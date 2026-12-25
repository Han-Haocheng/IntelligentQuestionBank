#!/usr/bin/env python3
"""check_pr_issue: 每个 PR 必须在正文里指向一个真实存在的 Issue（L2 CI 门禁）。

用法：
  python3 .agents/scripts/check_pr_issue.py [--event-file PATH] [--lookup api|none]

退出码：0 通过；1 正文未引用 Issue 或引用的编号全部无效；2 环境/读取/网络错误（fail-closed）。
`--lookup none` 仅用于离线自测，CI 中不得使用。
"""
import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request

ISSUE_REF_RE = re.compile(
    r"(?i)\b(closes|close|closed|fixes|fix|fixed|resolves|resolve|resolved|refs|ref)\s*:?\s*#(\d+)"
)
API_ROOT = "https://api.github.com/repos"
LOOKUP_API = "api"
LOOKUP_NONE = "none"


def die(code, message):
    print(message, file=sys.stderr)
    return code


def load_event(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def issue_numbers(body):
    """按出现顺序取出 Issue 编号，去重保序。"""
    seen, ordered = set(), []
    for match in ISSUE_REF_RE.finditer(body):
        number = int(match.group(2))
        if number not in seen:
            seen.add(number)
            ordered.append(number)
    return ordered


def issue_state(repo, token, number):
    """返回 ("valid"|"invalid"|"error", detail)：404→invalid；200 且含 number→valid；其余→error。"""
    request = urllib.request.Request(
        f"{API_ROOT}/{repo}/issues/{number}",
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "check_pr_issue",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            status = response.status
            payload = json.loads(response.read().decode("utf-8", "replace") or "{}")
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return "invalid", "404"
        return "error", f"HTTP {exc.code}"
    except Exception as exc:  # 网络不可达 / 超时 / 连接错误
        return "error", f"{type(exc).__name__}: {exc}"
    if status == 200 and isinstance(payload, dict) and payload.get("number") is not None:
        return "valid", str(payload.get("number"))
    return "error", f"HTTP {status}"


def branch_carries_issue(head_ref, number):
    """两种写法都接受：line/22-x（/22-）与 line-22-x（-22-）。"""
    return (f"/{number}-" in head_ref) or (f"-{number}-" in head_ref)


def main():
    parser = argparse.ArgumentParser(
        prog="check_pr_issue",
        description="每个 PR 必须对应一个存在的 Issue（PR 正文 Closes/Fixes/Resolves/refs #N）",
    )
    parser.add_argument("--event-file", default=None, help="覆盖 GITHUB_EVENT_PATH 的事件 JSON 路径（本地自测用）")
    parser.add_argument(
        "--lookup",
        choices=(LOOKUP_API, LOOKUP_NONE),
        default=LOOKUP_API,
        help="api=调用 GitHub API 校验存在性（CI 默认）；none=仅离线自测，CI 中不得使用",
    )
    args = parser.parse_args()

    if args.lookup == LOOKUP_NONE:
        print("lookup: none (offline test only)")

    event_path = args.event_file or os.environ.get("GITHUB_EVENT_PATH") or ""
    if not event_path:
        return die(2, "error: GITHUB_EVENT_PATH 未设置，且未传 --event-file")
    try:
        event = load_event(event_path)
    except FileNotFoundError:
        return die(2, f"error: 事件文件不存在：{event_path}")
    except json.JSONDecodeError as exc:
        return die(2, f"error: 事件文件不是合法 JSON：{event_path}（{exc}）")
    except Exception as exc:
        return die(2, f"error: 读取事件文件失败：{event_path}（{type(exc).__name__}: {exc}）")
    if not isinstance(event, dict):
        return die(2, "error: 事件 JSON 顶层不是对象")

    pr = event.get("pull_request")
    if not pr:
        print("skip: not a pull_request event")
        return 0

    body = pr.get("body") or ""
    number = pr.get("number")
    head_ref = (pr.get("head") or {}).get("ref") or ""
    base_ref = (pr.get("base") or {}).get("ref") or ""
    print(f"pr: #{number} {head_ref} -> {base_ref}")

    numbers = issue_numbers(body)
    if not numbers:
        return die(
            1,
            "error: PR 正文必须含 `Closes #<号>` 或 `refs #<号>`；实际正文前 200 字：" + repr(body[:200]),
        )

    if args.lookup == LOOKUP_NONE:
        valid = list(numbers)
    else:
        repo = os.environ.get("GITHUB_REPOSITORY") or ""
        token = os.environ.get("GITHUB_TOKEN") or ""
        if not repo or not token:
            return die(2, "error: 缺少环境变量 GITHUB_REPOSITORY / GITHUB_TOKEN，无法校验 Issue（fail-closed）")
        valid, invalid, unverifiable = [], [], []
        for n in numbers:
            state, detail = issue_state(repo, token, n)
            if state == "valid":
                valid.append(n)
            elif state == "invalid":
                invalid.append(n)
                print(f"invalid: #{n} ({detail})")
            else:
                unverifiable.append(n)
                print(f"unverifiable: #{n} ({detail})")
        if unverifiable:
            return die(2, "error: 无法校验 Issue 存在性（网络异常或非 200/404），不静默放行")
        if not valid:
            return die(1, "error: PR 引用的 Issue 编号全部无效（404）：" + ", ".join(f"#{n}" for n in invalid))

    print("ok: references issue(s) " + ", ".join(f"#{n}" for n in valid))
    if not any(branch_carries_issue(head_ref, n) for n in valid):
        print("warn: branch name does not carry issue number")
    return 0


if __name__ == "__main__":
    sys.exit(main())

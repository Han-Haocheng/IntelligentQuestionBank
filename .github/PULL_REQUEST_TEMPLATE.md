Closes #<issue号>

<!-- 提交前确认：目标分支为 main（唯一长期分支）；任务分支命名 line/<issue号>-<slug>，从 main 切出；改动只落在本次任务的写域内。 -->

## 关联 Issue

Closes #<号>

<!-- 一个 PR 至少关联一个 Issue；无关联 Issue 的 PR 会被打回，多关联写多行。 -->

## 改动摘要

<!-- 逐条写清改了什么、为什么改；不贴大段 diff，不贴与本次改动无关的内容。 -->

1. ...
2. ...

## 验证证据

<!-- 贴可复算的命令与原始输出摘录（关键行 + 退出码）；没跑的门禁逐项写明「没跑 + 原因」。 -->

| 命令 | 结果（原始输出摘录 / rc） |
| --- | --- |
| `<命令>` | `<输出摘录>`，rc=<退出码> |

未跑的项与原因：

- `<门禁项>`：<为什么没跑>

## 门禁清单

- [ ] `python3 .agents/scripts/platform_entries.py check` 通过
- [ ] 本地门禁全绿（`.githooks/` 仅作提前发现，合并闸门是必需检查）：
  - [ ] 前端：`cd frontend && npm ci && npm run build`
  - [ ] 后端：`mvn -B package --file backend/pom.xml`
  - [ ] qbank-web：`mvn -B -DskipTests package --file qbank-web/pom.xml`
  - [ ] 测试：后端 193 个 `@Test` 随 `backend-package` 跑；前端与 qbank-web 本项目无自动化测试（本项目无此项自动化）
  - [ ] 改 `db/init.sql` 时：人工验证可重复导入（幂等）
- [ ] 样式令牌：`bash .agents/scripts/check_md_tokens.sh`
- [ ] 必需检查六项全绿：`frontend-build` / `backend-package` / `qbank-web-package` / `style-tokens` / `pr-issue-link` / `static`
- [ ] 未涉及的影响域在上方显式写「本项目无此项」，不留空勾

## 红因分析（若本 PR 检查曾变红）

<!-- 审查报告 = 对必需检查「出红」的分析结论；未变红可留空。 -->

## 影响域与回退

<!-- 影响域：前端 / 后端 / qbank-web / DB / 规范。回退：写清回退方式与回退后的预期状态。 -->

- 影响域：
- 回退方式：

## 署名

Agent: <平台>/<模型>

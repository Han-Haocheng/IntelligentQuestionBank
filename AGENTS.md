# AGENTS.md — AI 协作强制约定（唯一事实源）

> 适用：本仓库全部 AI 代理与成员（DSH / Trae / Claude Code / Copilot / Cursor / Cline / Gemini 等）。
> 本文件是规则唯一事实源。各平台入口文件由 `.agents/scripts/platform_entries.py` 从下方 `RULES` 块渲染，**禁止手写正文**；未登记即出现的入口文件由 CI 判红。
> 修改规则：只改 `RULES` 块 → `generate` → `check` 通过 → 提交。

<!-- RULES:BEGIN -->
## 硬性约定（所有平台、所有成员，违反即事故）

1. **先对齐**：实质请求先输出「理解 / 异议 / 动作」。方案有错误、风险或会累积技术债时必须反驳并给替代方案；不可逆、敏感、跨契约、需求歧义 → 停下等确认。
2. **分支与推送**：`main` 是唯一长期分支；任务在短命分支上开发（命名 `line/<issue号>-<slug>`，从 `main` 切出），经 PR 合入 `main`。禁止 force、rebase、直接 push `main`；发布 tag 仅由发布工作流创建。push 任务分支与开 PR 只在用户明说「推送」后执行。**唯一例外**：发布工作流以 DeployKey 直推 `main` 的机器版本提交（`chore(release): …`）。**每个 PR 必须对应一个 Issue**：PR 正文须含 `Closes #<号>` 或 `refs #<号>`，分支名带该 Issue 号；无 Issue 不开分支、不开 PR（由 `pr-issue-link` 检查强制）。
3. **提交带 pathspec**：`git commit -m "..." -- <文件>`；禁止 `git add -A`；误暂存用 `git restore --staged <文件>` 摘出，不动工作树；禁止 `--no-verify`。
4. **禁改清单**：版本声明文件（见「版本与发布」）、`CHANGELOG.md`、依赖与锁文件、`.github/workflows/` 发布三件（beta / formal / release）、他人未提交改动。人工发布走 `.github/scripts/bump-version.sh`。受保护路径的例外：提交信息含 `Protected-Change-Approved-By: <授权人>` 且该值在 `gate-config.json` 的 `protected_change_allowed_values` 内时，L1 与 L2 一致放行；此外无其它通道（`chore(release)` 前缀与 `github-actions[bot]` 作者沿用发布白名单）。
5. **提交前必跑与 CI**：提交前跑 `python3 .agents/scripts/platform_entries.py check`；有结构化任务时加 `python3 .agents/scripts/task check <任务id>` 与 `python3 .agents/scripts/gate.py check`。PR 由 GitHub CI 把关，**合并闸门 = 必需检查全绿**：`frontend-build` / `backend-package` / `qbank-web-package` / `style-tokens` / `pr-issue-link` / `static`（`backend-package` 承载后端单测、`static` 承载门禁：脚本编译、task check、gate doctor、平台入口同源、提交范围校验）。这六项在 `main` 的 ruleset 上为必需检查，缺一不得合并；`.githooks/` 本地门禁仅作提前发现。
6. **写域互斥**：同一文件域同一时刻只允许一个写者，动手前声明写域；全量构建与门禁由协调者统一执行。
7. **任务状态以 GitHub 为准**：Issue 记录需求与**分析结论**（分析完成后以评论写入该 Issue）、PR 记录交付与**检查结果**（必需检查即审查闸门）、Project 看板做调度；`.agents/COLLAB_STATE.md` 已归档只读。**必需检查变红时，须在 PR 中给出对该红因的分析结论（审查报告），修绿后再合并**；不另设机器校验。
8. **越界即停**：方案偏离、门禁变红、契约冲突、无归属改动 → 保留现场上报，不盲目重试，不自行扩大范围。
<!-- RULES:END -->

## AI 工作流

> 本节登记本仓 AI 工作流的现状事实与最小口径，不复制全局文档全文；全局 `~/.dsh/AGENTS.md` 优先级更高，冲突以全局为准。

1. **派工机制现状**：本仓无 `.agents/flow` → project-flow 未初始化 → 按通用派工执行：不建卡、不写决策、不做 claim / 门禁台账动作。若后续建卡，任务书以 `.agents/tasks/TASK-00x`（markdown，已跟踪）为准；当前仅 `TASK-001.md`、`TASK-002.md`。任务以 GitHub Issue 为载体，派工对应一条 `line/<issue号>-<slug>` 短命分支（从 `main` 切出）或本机工作树分支，交付经 PR 合入 `main`；PR 由 CI 把关；分析结论以评论写入 Issue；**若 PR 的必需检查曾变红，红因分析与处置结论写入该 PR（即审查报告）**。看板与标签口径（2026-12-25 建立）：Project #4「智能题库仓 任务看板」（https://github.com/users/Han-Haocheng/projects/4，已链接本仓）；字段 Status（Todo / In Progress / In Review / Blocked / Done）、Priority（P0 / P1 / P2）、Area（frontend / backend / qbank-web / db / spec / infra）；标签前缀 type/*（feat / fix / docs / chore / spec / ci）、area/*（同名六域）、status/blocked；原有 bug / enhancement / accessibility 等 10 个标签保留不动。
2. **台账判定键与遗留物**：判定键 = 主检出 `<root>/.agents/flow/flow.json` 存在且 `schema: 2`；不存在即未初始化（依据：project-flow `packages/core/lib/store/contract.mjs:24` `CONTRACT_REL = '.agents/flow/flow.json'`、`CONTRACT.md:1365`）。遗留物：根 `flow.json`（schema 1，2026-10-28，未跟踪未入库，当前 loader 无读取点）与 `.dsh/flow/`（schema 2 但 `store.root = ".dsh/flow"`，2026-10-30，被 `.gitignore:31` 忽略）均为 2026-11-08 布局变更前产物（project-flow `fe4827d`）；**派工 / 门禁 / 巡检不读不写、不作判据**，清理另立一笔。本工作树内无这两处遗留物。
3. **子代理角色与写域**：三类角色——分析（只读取证）/ 实现（改文件、跑门禁）/ 裁决（评审放行），按领域长期复用、不新建同域代理；同一文件同一时刻仅一个写者。派工必须写死双重范围（可读范围、可写路径、可跑命令）。角色定义与纪律引用全局 §一，本文件不复制全文。
4. **派工必带项**：① 技能（本仓无 `.agents/flow` 且无仓内角色技能时，改为内联「逐步骤循环表：步 / 命令 / 判据 / 回退」，并写明这是替代口径）；② 禁 `wait_agent` 轮询，派工后本轮收尾、等唤醒；③ 子代理只回结论，不贴完整 diff 与长日志。三项均为全局 §一的收窄，不新增权限。
5. **输出预算**：单条工具输出 ≤8KB；超限只回头 60 行 + 尾 20 行 + 落盘路径；大 JSON / 日志 / 全量表落文件只回路径。引用全局 §五。
6. **记忆系统路由**：空间 id 与路由以全局 `~/.dsh/AGENTS.md` §四 M1–M3 为唯一真源，**本文件不复制 UUID 清单**。实测事实：题库路由空间 `d7b1afe3…` 当前 `active=false`，写入前需先激活；M3 尚未覆盖 `default` 与 `legado` 两个 active 空间。双轨边界：历史决策走 mnemon（M1–M3），资料原文走 OpenViking `find` 且限 `--uri viking://user/hanhaocheng/resources`，两库不混用（引用全局 §五）。
7. **工作树与分支**：DSH 独立工作树位于 `.agents/worktrees/<name>`（本机运行环境、不入 git），分支名即工作树名。主检出常驻 `main`（dev 取消后由协调者切换；本卡不动主检出）。工作树内提交按第 3 条带 pathspec 定点提交，push 与切分支仍按第 2 条与全局 T4 执行。分支命名约定见第 2 条（任务分支 `line/<issue号>-<slug>`，从 `main` 切出）：PR 目标分支为 `main`。
8. **第三方前置与归类**：第三方操作前置引用全局 §六；对话归类 D1–D4 引用全局 §五，本文件不重写。

## 平台入口

| 项 | 约定 |
|---|---|
| 规则源 | 本文件 `RULES` 块，唯一可编辑处 |
| 生成 | `python3 .agents/scripts/platform_entries.py generate` |
| 校验 | `python3 .agents/scripts/platform_entries.py check`：0 通过 / 1 漂移或未登记 / 2 配置错误；CI 与 pre-commit 均执行 |
| 新平台接入 | 成员在 `.agents/platforms.json` 登记后生成；仓库内出现未登记的已知入口文件即判红 |
| 本机专用入口 | `install --local`（如 `.trae/rules/project_rules.md`），写入本机，不入 git |
| 能力差异 | 任务板、多代理编排等仅部分平台具备；任一强制约定不得依赖平台独有能力，共同下限 = git + bash + python3 |

平台入口不预置：用哪个平台由该成员自行登记并生成，不替他人决定文件形态。

## 验证门禁（全绿才提交；缺项须显式写「本项目无此项」）

- 前端：`(cd frontend && npm ci && npm run build)`
  - 同源说明：`.agents/gate-config.json` 的 `build.frontend` 为 `bash -c "npm ci && npm run build"`（cwd=frontend），与本行、`.github/workflows/release.yml:75-76` 及 `:154-155`、`docs/13-frontend-md3-审计与迁移方案.md:66,80` 一致；`gate.py:191-194` 按单条 argv 直接 exec，故用一层 shell 承载两条命令。
- 后端：`mvn -B package --file backend/pom.xml`
- qbank-web：`mvn -B -DskipTests package --file qbank-web/pom.xml`
- 测试：后端 193 个 `@Test` 随 `backend-package` 跑（`mvn -B package --file backend/pom.xml`）；前端与 qbank-web 本项目无自动化测试（本项目无此项自动化）
- 样式令牌：`bash .agents/scripts/check_md_tokens.sh`
- DB：本项目无自动 DB 门禁（本项目无此项自动化）；改 `db/init.sql` 须人工验证可重复导入（幂等）
- 文档：`docs/` 下 md 受 `.agents/doc-standard.json` 约束（入口 `gate.py:92`，配置读取在 `.agents/scripts/doc_check.py:23`，经 `gate-config.json:3` 的 `doc_standard` 加载）
- CI：PR 到 `main` 与 push 到 `main` 触发 `.github/workflows/ci.yml`（五个 job）与 `.github/workflows/discipline.yml`（static）；六项（frontend-build / backend-package / qbank-web-package / style-tokens / pr-issue-link / static）在 main ruleset 上为必需检查，缺一不得合并；`pr-issue-link` 仅 pull_request 事件运行。

## 门槛阶梯

| 层 | 位置 | 强度 | 内容 |
|---|---|---|---|
| L1 | `.githooks/` | 提前发现 | `bash .agents/scripts/bootstrap.sh` 安装 `core.hooksPath`；无任务上下文也检查提交格式、受保护路径、平台入口同源 |
| L2 | `.github/workflows/`（`discipline.yml` 静态门禁 + `ci.yml` 构建测试） | 权威，不可绕过 | 提交范围校验（格式 / 禁改文件 / 白名单）、平台入口同源、任务与门禁自检、GitHub CI 与 discipline 六个检查（frontend-build / backend-package / qbank-web-package / style-tokens / pr-issue-link / static） |
| L3 | 协调者验收 | 兜底 | 复查提交内容、全仓复跑门禁、检查影响域接口兼容 |

现状（更新于 2026-12-26）：dev/beta 分支已取消，`main` 为唯一长期分支；main 的 ruleset 目前仅含 deletion / non_fast_forward，**阶段 3 将收敛为含 pull_request 与六项必需检查**（frontend-build / backend-package / qbank-web-package / style-tokens / pr-issue-link / static）；push `main` 与 PR `main` 均触发门禁（ci.yml + discipline.yml）。

版本放行白名单：作者 `github-actions[bot]` 或标题前缀 `chore(release)`；其余提交触及版本声明或 `CHANGELOG.md` 一律由 L2 阻断；受保护路径另有人类授权通道：提交信息带 `Protected-Change-Approved-By: <授权人>`（授权人取自 `gate-config.json`）

## 已知缺口（登记，非裁决）

本节只登记事实与现状，**不改变任何门禁强度**；每条列出证据、现状与本次不动的原因。

- **平台入口同源零覆盖**：`.agents/platforms.json:8` `targets: []`，仓内无任何登记入口文件。现状：`platform_entries.py check` 属空集绿 rc=0，同源校验对入口文件无实际约束。本次不动：登记新平台或收紧门禁属契约面决策，未获授权。
- **L2 不跑 `gate.py check`**：`.github/workflows/discipline.yml:24-37` 只做 `py_compile` / `task check --all-active` / `gate.py doctor`（`:24-29`）与平台入口同源（`:30-37`）；scope、文档标准、sync 校验只挂 L1 且需任务上下文。现状：CI 权威层未覆盖上述三面。本次不动：补进 L2 即改门禁强度。
- **台账 Active 与任务书不符**：`.agents/COLLAB_STATE.md:40`、`:46` 声明 TASK-003 / TASK-004，而 `.agents/tasks/` 只有 `TASK-001.md`、`TASK-002.md`。现状：门禁仅 WARN，rc=0。本次不动：补 TASK-003/004 属新增交付物，已明确排除；WARN 不升级。本轮起 `.agents` 台账已降为本机缓存，该不一致不再阻断提交；库存清理另立一笔。
- **LFS 钩子挡 push**：本工作树 4 个未跟踪 git-lfs 钩子 `.githooks/post-checkout`、`post-commit`、`post-merge`、`pre-push`（`git status --porcelain` 实测 `??`），而 `gate.py:140-142` 的 push 门禁要求工作区干净（`worktree: DIRTY`）。现状：push 前需先处置这 4 个文件。本次不动：清理或纳管属本机环境处置，另立一笔。
- **协作技能实体缺失**：证据 = `.agents/COLLAB_STATE.md:12` 记「通用 2.9 / 项目 2.6」，`.agents/templates/collab-state.md` 已对齐为同值（2026-12-25 本次）；两者所指技能实体在仓内与本机均未找到。现状 = 台账中的技能版本号无对应实体可核对（版本双源已消除）。处置 = 若该技能确已弃用，另立一笔把该字段停用。
- **发布双源**：`.github/RELEASE_AUTOMATION.md` 存在，但本文件「版本与发布」节未引用。现状：发布口径有两个来源，读者可能只看其一。本次不动：本轮只做事实补登，发布节文本未在授权范围内改动。
- **构建类门禁在沙箱内的环境前置（实测）**：证据 = 2026-12-25 本工作树实测：① 后端 `JAVA_HOME=/usr/lib/jvm/java-17-openjdk mvn -B -Dmaven.repo.local=<可写目录> package --file backend/pom.xml` → `Tests run: 193, Failures: 0, Errors: 0, Skipped: 0`、`BUILD SUCCESS`、19.4s；② 去掉前置会得到两种环境性假红：默认 JDK 27 下 Mockito 无法 mock（同命令 `Errors: 47`），`~/.m2` 与 `/opt/maven-repo` 只读致 Maven 无法创建 `.locks`（rc=1）；③ 前端 `cd frontend && npm ci` → `touch /home/hanhaocheng/.npm/probe: 只读文件系统`、`EXIT=226`（以 `npm_config_cache=<可写目录>` 绕行**未实测**）。现状 = 在 DSH 会话内跑构建类门禁须显式指定可写缓存目录与正确 JDK，并非不可执行；正式验收仍应由协调者在原生 shell 或 PR 上的 CI 执行。
- **FUSE 孤儿文件陷阱（ENOTEMPTY）**：证据 = `.agents/COLLAB_STATE.md:49`、`:109`。现状 = `frontend/node_modules/@rollup/rollup-linux-x64-gnu` 曾因 `.fuse_hidden*` 致 `npm ci` ENOTEMPTY；同源改动后 `gate.py build --scope frontend` 每次都跑 `npm ci`，该陷阱会直接命中此命令。本次未复跑，未坐实。
- **doc-standard 将 docs/ 业务文档判为 design 而必然判红**：证据 = `.agents/scripts/gate.py:45-53`（路径不含 incident/release/task 即归 design）、`:90-94`（仅对暂存区中 `docs/` 的 .md 调 `doc_check.validate`）、`.agents/doc-standard.json` 只有 `vague_words`/`max_lines`/`required_sections` 三键、无按路径或文件名匹配的键；实测 5 个业务 md 行数为 739/245/179/101/329（design 上限 150）、必备章节缺 8、含糊词「可能」命中。现状 = `docs/` 下业务文档一旦进入暂存区并按 design 校验即报错，与其是否真是设计文档无关；该路径仅在 `gate.py check` 跑起来时才可达（见本节「L2 不跑 `gate.py check`」条）。本轮不动：修它要改门禁口径（新增路径豁免或类型映射），属契约面变更且不在本轮授权内。
- **受保护路径在「重命名走」时两层均漏拦**：证据 = 2026-12-25 本工作树实测：`git mv` 一个受保护文件（改为非受保护名）后 `git diff --cached --name-status` 为 `R100 旧 新`，而 `--name-only` 只列新名（`diff.renames` 默认 true）；L1 `.githooks/commit-msg` 与 L2 `.agents/scripts/range_check.py` 取文件集合都用 `--name-only`，实测两层 rc 均为 0（放行）。现状 = 受保护文件可经重命名绕过两层拦截（既有口径，非本轮引入）。本轮不动：收紧需两层同时改为比对 `--name-status` 的旧名（或加 `--no-renames` / `-M0`），属门禁口径变更，未获授权。
- **main 强制规则（2026-12-26 起）**：证据 = `gh api repos/Han-Haocheng/IntelligentQuestionBank/rulesets` 实测 `22777166`（protect-dev-history）含 `pull_request` + required checks（`frontend-build` / `backend-package` / `qbank-web-package` / `style-tokens` / `pr-issue-link`），`22776837`（protect-release-branches，覆盖 main/beta）仅含 `deletion` / `non_fast_forward`；dev 取消后 `22777166` 成为遗留。现状 = 六项必需检查（含 `static`）尚未落到 main 的 ruleset，阶段 3 收敛；当前 push `main` 与 PR `main` 已触发 ci.yml + discipline.yml，发布流以 DeployKey bypass 直推 main 与标签。本次不动：ruleset 变更由协调者执行，不在本卡授权内。
- **分支命名与建 Issue 的口径（已定，2026-12-25）**：每个 PR 必须对应一个 Issue（RULES 第 2 条，`pr-issue-link` 检查强制）——先建 Issue 再开分支与 PR；无 Issue 不得开分支与 PR。此前本轮早期曾因无 Issue 而用日期段命名分支，该偏离已由本条消除。
- **合并方式已收口（更新于 2026-12-25）**：证据 = `gh repo view` 实测 `mergeCommitAllowed=false`、`squashMergeAllowed=true`、`rebaseMergeAllowed=false`、`deleteBranchOnMerge=true`（此前读数为三开关全开 + 不自动删分支）。现状 = 只允许 squash 合并、合并后自动删头分支。本次不动：该设置已在 GitHub 侧生效，本条仅同步读数。
- **发布为 tag 驱动，首次真实发布待验证（2026-12-26 起）**：beta 与正式版均在 `main` 上 bump + 提交 + 打 tag（`beta-release` / `formal-release` 均为手动派发），由 `v*` tag 事件触发 `release.yml` 出包并创建 Release；提交数阈值自动 beta 已废弃，beta 触发模型（目标 Issue 驱动）待下一 Issue 定。证据 = 2026-12-25 旧阈值模型下 Beta Release run `51751266145` 全部 12 个业务步 skipped；历史上唯一真跑 run `40514667213`（2026-10-27）用的是改动前工作流，不能证明新路径。现状 = 新流程（main + tag 驱动）尚未真实跑过一次发布，需首次派发验证。
- **本地 `pull.rebase=true` 与第 2 条相冲（已修）**：证据 = `git config --get-regexp 'pull\.'` 实测曾为 `true`；现状 = 本仓已改为 `pull.rebase=false` + `pull.ff=only`；全局 `~/.gitconfig` 仍为 `pull.rebase=true`（按用户裁决本轮不动，由仓库级覆盖生效）。

## 版本与发布

- 版本声明：`frontend/package.json`、`frontend/package-lock.json`、`backend/pom.xml`、`qbank-web/pom.xml`、`README.MD`（启动 jar 名）
- beta：手动派发 `.github/workflows/beta-release.yml`（版本号暂由 `.github/scripts/next-beta-version.sh` 计算，目标 Issue 驱动口径待下一 Issue 落实）→ main 上 bump 并打 `vX.Y.Z-beta.N` tag；正式版：手动派发 `.github/workflows/formal-release.yml` 打 `vX.Y.Z` tag；两者由 tag 触发 `.github/workflows/release.yml` 打包并创建 Release（tag 含 `-beta.`/`-rc.`/`-alpha.` 标预发布）

## 协作台账与脚本

- 台账 `.agents/COLLAB_STATE.md` 已**归档只读**（历史见 `.agents/COLLAB_STATE.archive.md`）；任务 / 分析 / 审查 / 状态的权威源全部在 GitHub（Issue / PR / Project 看板，见硬性约定第 7 条）
- `bootstrap.sh` 装钩子与环境自检；`check_staged_files.sh` 暂存区归属自检；`check_state.sh` 恢复前体检
- 旧协作脚本 `collab_status.sh` / `collab_sync.sh` / `heartbeat_sync.sh` / `ledger_union_merge.sh` 与心跳目录 `.agents/heartbeat/` 已删除（dev 集成分支取消后的遗留物）

## 并行协作

- 并行前提：文件域两两不相交、任务书写明边界、协调者统一提交
- 共享热点单写：`AGENTS.md`、`COLLAB_STATE.md`、`gate-config.json`、`platforms.json`、发布相关文件
- 多 clone：push 前必 `git fetch` 复核；禁止默认 rebase；冲突用 merge + union；无归属改动先冻结上报

## 工作环境

- `.dsh/`、`.dsh-ops/`、`.trae/`、`.tools/`、`.agents/heartbeat/` 为本机运行环境，不入 git；删除前确认无本机进程使用
- Windows 成员用 Git for Windows 的 Git Bash 或 WSL 执行 bash / python3 脚本；cmd 与 PowerShell 无原生 bash

## 提交风格

- Conventional Commits：`feat|fix|docs|chore|ci|refactor|style` + 可选范围 + 中文说明
- body 带 `Agent: <平台>/<模型>`；结构化任务带 `Task: T-YYYYMMDD-NN`
- 原子提交：一个可独立验证的步骤一个提交

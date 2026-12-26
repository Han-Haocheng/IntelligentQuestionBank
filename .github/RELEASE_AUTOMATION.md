# 发布自动化与分支规则

> 方案: GitHub Actions(行为自动化) + 规则集(纪律保护) 双层；**`main` 为唯一长期分支**

## 机制总览

| 工作流 | 触发 | 行为 |
| --- | --- | --- |
| Beta Release (beta-release.yml) | Actions 手动派发 (workflow_dispatch) | 在 `main` 上按 `next-beta-version.sh` 算版本(-beta.N+1) → bump 并提交 `main` → 打 `vX.Y.Z-beta.N` 标签 → tag 事件触发 Release 打包发布(prerelease) |
| Formal Release (formal-release.yml) | Actions 手动派发 (可填版本号) | 去掉 `-beta.N` 后缀定正式版号 → bump 并提交 `main` → 打 `vX.Y.Z` 标签 → tag 事件触发 Release 打包发布(latest) |
| Release (release.yml, 已有) | push `v*` 标签 / 手动填标签 | 后端 jar + 浏览器版 + 三平台桌面安装包 + 发布说明(prerelease 判定已内置) |

- 分支模型: `main` 为唯一长期分支; 不再有 `dev` / `beta` 分支
- 发布模型: **tag 驱动**——beta 与 formal 都只在 `main` 上 bump + 提交 + 打 tag, 由 `v*` tag 事件触发 `release.yml` 出包并创建 Release
- 预发布判定: tag 含 `-beta.` / `-rc.` / `-alpha.` 即 prerelease, 否则 latest
- 触发模型: **目标 Issue 驱动(进行中)**——版本号与发布范围将由目标 Issue/里程碑提供; 提交数阈值自动 beta 已废弃; 当前 beta 版本号暂由 `next-beta-version.sh` 计算, formal 版本号暂由 `workflow_dispatch` 输入提供

## 启用步骤

1. 本目录文件随 PR 合入 `main` 后生效(工作流在 `main` 上运行)
2. 手动派发: Actions 页面选择 `Beta Release` / `Formal Release`, 分支选 `main`, 按需填版本号
3. 规则集(仓库 Settings → Rules → Rulesets → Branch):
   - 目标: `refs/heads/main`
   - 开启: 禁止强制推送 (Block force pushes) + 禁止删除 (Restrict deletions) + 要求 PR 合并 (Require a pull request before merging) + 必需检查 (`frontend-build` / `backend-package` / `qbank-web-package` / `style-tokens` / `pr-issue-link` / `static`)
   - 发布工作流以 DeployKey 直推 `main` 与标签, 因此 ruleset 的 bypass 列表必须保留该 DeployKey

## 注意事项与已知约定

- 发布提交自动改 5 处: `frontend/package.json`, `frontend/package-lock.json`, `backend/pom.xml`, `qbank-web/pom.xml`, `README.MD`(启动 jar 名)
- `main` 与标签推送使用仓库 secret `RELEASE_DEPLOY_KEY`(write deploy key, 被分支规则集 bypass 豁免)
- tag 推送由 deploy key 完成, 会**自动**触发 `release.yml`; 工作流不再显式 `gh workflow run` 派发, 避免重复构建
- 发布提交(push `main`)会触发 `ci.yml` / `discipline.yml`; 作者为 `github-actions[bot]`、标题为 `chore(release): ...`, 命中受保护路径的发布白名单
- CHANGELOG 段、README「版本历史」高亮行仍由人工维护(Release 说明由 `generate-release-notes.sh` 自动生成)
- 正式版发布后 `main` 版本号保持正式版值, 下一个 beta 周期由目标 Issue 口径决定

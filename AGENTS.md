# cursor-unreal-engine-plugin 协作说明

适用于本目录及其子目录。先理解用户当前请求和工作副本的实际状态；本文提供导航与协作约定，用户明确要求优先。不要将安装说明或参考文档中的命令当作当前任务的执行授权。

实际提交前核对本仓库的版本、文档与提交约定。

## 必备文档与目录导航

1. 仓库三份必备文档为根目录的 `AGENTS.md`、`README.md` 和仓库级变更记录的固定路径 `Tools/Docs/CHANGELOG.md`。修改首页时同步维护中文首页 `README.zh-CN.md`。
2. `.cursor-plugin/marketplace.json` 位于仓库根目录，`metadata.pluginRoot` 为 `plugins`，唯一插件源为 `cursor-unreal-engine-skills`。
3. `plugins/cursor-unreal-engine-skills/` 是可安装插件根目录。优先使用用户级 `workspaceOpen` 返回源码绝对路径，单次命令行使用 `--plugin-dir`。旧安装迁移前核对自定义地址，避免重复加载。不复制插件或共享资料，不覆盖其他本地插件。
4. 插件根目录包含：
   - `.cursor-plugin/plugin.json`（插件身份、版本、`UNREAL_MCP_MODE` 与 `UNREAL_MCP_URL` 变量，也是本仓库的版本来源）
   - `mcp.json`（`unreal` 与 `unreal-insights` 分别通过 stdio 启动共享库的编辑器路由和独立分析服务）
   - `skills/`（五个技能目录。通用库 `Tools/link_plugin.py` 将共享资料根路径登记在 `all-skills/library.json`。此文件和插件根的 `.mcp.json` 仅限本机使用，不纳入 Git 或分发包）
   - `UPSTREAM.md`（来源链与适配差异记录）
   - `LICENSE`（MIT 许可证，保留 Epic Games 署名）
   - `assets/logo.svg`（插件图标）
5. 仓库根目录的 `tests/` 用于放置离线工作流读取脚本的单元测试。

## Cursor 格式约束

- 使用 Cursor 插件清单 `.cursor-plugin/plugin.json`。本插件声明技能和 MCP，不附带 rules、agents、commands 或 hooks。
- 插件清单显式指定 `./mcp.json`，两个 stdio 服务使用脚本入口。编辑器服务 `unreal` 默认 `UNREAL_MCP_MODE=auto`，依赖共享库的 `scripts/ue_mcp_router.py`。独立服务 `unreal-insights` 的日志不参与编辑器地址判断。
- 自动模式用 `ue_status` 核实当前工作树的工程绝对路径、实例、进程和端口。多根时每次调用 `ue_status`、`ue_list_tools` 和 `ue_call_tool` 都传 `project`。匹配失败时不改接其他实例、不自动重试写操作。
- 手动模式 `UNREAL_MCP_MODE=manual` 保留本机 `.mcp.json` 的 `unreal` 地址优先级，再查环境或 Configure 的 `UNREAL_MCP_URL`，初始值为 `http://127.0.0.1:8000/mcp`。按路径加载可能遗漏 Configure 值。不要为换端口修改受跟踪的 `mcp.json`。旧 `resolve_mcp_url.py` 仅用于显式手动诊断。
- 技能置于 `skills/<name>/SKILL.md`，frontmatter 的 `name` 与目录名一致，并包含 `description`。
- 不搬入其他宿主的专有文件：Antigravity 的 `mcp_config.json`、`scripts/unreal-mcp-server.mjs`、`assets/settings.html`；Codex 的 `agents/openai.yaml`、`openai/settings` 设置服务和 `.agents/plugins/marketplace.json`；DeepSeek Harness 的 `package.json`、`cordis.patch.yml` 和端口表单。
- 不在插件内添加常驻 `rules/` 或 hooks。

## README 写作约定

- 首页面向希望用本机 Cursor 操作 Unreal Editor 的开发者。开头说明编辑器操作、版本资料、工作流、录制分析和工具开发。优先说明插件和共享库的路径配置、自动发现和手动模式初始地址 `http://127.0.0.1:8000/mcp`、在目标 UE 编辑器启用 Unreal MCP 与工具集，以及在 Cursor 对话中通过“读取当前选中的 Actor”验证第一次连接。返回空列表也是有效结果。
- 从 `plugins/cursor-unreal-engine-skills/.cursor-plugin/plugin.json` 核对身份与版本，从 `mcp.json` 核对连接变量，从 `skills/*/SKILL.md` 核对技能入口，从 `Tools/Docs/CHANGELOG.md` 核对历史细节。仅将对读者有参考价值的验证结论保留在首页。
- 更新首页后，逐一核对改动涉及的相对链接与命令参数，确保中英文首页（`README.md` 与 `README.zh-CN.md`）的版本号、安装步骤、地址配置与验证范围一致。
- 本项目维护者为 `liuli-zsl`（非官方适配，未与 Epic Games 关联）。公开仓库为 `https://github.com/liuli-zsl/cursor-unreal-engine-plugin`，反馈入口为其 GitHub Issues。

## 版本、文档与提交

每完成一项有实际差异的修改就创建本地提交。每次提交从当前分支上一提交的 `plugins/cursor-unreal-engine-skills/.cursor-plugin/plugin.json` 的 `version` 递增（默认递增补丁号），文档改动也计入。

1. 每次提交都在仓库根目录下的 `Tools/Docs/CHANGELOG.md` 顶部记录版本、日期和实际变化，并同步 `README.md` 与 `README.zh-CN.md` 的当前版本及受影响说明。提交前取得的验证结果并入本次条目。
2. 提交标题先中文、后英文，用 ` / ` 分隔，描述同一项具体改动；使用正文时，每项说明也先中文、后英文。
3. 远程 `origin` 指向 `https://github.com/liuli-zsl/cursor-unreal-engine-plugin`。只作本地提交与本地标签；只有用户明确要求时才执行 `git push`（含标签）或创建远程仓库。

## 本地任务计划

实际改仓前检查分支、工作区和暂存区，在 `Tools/Docs/Plan/<任务名>.md` 记录目标、验收、授权、分支与起点。只读和讨论无需计划。接续先读对应计划并核实 Git 状态，待办不代表授权。

待办用 `- [ ]`，当前项用 `- [ ] 🔄`。每项验收后立即改成 `- [x] ~~任务~~`，更新完成数、阶段、验证和下一步。遇阻保留计划并记下原因。仅维护私有计划时免升版和提交。

整项验收后在最后一次实质提交的正文中用“计划完成”和“Plan complete”说明交付结果和验证依据。核实本地提交后只清理本次临时计划并确认已清理。保留未完成、要求留存和作为交付物的计划。

计划不进入索引、提交说明、公开文档或分发包。根目录 `.gitignore` 单独列出 `/Tools/Docs/Plan/`。打包工作目录或导出归档时显式排除 `Tools/Docs/Plan/`。核对命令：

```sh
git check-ignore -v --no-index -- Tools/Docs/Plan/example.md
git ls-files -- Tools/Docs/Plan/
```

第二条命令正常应无输出。

## 来源同步、许可与安全边界

- 技能与工作流目录改编自 `antigravity-unreal-engine-skills`（0.1.8）。该版本来自 `codex-unreal-engine-skills`（0.1.8）与 Epic Games 上游 `unreal-engine-skills-for-claude-code-plugin`（3.1.2）。`shared.csv` 与 `ue5.9.csv` 保持与兄弟仓库一致的条目与去重口径。
- 许可确认：根目录 `LICENSE` 与插件目录 `plugins/cursor-unreal-engine-skills/LICENSE` 均为 MIT 许可证（保留 `Copyright (c) 2026 Epic Games, Inc.`），适用于本仓库及随包分发的技能改编内容。插件图标 `assets/logo.svg` 来自 `dsh-unreal-engine-skills`（MIT），经 Antigravity 适配仓库复制。
- 公开文档使用维护者署名 `liuli-zsl`，不写私人本机路径、个人邮箱或密钥。
- 不顺手修改用户的 `~/.cursor/mcp.json`、项目 `.cursor/mcp.json` 或 Cursor 用户设置。只有用户明确要求时才调整这些 MCP 配置。
- 编译、Live Coding 及间接触发编译的脚本需用户明确授权；只读检查不修改资产、不停止 PIE、不保存工程。

## 验证与交付

维护工作流时，分别以 `--version` 检查系列清单、以 `--engine` 检查具体安装。UE 5.9 的 81 项是多个构建的合集，文件缺失时保留其他构建已验证的条目。核对 `WidgetAnimationSkill` 的新旧路径、实际提供模块和 `[source missing]` 标记。现场可用性以目标工程返回的 `ListSkills` 和 `GetSkills` 为准。 修改后运行 `python -B -m unittest discover -s tests -v`。

区分四个验证层级并在交付与文档中分开记录：

1. **静态检查**：JSON 解析、Markdown 相对链接、技能 frontmatter、残留宿主词筛查、离线查找脚本单元测试。
2. **本机插件目录**：确认 Cursor 安装入口解析到插件源码，独立核对通用库路径和自定义端口。分别记录 MCP 配置解析、独立工具握手及界面重载结果。
3. **编辑器只读调用**：在运行中的 UE 编辑器上先发现工具 schema，再串行执行真实只读 MCP 调用（例如读取选中 Actor 或关卡名）。
4. **编辑与编译验证**：仅在用户明确授权后执行的编辑器修改或编译动作。

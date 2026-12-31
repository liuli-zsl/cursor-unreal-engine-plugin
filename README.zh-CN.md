# Unreal Engine Plugin for Cursor

[English](README.md) | 简体中文

在本地 Cursor 会话中通过 MCP 操作 Unreal Editor、按目标版本检索内置引擎工作流，或编写工具集与 Unreal Agent Skill。本插件基于 [Epic 官方 Claude Code 插件](https://github.com/EpicGames/unreal-engine-skills-for-claude-code-plugin) 改编，为非官方适配版。

当前版本 **0.2.1**，同一插件支持 **UE 5.8 和 5.9**。五个技能覆盖编辑器控制、内置工作流、工具集开发、引擎技能编写和 235 个开发专题。还可以通过独立的 Unreal Insights 服务分析已有录制，核对发布说明、引擎安装与在线工具变化。

[用 AI 智能体运行编辑器 Python](plugins/cursor-unreal-engine-skills/skills/unreal-mcp/references/python-agents.md)。先用只读示例核对引擎版本，再按版本选择工具集注册和测试方式。

## 安装

Cursor 可以直接从 Git 工作目录加载插件，插件标识为 `cursor-unreal-engine-skills`。本机准备好 Python 3.11 以上版本，确保 Cursor 能在 PATH 中找到 `python`。插件和[通用技能库](https://github.com/liuli-zsl/unreal-engine-skills-library)各保留一份可信的工作目录。已有仓库时跳过克隆。下面从两个仓库的父目录运行 PowerShell，按实际位置调整路径。

```powershell
git clone https://github.com/liuli-zsl/cursor-unreal-engine-plugin.git
git clone https://github.com/liuli-zsl/unreal-engine-skills-library.git
$library = Resolve-Path ./unreal-engine-skills-library
$plugin = Resolve-Path ./cursor-unreal-engine-plugin/plugins/cursor-unreal-engine-skills
python -B "$library/Tools/link_plugin.py" "$plugin"
python -B "$library/Tools/link_plugin.py" "$plugin" --check
if ($LASTEXITCODE) { throw "Check the library path" }
python -I -B ./cursor-unreal-engine-plugin/Tools/workspace_open.py
```

确认 `$plugin/skills/all-skills/library.json` 的 `root` 是共享库的绝对路径。旧版两条目录链接由通用库的路径工具迁移。通用库无需单独注册。未设置共享路径时，原有四项技能和编辑器连接仍可用。

**桌面版。** 将下面的 [workspaceOpen](https://cursor.com/docs/hooks#workspaceopen) 配置合并到用户级 `~/.cursor/hooks.json`。保留已有条目，替换 Python 和[入口脚本](Tools/workspace_open.py)的绝对路径。脚本只返回自身仓库内的插件目录，忽略工作区输入。仅使用可信的解释器和源码目录。

```json
{
  "version": 1,
  "hooks": {
    "workspaceOpen": [
      {"command": "C:/Python311/python.exe -I -B C:/Development/cursor-unreal-engine-plugin/Tools/workspace_open.py"}
    ]
  }
}
```

**单次命令行。** 可选择 `cursor-agent --plugin-dir "$plugin"`。请保留一种加载入口。桌面方式在打开本机工作区或切换工作区文件夹时触发，空窗口不会执行。旧版本不支持此方式时，可保留已有的 `~/.cursor/plugins/local` 源码目录联接。

**迁移已有安装。** 先核对旧安装的端口和路径。路径加载可能不带入 **Plugins → Configure** 的保存值。需要自定义地址时，在 `$plugin/.mcp.json` 中保留实际 `unreal` 地址。下例使用 UE 首次设置的默认地址。不要覆盖已有条目。

```json
{"mcpServers":{"unreal":{"url":"http://127.0.0.1:8000/mcp"}}}
```

`.mcp.json` 和 `library.json` 是本机配置，Git 会忽略。核对 `pluginPaths` 指向正确源码后，只解除旧的插件安装联接，保留目标目录和其他插件。打开工作区，执行 **Developer: Reload Window**，检查五个技能和 `unreal`、`unreal-insights` 两项服务。若插件或共享库迁移位置，更新对应路径并再次验证。

## 编辑器配置与第一次连接验证

1. 用 Unreal Editor 打开目标工程，启用 **Unreal MCP**（`ModelContextProtocol`）和 **All Toolsets**（或需要的单个工具集），如提示重启则重启编辑器。
2. 确认 MCP 服务已监听（UE 5.8 默认关闭自动启动，UE 5.9 默认开启）。若需在当前会话手动启动 `8000` 端口，在编辑器控制台（`~`）执行 `ModelContextProtocol.StartServer 8000`。详见 [setup.md](plugins/cursor-unreal-engine-skills/skills/unreal-mcp/references/setup.md)。
3. 在与编辑器同一台机器的 Cursor 对话中发送：“使用 Unreal MCP 读取当前选中的关卡 Actor，不修改工程。”成功返回空列表即表示当前无选中对象。若编辑器在 Cursor 加载插件之后才打开，在 Cursor 的 MCP 设置中刷新或重连 `unreal` 服务。

连接后按编辑器实际提供的工具发现目录：UE 5.8 使用 `describe_toolset`，UE 5.9 使用 `describe_toolsets` 和 `describe_tools`。多编辑器并行时请分配不同端口并核对当前工程实例。详见 [`unreal-mcp`](plugins/cursor-unreal-engine-skills/skills/unreal-mcp/SKILL.md) 与 [operations.md](plugins/cursor-unreal-engine-skills/skills/unreal-mcp/references/operations.md)。

Cloud Agent 或运行在另一台机器上的代理访问 `127.0.0.1` 时，到达的不是用户本机的 Unreal Editor。请在编辑器所在的计算机上使用 Cursor。

## 配置地址与多编辑器连接

路径加载优先使用插件根目录 `.mcp.json` 的明确地址，也可以在没有此覆盖项时设置启动环境变量 `UNREAL_MCP_URL`。普通安装可使用 **Plugins → Configure → Unreal MCP URL**。请保留受版本控制的 [mcp.json](plugins/cursor-unreal-engine-skills/mcp.json)，其中仍提供独立的 Insights 服务。

从仓库根目录运行以下命令时，请把示例地址换成实际配置。`probe.ok` 为 `true` 表示 MCP 初始化成功。普通网页和 JSON-RPC 报错会被判为失败。仍需用上面的只读查询核对目标工程。

```sh
python plugins/cursor-unreal-engine-skills/skills/unreal-mcp/scripts/resolve_mcp_url.py --url "http://127.0.0.1:8000/mcp" --probe --json
```

仅在需要同时连接多个并行编辑器时：

1. 在用户 MCP 配置（`~/.cursor/mcp.json`）或项目 MCP 配置（`.cursor/mcp.json`）中新增一个不同名的 Streamable HTTP 条目，例如：

```json
{
  "mcpServers": {
    "unreal-mcp-8001": {
      "url": "http://127.0.0.1:8001/mcp"
    }
  }
}
```

2. 保持插件的 `mcp.json` 不变。直接编辑该文件会修改仓库源码。
3. 仅在用户明确要求时，才允许代理修改 `~/.cursor/mcp.json` 或项目的 `.cursor/mcp.json`。

## 开发资料、录制分析和升级核查

- 让 [all-skills](plugins/cursor-unreal-engine-skills/skills/all-skills/SKILL.md) 查询 UE 5.9 的 Niagara 专题。共享库中有 UE 5.8 的 106 个专题、UE 5.9 的 125 个专题及 4 个跨版本专题。共享库独立更新，来源与许可见库内 `references/provenance.md` 和 `references/sources.json`。
- 已有 `.utrace` 时提供本机绝对路径，让 Cursor 核对平台、有效帧及 CPU/GPU 瓶颈。独立的 `unreal-insights` stdio 服务按需启动本机 `UnrealInsightsMCP`，编辑器可以关闭。若只看到 `insights_status`，先看诊断结果。可在启动 Cursor 的环境中用 `UE_ENGINE_ROOT` 指定兼容的引擎目录后重连。
- 引擎升级时按 [unreal-mcp](plugins/cursor-unreal-engine-skills/skills/unreal-mcp/SKILL.md#upgrade-and-tool-availability) 的指引，分别比较发布说明、安装组件和已确认编辑器的在线工具列表。共享文件缺失或 Python 启动失败时，先检查上面的路径和运行环境。

## 技能来源与 UE 版本

同一份安装同时支持 UE 5.8 和 5.9。前三项技能改编自 Epic 的 MIT 开源插件，第四项 [`unreal-engine-workflows`](plugins/cursor-unreal-engine-skills/skills/unreal-engine-workflows/SKILL.md) 提供引擎内置工作流的在线与离线检索。

| 来源与工作流 | UE 5.8 可用 | UE 5.9 可用 |
| --- | --- | --- |
| Epic GitHub · `unreal-mcp`（操作编辑器）、`create-toolset`（编写 MCP 工具）、`unreal-skill`（编写引擎技能） | 三项均可用。引擎技能采用 Python 类或 UAsset 蓝图。 | 三项均可用。引擎同时支持 Markdown 技能。 |
| UE 自带 · 编辑器基础与 Niagara | 蓝图、室外光照、材质、技能编写；Niagara 基础、蓝图交互、清理、自定义 HLSL、关卡放置、优化、渲染器。 | 同左，共 11 项。 |
| UE 自带 · Dataflow、Chaos Cloth 与 PCG 资产 | Dataflow 图编辑、布料转换；PCG 图生成、关卡批处理、资产陈列、Biome Core 配置与排错、网格实例化、网格分区、形状语法。 | 同左，共 10 项。 |
| UE 自带 · 新增编辑器和 UI 工作流 | — | Actor 放置、资产差异比较、版本控制、UMG 基础、焦点导航、编辑器实用控件、运行时 UI 排错、MVVM 绑定、Slate 输入、控件动画、控件说明文档。 |
| UE 自带 · Sequencer、音频、渲染与变形 | — | Sequencer 核心、绑定、相机、Control Rig、动画工具、玩法事件、Director 蓝图、导入导出、关键帧、动画混合器；MetaSound 基础、分页、性能、预设、配方、触发拓扑、工作流选择；电影渲染图与队列、Scene Capture 诊断、ML Deformer、Texture Graph。 |
| UE 自带 · 动画生成与定制 | — | Sequencer 中的 AnimGenOffline 轨道、Kimodo 姿势生成、Mutable 可定制对象图编辑。 |
| UE 自带 · 引擎与平台 Markdown | — | 构建诊断、无界面运行、日志分析、体积裁剪及 6 个专题指南；另有 Wasm 部署、性能、纹理集。 |
| UE 自带 · PCG Markdown | — | PCG 总览、调试、手动编辑、性能、低端设备、运行时生成配置与验证（含 Landscape 与 MeshTerrain 分支）。 |
| UE 5.9 宿主集成 | — | Canvas 扩展编写（`unrealcanvas-extension-author`）与画布技能按当前 Canvas 能力使用；Unreal Assistant 共用编辑器注册表。[宿主说明](plugins/cursor-unreal-engine-skills/skills/unreal-engine-workflows/references/canvas-assistant.md) |

**完整清单** · [5.8 和 5.9 共用的 21 项](plugins/cursor-unreal-engine-skills/skills/unreal-engine-workflows/references/shared.csv) · [5.9 新增的 60 项](plugins/cursor-unreal-engine-skills/skills/unreal-engine-workflows/references/ue5.9.csv)。UE 5.9 合计 81 项去重条目。

按 UE 5.9 系列查询时，清单涵盖多个构建。用 `--engine` 指向具体安装即可查看找到的文件数和 `[source missing]` 标记。实测 UE 5.8.4（CL 58902052）找到 21/21 项，UE 5.9.0（CL 61469031）找到 78/81 项，缺少 3 份 Wasm 指南。控件动画优先从 `EditorToolset` 读取，旧版可回退到 `WidgetAnimationToolset`。工程实际启用了哪些技能，以 `ListSkills` 返回为准。

### 离线工作流查找

可直接使用 Python 3 运行 [`engine_workflows.py`](plugins/cursor-unreal-engine-skills/skills/unreal-engine-workflows/scripts/engine_workflows.py)：

```sh
python plugins/cursor-unreal-engine-skills/skills/unreal-engine-workflows/scripts/engine_workflows.py --version 5.8
python plugins/cursor-unreal-engine-skills/skills/unreal-engine-workflows/scripts/engine_workflows.py --version 5.9 --show SequencerCameraSkill
python plugins/cursor-unreal-engine-skills/skills/unreal-engine-workflows/scripts/engine_workflows.py --engine "<target engine root>"
python plugins/cursor-unreal-engine-skills/skills/unreal-engine-workflows/scripts/engine_workflows.py --engine "<target engine root>" --show BlueprintBasicsSkill --source
```

## 安全与编译授权

MCP 连接允许代理对运行中的编辑器执行广泛操作，包括通过 `ProgrammaticToolset.execute_tool_script` 在编辑器进程内执行任意 Python 代码。建议在长会话前提交或暂存工程改动，结束后复查 diff。详见上游[安全说明](https://github.com/EpicGames/unreal-engine-skills-for-claude-code-plugin#security)。

触发编译、Live Coding 或间接触发编译的测试/脚本均需用户明确授权。

## 验证范围

0.2.1 的 22 项离线测试通过。用 Cursor 3.36.4 自带的加载器从脚本返回的 Git 路径识别出 5 个技能和 2 项 MCP 服务，核对了自定义地址、235 个专题与独立 Insights 握手。通过 Cursor 的 MCP 客户端从 UE 5.9.0 临时工程读取了蓝图技能正文。未重启 Cursor 界面。

0.1.4 的连接探针已在 UE 5.8.4 和 5.9.0 完成 MCP 初始化。下表中的编辑器工具调用来自早期版本。

| 范围 | 结果 |
| --- | --- |
| 连接地址解析（`0.1.2`） | `resolve_mcp_url.py` 单元测试通过。对本机工程（`ServerPortNumber=9999`）解析并 `--probe` 成功，优先命中配置地址而非默认 `8000`。 |
| 静态检查（`0.1.0`） | `python -m unittest discover -s tests -v` 通过（`2` 项）。`shared.csv` 有 `21` 条数据，`ue5.9.csv` 有 `57` 条。插件、marketplace 与 MCP 的 JSON 可解析。每个技能的 `name` 与目录名一致。相对链接可解析。 |
| 本机插件副本（`0.1.0`） | `robocopy` 复制到 `%USERPROFILE%\.cursor\plugins\local\cursor-unreal-engine-skills`，退出码 `1`，`15` 个文件的 SHA-256 与源码一致。Cursor 已加载该插件、4 个技能和 `unreal` 服务。 |
| UE 5.8.4 只读调用（`0.1.0`，端口 `9999`） | CL 58902052。`list_toolsets`、`describe_toolset` 和 `call_tool` 可用。当前关卡为 `/Temp/Untitled_1`，选中 Actor 返回 `[]`。`ListSkills` 返回 20 个键。`GetSkills` 读回了 Blueprint Basics 的 Python 技能和 PCG 图生成蓝图资产。 |
| UE 5.9.0 只读调用（`0.1.0`，端口 `9999`） | CL 60738873。`list_toolsets` 返回 150 个工具集。`ListSkills` 返回 87 个键。`GetSkills` 读回了日志分析 Markdown 技能（5,499 字符）、Sequencer 相机 Python 技能（8,080 字符）和 PCG 图生成蓝图资产（10,114 字符）。选中 Actor 返回 `[]`。该编辑器公布的是 `describe_toolsets` 和 `describe_tools`。仍缓存上一台编辑器 `describe_toolset` 的 Cursor 会话会收到 `Unknown tool`，刷新该 MCP 服务后才会换成 5.9 的发现工具。`list_toolsets` 和 `call_tool` 已经到达这台编辑器。 |

各版本记录见 [Tools/Docs/CHANGELOG.md](Tools/Docs/CHANGELOG.md)。

## 项目结构

| 路径 | 用途 |
| --- | --- |
| [`plugins/cursor-unreal-engine-skills/`](plugins/cursor-unreal-engine-skills/) | 可安装插件根目录（`.cursor-plugin/plugin.json`、`mcp.json`、`skills/`、`UPSTREAM.md`、`LICENSE`、`assets/logo.svg`）。 |
| [`.cursor-plugin/marketplace.json`](.cursor-plugin/marketplace.json) | 供日后从 GitHub 导入的仓库 marketplace 清单。 |
| [`tests/`](tests/) | 离线工作流、地址解析、插件清单、共享库和 stdio 测试。 |
| [`AGENTS.md`](AGENTS.md) | 维护约定、Cursor 格式约束与验证层级说明。 |
| [`Tools/Docs/CHANGELOG.md`](Tools/Docs/CHANGELOG.md) | 逐版变更记录与验证范围。 |

## 开发与测试

在本地运行单元测试（不触发任何 UE 编译）：

```sh
python -m unittest discover -s tests -v
```

## 相关项目

- [EpicGames/unreal-engine-skills-for-claude-code-plugin](https://github.com/EpicGames/unreal-engine-skills-for-claude-code-plugin) — 上游 MIT 开源 Claude Code 插件。
- [antigravity-unreal-engine-plugin](https://github.com/liuli-zsl/antigravity-unreal-engine-plugin)（0.1.8）— 兄弟 Antigravity 适配仓库，本插件原有的四个技能与工作流读取器从该版本迁入。
- `codex-unreal-engine-skills`（0.1.8，现为私有）— 兄弟 Codex 适配仓库，版本化工作流检索始于此版本。
- [dsh-unreal-engine-plugin](https://github.com/liuli-zsl/dsh-unreal-engine-plugin)（1.2.0）— 兄弟 DeepSeek Harness 插件，插件图标来自其 `logo.svg`。

## 支持与反馈

本 Cursor 适配版由 `liuli-zsl` 维护。安装或连接问题可在 [GitHub Issues](https://github.com/liuli-zsl/cursor-unreal-engine-plugin/issues) 反馈。

## 许可证

本仓库由 `liuli-zsl` 维护。仓库与可安装插件均采用 MIT 许可证并保留 Epic Games 原版权声明（[仓库许可证](LICENSE)、[插件许可证](plugins/cursor-unreal-engine-skills/LICENSE)、[来源说明](plugins/cursor-unreal-engine-skills/UPSTREAM.md)）。本项目为非官方适配版，与 Epic Games 无关联或背书关系。

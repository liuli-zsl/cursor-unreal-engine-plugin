# Unreal Engine Plugin for Cursor

English | [简体中文](README.zh-CN.md)

Use a local Cursor session to operate Unreal Editor through MCP, read version-matched built-in workflows for your project, or author toolsets and Unreal Agent Skills. This unofficial plugin adapts [Epic's Claude Code skills](https://github.com/EpicGames/unreal-engine-skills-for-claude-code-plugin) and brings versioned UE workflow lookup into Cursor.

Version **0.3.0** supports **UE 5.8 and 5.9**. Five skills cover editor control, built-in workflows, toolset development, engine skill authoring and 235 development topics. Analyze existing recordings with a separate Unreal Insights service and compare releases, engine installations and live tool inventories.

[Run editor Python with AI agents](plugins/cursor-unreal-engine-skills/skills/unreal-mcp/references/python-agents.md). Check the engine version with a read-only script, then choose the matching toolset registration and test workflow.

## Install

Cursor can load `cursor-unreal-engine-skills` directly from your Git checkout. Have Python 3.11+ available as `python` on Cursor's PATH. Use one trusted checkout each of this plugin and the [shared library](https://github.com/liuli-zsl/unreal-engine-skills-library). Skip the clone commands for existing checkouts. Start PowerShell in the parent of both repositories and adjust the paths as needed.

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

Check that `root` in `$plugin/skills/all-skills/library.json` points to the shared checkout. The library tool migrates its two legacy directory links. Leave the standalone library unregistered. Both MCP services use the library. Update existing checkouts to include `scripts/ue_mcp_router.py` before reconnecting.

**Desktop.** Merge this [workspaceOpen](https://cursor.com/docs/hooks#workspaceopen) entry into the user-level `~/.cursor/hooks.json`, preserving any existing entries. Replace both absolute paths with trusted paths to Python and [the entry script](Tools/workspace_open.py). The script ignores workspace input and returns only the plugin directory in its own checkout.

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

**CLI.** For a single launch use `cursor-agent --plugin-dir "$plugin"`. Use one registration method at a time. The desktop event runs when you open a local workspace or change its folders. An empty window skips the event. Older clients can retain their existing `~/.cursor/plugins/local` source link.

**Migration.** The default is now `auto`. Keep any custom `unreal` URL in the plugin's local `.mcp.json` for manual mode. The manifest selects the tracked [mcp.json](plugins/cursor-unreal-engine-skills/mcp.json) for both services.

Git ignores both `.mcp.json` and `library.json`. Verify the absolute directory in `pluginPaths`, then detach only the old install link, preserving its target and other plugins. Open a workspace, run **Developer: Reload Window** and check for five skills and the servers `unreal` and `unreal-insights`. If a checkout moves, update its path and repeat the check.

## Editor setup and first verification

1. Open the target project in Unreal Editor, enable **Unreal MCP** (`ModelContextProtocol`) and **All Toolsets** (or the individual toolsets you need), and restart the editor if prompted.
2. Confirm the editor's MCP server is listening. Each running editor needs its own available port. See [setup](plugins/cursor-unreal-engine-skills/skills/unreal-mcp/references/setup.md) for startup, including the optional launcher that chooses a free port.
3. Open the same worktree in a local Cursor window and ask **“Use ue_status to verify this project's path and editor, then read the selected level actors without changing anything.”** An empty selection is a valid result. Reconnect `unreal` if the list of native tools is stale.

When connected, use the tool catalog advertised by the running editor: UE 5.8 exposes `describe_toolset`, while UE 5.9 exposes `describe_toolsets` and `describe_tools`. With multiple editors open, assign distinct ports and verify the active project instance. See [`unreal-mcp`](plugins/cursor-unreal-engine-skills/skills/unreal-mcp/SKILL.md) and [operations.md](plugins/cursor-unreal-engine-skills/skills/unreal-mcp/references/operations.md).

A Cloud Agent or any agent running on another machine cannot reach the editor at `127.0.0.1`. Use Cursor on the same computer as Unreal Editor.

## Configure the endpoint and multiple editors

**Automatic (default).** Open each worktree in its own window. The `unreal` stdio service uses the workspace root to find the nearest unique `.uproject`, checks its logs and editor settings, and verifies the project path, PID and instance ID returned by Unreal. Matching names alone are insufficient. An absent or ambiguous match stops the call. Automatic discovery leaves running editors and global settings untouched.

In a multi-root window pass the absolute `project` on each `ue_status`, `ue_list_tools` and `ue_call_tool` request. Use the same approach when the client supplies no usable workspace. If several instances match the same file, include `instance_id`. Inspect each tool's schema before calling it.

**Manual.** Set `UNREAL_MCP_MODE=manual` in Cursor's launch environment or **Plugins → Configure → Unreal MCP mode**, then reconnect. The plugin-local `.mcp.json` entry `mcpServers.unreal.url` takes priority over `UNREAL_MCP_URL` from the environment or Configure. The initial manual URL is `http://127.0.0.1:8000/mcp`. Path-based installs may omit saved Configure values. Keep any local URL intact when switching back to `auto`.

Manual mode is useful for remote editors and builds without Unreal instance metadata. Check the target independently when `ue_status` shows `verified: false`. Never edit the tracked MCP file to change ports.

## Reference, profiling and upgrades

- Ask [all-skills](plugins/cursor-unreal-engine-skills/skills/all-skills/SKILL.md) for a UE 5.9 Niagara topic. The shared library provides 106 UE 5.8 topics, 125 UE 5.9 topics and 4 cross-version topics. Its sources and licenses are listed in `references/provenance.md` and `references/sources.json`. The library has its own update history.
- To analyze an existing `.utrace`, give Cursor its local absolute path and ask for the platform, frame coverage and CPU/GPU bottlenecks. The independent `unreal-insights` stdio service starts the local `UnrealInsightsMCP` on demand. The editor can stay closed. If only `insights_status` appears, check its diagnostic. Select a compatible installation via `UE_ENGINE_ROOT` in Cursor's launch environment and reconnect.
- For upgrade checks, follow [unreal-mcp](plugins/cursor-unreal-engine-skills/skills/unreal-mcp/SKILL.md#upgrade-and-tool-availability). The shared scripts compare release notes, installed programs and a confirmed editor's tool list separately. If shared files are missing or Python fails to start, check the paths and interpreter as described above.

## Skills by source and engine version

One installation covers both engine series. Three skills adapt Epic's MIT-licensed plugin, and [`unreal-engine-workflows`](plugins/cursor-unreal-engine-skills/skills/unreal-engine-workflows/SKILL.md) adds offline and online lookup for engine-bundled workflows.

| Origin and workflow | UE 5.8 | UE 5.9 |
| --- | --- | --- |
| Epic GitHub · `unreal-mcp` (operate editor), `create-toolset` (author MCP tools), `unreal-skill` (author engine skills) | All three. Use class/asset formats for engine skills. | All three. Engine-side Markdown skills are also supported. |
| UE · editor foundations and Niagara | Blueprints, outdoor lighting, materials, skill authoring. Niagara fundamentals, Blueprint interaction, cleanup, custom HLSL, level placement, optimization and renderers. | Same 11 topics. |
| UE · Dataflow, Chaos Cloth and PCG assets | Dataflow graph editing and cloth conversion. PCG graph generation, instant level operations, asset lineups, Biome Core setup and diagnosis, mesh instancing, mesh partition and shape grammar. | Same 10 topics. |
| UE · additional editor and UI workflows | — | Actor placement, asset diff, source control, UMG basics, focus navigation, Editor Utility Widgets, runtime UI diagnosis, MVVM binding, Slate input, widget animation and widget documentation. |
| UE · Sequencer, audio, rendering and deformation | — | Sequencer core, bindings, camera, Control Rig, animation tools, gameplay, Director Blueprint, import/export and keyframing. Animation Mixer, MetaSound fundamentals, pages, performance, presets, recipes, trigger topology and workflow selection. Movie Render Graph and Queue, Scene Capture diagnostics, ML Deformer and Texture Graph. |
| UE · animation generation and customization | — | AnimGenOffline tracks in Sequencer, Kimodo pose generation and Mutable Customizable Object graphs. |
| UE · engine and platform Markdown | — | Build diagnosis, headless runs, log triage, build trimming and its six guides (measure, code, content, shaders, delivery, validate). Wasm deployment, performance and texture sets. |
| UE · PCG Markdown | — | PCG overview, debug, manual edits, performance, low-end devices, runtime setup and validation, including Landscape and MeshTerrain variants. |
| UE 5.9 host integrations | — | Canvas extension authoring (`unrealcanvas-extension-author`) and canvas-scoped skills depend on Canvas capabilities. Unreal Assistant uses the shared editor registry. [Host details](plugins/cursor-unreal-engine-skills/skills/unreal-engine-workflows/references/canvas-assistant.md) |

**Complete lists** · [21 shared built-in workflows](plugins/cursor-unreal-engine-skills/skills/unreal-engine-workflows/references/shared.csv) · [60 additional built-in workflows for 5.9](plugins/cursor-unreal-engine-skills/skills/unreal-engine-workflows/references/ue5.9.csv). UE 5.9 has 81 distinct catalog entries.

The UE 5.9 catalog spans multiple builds. Pass `--engine` to count files in a specific installation and flag absent entries with `[source missing]`. We found 21/21 files on UE 5.8.4 (CL 58902052) and 78/81 on UE 5.9.0 (CL 61469031), where the three Wasm guides were absent. Widget animation resolves to `EditorToolset` first and falls back to `WidgetAnimationToolset` on older builds. Use `ListSkills` to check what the project exposes.

### Offline workflow lookup

Run [`engine_workflows.py`](plugins/cursor-unreal-engine-skills/skills/unreal-engine-workflows/scripts/engine_workflows.py) directly with Python 3:

```sh
python plugins/cursor-unreal-engine-skills/skills/unreal-engine-workflows/scripts/engine_workflows.py --version 5.8
python plugins/cursor-unreal-engine-skills/skills/unreal-engine-workflows/scripts/engine_workflows.py --version 5.9 --show SequencerCameraSkill
python plugins/cursor-unreal-engine-skills/skills/unreal-engine-workflows/scripts/engine_workflows.py --engine "<target engine root>"
python plugins/cursor-unreal-engine-skills/skills/unreal-engine-workflows/scripts/engine_workflows.py --engine "<target engine root>" --show BlueprintBasicsSkill --source
```

## Security and authorization

The MCP connection can grant an agent broad live access to a running editor, including `ProgrammaticToolset.execute_tool_script` (arbitrary Python inside the editor process). Commit or shelve project changes before long MCP sessions and review diffs afterwards. See Epic's [security section](https://github.com/EpicGames/unreal-engine-skills-for-claude-code-plugin#security).

Compilation, Live Coding, and scripts that trigger compilation require explicit user authorization.

## Verification

For 0.3.0, 26 tests passed. Cursor 3.36.4’s plugin parser selected both stdio services with a legacy local URL present. The editor entry read the current level from two UE 5.9 worktrees in A → B → A order with single and multiple roots. Checks excluded a desktop UI reload, asset edits and compilation.

For 0.2.1, all 22 offline tests passed. Cursor 3.36.4's own loader read five skills and two MCP servers from the returned Git path. Checks covered the custom editor URL, 235 topics and standalone Insights handshake. Cursor's MCP client read Blueprint Basics from a temporary UE 5.9.0 project. The desktop UI was outside this check.

The 0.1.4 endpoint probe completed MCP initialization on UE 5.8.4 and 5.9.0. The editor calls below were made with earlier versions.

| Scope | Result |
| --- | --- |
| Endpoint resolution (`0.1.2`) | `resolve_mcp_url.py` unit tests pass. Against a local project with `ServerPortNumber=9999`, `--probe` succeeds and prefers the configured URL over the `8000` default. |
| Static checks (`0.1.0`) | `python -m unittest discover -s tests -v` passed (`2` tests). `shared.csv` has `21` data rows and `ue5.9.csv` has `57`. Plugin, marketplace, and MCP JSON parse. Each skill `name` matches its directory. Relative Markdown links resolve. |
| Local plugin copy (`0.1.0`) | `robocopy` to `%USERPROFILE%\.cursor\plugins\local\cursor-unreal-engine-skills` exited `1` and copied `15` files. SHA-256 matches the source. Cursor loaded the plugin, its four skills, and the `unreal` server. |
| UE 5.8.4 read-only (`0.1.0`, port `9999`) | CL 58902052. `list_toolsets`, `describe_toolset`, and `call_tool` worked. The open level was `/Temp/Untitled_1`. Selected actors returned `[]`. `ListSkills` returned 20 keys. `GetSkills` read the Blueprint Basics Python skill and the PCG graph-generation Blueprint asset. |
| UE 5.9.0 read-only (`0.1.0`, port `9999`) | CL 60738873. `list_toolsets` returned 150 toolsets. `ListSkills` returned 87 keys. `GetSkills` read the log-triage Markdown skill (5,499 characters), the Sequencer camera Python skill (8,080 characters), and the PCG graph-generation Blueprint asset (10,114 characters). Selected actors returned `[]`. This editor advertises `describe_toolsets` and `describe_tools`. A Cursor session that still had the previous editor's `describe_toolset` received `Unknown tool` until that server is refreshed. `list_toolsets` and `call_tool` still reached this editor. |

See [Tools/Docs/CHANGELOG.md](Tools/Docs/CHANGELOG.md) for the version record.

## Project layout

| Path | Purpose |
| --- | --- |
| [`plugins/cursor-unreal-engine-skills/`](plugins/cursor-unreal-engine-skills/) | Installable plugin root (`.cursor-plugin/plugin.json`, `mcp.json`, `skills/`, `UPSTREAM.md`, `LICENSE`, `assets/logo.svg`). |
| [`.cursor-plugin/marketplace.json`](.cursor-plugin/marketplace.json) | Repository marketplace manifest for a later GitHub import. |
| [`tests/`](tests/) | Offline workflow, URL resolution, plugin, shared library and stdio checks. |
| [`AGENTS.md`](AGENTS.md) | Maintenance conventions, Cursor constraints, and verification tiers. |
| [`Tools/Docs/CHANGELOG.md`](Tools/Docs/CHANGELOG.md) | Versioned change history and verification records. |

## Development and tests

Run the unit tests locally without triggering any UE build:

```sh
python -m unittest discover -s tests -v
```

## Related projects

- [EpicGames/unreal-engine-skills-for-claude-code-plugin](https://github.com/EpicGames/unreal-engine-skills-for-claude-code-plugin) — upstream MIT-licensed Claude Code plugin.
- [antigravity-unreal-engine-plugin](https://github.com/liuli-zsl/antigravity-unreal-engine-plugin) (0.1.8) — sibling adaptation from which this plugin's original four skills and workflow reader were ported.
- `codex-unreal-engine-skills` (0.1.8, now private) — sibling Codex adaptation that introduced the versioned workflow lookup.
- [dsh-unreal-engine-plugin](https://github.com/liuli-zsl/dsh-unreal-engine-plugin) (1.2.0) — sibling DeepSeek Harness bundle; the plugin icon comes from its `logo.svg`.

## Support

`liuli-zsl` maintains this Cursor adaptation. Report installation and connection problems in [GitHub Issues](https://github.com/liuli-zsl/cursor-unreal-engine-plugin/issues).

## License

Maintained by `liuli-zsl`. This repository and installable plugin carry the MIT license with Epic Games' copyright notice ([`LICENSE`](LICENSE), [`plugins/cursor-unreal-engine-skills/LICENSE`](plugins/cursor-unreal-engine-skills/LICENSE), [`UPSTREAM.md`](plugins/cursor-unreal-engine-skills/UPSTREAM.md)). This is an unofficial adaptation and is not affiliated with or endorsed by Epic Games.

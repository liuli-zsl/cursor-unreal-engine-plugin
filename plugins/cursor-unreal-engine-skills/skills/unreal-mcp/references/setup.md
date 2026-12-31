# Cursor Setup for Unreal MCP

Use this reference only when setup or connection recovery is part of the task.
Inspect the current working configuration before changing anything. Keep an
already functioning connection and user-specified endpoint.

## 1. Confirm the target project and host

Identify the intended `.uproject` and ensure Unreal Editor is reachable from the
same host where Cursor runs (loopback `127.0.0.1` does not reach a local
editor from a Cloud Agent, remote, or container environment). For launcher
projects the root contains the `.uproject`; source engine workspaces may have
`GenerateProjectFiles.bat`, `.sh`, or `.command`. A bare `Engine` folder alone is
not a reliable root marker. Do not edit an unrelated project.

## 2. Enable the server and tools

In UE 5.8 and 5.9, check `Unreal MCP` (`ModelContextProtocol`) and `All Toolsets`
(`AllToolsets`) through Edit > Plugins. Individual toolset plugins may replace
the aggregate when a narrower surface is wanted. The registry dependency is
enabled automatically. Restart only as part of an authorized setup action.

Inspect and preserve existing `.uproject` entries if editing the file directly.
Enabling only the transport does not guarantee the required toolsets are loaded.

## 3. Start the intended endpoint

Read the intended editor's existing settings and startup logs first. Preserve
its port and URL path. Auto-start defaults to off in UE 5.8. The UE 5.9 base
configuration enables it. Check Editor Preferences > Agentic Workflows > Model
Context Protocol in 5.9. In the example below use the section for your engine and
put the three values under that section.

| Engine | Section in `EditorPerProjectUserSettings.ini` |
| --- | --- |
| UE 5.8 | `[/Script/ModelContextProtocolEngine.ModelContextProtocolSettings]` |
| UE 5.9 | `[/Script/ModelContextProtocol.ModelContextProtocolSettings]` |

```ini
bAutoStartServer=True
ServerPortNumber=8000
ServerUrlPath=/mcp
```

Per-user settings normally live in
`<Project>/Saved/Config/<Platform>Editor/EditorPerProjectUserSettings.ini`.
Prefer the editor UI while it is running; do not overwrite its active settings.

When manual startup is actually needed, use the UE console and substitute the
intended editor's actual configured port for `<port>`; do not enter the angle
brackets literally:

```text
ModelContextProtocol.StartServer <port>
```

A no-argument start command may use the API default instead of a custom editor
port. Starting again can stop an existing MCP instance first. Use an explicit
port derived from the current configuration, and do not restart a working server
merely to follow this setup guide. Check the installed engine version's behavior
when diagnosing a discrepancy.

## 4. Connect Cursor

The plugin manifest selects [mcp.json](../../../mcp.json). Python starts the
`unreal` editor router and the independent `unreal-insights` service over
stdio. Check [the shared library](../../all-skills/SKILL.md) and ensure its
`scripts/ue_mcp_router.py` is present. Reconnect after changing the plugin.

### Automatic routing

Open the target worktree in Cursor. In `auto` mode the router uses the roots
advertised by MCP or a single folder in Cursor's `WORKSPACE_FOLDER_PATHS`.
It resolves the nearest unique project file and checks only endpoints from
that project's editor logs and settings. Matching requires the absolute project
file or directory, a PID and an instance ID from Unreal. An unavailable,
ambiguous or mismatched target stops the request.

Use a window per worktree for automatic binding. When Cursor supplies multiple
folders, pass the absolute `project` to each routing tool. Also do this when
the client provides no roots. If more than one editor is running the same
project, add `instance_id` to each call.

### Manual routing

Set `UNREAL_MCP_MODE=manual` in Cursor's launch environment or select **Plugins →
Configure → Unreal MCP mode** and enter `manual`. Reconnect. The first applicable
setting supplies the URL.

1. The literal `mcpServers.unreal.url` in the plugin's local `.mcp.json`.
2. The `UNREAL_MCP_URL` environment variable or **Plugins → Configure → Unreal MCP URL**.
3. The initial manual URL `http://127.0.0.1:8000/mcp`.

Use a plain absolute HTTP(S) URL without credentials, query parameters or a
fragment. Path-based plugin registration can omit saved Configure values.
Changing the mode back to `auto` preserves these values and ignores them.
The [legacy probe](../scripts/resolve_mcp_url.py) with explicit `--url` and
`--probe` only checks a manual handshake. Keep it out of automatic routing.

## Several editors on the same machine

Every editor needs its own listening port. Discovery leaves existing processes
and global configuration alone. If another editor already owns the configured
port, choose a different port on the next authorized launch. From the trusted
shared library checkout, the optional launcher requests an available port and
checks the new process ID and project after startup.

```sh
python -B scripts/ue_mcp_router.py --launch "<absolute UnrealEditor executable>" --project "<absolute file.uproject>"
```

Only launch with the user's authorization. If startup times out, check the
reported process and log before taking further action.

## 5. Verify the actual state

Follow the [connection test order](../SKILL.md#connection-test-order). The
library also supports a standalone check for a running local editor.

```sh
python -B scripts/ue_mcp_router.py --project "<absolute file.uproject>" --check
```

Inspect `LogModelContextProtocol` and `LogHttpListener` if startup failed.
Recheck `ue_status` and discover the live schema before reading the current
level or selected actors. An empty selection is valid. A successful handshake
alone cannot establish whether a domain tool works.

## Optional proxy

The upstream supports a proxy when the engine ships
`Engine/Plugins/Experimental/ModelContextProtocol/Extras/Proxy`. This adaptation
uses its own project router and leaves the optional proxy uninstalled. If the
user requests it, inspect that engine version's README and Cursor's stdio MCP
schema (`command` / `args` / `env`) first. See
[operations.md](operations.md) for recovery semantics and the
[upstream setup reference](https://github.com/EpicGames/unreal-engine-skills-for-claude-code-plugin/blob/main/skills/unreal-mcp/references/setup.md).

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

The plugin's [`mcp.json`](../../../mcp.json) keeps the editor connection and
the standalone analysis process separate.

```json
{
  "mcpServers": {
    "unreal": {
      "url": "${UNREAL_MCP_URL:-http://127.0.0.1:8000/mcp}"
    },
    "unreal-insights": {
      "command": "python",
      "args": ["-I", "-B", "${CURSOR_PLUGIN_ROOT}/skills/all-skills/insights.py"]
    }
  }
}
```

`UNREAL_MCP_URL` is declared on the plugin and defaults to
`http://127.0.0.1:8000/mcp` (UE's official first-setup default). Cursor connects
to that address directly. Approval prompts show the server as
`plugin-cursor-unreal-engine-skills-unreal`. The local UE server has no token
authentication by default; keep it on loopback.

Cursor expands `${CURSOR_PLUGIN_ROOT}` to the installed plugin directory.
If the Python process cannot find the script, check the
[shared library path](../../all-skills/SKILL.md) and the interpreter on Cursor's PATH.
If the process responds with `insights_status`, check the local analysis
binary via [recording diagnostics](../SKILL.md#performance-recordings-and-device-diagnostics).

For a plugin loaded by `workspaceOpen` or `--plugin-dir`, check the plugin's
local `.mcp.json` first. The path-based loader may omit Configure values.
Set `mcpServers.unreal.url` in this ignored file to preserve an existing
address, or use the process environment variable `UNREAL_MCP_URL` if no local
override exists. The literal URL in `.mcp.json` has priority. Keep the
remaining definitions in `mcp.json`. Substitute your editor's actual URL.

```json
{"mcpServers":{"unreal":{"url":"http://127.0.0.1:8000/mcp"}}}
```

For a conventional installation without overrides:

1. Open **Plugins → Configure** for `cursor-unreal-engine-skills`.
2. Edit **Unreal MCP URL**. Use an absolute `http` or `https` URL, for example
   `http://127.0.0.1:8000/mcp`. To restore the first-setup address, set the
   field back to `http://127.0.0.1:8000/mcp`.
3. Cursor stores the value outside the plugin directory. Reinstalling or
   upgrading the plugin does not reset a saved address, and the installed
   `mcp.json` remains read-only.
4. If the Unreal Editor starts after Cursor loads the plugin, refresh or
   reconnect the `unreal` server in Cursor's MCP settings.

For multiple concurrently running editors at the same time:

1. Add a differently named entry in the user MCP config (`~/.cursor/mcp.json`)
   or the project MCP config (`.cursor/mcp.json`). An agent must edit either
   file only when the user explicitly requests it.
2. Use `"url"` — for example:

```json
{
  "mcpServers": {
    "unreal-mcp-8001": {
      "url": "http://127.0.0.1:8001/mcp"
    }
  }
}
```

3. Keep the plugin's `mcp.json` unchanged. In a path installation it belongs
   to the source checkout. The editor uses `unreal`. The separate stdio
   server `unreal-insights` analyzes recordings without an editor connection.

`ModelContextProtocol.GenerateClientConfig` in UE has no Cursor target.
Use the matching address setting above, or add a user or project MCP
entry, and do not silently disable or duplicate a working connection.

## Several editors on the same machine

Give each concurrently running editor a fixed port via its project preferences
or the launch argument `-ModelContextProtocolPort=<port>`. A second editor
cannot bind the same address and port. A client using the first port will keep
reaching the first editor.

When switching between editors one at a time, update **Unreal MCP URL** in
**Plugins → Configure**. For simultaneous connections from Cursor, assign each
editor a distinct port and register a distinct named Streamable HTTP entry per
port in `~/.cursor/mcp.json` or `.cursor/mcp.json` (for example
`unreal-mcp-8001`, `unreal-mcp-8002`). Switching Git branches does not select
an editor. [Verify the instance](operations.md#identify-the-editor) through the
intended connection.

## 5. Verify the actual state

1. Resolve the endpoint before probing. Prefer **Plugins → Configure**
   `UNREAL_MCP_URL`, then the project's `ServerPortNumber` /
   `ServerUrlPath`. Do **not** start by probing `8000` when those differ.
   Use [`../scripts/resolve_mcp_url.py`](../scripts/resolve_mcp_url.py):

```sh
python skills/unreal-mcp/scripts/resolve_mcp_url.py --project "<project root or .uproject>" --probe --json
```

2. Check UE's `LogModelContextProtocol` and `LogHttpListener` output for startup
   and successful binding on the intended port.
3. Refresh or reconnect the MCP server in Cursor's MCP settings when a changed
   connection requires a new tool list, or when Cursor connected while the
   editor was still down (failed connects can stay non-retryable until refresh).
4. Discover the MCP tools and perform a read-only Unreal domain call, such as
   `GetSelectedActors` after reading its live schema.
5. Report an empty result as no selected actors, not a connection error.

A TCP connection or HTTP response (including 404) does not establish MCP
initialization. An initialized session or cached tool list alone does not prove
that an editor domain call can currently execute. A process listening on 8000
that is not Unreal Editor is unrelated to a Configure value that points elsewhere.

## Optional proxy

The upstream supports a proxy when the engine ships
`Engine/Plugins/Experimental/ModelContextProtocol/Extras/Proxy`. This adaptation
does not install it or change the direct HTTP connection automatically. If the
user requests it, inspect that engine version's README and Cursor's stdio MCP
schema (`command` / `args` / `env`) first. See
[operations.md](operations.md) for recovery semantics and the
[upstream setup reference](https://github.com/EpicGames/unreal-engine-skills-for-claude-code-plugin/blob/main/skills/unreal-mcp/references/setup.md).

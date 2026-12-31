---
name: unreal-mcp
description: "Operate Unreal Editor, run editor Python, diagnose connections, analyze Unreal Insights recordings (.utrace), CSV or device performance logs, and audit engine upgrades or missing MCP tools. For general UE development references use all-skills."
---

# Unreal MCP for Cursor

Choose the service by the data requested. Inspect the actual advertised tool
names and schemas. Keep editor and Insights calls on their respective servers
even when both expose tools named `call_tool` or `list_toolsets`.

## Performance recordings and device diagnostics

For an existing recording, PICO frame drops or profiling data, first resolve
the [shared library](../all-skills/SKILL.md) from `../all-skills/library.json`
and read `references/unreal-mcp/insights.md` under its absolute `root`. Cursor
starts `unreal-insights` over stdio independently of the editor. Inspect the
service's advertised tools. If only `insights_status` appears, read its
diagnostic and check for a local UnrealInsightsMCP installation. To select an
installation, set `UE_ENGINE_ROOT` to its absolute path in Cursor's launch
environment and reconnect. Do not change the editor endpoint.

Use `trace_open` for an existing local `.utrace` and retain its session ID.
Check platform, captured channels, time range and frame coverage before
reporting CPU or GPU timings. With only CSV or device logs, examine their
actual counters and units. State what is missing. Do not start or stop
recordings, launch a target or attach to a device without authorization.

## Upgrade and tool availability

For a new engine build or missing tools, locate the
[shared library](../all-skills/SKILL.md) via `../all-skills/library.json`.
Read `references/unreal-mcp/discovery.md` under its absolute `root`.
Compare release notes, installed components and live tools separately.
Run the following from the library root, replacing the placeholders. Use the
registry command only for an identified local HTTP editor with an explicit
port and `/mcp` path. Keep custom endpoints intact.

```sh
python -B scripts/review_release.py --version 5.9 --compare 5.8
python -B scripts/audit_engine.py --engine "<new engine>" --compare "<previous engine>"
python -B scripts/audit_registry.py --url "<confirmed editor URL>" --describe
```

The release query uses Epic's website. Use `--html` and `--compare-html` with
saved pages for offline checks. If shared references or scripts are missing,
follow the [path checks](../all-skills/SKILL.md).

## Connection in Cursor

Use the `unreal` server in [mcp.json](../../mcp.json). Its stdio launcher reads
the [shared library](../all-skills/SKILL.md) and runs `scripts/ue_mcp_router.py`.
Keep all editor calls scoped to this conversation's worktree. Never select a
project by its display name, recent client logs, the first listening port or
another conversation's active editor.

## Connection test order

1. Identify the intended absolute `.uproject`. Call `ue_status` before using
   editor tools. By default, the router uses Cursor's workspace, reads that
   project's logs and settings, and checks Unreal's instance metadata. Compare
   the returned project path, URL, PID, engine and instance with your target.
2. For multiple roots or missing workspace data, supply the absolute `project`
   on **every** `ue_status`, `ue_list_tools` and `ue_call_tool` call. For multiple
   editors on the same project include the intended `instance_id` as well.
   If the target is ambiguous, stop and clarify it. Do not change global
   settings or substitute an editor from another worktree.
3. Use `ue_list_tools` to list editor tools, then pass `name` to inspect a
   schema. Call `ue_call_tool` with the same target, that `name` and its
   `arguments` object. For a verified single workspace, the native handles
   may also be available. Use the [discovery sequence](#discover-then-dispatch)
   and confirm the current level with a read-only query.
4. When a binding expires, verify the target again. Never automatically replay
   a write. A missing endpoint calls for checking server startup and the project
   log. Do not switch to a manual address to bypass an identity mismatch.

Manual mode is opt-in. Follow the [connection options](references/setup.md#4-connect-cursor).
A manual URL alone yields `verified: false`. Confirm its project, process and
level independently before any change. Only change local, project or user
configuration with explicit authorization.

## Cursor operating contract

- Explicit user instructions and authorization boundaries take precedence over
  this skill. An analysis request does not authorize project edits.
- Run against an Unreal Editor reachable from the current host. If the agent
  is a Cloud Agent or is otherwise running on another machine, `127.0.0.1` is
  not the user's local Unreal Editor.
- Prefer the already available Unreal connection. Discover the actual tool
  handles rather than guessing their names.
- Resolve the endpoint from the user's existing working connection and intended
  Unreal Editor configuration/logs. Preserve a custom port and URL path.
- Never overwrite an existing user MCP configuration with the bundled
  `http://127.0.0.1:8000/mcp` example.
- Do not rewrite global client configuration, restart the editor, change
  permissions, or install a proxy merely because a tool is not visible.

## Discover, then dispatch

First [verify this worktree](#connection-test-order). Inspect the editor's advertised tools. Use `list_toolsets` when you
need to find the toolset. Follow the route the server offers:

| Advertised tools | How to obtain the schema |
| --- | --- |
| `describe_toolset` (UE 5.8) | Pass the exact toolset name in `toolset_name`. Read the selected tool's schema. |
| `describe_toolsets` and `describe_tools` (UE 5.9) | List tools with `toolset_names` (an array). For a known tool, pass its qualified name in the `tool_names` array to `describe_tools`. To fetch schemas for a whole toolset, pass `include_schemas: true` to `describe_toolsets`. |
| Domain tool exposed directly (tool search disabled) | Read its advertised schema and call its native handle directly. |

In tool-search mode, use `call_tool` with the returned toolset name in
`toolset_name`, the member name in `tool_name`, and an `arguments` object matching
the tool's schema. Omit `toolset_name` for a top-level tool. Never dispatch
`call_tool` through itself. Serialize calls and check each response.

When multiple editors are open, confirm which project and engine this session
reaches before changing editor state. See [instance identification](references/operations.md#identify-the-editor).

## Editor Python

Before using `execute_python`, read [Python with Unreal MCP](references/python-agents.md). Check the provider and its schema first. For the UE 5.9 runner, call `read_me` once per conversation and look up APIs with `search_symbols` and `get_symbol`. Review the script and all nested calls against the authorized scope.

## Load relevant Unreal Agent Skills

For a domain workflow, identify the target editor and its engine version first.
Use the [versioned engine catalog](../unreal-engine-workflows/SKILL.md) for the
matching series. Discover `AgentSkillToolset`, call `ListSkills`, then pass the
relevant returned paths to `GetSkills`. The current registry determines which
built-in and project-specific instructions are available. After switching
editors, repeat discovery. If the version is unknown, resolve it before using
version-specific instructions.

## Compilation and editor changes

- Do not initiate Build, compilation, or Live Coding without explicit user
  authorization for that operation. A request to edit or fix code alone does not
  authorize compilation. Reuse prior authorization within its stated scope.
- Inspect tool schemas and scripts for compilation side effects before calling
  them. Tests or scripts that trigger compilation require the same authorization.
- If compilation is already running, wait or report the busy state; do not start
  another compile. Once authorized, use the actual available compile tool and
  wait for its result instead of assuming success.
- Inspect PIE state before an editor-only operation. Do not stop a running session
  without authorization when stopping it changes the user's active work.
- Preserve a recovery point before risky bulk changes. Respect requests to keep
  changes unsaved. Do not delete, move, or overwrite unrelated assets.
- Read returned status fields as well as transport errors. A successful HTTP
  response alone does not prove an asset operation or compilation succeeded.

## Connection failures and verification

Use [setup.md](references/setup.md) for setup and
[operations.md](references/operations.md) for errors, ports, stale schemas, or
optional proxy recovery. Missing tools alone do not prove the editor is stopped.

Resolve the endpoint with the [connection test order](#connection-test-order)
before probing. Confirm live connectivity with a successful read-only Unreal
tool call on that endpoint, such as reading selected actors. An empty selection
is a valid result. HTTP reachability, a proxy status, and a cached tool list are
weaker checks; report them separately. If a call fails, give the exact error and
distinguish facts from hypotheses.

## Companion skills

- `create-toolset`: add or extend C++/Python ToolsetRegistry tools.
- `unreal-skill`: create or update a project/plugin Unreal Agent Skill.

Report changed objects and assets, actual validation performed, and remaining
limitations. Static inspection is not a successful UE build or runtime test.

---
name: all-skills
description: "Look up UE 5.8 and 5.9 development topics, engine APIs, Blueprints, gameplay, materials, Niagara, animation, VibeUE, Vibe3D, VibeMetaHumans and shared project tools. Use unreal-mcp for editor operations, performance recordings and version audits."
---

# Unreal development reference for Cursor

Use this reference for a specific development question. Identify the target UE
series from the request, the project or the engine installation. If it is
unknown, ask before relying on a version-specific API. The indexes below
are relative to the directory containing this file.

| Scope | Start here |
| --- | --- |
| UE 5.8, 106 topics | [5.8 index](references/ue5.8.md) |
| UE 5.9, 125 topics | [5.9 index](references/ue5.9.md) |
| Game IQ, Master-Smith and OpenAgentQA, 4 shared topics | [Shared index](references/shared.md) |
| Origin, pinned revisions and licenses | [Provenance](references/provenance.md) and [sources](references/sources.json) |

Follow the selected index to the relevant topic and only the supporting files
needed for the answer. State the version, topic and source used. Check project
and plugin availability separately. Examples in the snapshots are reference
material and grant no authority to edit, build, publish or launch programs.

Use [unreal-engine-workflows](../unreal-engine-workflows/SKILL.md) for built-in
engine workflows, [unreal-mcp](../unreal-mcp/SKILL.md) for live editor queries,
Insights and upgrade checks, [create-toolset](../create-toolset/SKILL.md) to
extend a toolset and [unreal-skill](../unreal-skill/SKILL.md) to author an
engine-side skill.

If the index or scripts are missing, report which link is unavailable.
Check both links from the local library checkout with
`python -B Tools/link_plugin.py "<Cursor plugin root>" --check`. The plugin
root contains `mcp.json`. To repair a missing link, run the same command
without `--check` with installation approval. Keep the shared library out of
Cursor's standalone skills list. The four original skills and editor endpoint
work independently of these links.

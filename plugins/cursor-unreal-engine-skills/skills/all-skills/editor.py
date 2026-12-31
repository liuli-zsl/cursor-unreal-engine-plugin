"""Bind Cursor's Unreal MCP service to the current workspace or a manual URL."""

import json
import os
from pathlib import Path
import runpy


def manual_url(plugin, default):
    local = plugin / ".mcp.json"
    if local.exists():
        config = json.loads(local.read_text(encoding="utf-8-sig"))
        servers = config.get("mcpServers", {})
        if "unreal" in servers:
            entry = servers["unreal"]
            if not isinstance(entry, dict) or not isinstance(entry.get("url"), str) or entry.get("headers"):
                raise ValueError("Expected a plain unreal URL in the plugin's .mcp.json")
            return entry["url"]
    return os.environ.get("UNREAL_MCP_URL") or os.environ.get("CURSOR_UNREAL_URL") or default


def cursor_router(api, plugin):
    mode = (os.environ.get("UNREAL_MCP_MODE") or os.environ.get("CURSOR_UNREAL_MODE") or "auto").strip().lower()
    if mode == "manual":
        url = manual_url(plugin, api["DEFAULT_URL"])
        api["checked_url"](url)
        return api["Router"](mode=mode, url=url)

    folders = os.environ.get("WORKSPACE_FOLDER_PATHS", "")
    folder = Path(folders)
    single = folder.is_absolute() and folder.is_dir()
    router = api["Router"](mode=mode, require_project=bool(folders) and not single)
    router.roots = [{"uri": folder.as_uri()}] if single else []
    return router


def main():
    skill = Path(__file__).resolve().parent
    try:
        library = runpy.run_path(str(skill / "insights.py"))["library_root"](skill)
        script = library / "scripts/ue_mcp_router.py"
        if not script.is_file() or script.resolve() != script:
            raise ValueError("Update the shared library to include scripts/ue_mcp_router.py")
    except (OSError, ValueError) as exc:
        raise SystemExit(f"{exc}. Check the library with Tools/link_plugin.py --check.")
    api = runpy.run_path(str(script))
    try:
        router = cursor_router(api, skill.parents[1])
    except (OSError, ValueError, AttributeError, api["RouteError"]) as exc:
        raise SystemExit(f"Check Unreal MCP mode and manual URL settings. {exc}")
    api["serve"](router)


if __name__ == "__main__":
    main()

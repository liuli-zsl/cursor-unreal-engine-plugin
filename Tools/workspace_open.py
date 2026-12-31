"""Return this checkout's Cursor plugin path without reading the workspace."""

import json
from pathlib import Path


def main():
    root = Path(__file__).resolve().parents[1] / "plugins/cursor-unreal-engine-skills"
    manifest = root / ".cursor-plugin/plugin.json"
    if json.loads(manifest.read_text(encoding="utf-8-sig")).get("name") != root.name:
        raise SystemExit("Unexpected Cursor plugin manifest.")
    print(json.dumps({"pluginPaths": [str(root)]}))


if __name__ == "__main__":
    main()

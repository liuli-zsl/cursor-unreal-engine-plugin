"""Start the shared Unreal Insights service from a trusted local checkout."""

import json
from pathlib import Path
import runpy


def library_root(skill):
    config = skill / "library.json"
    if config.exists() or config.is_symlink():
        values = json.loads(config.read_text(encoding="utf-8-sig"))
        root = values.get("root") if isinstance(values, dict) else None
        if not isinstance(root, str) or not Path(root).is_absolute():
            raise ValueError(f"Expected an absolute library root in {config}")
        root = Path(root).resolve(strict=True)
    else:
        references = (skill / "references").resolve(strict=True)
        scripts = (skill / "scripts").resolve(strict=True)
        root = references.parent
        if root == skill or scripts.parent != root:
            raise ValueError("The legacy directories must link to the same checkout.")
    for name in ("references/sources.json", "scripts/insights_mcp.py"):
        file = root / name
        if not file.is_file() or file.resolve() != file:
            raise ValueError(f"Expected a library file at {file}")
    return root


if __name__ == "__main__":
    try:
        library = library_root(Path(__file__).resolve().parent)
    except (OSError, ValueError) as exc:
        raise SystemExit(f"{exc}. Check the library with Tools/link_plugin.py --check.")
    runpy.run_path(str(library / "scripts/insights_mcp.py"), run_name="__main__")

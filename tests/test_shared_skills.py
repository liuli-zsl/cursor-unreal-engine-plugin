"""Offline checks for Cursor discovery, shared references and Insights stdio."""

import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins/cursor-unreal-engine-skills"
SHARED = PLUGIN / "skills/all-skills"
spec = importlib.util.spec_from_file_location("cursor_insights", SHARED / "insights.py")
insights = importlib.util.module_from_spec(spec)
spec.loader.exec_module(insights)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


class PluginTests(unittest.TestCase):
    def test_cursor_entries_and_server_separation(self):
        manifest = read_json(PLUGIN / ".cursor-plugin/plugin.json")
        listing = read_json(ROOT / ".cursor-plugin/marketplace.json")["plugins"][0]
        self.assertEqual(listing["source"], PLUGIN.name)
        self.assertEqual(manifest["name"], listing["name"])
        self.assertEqual(manifest["description"], listing["description"])
        skills = {p.parent.name for p in (PLUGIN / "skills").glob("*/SKILL.md")}
        self.assertEqual(skills, {"all-skills", "create-toolset", "unreal-engine-workflows",
                                  "unreal-mcp", "unreal-skill"})
        for name in skills:
            entry = (PLUGIN / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn(f"\nname: {name}\n", entry)
            self.assertIn("\ndescription: ", entry)
        servers = read_json(PLUGIN / "mcp.json")["mcpServers"]
        self.assertEqual(manifest["mcpServers"], "./mcp.json")
        variables = manifest["variables"]["properties"]
        self.assertEqual(variables["UNREAL_MCP_MODE"]["default"], "auto")
        self.assertEqual(variables["UNREAL_MCP_URL"]["default"], "http://127.0.0.1:8000/mcp")
        self.assertEqual(servers["unreal"], {
            "command": "python",
            "args": ["-I", "-B", "${CURSOR_PLUGIN_ROOT}/skills/all-skills/editor.py"],
            "env": {"CURSOR_UNREAL_MODE": "${UNREAL_MCP_MODE:-auto}",
                    "CURSOR_UNREAL_URL": "${UNREAL_MCP_URL:-http://127.0.0.1:8000/mcp}"},
        })
        self.assertEqual(servers["unreal-insights"], {
            "command": "python",
            "args": ["-I", "-B", "${CURSOR_PLUGIN_ROOT}/skills/all-skills/insights.py"],
        })

    def test_workspace_entry_uses_own_checkout(self):
        with tempfile.TemporaryDirectory() as workspace:
            result = subprocess.run(
                [sys.executable, "-I", "-B", ROOT / "Tools/workspace_open.py"],
                input=json.dumps({"workspace_roots": [workspace]}), capture_output=True,
                cwd=workspace, encoding="utf-8", timeout=10, check=True,
            )
        self.assertEqual(json.loads(result.stdout), {"pluginPaths": [str(PLUGIN)]})

    def test_external_library_with_spaces(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            skill = root / "skill"
            skill.mkdir()
            library = root / "UE 资料"
            for rel in ("references/sources.json", "scripts/insights_mcp.py"):
                (library / rel).parent.mkdir(parents=True)
                (library / rel).touch()
            (skill / "library.json").write_text(
                json.dumps({"root": library.as_posix()}, ensure_ascii=False), encoding="utf-8")
            self.assertEqual(insights.library_root(skill), library)
            self.assertEqual(list(skill.iterdir()), [skill / "library.json"])

    def test_invalid_config_cannot_load_from_current_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            skill = Path(tmp)
            for value in ("{}", "[]", '{"root":"../bad"}', '{"root": 123}', "malformed"):
                (skill / "library.json").write_text(value, encoding="utf-8")
                with self.subTest(value=value), self.assertRaises(ValueError):
                    insights.library_root(skill)


class SharedLibraryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not any(os.path.lexists(SHARED / name) for name in ("library.json", "references", "scripts")):
            raise unittest.SkipTest("Run the library's Tools/link_plugin.py for the shared checks")
        cls.library = insights.library_root(SHARED)

    def test_all_indexed_topics_resolve(self):
        base = self.library / "references"
        manifest = read_json(base / "sources.json")
        for section, count in (("ue5.8", 106), ("ue5.9", 125), ("shared", 4)):
            index = (base / f"{section}.md").read_text(encoding="utf-8")
            topics = {Path(section, row["project"], p).with_name("topic.md")
                      for row in manifest[section] for p in row["topics"]}
            self.assertEqual(len(topics), count)
            for path in topics:
                self.assertIn(f"({path.as_posix()})", index)
                self.assertTrue((base / path).is_file(), path)

    def test_audit_scripts_have_offline_entry_points(self):
        for module in ("audit_engine", "audit_registry", "review_release"):
            with self.subTest(module=module):
                result = subprocess.run(
                    [sys.executable, "-B", self.library / "scripts" / f"{module}.py", "--help"],
                    capture_output=True, timeout=10, check=True,
                )
                self.assertIn(b"--compare", result.stdout)

    def test_insights_stdio_diagnoses_missing_engine_without_editor(self):
        server = read_json(PLUGIN / "mcp.json")["mcpServers"]["unreal-insights"]
        args = [arg.replace("${CURSOR_PLUGIN_ROOT}", str(PLUGIN)) for arg in server["args"]]
        messages = [
            {"method": "initialize", "id": 1,
             "params": {"protocolVersion": "2025-06-18", "capabilities": {},
                        "clientInfo": {"name": "cursor-test", "version": "1"}}},
            {"method": "notifications/initialized"},
            {"method": "tools/list", "id": 2},
            {"method": "tools/call", "id": 3,
             "params": {"name": "insights_status", "arguments": {}}},
        ]
        payload = "".join(json.dumps(dict(row, jsonrpc="2.0")) + "\n" for row in messages)
        with tempfile.TemporaryDirectory() as tmp:
            result = subprocess.run(
                [sys.executable, *args], input=payload, capture_output=True, timeout=15,
                cwd=tmp, encoding="utf-8", check=True,
                env={**os.environ, "UE_ENGINE_ROOT": str(Path(tmp) / "missing-engine")},
            )
        replies = {msg["id"]: msg["result"] for msg in map(json.loads, result.stdout.splitlines())}
        self.assertIn("tools", replies[1]["capabilities"])
        self.assertEqual([tool["name"] for tool in replies[2]["tools"]], ["insights_status"])
        self.assertFalse(replies[3]["structuredContent"]["available"])
        self.assertIn("UE_ENGINE_ROOT", replies[3]["structuredContent"]["action"])

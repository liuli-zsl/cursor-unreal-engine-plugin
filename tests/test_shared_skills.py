"""Offline checks for Cursor discovery, linked references and Insights stdio."""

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
        self.assertEqual(servers["unreal"], {"url": "${UNREAL_MCP_URL}"})
        self.assertEqual(servers["unreal-insights"], {
            "command": "python",
            "args": ["-B", "${CURSOR_PLUGIN_ROOT}/skills/all-skills/scripts/insights_mcp.py"],
        })


class LinkedLibraryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        links = [SHARED / key for key in ("references", "scripts")]
        if not any(os.path.lexists(path) for path in links):
            raise unittest.SkipTest("Run the library's Tools/link_plugin.py for the linked checks")
        for link in links:
            if not link.is_dir() or link.resolve() == link:
                raise AssertionError(f"Expected a valid shared directory link: {link}")
        if links[0].resolve().parent != links[1].resolve().parent:
            raise AssertionError("References and scripts must use the same checkout")

    def test_all_indexed_topics_resolve(self):
        base = SHARED / "references"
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
                    [sys.executable, "-B", SHARED / "scripts" / f"{module}.py", "--help"],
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

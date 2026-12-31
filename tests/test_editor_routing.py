"""Exercise the Cursor stdio entry with isolated same-name projects."""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest


SKILL = Path(__file__).resolve().parents[1] / "plugins/cursor-unreal-engine-skills/skills/all-skills"


class Editor(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        msg = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        project = self.server.project
        method = msg["method"]
        self.server.messages.append(method)
        if method == "initialize":
            result = {"protocolVersion": "2025-11-25", "capabilities": {"tools": {}},
                      "_meta": {"com.epicgames.unrealengine/instance": {
                          "instanceId": project.parent.name, "projectFile": str(project),
                          "processId": self.server.server_port}}}
        elif method == "tools/list":
            result = {"tools": [{"name": "read_level", "inputSchema": {"type": "object"}}]}
        elif method == "tools/call":
            result = {"content": [{"type": "text", "text": project.parent.name}]}
        else:
            self.send_response(202)
            self.end_headers()
            return
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps({"jsonrpc": "2.0", "id": msg["id"], "result": result}).encode())


class RoutingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not any(os.path.lexists(SKILL / name) for name in ("library.json", "references", "scripts")):
            raise unittest.SkipTest("Link the shared library to test the editor service")
        cls.library = runpy.run_path(str(SKILL / "insights.py"))["library_root"](SKILL)

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.plugin = Path(folder.name).resolve()
        self.skill = self.plugin / "skills/all-skills"
        self.skill.mkdir(parents=True)
        for name in ("editor.py", "insights.py"):
            shutil.copyfile(SKILL / name, self.skill / name)
        (self.skill / "library.json").write_text(json.dumps({"root": str(self.library)}), encoding="utf8")
        self.a, self.b = self.editor("branch A"), self.editor("branch B")
        self.legacy = self.plugin / ".mcp.json"
        self.legacy.write_text(json.dumps({"mcpServers": {"unreal": {"url": self.url(self.b)}}}), encoding="utf8")

    @staticmethod
    def url(server):
        return f"http://127.0.0.1:{server.server_port}/mcp"

    def editor(self, folder):
        server = ThreadingHTTPServer(("127.0.0.1", 0), Editor)
        self.addCleanup(server.server_close)
        server.project = self.plugin / folder / "Twin.uproject"
        server.messages = []
        logs = server.project.parent / "Saved/Logs"
        logs.mkdir(parents=True)
        server.project.touch()
        (logs / "Twin.log").write_text(
            f"LogModelContextProtocol: Starting MCP server on port {server.server_port} at URL path '/mcp'",
            encoding="utf8")
        threading.Thread(target=server.serve_forever, args=(0.02,), daemon=True).start()
        self.addCleanup(server.shutdown)
        return server

    def invoke(self, folders, calls, mode="auto", root=None):
        capabilities = {"roots": {}} if root else {}
        rows = [{"method": "initialize", "id": 0, "params": {"capabilities": capabilities}},
                {"method": "notifications/initialized"}]
        if root:
            rows.append({"id": "ue-project-roots", "result": {"roots": [{"uri": root.as_uri()}]}})
        for index, (name, args) in enumerate(calls, 1):
            rows.append({"method": "tools/call", "id": index, "params": {"name": name, "arguments": args}})
        env = dict(os.environ, CURSOR_UNREAL_MODE=mode, CURSOR_UNREAL_URL=self.url(self.a),
                   WORKSPACE_FOLDER_PATHS=folders)
        for key in ("UNREAL_MCP_MODE", "UNREAL_MCP_URL"):
            env.pop(key, None)
        output = subprocess.run(
            [sys.executable, "-I", "-B", self.skill / "editor.py"],
            input="".join(json.dumps(dict(row, jsonrpc="2.0")) + "\n" for row in rows),
            env=env, cwd=self.b.project.parent, capture_output=True, encoding="utf8", timeout=15, check=True)
        return [row["result"] for row in map(json.loads, output.stdout.splitlines())
                if isinstance(row.get("id"), int) and row["id"] > 0]

    def test_automatic_workspace_ignores_cwd_and_legacy_url(self):
        a = self.a.project.parent
        for folders, root in ((str(a), None), ("", a)):
            rv, = self.invoke(folders, [("ue_status", {})], root=root)
            info = json.loads(rv["content"][0]["text"])
            self.assertEqual(info["url"], self.url(self.a))
            self.assertTrue(info["verified"])
        self.legacy.write_text("bad json", encoding="utf8")
        rv, = self.invoke(str(a), [("ue_status", {})])
        self.assertFalse(rv["isError"])
        self.assertEqual(self.b.messages, [])

    def test_multi_root_explicit_project_per_call(self):
        paths = f"{self.a.project.parent},{self.b.project.parent}"
        order = [self.a, self.b, self.a]
        calls = [("ue_call_tool", {"name": "read_level", "project": str(s.project)}) for s in order]
        first, *others = self.invoke(paths, [("ue_status", {}), *calls])
        self.assertTrue(first["isError"])
        self.assertEqual([x["content"][0]["text"] for x in others], [s.project.parent.name for s in order])

    def test_missing_or_wrong_workspace_does_not_call_editor(self):
        self.a.project = self.b.project
        for folders in ("", str(self.plugin / "branch A")):
            rv, = self.invoke(folders, [("ue_call_tool", {"name": "read_level"})])
            self.assertTrue(rv["isError"])
        self.assertNotIn("tools/call", self.a.messages)
        self.assertEqual(self.b.messages, [])

    def test_manual_uses_legacy_then_configure(self):
        for server in (self.b, self.a):
            rv, = self.invoke("", [("ue_status", {})], mode="manual")
            info = json.loads(rv["content"][0]["text"])
            self.assertEqual(info["url"], self.url(server))
            self.assertFalse(info["verified"])
            self.legacy.unlink(missing_ok=True)
        self.legacy.write_text('{"mcpServers":{"unreal":{"url":""}}}', encoding="utf8")
        with self.assertRaises(subprocess.CalledProcessError):
            self.invoke(str(self.a.project.parent), [("ue_status", {})], mode="manual")

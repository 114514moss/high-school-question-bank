"""HTTP/API contract for the local Python backend (stdlib + unittest)."""
import json
import os
import socket
import subprocess
import sys
import time
import unittest
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class LocalApiTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sock = socket.socket()
        sock.bind(("127.0.0.1", 0))
        cls.port = sock.getsockname()[1]
        sock.close()
        env = dict(os.environ, PORT=str(cls.port), PYTHONUTF8="1")
        cls.proc = subprocess.Popen([sys.executable, str(ROOT / "server.py")], cwd=ROOT, env=env,
                                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        deadline = time.time() + 8
        while time.time() < deadline:
            try:
                if cls.request("/api/v1/health")[0] == 200:
                    return
            except OSError:
                time.sleep(0.1)
        cls.tearDownClass()
        raise RuntimeError("server did not start")

    @classmethod
    def tearDownClass(cls):
        if cls.proc and cls.proc.poll() is None:
            cls.proc.terminate()
            try:
                cls.proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                cls.proc.kill()
                cls.proc.wait(timeout=5)

    @classmethod
    def request(cls, path, method="GET", headers=None):
        req = urllib.request.Request(f"http://127.0.0.1:{cls.port}{path}", method=method, headers=headers or {})
        try:
            with urllib.request.urlopen(req, timeout=5) as response:
                return response.status, dict(response.headers), response.read()
        except urllib.error.HTTPError as error:
            with error as response:
                return response.code, dict(response.headers), response.read()

    def get_json(self, path):
        status, headers, body = self.request(path)
        self.assertEqual(status, 200, path)
        return json.loads(body), headers

    def test_health_and_root_and_assets(self):
        data, headers = self.get_json("/api/v1/health")
        self.assertTrue(data["ok"])
        self.assertIn("no-store", headers.get("Cache-Control", ""))
        for path in ("/", "/index.html", "/styles.css", "/experience.css", "/app.js", "/questions.json",
                     "/github_sources/cn-math-taxonomy/data/questions/physics.json"):
            status, _, body = self.request(path)
            self.assertEqual(status, 200, path)
            self.assertGreater(len(body), 100, path)

    def test_questions_merge_pagination_and_validation(self):
        data, _ = self.get_json("/api/v1/questions")
        self.assertEqual(data["total"], 5953)
        self.assertEqual(len(data["items"]), 40)
        self.assertTrue(data["has_more"])
        self.assertEqual(len({q["id"] for q in data["items"]}), 40)
        whole = self.get_json("/api/v1/questions?page=2&page_size=100")[0]
        pair = self.get_json("/api/v1/questions?page=6&page_size=20")[0]
        self.assertEqual(whole["items"][:20], pair["items"])
        self.assertEqual((whole["page"], whole["page_size"]), (2, 100))
        self.assertFalse(self.get_json("/api/v1/questions?page=99999&page_size=100")[0]["has_more"])
        for query in ("page=0", "page=abc", "page=-4", "page=1.5"):
            self.assertEqual(self.get_json("/api/v1/questions?" + query)[0]["page"], 1)
        self.assertEqual(self.get_json("/api/v1/questions?page_size=0")[0]["page_size"], 1)
        self.assertEqual(self.get_json("/api/v1/questions?page_size=10000")[0]["page_size"], 100)

    def test_subject_grade_type_keyword_difficulty(self):
        p = self.get_json("/api/v1/questions?subject=physics&grade=senior-1")[0]
        self.assertEqual(p["total"], 209)
        self.assertTrue(all(q["subject"] == "physics" and q["grade"] == "senior-1" for q in p["items"]))
        self.assertEqual(sum(self.get_json(f"/api/v1/questions?subject=physics&grade=senior-{g}")[0]["total"] for g in (1,2,3)), 709)
        baseline = self.get_json("/api/v1/questions?page_size=100&subject=math&grade=senior-1&type=single_choice")[0]
        filtered = self.get_json("/api/v1/questions?page_size=100&subject=math&grade=senior-1&type=single_choice&keyword=" + urllib.parse.quote("集合"))[0]
        keyword = "集合"
        def fields(q):
            return " ".join([q.get("title", ""), q.get("analysis", ""), q.get("source", ""), *q.get("knowledgePoints", [])]).lower()
        self.assertEqual(baseline["total"], 105)
        self.assertEqual(filtered["total"], 10)
        self.assertLess(filtered["total"], baseline["total"])
        self.assertEqual(len(filtered["items"]), 10)
        self.assertTrue(all(q["subject"] == "math" and q["grade"] == "senior-1" and q["type"] == "single_choice" for q in filtered["items"]))
        self.assertTrue(all(keyword in fields(q) for q in filtered["items"]))
        self.assertIn("math-s1-001", [q["id"] for q in filtered["items"]])
        listed = self.get_json("/api/v1/questions?page_size=100&subject=math&grade=senior-1&type=single_choice&keyword=" + urllib.parse.quote("集合") + "&page=2")[0]
        self.assertEqual(listed["items"], [])
        self.assertTrue(listed["has_more"] is False)
        self.assertTrue(all(keyword in fields(q) for q in self.get_json("/api/v1/questions?page_size=100&keyword=" + urllib.parse.quote("集合"))[0]["items"]))
        hard = self.get_json("/api/v1/questions?subject=math&difficulty=hard&page_size=100")[0]
        self.assertTrue(hard["total"] > 0)
        self.assertTrue(all(q["difficulty"] == "hard" and q["difficultyLabel"] == "提高" for q in hard["items"]))

    def test_unknown_api_methods_and_head(self):
        for path in ("/api/v1/nope", "/api/nope"):
            status, headers, body = self.request(path)
            self.assertEqual(status, 404, path)
            self.assertEqual(headers.get("Content-Type"), "application/json; charset=utf-8")
            self.assertFalse(json.loads(body)["ok"])
        for method in ("POST", "PUT", "PATCH", "DELETE"):
            for path in ("/api", "/api/v1/questions"):
                status, headers, body = self.request(path, method)
                self.assertEqual(status, 405, (method, path))
                self.assertIn("application/json", headers["Content-Type"])
                self.assertIn("no-store", headers["Cache-Control"])
                self.assertEqual(json.loads(body)["error"], "method_not_allowed")
        status, headers, body = self.request("/api/v1/questions?page_size=2", "HEAD")
        self.assertEqual(status, 200)
        self.assertEqual(body, b"")
        self.assertIn("application/json", headers["Content-Type"])
        status, headers, body = self.request("/", "HEAD")
        self.assertEqual(status, 200)
        self.assertEqual(body, b"")

    def test_method_not_allowed_and_options_contract(self):
        expected_body = {"ok": False, "error": "method_not_allowed", "message": "Only GET is supported"}
        for method in ("POST", "PUT", "PATCH", "DELETE"):
            for path in ("/api", "/api/", "/api/v1/health", "/api/v1/questions?page=1",
                         "/index.html", "/nope.html", "/index.html?x=1"):
                status, headers, body = self.request(path, method)
                self.assertEqual(status, 405, (method, path))
                self.assertEqual(headers.get("Content-Type"), "application/json; charset=utf-8", (method, path))
                self.assertIn("no-store", headers.get("Cache-Control", ""), (method, path))
                self.assertEqual(headers.get("Allow"), "GET, HEAD, OPTIONS", (method, path))
                payload = json.loads(body)
                self.assertEqual(set(payload), set(expected_body), (method, path))
                for key, value in expected_body.items():
                    self.assertEqual(payload[key], value, (method, path, key))
        for path in ("/api/v1/health", "/api/v1/questions", "/index.html", "/nope.html"):
            status, headers, body = self.request(path, "OPTIONS")
            self.assertEqual(status, 204, path)
            self.assertEqual(body, b"", path)
            self.assertEqual(headers.get("Allow"), "GET, HEAD, OPTIONS", path)
            self.assertEqual(headers.get("Access-Control-Allow-Origin"), "*", path)
            self.assertEqual(headers.get("Access-Control-Allow-Methods"), "GET, OPTIONS", path)
            self.assertEqual(headers.get("Access-Control-Allow-Headers"), "Content-Type, X-API-Key", path)

    def test_static_allowlist_blocks_source_and_variants(self):
        private = ["/server.py", "/SERVER.PY", "/Server.Py?x=1", "/server.py::$DATA", "/server.py.", "/server.py%20",
                   "/README.md", "/README.MD", "/.GIT/config", "/docs/fast-server-contract.MD", "/.gitignore",
                   "/test_site.py", "/tests/test_storage_contract.py", "/_qa_deps/playwright/__init__.py",
                   "/github_sources/../server.py", "/github_sources/cn-math-taxonomy/data/questions/../README.md",
                   "/github_sources/cn-math-taxonomy/data/questions/%2e%2e/%2e%2e/repos.json"]
        for path in private:
            for method in ("GET", "HEAD"):
                status, headers, body = self.request(path, method)
                self.assertEqual(status, 404, (method, path))
                if method == "HEAD":
                    self.assertEqual(body, b"", (method, path))
                else:
                    self.assertNotIn(b"import ", body, path)

    def test_textbook_traversal_and_null_byte(self):
        for path in ("/textbooks/../server.py", "/textbooks/%2e%2e/server.py", "/textbooks/..%5cserver.py",
                     "/textbooks/..%2fserver.py%00.pdf", "/textbooks/%00.pdf"):
            status, _, _ = self.request(path)
            self.assertEqual(status, 404, path)
        link, _ = self.get_json("/api/v1/textbook-link?subject=math&grade=senior-3")
        self.assertIn("ok", link)


if __name__ == "__main__":
    unittest.main(verbosity=2)
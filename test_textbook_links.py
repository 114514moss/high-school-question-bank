"""Official and optional local textbook links should never break the question bank."""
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

ROOT = Path(__file__).resolve().parent


class TextbookLinkTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            cls.port = sock.getsockname()[1]
        cls.server = subprocess.Popen(
            [sys.executable, "server.py"], cwd=ROOT,
            env={**os.environ, "PORT": str(cls.port)},
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        cls.base = f"http://127.0.0.1:{cls.port}"
        deadline = time.time() + 8
        while time.time() < deadline:
            try:
                with urllib.request.urlopen(cls.base + "/api/v1/health", timeout=1) as response:
                    if json.load(response).get("ok"):
                        return
            except (urllib.error.URLError, ConnectionError):
                time.sleep(0.08)
        cls.tearDownClass()
        raise RuntimeError("server.py did not start")

    @classmethod
    def tearDownClass(cls):
        if cls.server.poll() is None:
            cls.server.terminate()
            try:
                cls.server.wait(timeout=5)
            except subprocess.TimeoutExpired:
                cls.server.kill()
                cls.server.wait(timeout=5)

    def get_json(self, path):
        with urllib.request.urlopen(self.base + path, timeout=5) as response:
            return json.load(response)

    def test_link_contract_with_or_without_local_pdfs(self):
        for subject, grade, _ in [
            ("math", "senior-3", None),
            ("physics", "senior-1", "https://book.pep.com.cn/"),
            ("politics", "senior-1", None),
        ]:
            with self.subTest(subject=subject, grade=grade):
                query = urllib.parse.urlencode({"subject": subject, "grade": grade})
                link = self.get_json("/api/v1/textbook-link?" + query)
                self.assertIsInstance(link["ok"], bool)
                self.assertTrue(link.get("message") or link.get("url"))
                if "subject" in link:
                    self.assertEqual(link["subject"], subject)
                if "grade" in link:
                    self.assertEqual(link["grade"], grade)
                if link["ok"]:
                    url = link["url"]
                    self.assertTrue(url.startswith("/textbooks/"))
                    with urllib.request.urlopen(self.base + url, timeout=5) as response:
                        self.assertEqual(response.status, 200)
                        self.assertIn("application/pdf", response.headers.get("Content-Type", ""))
                        self.assertEqual(response.read(5), b"%PDF-")
                else:
                    self.assertFalse(link.get("url"))

    def test_missing_mapping_returns_a_json_error_not_500(self):
        result = self.get_json("/api/v1/textbook-link?subject=unknown&grade=senior-1")
        self.assertIs(result["ok"], False)
        self.assertTrue(result.get("message"))
        self.assertIsInstance(result.get("official", {}), dict)


if __name__ == "__main__":
    unittest.main(verbosity=2)

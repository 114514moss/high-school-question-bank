"""Browser-level storage persistence contract for the high-school question bank.

Covers real user-visible persistence of favorites and wrong questions, malformed
JSON recovery, and localStorage write failures (QuotaExceeded / privacy mode).

Run from the project root:
    python tests/test_storage_contract.py

The suite starts server.py on an ephemeral local port and drives local Chrome
through Playwright (installed in _qa_deps). All GitHub requests are routed to
the repository snapshot or aborted, so the tests never touch the public
network. If server.py or a Chromium browser is unavailable the run is reported
as SKIP with exit code 0 (the same convention as tests/e2e_multi_select.py).
"""

import json
import os
import socket
import subprocess
import sys
import time
import unittest
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BANK = ROOT / "github_sources" / "cn-math-taxonomy" / "data" / "questions"
sys.path.insert(0, str(ROOT / "_qa_deps"))

try:
    from playwright.sync_api import sync_playwright
except Exception as _pw_import_error:  # pragma: no cover - environment gate
    sync_playwright = None
    _PW_IMPORT_ERROR = _pw_import_error
else:
    _PW_IMPORT_ERROR = None

FAV_KEY = "qbank_favorites_v1"
WRONG_KEY = "qbank_wrong_ids_v1"
FAQ_1 = "math-s1-001"  # local single_choice, answer B
FAQ_2 = "math-s1-002"  # local fill_blank, answer R
WRONG_OPTION = "A"
RIGHT_OPTION = "B"
WRONG_FILL = "x"


def _find_chrome():
    candidates = [
        os.environ.get("CHROME_PATH"),
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    ]
    for candidate in candidates:
        if candidate and Path(candidate).is_file():
            return candidate
    return None


def _free_port():
    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    port = sock.getsockname()[1]
    sock.close()
    return port


class StorageContractTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.playwright = None
        cls.browser = None
        cls.server = None
        cls.skip_reason = None
        if sync_playwright is None:
            cls.skip_reason = f"playwright unavailable: {_PW_IMPORT_ERROR}"
            return
        chrome = _find_chrome()
        if not chrome:
            cls.skip_reason = "local Chrome/Edge executable not found"
            return
        if not (ROOT / "server.py").is_file():
            cls.skip_reason = "server.py missing"
            return
        cls.chrome = chrome
        cls.port = _free_port()
        cls.url = f"http://127.0.0.1:{cls.port}/"
        env = dict(os.environ, PORT=str(cls.port))
        cls.server = subprocess.Popen(
            [sys.executable, "server.py"],
            cwd=str(ROOT),
            env=env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        deadline = time.time() + 15
        last_error = None
        while time.time() < deadline:
            try:
                with urllib.request.urlopen(cls.url, timeout=1) as response:
                    if response.status < 500:
                        last_error = None
                        break
            except Exception as error:  # server still booting
                last_error = error
            time.sleep(0.1)
        if last_error is not None:
            cls.skip_reason = f"server.py did not start: {last_error}"
            cls._stop_server()
            return
        try:
            cls.playwright = sync_playwright().start()
            cls.browser = cls.playwright.chromium.launch(
                executable_path=chrome, headless=True
            )
        except Exception as error:  # pragma: no cover - environment gate
            cls.skip_reason = f"browser launch failed: {str(error).splitlines()[0]}"
            cls._stop_server()
            if cls.playwright is not None:
                cls.playwright.stop()
                cls.playwright = None

    @classmethod
    def _stop_server(cls):
        if cls.server is not None:
            cls.server.terminate()
            try:
                cls.server.wait(timeout=5)
            except Exception:
                cls.server.kill()

    @classmethod
    def tearDownClass(cls):
        if cls.browser is not None:
            cls.browser.close()
        if cls.playwright is not None:
            cls.playwright.stop()
        cls._stop_server()

    def setUp(self):
        if self.skip_reason:
            self.skipTest(self.skip_reason)
        self.context = self.browser.new_context(locale="zh-CN")
        # Offline-by-default browser: only the local server is reachable.
        # GitHub requests are fulfilled from the local snapshot; anything else is aborted.
        def route_handler(route):
            request_url = route.request.url
            if request_url.startswith(self.url) or request_url.startswith(
                f"http://127.0.0.1:{self.port}/"
            ):
                return route.continue_()
            marker = "/data/questions/"
            if marker in request_url and request_url.endswith(".json"):
                name = request_url.split(marker, 1)[1].split("?", 1)[0]
                snapshot = BANK / name
                if snapshot.is_file():
                    return route.fulfill(
                        path=str(snapshot),
                        headers={"Access-Control-Allow-Origin": "*"},
                    )
            return route.abort()

        self.context.route("**/*", route_handler)
        self.page = self.context.new_page()
        self.page_errors = []
        self.page.on("pageerror", lambda error: self.page_errors.append(str(error)))
        self.page.set_default_timeout(10000)

    def tearDown(self):
        if getattr(self, "page", None) is not None:
            self.page.close()
            self.assertEqual(self.page_errors, [], "unexpected uncaught page errors")
        if getattr(self, "context", None) is not None:
            self.context.close()

    # ---------- helpers ----------

    def _ready(self, page=None, expect_local=FAQ_1):
        page = page or self.page
        page.goto(self.url, wait_until="domcontentloaded")
        page.wait_for_function(
            "() => typeof state !== 'undefined' && typeof remoteInflight !== 'undefined'"
        )
        page.wait_for_function("() => remoteInflight.size === 0")
        page.wait_for_selector(f'#questionList [data-question="{expect_local}"]')

    def _reload_fresh_ready(self, page=None):
        page = page or self.page
        page.reload(wait_until="domcontentloaded")
        page.wait_for_function(
            "() => typeof state !== 'undefined' && typeof remoteInflight !== 'undefined'"
        )
        page.wait_for_function("() => remoteInflight.size === 0")
        page.wait_for_function("() => state.questions.length > 100")

    def _seed_storage(self, entries, page=None):
        """Write raw values into localStorage, then reload so app startup reads them."""
        page = page or self.page
        page.goto(self.url, wait_until="domcontentloaded")
        for key, value in entries.items():
            page.evaluate("([k, v]) => localStorage.setItem(k, v)", [key, value])
        self._reload_fresh_ready(page)

    def _local_storage(self, key, page=None):
        return (page or self.page).evaluate("k => localStorage.getItem(k)", key)

    def _favorite_button(self, question_id, page=None):
        page = page or self.page
        return page.locator(f'#questionList [data-favorite="{question_id}"]')

    def _open_wrong_question(self, question_id, page=None):
        page = page or self.page
        page.locator(f'#questionList [data-question="{question_id}"]').click()
        page.wait_for_selector("#questionModal:not(.hidden)")
        page.wait_for_selector("#submitAnswerButton")

    def _close_question_modal(self, page=None):
        page = page or self.page
        page.locator('[data-close-modal="questionModal"]').click()
        page.wait_for_selector("#questionModal", state="hidden")

    def _answer_choice_wrong(self, page=None):
        page = page or self.page
        self._open_wrong_question(FAQ_1, page)
        page.locator(f'.option-item[data-option="{WRONG_OPTION}"]').click()
        page.locator("#submitAnswerButton").click()
        page.wait_for_selector("#quizFeedback.incorrect")
        feedback = page.inner_text("#quizFeedback")
        self.assertIn("回答错误", feedback)
        return feedback

    # ---------- 1. favorites ----------

    def test_favorite_click_persists_across_reload_and_survives_reopen(self):
        self._ready()
        button = self._favorite_button(FAQ_1)
        self.assertEqual(button.inner_text().strip(), "☆")
        self.assertIsNone(self._local_storage(FAV_KEY))

        button.click()
        self.page.wait_for_function(
            "id => JSON.parse(localStorage.getItem('qbank_favorites_v1') || '[]').includes(id)",
            arg=FAQ_1,
        )
        stored = json.loads(self._local_storage(FAV_KEY))
        self.assertEqual(stored, [FAQ_1])
        self.assertEqual(self._favorite_button(FAQ_1).inner_text().strip(), "★")
        self.assertEqual(
            self.page.locator('.nav-item[data-view="favorites"] .nav-count').count(), 1
        )

        self._reload_fresh_ready()
        self.assertEqual(self._favorite_button(FAQ_1).inner_text().strip(), "★")
        self.assertEqual(
            self.page.locator('.nav-item[data-view="favorites"] .nav-count').inner_text(),
            "1",
        )

        # Favorites view should show the favorited question after reload.
        self.page.locator('.nav-item[data-view="favorites"]').click()
        self.page.wait_for_selector(f'#questionList [data-question="{FAQ_1}"]')
        self.assertEqual(self.page.locator("#questionList .question-card").count(), 1)

        # Unfavoriting and reloading must remove the persisted entry.
        self._favorite_button(FAQ_1).click()
        self.page.wait_for_function(
            "() => localStorage.getItem('qbank_favorites_v1') === '[]'"
        )
        self._reload_fresh_ready()
        self.assertEqual(self._favorite_button(FAQ_1).inner_text().strip(), "☆")
        self.page.locator('.nav-item[data-view="favorites"]').click()
        self.page.wait_for_selector("#emptyState:not(.hidden)")

    def test_corrupt_favorite_storage_falls_back_to_empty_without_crashing(self):
        self._seed_storage({FAV_KEY: "{not valid json"})
        self.assertEqual(self.page.evaluate("state.favorites.size"), 0)
        self.assertEqual(self._favorite_button(FAQ_1).inner_text().strip(), "☆")
        self.page.locator('.nav-item[data-view="favorites"]').click()
        self.page.wait_for_selector("#emptyState:not(.hidden)")
        # Return to the library before favoriting; the favorites view is empty.
        self.page.locator('.nav-item[data-view="library"]').click()
        self.page.wait_for_selector(f'#questionList [data-question="{FAQ_1}"]')

        # Recovery after corrupt data: a later write produces valid JSON again.
        self._favorite_button(FAQ_1).click()
        self.page.wait_for_function(
            "id => { try { return JSON.parse(localStorage.getItem('qbank_favorites_v1') || '[]').includes(id); } catch { return false; } }",
            arg=FAQ_1,
        )
        self._reload_fresh_ready()
        self.assertEqual(self._favorite_button(FAQ_1).inner_text().strip(), "★")

    def test_non_array_favorite_storage_is_ignored(self):
        self._seed_storage({FAV_KEY: '{"a": 1}'})
        self.assertEqual(self.page.evaluate("state.favorites.size"), 0)
        self._favorite_button(FAQ_1).click()
        self.page.wait_for_function(
            "() => (localStorage.getItem('qbank_favorites_v1') || '').startsWith('[')"
        )
        self.assertEqual(json.loads(self._local_storage(FAV_KEY)), [FAQ_1])

    def test_favorite_write_failure_keeps_in_memory_state_and_warns(self):
        self._ready()
        self.page.evaluate(
            """() => {
                Storage.prototype.setItem = function () {
                    throw new DOMException('QuotaExceededError', 'QuotaExceededError');
                };
            }"""
        )
        self._favorite_button(FAQ_1).click()
        self.page.wait_for_selector("#toast:not(.hidden)")
        toast = self.page.inner_text("#toast")
        self.assertIn("无法", toast)
        self.assertIn("本页有效", toast)
        # In-memory favorite is still rendered for the current page.
        self.assertEqual(self._favorite_button(FAQ_1).inner_text().strip(), "★")
        self.assertEqual(self.page.evaluate("state.favorites.has('math-s1-001')"), True)
        self.assertIsNone(self._local_storage(FAV_KEY))

    def test_favorite_privacy_mode_storage_blocked_does_not_throw(self):
        # Simulate privacy mode / blocked origin storage: every localStorage access throws.
        self.page.add_init_script(
            """(() => {
                const blocked = () => { throw new DOMException('SecurityError', 'SecurityError'); };
                Object.defineProperty(window, 'localStorage', {
                    configurable: true,
                    get: () => ({ getItem: blocked, setItem: blocked, removeItem: blocked, clear: blocked, key: blocked, length: 0 }),
                });
            })()"""
        )
        self._ready()
        self.assertEqual(self.page.evaluate("state.favorites.size"), 0)
        self.assertEqual(self.page.evaluate("state.wrongIds.size"), 0)
        self._favorite_button(FAQ_1).click()
        self.page.wait_for_selector("#toast:not(.hidden)")
        self.assertIn("本页有效", self.page.inner_text("#toast"))
        self.assertEqual(self._favorite_button(FAQ_1).inner_text().strip(), "★")
        self.assertEqual(self.page.evaluate("state.favorites.has('math-s1-001')"), True)
        self.assertEqual(self.page_errors, [])

    # ---------- 2. wrong questions ----------

    def test_wrong_answer_persists_across_reload_and_clears_on_correct_answer(self):
        self._ready()
        self.assertEqual(self._local_storage(WRONG_KEY), None)
        self.assertEqual(self.page.inner_text("#wrongCount"), "0")

        feedback = self._answer_choice_wrong()
        self.assertNotIn("无法保存", feedback)
        self.page.wait_for_function(
            "id => JSON.parse(localStorage.getItem('qbank_wrong_ids_v1') || '[]').includes(id)",
            arg=FAQ_1,
        )
        self.assertEqual(json.loads(self._local_storage(WRONG_KEY)), [FAQ_1])
        self.assertEqual(self.page.inner_text("#wrongCount"), "1")
        self._close_question_modal()

        self._reload_fresh_ready()
        self.assertEqual(self.page.inner_text("#wrongCount"), "1")
        self.assertEqual(json.loads(self._local_storage(WRONG_KEY)), [FAQ_1])
        self.page.locator('.nav-item[data-view="wrong"]').click()
        self.page.wait_for_selector(f'#questionList [data-question="{FAQ_1}"]')
        self.assertEqual(self.page.locator("#questionList .question-card").count(), 1)

        # Answering the same question correctly must remove it from persisted wrong IDs.
        self._open_wrong_question(FAQ_1)
        self.page.locator(f'.option-item[data-option="{RIGHT_OPTION}"]').click()
        self.page.locator("#submitAnswerButton").click()
        self.page.wait_for_selector("#quizFeedback.correct")
        self.page.wait_for_function(
            "() => localStorage.getItem('qbank_wrong_ids_v1') === '[]'"
        )
        self._close_question_modal()
        self.page.wait_for_selector("#emptyState:not(.hidden)")
        self.assertEqual(self.page.inner_text("#wrongCount"), "0")

    def test_corrupt_wrong_storage_falls_back_to_empty_without_crashing(self):
        self._seed_storage({WRONG_KEY: "[{broken json"})
        self.assertEqual(self.page.evaluate("state.wrongIds.size"), 0)
        self.assertEqual(self.page.inner_text("#wrongCount"), "0")
        self.page.locator('.nav-item[data-view="wrong"]').click()
        self.page.wait_for_selector("#emptyState:not(.hidden)")

        self.page.locator('.nav-item[data-view="library"]').click()
        self.page.wait_for_selector(f'#questionList [data-question="{FAQ_1}"]')
        self._answer_choice_wrong()
        self.page.wait_for_function(
            "id => { try { return JSON.parse(localStorage.getItem('qbank_wrong_ids_v1') || '[]').includes(id); } catch { return false; } }",
            arg=FAQ_1,
        )
        self._close_question_modal()
        self.assertEqual(self.page.inner_text("#wrongCount"), "1")
        self._reload_fresh_ready()
        self.assertEqual(self.page.inner_text("#wrongCount"), "1")

    def test_wrong_write_failure_keeps_in_memory_state_and_warns(self):
        self._ready()
        self.page.evaluate(
            """() => {
                Storage.prototype.setItem = function () {
                    throw new DOMException('QuotaExceededError', 'QuotaExceededError');
                };
            }"""
        )
        feedback = self._answer_choice_wrong()
        self.assertIn("当前浏览器无法保存", feedback)
        self.assertIn("错题记录仅本页有效", feedback)
        self.assertEqual(self.page.evaluate("state.wrongIds.has('math-s1-001')"), True)
        self.assertEqual(self.page.inner_text("#wrongCount"), "1")
        self.assertIsNone(self._local_storage(WRONG_KEY))
        self.assertEqual(self.page_errors, [])

    def test_wrong_privacy_mode_storage_blocked_keeps_in_memory_without_crashing(self):
        self.page.add_init_script(
            """(() => {
                const blocked = () => { throw new DOMException('SecurityError', 'SecurityError'); };
                Object.defineProperty(window, 'localStorage', {
                    configurable: true,
                    get: () => ({ getItem: blocked, setItem: blocked, removeItem: blocked, clear: blocked, key: blocked, length: 0 }),
                });
            })()"""
        )
        self._ready()
        feedback = self._answer_choice_wrong()
        self.assertIn("错题记录仅本页有效", feedback)
        self.assertEqual(self.page.evaluate("state.wrongIds.has('math-s1-001')"), True)
        self.assertEqual(self.page.inner_text("#wrongCount"), "1")
        self.assertEqual(self.page_errors, [])

    # ---------- 3. malformed storage boundary extras ----------

    def test_invalid_entry_types_are_filtered(self):
        self._seed_storage({
            FAV_KEY: json.dumps([1, None, FAQ_1, {}]),
            WRONG_KEY: json.dumps({"not": "array"}),
        })
        self.assertEqual(self.page.evaluate("[...state.favorites]"), [FAQ_1])
        self.assertEqual(self.page.evaluate("state.wrongIds.size"), 0)
        self._seed_storage({WRONG_KEY: json.dumps([7, None, FAQ_1])})
        self.assertEqual(self.page.evaluate("[...state.wrongIds]"), [FAQ_1])
        self.assertEqual(self.page.inner_text("#wrongCount"), "1")


def main():
    if sync_playwright is None:
        print(f"SKIP playwright import failed: {_PW_IMPORT_ERROR}")
        return 0
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(StorageContractTest)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    # Report a dedicated summary so a skipped run is distinguishable from pass.
    skipped = len(result.skipped)
    print(f"\nSUMMARY: run={result.testsRun} failures={len(result.failures)} errors={len(result.errors)} skipped={skipped}")
    if result.testsRun == skipped and skipped:
        print("SKIP_STORAGE_CONTRACT: environment unavailable")
        return 0
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())

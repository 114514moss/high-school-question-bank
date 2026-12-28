"""Real-Chrome acceptance for the phase-1 learning loop."""
import json, os, socket, subprocess, sys, time, unittest, urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "_qa_deps"))
from playwright.sync_api import sync_playwright

class Phase1BrowserTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        chrome_paths = [os.environ.get("CHROME_PATH"), r"C:\Program Files\Google\Chrome\Application\chrome.exe", r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"]
        cls.chrome = next((x for x in chrome_paths if x and Path(x).is_file()), None)
        if not cls.chrome: raise RuntimeError("Chrome/Edge unavailable")
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0)); cls.port = sock.getsockname()[1]
        cls.server = subprocess.Popen([sys.executable, "server.py"], cwd=ROOT, env={**os.environ, "PORT": str(cls.port), "PYTHONIOENCODING": "utf-8"}, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        cls.base = f"http://127.0.0.1:{cls.port}"
        for _ in range(100):
            try:
                if json.loads(urllib.request.urlopen(cls.base + "/api/v1/health", timeout=2).read()).get("ok"): break
            except Exception: time.sleep(.1)
        else: raise RuntimeError("server failed to start")
        cls.pw = sync_playwright().start()
        cls.browser = cls.pw.chromium.launch(executable_path=cls.chrome, headless=True)
        cls.page = cls.browser.new_context(viewport={"width": 1280, "height": 900}).new_page()
        cls.errors = []
        cls.page.on("pageerror", lambda e: cls.errors.append(str(e)))
        cls.page.goto(cls.base + "/index.html", wait_until="domcontentloaded")

    @classmethod
    def tearDownClass(cls):
        if getattr(cls, "browser", None): cls.browser.close()
        if getattr(cls, "pw", None): cls.pw.stop()
        if getattr(cls, "server", None) and cls.server.poll() is None:
            cls.server.terminate()
            try: cls.server.wait(timeout=4)
            except subprocess.TimeoutExpired: cls.server.kill()

    def wait_loaded(self):
        self.page.wait_for_function("state.questions.length === 5953 && document.querySelectorAll('.question-card').length === 40 && remoteInflight.size === 0", timeout=30000)
        return self.page

    def test_01_search_all_whole_library_and_empty_state(self):
        p = self.wait_loaded()
        p.select_option("#subjectFilter", "physics")
        p.wait_for_function("currentSubject() === 'physics'", timeout=10000)
        p.fill("#searchInput", "物质的量")
        p.wait_for_timeout(300)
        self.assertEqual(p.evaluate("getVisibleQuestions().length"), 0)
        self.assertTrue(p.locator("#searchAllButton").is_visible())
        p.click("#searchAllButton")
        p.wait_for_timeout(300)
        info = p.evaluate("() => ({subject: currentSubject(), cat: state.selectedCategory, n: getVisibleQuestions().length, review: state.reviewMode})")
        self.assertEqual(info["subject"], "all")
        self.assertEqual(info["cat"], "all-category")
        self.assertGreater(info["n"], 0)
        hits = p.locator(".search-hit-hint mark").all_inner_texts()
        self.assertIn("物质的量", hits)
        # clearing all filters restores the unfiltered library
        p.click("#advancedFilterButton")
        p.wait_for_timeout(300)
        self.assertEqual(p.evaluate("state.search"), "")
        self.assertEqual(p.locator("#searchInput").input_value(), "")
        self.assertGreater(p.evaluate("getVisibleQuestions().length"), 100)
        # zero-result keyword shows the clear-keyword action, which restores the list
        p.fill("#searchInput", "zzzznotaword")
        p.wait_for_timeout(300)
        self.assertEqual(p.evaluate("getVisibleQuestions().length"), 0)
        p.click("#clearKeywordButton")
        p.wait_for_timeout(300)
        self.assertEqual(p.evaluate("state.search"), "")
        self.assertGreater(p.evaluate("getVisibleQuestions().length"), 100)

    def test_02_review_scheduling_and_self_grade(self):
        p = self.wait_loaded()
        qid, wrong_letter = p.evaluate("""() => { const q = state.questions.find(q => q.type === "single_choice" && q.options && q.options.length >= 2); const answer = String(q.answer).trim().toUpperCase(); const letters = q.options.map(o => (String(o).trim().match(/^([A-H])/i) || [null, "A"])[1].toUpperCase()); return [q.id, letters.find(l => l !== answer[0])]; }""")
        p.evaluate("openQuestion(" + json.dumps(qid) + ")")
        p.wait_for_selector("#questionModal:not(.hidden)")
        p.click(".option-item[data-option='" + wrong_letter + "']")
        p.click("#submitAnswerButton")
        p.wait_for_timeout(200)
        self.assertTrue(p.evaluate("state.wrongIds.has(" + json.dumps(qid) + ")"))
        card = p.evaluate("loadReviewCards().get(" + json.dumps(qid) + ")")
        self.assertEqual(card["box"], 0)
        due_ms = p.evaluate("Date.parse(loadReviewCards().get(" + json.dumps(qid) + ").dueAt) - Date.now()")
        self.assertGreater(due_ms, 17 * 3600 * 1000)
        self.assertLess(due_ms, 22 * 3600 * 1000)
        # correct answer on a fresh attempt -> box 1, ~3 days
        p.evaluate("closeModal('#questionModal'); openQuestion(" + json.dumps(qid) + ")")
        right = p.evaluate("String(state.questions.find(q => q.id === " + json.dumps(qid) + ").answer).trim()[0].toUpperCase()")
        p.click(".option-item[data-option='" + right + "']")
        p.click("#submitAnswerButton")
        p.wait_for_timeout(200)
        self.assertFalse(p.evaluate("state.wrongIds.has(" + json.dumps(qid) + ")"))
        card3 = p.evaluate("loadReviewCards().get(" + json.dumps(qid) + ")")
        self.assertEqual(card3["box"], 1)
        due3 = p.evaluate("Date.parse(loadReviewCards().get(" + json.dumps(qid) + ").dueAt) - Date.now()")
        self.assertGreater(due3, 2 * 86400 * 1000)
        self.assertLess(due3, 4 * 86400 * 1000)
        self.assertEqual(p.evaluate("getDueReviewIds().length"), 0)

    def test_03_self_grade_and_backup_roundtrip(self):
        p = self.wait_loaded()
        free = p.evaluate("state.questions.find(q => !isChoiceQuestion(q) && isAnswerCorrect(q, '我的作答') === null).id")
        p.evaluate("openQuestion(" + json.dumps(free) + ")")
        p.wait_for_selector("#questionModal:not(.hidden)")
        p.fill("#freeAnswerInput", "我的作答")
        p.click("#submitAnswerButton")
        p.wait_for_timeout(200)
        self.assertTrue(p.locator("#selfGradeButtons").is_visible())
        p.click("#selfGradeWrong")
        p.wait_for_timeout(200)
        self.assertTrue(p.evaluate("state.wrongIds.has(" + json.dumps(free) + ")"))
        self.assertEqual(p.evaluate("loadReviewCards().get(" + json.dumps(free) + ").box"), 0)
        payload = p.evaluate("buildBackup()")
        data = json.loads(payload)
        self.assertEqual(data["format"], "zhiti-qbank-backup")
        self.assertEqual(data["version"], 1)
        self.assertIn(free, data["wrongIds"])
        p.evaluate("() => { state.favorites.clear(); state.wrongIds.clear(); saveReviewCards(new Map()); render(); }")
        result = p.evaluate("restoreBackup(" + json.dumps(payload) + ")")
        self.assertTrue(result["ok"])
        self.assertTrue(p.evaluate("state.wrongIds.has(" + json.dumps(free) + ")"))
        self.assertEqual(p.evaluate("loadReviewCards().get(" + json.dumps(free) + ").box"), 0)
        self.assertEqual(self.errors, [])

    def test_04_due_review_entry_and_exit(self):
        p = self.page
        p.goto(self.base + "/index.html", wait_until="domcontentloaded")
        self.wait_loaded()
        p.evaluate("scheduleReview('math-s1-001', false); const cards = loadReviewCards(); cards.get('math-s1-001').dueAt = new Date(Date.now() - 60000).toISOString(); saveReviewCards(cards); render();")
        self.assertTrue(p.locator("#reviewTodayButton").is_visible())
        self.assertEqual(p.locator("#reviewCount").inner_text().strip(), "1")
        p.click("#reviewTodayButton")
        p.wait_for_timeout(250)
        info = p.evaluate("() => ({review: state.reviewMode, vis: getVisibleQuestions().map(q => q.id), title: document.getElementById('sectionTitle').textContent, bannerHidden: document.getElementById('reviewListBanner').classList.contains('hidden'), cards: document.querySelectorAll('.question-card').length})")
        self.assertTrue(info["review"])
        self.assertEqual(info["vis"], ["math-s1-001"])
        self.assertEqual(info["title"], "今日复习")
        self.assertFalse(info["bannerHidden"])
        self.assertEqual(info["cards"], 1)
        self.assertTrue(p.locator("#exitReviewButton").is_visible())
        p.click("#exitReviewButton")
        p.wait_for_timeout(250)
        after = p.evaluate("() => ({review: state.reviewMode, n: getVisibleQuestions().length, bannerHidden: document.getElementById('reviewListBanner').classList.contains('hidden'), title: document.getElementById('sectionTitle').textContent})")
        self.assertFalse(after["review"])
        self.assertTrue(after["bannerHidden"])
        self.assertGreater(after["n"], 1000)
        self.assertNotEqual(after["title"], "今日复习")
        # re-enter, leave through the library nav, review mode must switch off as well
        p.click("#reviewTodayButton")
        p.wait_for_timeout(200)
        self.assertTrue(p.evaluate("state.reviewMode"))
        p.click(".nav-item[data-view='library']")
        p.wait_for_timeout(200)
        self.assertFalse(p.evaluate("state.reviewMode"))
        self.assertTrue(p.locator("#reviewListBanner").is_hidden())
        self.assertEqual(self.errors, [])

if __name__ == "__main__":
    unittest.main(verbosity=2)

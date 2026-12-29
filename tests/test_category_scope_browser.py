"""Real-browser regression for the subject-scoped type category fix."""
import json, os, socket, subprocess, sys, time, unittest, urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "_qa_deps"))
from playwright.sync_api import sync_playwright

SUBJECTS = ["all", "math", "physics", "chemistry", "biology", "chinese", "english", "history", "geography", "politics"]

class CategoryScopeBrowserTest(unittest.TestCase):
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

    @classmethod
    def tearDownClass(cls):
        if getattr(cls, "browser", None): cls.browser.close()
        if getattr(cls, "pw", None): cls.pw.stop()
        if getattr(cls, "server", None) and cls.server.poll() is None:
            cls.server.terminate()
            try: cls.server.wait(timeout=4)
            except subprocess.TimeoutExpired: cls.server.kill()

    def setUp(self):
        self.context = self.browser.new_context(viewport={"width": 1280, "height": 900})
        self.page = self.context.new_page()
        self.errors = []
        self.page.on("pageerror", lambda e: self.errors.append(str(e)))
        self.page.goto(self.base + "/index.html", wait_until="domcontentloaded")
        self.page.wait_for_function("state.questions.length === 5953 && document.querySelectorAll('.question-card').length === 40 && remoteInflight.size === 0", timeout=30000)

    def tearDown(self):
        self.context.close()

    def info(self):
        return self.page.evaluate("""() => ({
          subject: currentSubject(), classification: currentClassification(), selected: state.selectedCategory,
          cards: [...document.querySelectorAll("#categoryGrid .category-card")].map(c => ({id: c.dataset.category, title: c.querySelector(".category-title").textContent, count: Number(c.querySelector(".category-count").textContent.match(/\\d+/)[0]), selected: c.classList.contains("selected")})),
          visible: getVisibleQuestions().length, result: Number(document.getElementById("resultCount").textContent),
          resultLabels: [...document.querySelectorAll("#questionList .badge.subject")].map(e => e.textContent),
          breadcrumb: document.getElementById("breadcrumbCurrent").textContent, sectionTitle: document.getElementById("sectionTitle").textContent,
          subjectFilter: document.getElementById("subjectFilter").value, search: document.getElementById("searchInput").value,
          subjectCardsSelected: [...document.querySelectorAll("#subjectGrid .subject-card.selected")].map(e => e.dataset.subjectCard),
          categoryHidden: document.getElementById("categoryGrid").classList.contains("hidden"),
          wrongOnly: state.wrongOnly, favoritesOnly: state.favoritesOnly, difficulty: state.difficulty, sort: state.sort
        })""")

    def test_01_math_counts_and_only_nonzero_types_for_every_subject(self):
        p = self.page
        self.assertEqual(p.evaluate("state.questions.length"), 5953)
        p.locator(".subject-card[data-subject-card=\"math\"]").click()
        p.locator(".classification-tab[data-classification=\"type\"]").click()
        info = self.info()
        self.assertEqual(info["subject"], "math")
        self.assertEqual(info["classification"], "type")
        cards = {c["id"]: c["count"] for c in info["cards"] if c["id"] != "all-category"}
        self.assertEqual(cards, {"single_choice": 381, "fill_blank": 726, "solution": 1})
        self.assertEqual(next(c["count"] for c in info["cards"] if c["id"] == "all-category"), 1108)
        self.assertEqual(info["visible"], 381)
        self.assertEqual(set(info["resultLabels"]), {"数学"})
        self.assertEqual(info["subjectFilter"], "math")
        self.assertEqual(info["subjectCardsSelected"], ["math"])
        self.assertEqual(info["breadcrumb"], "数学 / 单选题")
        for subject in SUBJECTS:
            p.locator(f".subject-card[data-subject-card=\"{subject}\"]").click()
            p.wait_for_function("(s) => currentSubject() === s", arg=subject)
            info = self.info()
            expected = p.evaluate("(s) => Object.fromEntries(getTypeCategoryCounts(s))", subject)
            cards = {c["id"]: c["count"] for c in info["cards"] if c["id"] != "all-category"}
            self.assertEqual(info["subject"], subject)
            self.assertEqual(info["classification"], "type")
            self.assertEqual(cards, expected, subject)
            self.assertTrue(all(v > 0 for v in cards.values()), subject)
            total = p.evaluate("(s) => s === 'all' ? state.questions.length : state.questions.filter(q => q.subject === s).length", subject)
            self.assertEqual(next(c["count"] for c in info["cards"] if c["id"] == "all-category"), total)
            self.assertEqual(sum(cards.values()), total)
            self.assertEqual(info["cards"][0]["id"], "all-category")
            self.assertEqual([c["id"] for c in info["cards"] if c["selected"]], [info["selected"]])
            self.assertEqual(info["result"], info["visible"])
            self.assertEqual(info["subjectCardsSelected"], [subject])
            self.assertEqual(info["subjectFilter"], subject)
            expected_result = total if info["selected"] == "all-category" else cards[info["selected"]]
            self.assertEqual(info["result"], expected_result, subject)
            self.assertEqual(info["visible"], expected_result, subject)
            if subject != "all":
                self.assertGreater(len(info["resultLabels"]), 0, subject)
                self.assertLessEqual(len(info["resultLabels"]), info["visible"], subject)
                self.assertEqual(len(set(info["resultLabels"])), 1, subject)
        self.assertEqual(self.errors, [])

    def test_02_stale_type_falls_back_on_card_and_select_but_all_category_is_kept(self):
        p = self.page
        # English cloze exists; mathematics has no cloze card. A stale cloze selection must not yield a blank list.
        p.locator(".subject-card[data-subject-card=\"english\"]").click()
        p.locator(".classification-tab[data-classification=\"type\"]").click()
        p.locator("#categoryGrid .category-card[data-category=\"cloze\"]").click()
        before = self.info()
        self.assertEqual(before["subject"], "english")
        self.assertEqual(before["selected"], "cloze")
        self.assertGreater(before["result"], 0)
        self.assertTrue(p.locator("#categoryGrid .category-card[data-category=\"cloze\"].selected").is_visible())
        p.select_option("#subjectFilter", "math")
        p.wait_for_function("() => currentSubject() === 'math'")
        after = self.info()
        self.assertEqual(after["subject"], "math")
        self.assertEqual(after["classification"], "type")
        self.assertEqual(after["selected"], "single_choice")
        self.assertEqual(after["result"], 381)
        self.assertEqual(after["visible"], 381)
        self.assertNotIn("cloze", [c["id"] for c in after["cards"]])
        self.assertEqual(after["breadcrumb"], "数学 / 单选题")
        self.assertEqual(after["subjectFilter"], "math")
        # The subject card follows the same path.
        p.locator(".subject-card[data-subject-card=\"english\"]").click()
        p.locator("#categoryGrid .category-card[data-category=\"cloze\"]").click()
        p.locator(".subject-card[data-subject-card=\"math\"]").click()
        p.wait_for_function("() => currentSubject() === 'math'")
        after_card = self.info()
        self.assertEqual(after_card["selected"], "single_choice")
        self.assertEqual(after_card["result"], 381)
        self.assertEqual([c["id"] for c in after_card["cards"] if c["selected"]], ["single_choice"])
        # 全部题型 is scoped as well and intentionally survives a subject change.
        p.locator("#categoryGrid .category-card[data-category=\"all-category\"]").click()
        self.assertEqual(self.info()["result"], 1108)
        p.select_option("#subjectFilter", "physics")
        p.wait_for_function("() => currentSubject() === 'physics'")
        all_physics = self.info()
        self.assertEqual(all_physics["selected"], "all-category")
        self.assertEqual(all_physics["result"], 709)
        self.assertEqual(all_physics["breadcrumb"], "物理 / 全部题型")
        self.assertEqual(self.errors, [])

    def test_03_search_wrong_favorites_and_reset_keep_two_level_state_consistent(self):
        p = self.page
        p.locator(".subject-card[data-subject-card=\"math\"]").click()
        p.locator(".classification-tab[data-classification=\"type\"]").click()
        p.locator("#categoryGrid .category-card[data-category=\"fill_blank\"]").click()
        before = self.info()
        self.assertEqual((before["subject"], before["classification"], before["selected"], before["result"]), ("math", "type", "fill_blank", 726))
        keyword = p.locator("#questionList .question-tag").first.inner_text().strip()
        p.fill("#searchInput", keyword)
        p.wait_for_timeout(150)
        after = self.info()
        self.assertEqual((after["subject"], after["classification"], after["selected"]), ("math", "type", "fill_blank"))
        self.assertEqual(after["search"], keyword)
        self.assertEqual(after["result"], after["visible"])
        self.assertGreater(after["result"], 0)
        self.assertEqual(after["subjectCardsSelected"], ["math"])
        p.fill("#searchInput", "")
        p.wait_for_timeout(150)
        restored = self.info()
        self.assertEqual((restored["subject"], restored["classification"], restored["selected"], restored["result"]), ("math", "type", "fill_blank", 726))
        self.assertEqual(restored["subjectFilter"], "math")
        # Use one visible mathematics fill-in question in both local lists; the lists are scoped by the current subject.
        qid = p.evaluate("getVisibleQuestions()[0].id")
        other = p.evaluate("state.questions.find(q => q.subject === 'physics' && q.type === 'fill_blank').id")
        p.evaluate("([q, other]) => { state.wrongIds.add(q); state.wrongIds.add(other); state.favorites.add(q); state.favorites.add(other); render(); }", [qid, other])
        p.locator(".nav-item[data-view=\"wrong\"]").click()
        p.wait_for_timeout(150)
        wrong = self.info()
        self.assertEqual(wrong["subject"], "math")
        self.assertTrue(wrong["wrongOnly"])
        self.assertEqual(wrong["sectionTitle"], "我的错题")
        self.assertEqual(wrong["result"], 1)
        self.assertEqual(wrong["resultLabels"], ["数学"])
        self.assertTrue(wrong["categoryHidden"])
        self.assertEqual(wrong["subjectCardsSelected"], ["math"])
        p.locator(".nav-item[data-view=\"favorites\"]").click()
        p.wait_for_timeout(150)
        fav = self.info()
        self.assertEqual(fav["subject"], "math")
        self.assertTrue(fav["favoritesOnly"])
        self.assertEqual(fav["sectionTitle"], "收藏题目")
        self.assertEqual(fav["result"], 1)
        self.assertEqual(fav["resultLabels"], ["数学"])
        self.assertTrue(fav["categoryHidden"])
        p.locator(".nav-item[data-view=\"library\"]").click()
        p.wait_for_timeout(150)
        back = self.info()
        self.assertFalse(back["wrongOnly"]); self.assertFalse(back["favoritesOnly"])
        self.assertEqual((back["subject"], back["classification"], back["selected"], back["subjectFilter"]), ("math", "progress", "senior-1", "math"))
        self.assertEqual([c["id"] for c in back["cards"] if c["selected"]], ["senior-1"])
        self.assertEqual(back["result"], back["visible"])
        p.locator("#advancedFilterButton").click()
        p.wait_for_timeout(150)
        reset = self.info()
        self.assertEqual((reset["subject"], reset["classification"], reset["selected"], reset["subjectFilter"]), ("all", "progress", "senior-1", "all"))
        self.assertEqual(reset["subjectCardsSelected"], ["all"])
        self.assertEqual((reset["search"], reset["difficulty"], reset["sort"]), ("", "all", "recommended"))
        self.assertEqual(reset["result"], reset["visible"])
        self.assertGreater(reset["result"], 0)
        self.assertEqual([c["id"] for c in reset["cards"] if c["selected"]], ["senior-1"])
        self.assertEqual(self.errors, [])

if __name__ == "__main__":
    unittest.main(verbosity=2)

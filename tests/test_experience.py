"""Real-browser regression for study interactions and mobile navigation."""
import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_storage_contract import StorageContractTest, FAQ_1, RIGHT_OPTION, WRONG_OPTION, FAV_KEY

class ExperienceTest(StorageContractTest):
    def test_hidden_answer_and_submit_flow(self):
        p = self.page
        self._ready()
        p.locator('#questionList [data-question="' + FAQ_1 + '"]').click()
        modal = p.locator('#questionModal')
        self.assertTrue(modal.is_visible())
        self.assertFalse(p.locator('#quizAnswerBox').is_visible())
        self.assertFalse(p.locator('#quizAnalysisBox').is_visible())
        p.locator('#answerToggleButton').click()
        self.assertTrue(p.locator('#quizAnswerBox').is_visible())
        self.assertEqual(p.locator('#quizAnswerBox').inner_text().splitlines()[-1].strip(), 'B')
        self.assertEqual(p.locator('#answerToggleButton').inner_text(), '收起答案')
        p.locator('#answerToggleButton').click()
        self.assertFalse(p.locator('#quizAnswerBox').is_visible())
        self.assertEqual(p.locator('#answerToggleButton').inner_text(), '直接看答案')
        p.locator('.option-item[data-option="'+RIGHT_OPTION+'"]').click()
        p.locator('#submitAnswerButton').click()
        self.assertIn('回答正确', p.locator('#quizFeedback').inner_text())
        self.assertTrue(p.locator('#quizAnswerBox').is_visible())
        self.assertIn('答案解析', p.locator('#quizAnalysisBox').inner_text())
        p.keyboard.press('Escape')
        self.assertFalse(modal.is_visible())
        self.assertEqual(self.page_errors, [])

    def test_difficulty_category_sort_search_and_clear(self):
        p = self.page
        self._ready()
        p.locator('#difficultyFilter').select_option('hard')
        expected = p.evaluate("() => state.questions.filter(q => q.difficulty === 'hard' && q.grade === state.selectedCategory).length")
        self.assertEqual(p.locator('#resultCount').inner_text(), str(expected))
        self.assertTrue(expected > 0)
        self.assertTrue(p.evaluate("() => [...document.querySelectorAll('#questionList .badge')].filter(b=>b.textContent==='提高').length > 0"))
        self.assertNotIn('中等', p.locator('#questionList').inner_text())
        p.reload(wait_until='domcontentloaded')
        p.wait_for_function("() => remoteInflight.size===0 && state.questions.length===5953")
        self.assertEqual(p.locator('#difficultyFilter').input_value(), 'hard')
        p.locator('#sortSelect').select_option('difficulty-desc')
        p.locator('#advancedFilterButton').click()
        self.assertEqual(p.locator('#difficultyFilter').input_value(), 'all')
        self.assertEqual(p.locator('#sortSelect').input_value(), 'recommended')
        self.assertEqual(p.locator('#subjectFilter').input_value(), 'all')
        self.assertEqual(p.locator('#totalStat').inner_text(), '5953')
        self.assertEqual(p.locator('#resultCount').inner_text(), '2351')
        self.assertEqual(p.locator('#searchInput').input_value(), '')
        self.assertEqual(self.page_errors, [])

    def test_mobile_navigation_can_open_and_close(self):
        p = self.page
        p.set_viewport_size({'width': 390, 'height': 844})
        self._ready()
        toggle = p.locator('#mobileNavToggle')
        self.assertTrue(toggle.is_visible())
        self.assertFalse(p.locator('#sidebarNav').is_visible())
        toggle.click()
        self.assertTrue(p.locator('#sidebarNav').is_visible())
        self.assertEqual(toggle.get_attribute('aria-expanded'), 'true')
        self.assertTrue(p.locator('#mobileNavBackdrop').is_visible())
        p.keyboard.press('Escape')
        self.assertFalse(p.locator('#sidebarNav').is_visible())
        self.assertEqual(toggle.get_attribute('aria-expanded'), 'false')
        toggle.click()
        p.locator('#sidebarNav [data-view="wrong"]').click()
        self.assertFalse(p.locator('#sidebarNav').is_visible())
        self.assertIn('我的错题', p.locator('#sectionTitle').inner_text())
        self.assertEqual(self.page_errors, [])

    def test_source_validation_does_not_accept_javascript_urls(self):
        p = self.page
        self._ready()
        p.locator('#openSourceConfig').click()
        p.locator('#apiBaseInput').fill('javascript:alert(1)')
        p.locator('#saveSourceConfig').click()
        self.assertIn('有效的', p.locator('#sourceError').inner_text())
        self.assertTrue(p.locator('#sourceModal').is_visible())
        p.locator('#apiBaseInput').fill('ftp://example.org/questions')
        p.locator('#saveSourceConfig').click()
        self.assertIn('有效的', p.locator('#sourceError').inner_text())
        self.assertIsNone(p.evaluate("() => localStorage.getItem('qbank_api_base')"))
        self.assertEqual(self.page_errors, [])

if __name__ == '__main__':
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(ExperienceTest)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    raise SystemExit(0 if result.wasSuccessful() else 1)
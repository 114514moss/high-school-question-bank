"""Run with python test_site.py (requires Playwright and Chrome)."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
BANK = ROOT / 'github_sources/cn-math-taxonomy/data/questions'


def check(page):
    page.route('https://raw.githubusercontent.com/**', lambda route: route.fulfill(
        path=BANK / route.request.url.split('/')[-1], headers={'Access-Control-Allow-Origin': '*'}))
    page.goto((ROOT / 'index.html').as_uri())
    page.wait_for_function('remoteSubjectCache.size === 9')
    get = page.locator
    print('subjects:', get('.subject-count').all_text_contents())
    total = int(get('#resultCount').inner_text())
    print('senior-1:', total)
    issues = []
    def verify(condition, label):
        print('PASS' if condition else 'FAIL', label)
        if not condition:
            issues.append(label)

    verify(not page.evaluate('state.questions.some(q => /后面一个数是几|5 可以分成 2 和几/.test(q.title))'), 'exclude primary')
    next_page = page.get_by_role('button', name='下一页')
    verify(total > 40 and next_page.count() and next_page.is_enabled(), 'continue after 40')
    if next_page.count():
        next_page.click()
        verify(get('.question-card').count() == 40 and '41' in get('#pageRange').inner_text(), 'page 2')
    search = get('#searchInput')
    search.fill('函数 f(x)=2x+1')
    get('[data-question="math-s1-002"]').click()
    get('#freeAnswerInput').fill('全体实数')
    get('#submitAnswerButton').click()
    verify('回答正确' in get('#quizFeedback').inner_text(), 'equivalent answer')
    page.keyboard.press('Escape')
    search.fill('长度的国际单位')
    verify(get('.question-card').count() == 0, 'exclude grade 8 physics')
    search.fill('下列各种情况中，研究对象可以看成质点')
    wrong = 'B'
    target = get('[data-question]').first.get_attribute('data-question')
    get('[data-question]').first.click()
    get(f'[data-option="{wrong}"]').click()
    get('#submitAnswerButton').click()
    assert '回答错误' in get('#quizFeedback').inner_text()
    page.keyboard.press('Escape')
    get('[data-view="wrong"]').click()
    search.fill('')
    verify(get('[data-question]').get_attribute('data-question') == target if get('[data-question]').count() == 1 else False, 'wrong list')
    verify(get('[data-view="wrong"] .nav-count').inner_text() == '1', 'wrong count')
    page.reload()
    page.wait_for_function('remoteSubjectCache.size === 9')
    get('[data-view=wrong]').click()
    verify(get('[data-question]').count() == 1 and get('[data-question]').first.get_attribute('data-question') == target, 'persist after reload')
    for choice, count in [('B', '1'), ('A', '0')]:
        get('[data-question]').first.click()
        get(f'[data-option={choice}]').click()
        get('#submitAnswerButton').click()
        page.keyboard.press('Escape')
        verify(get('#wrongCount').inner_text() == count and get('[data-question]').count() == int(count), 'retry ' + choice)
    get('[data-view=library]').click()
    get('[data-question=chinese-s1-001]').click()
    get('#freeAnswerInput').fill('示例')
    get('#submitAnswerButton').click()
    verify('自行核对' in get('#quizFeedback').inner_text() and get('#wrongCount').inner_text() == '0', 'subjective review')
    page.keyboard.press('Escape')
    for i in range((total - 1) // 40):
        next_page.click()
    verify(next_page.is_disabled() and get('.question-card').count() == (total % 40 or 40), 'last page')
    get('#subjectFilter').select_option('physics')
    verify(get('#prevPage').is_disabled() and '第 1–40' in get('#pageRange').inner_text(), 'reset page on subject change')
    get('[data-category=senior-2]').click()
    verify('高2' in get('.question-meta').first.inner_text(), 'physics grade 2')
    get('[data-classification=type]').click()
    verify('单选题' in get('.question-meta').first.inner_text(), 'type filter')
    get('#sortSelect').select_option('difficulty-desc')
    descending = get('.question-meta .badge').all_text_contents()[2::3]
    get('#sortSelect').select_option('difficulty-asc')
    ascending = get('.question-meta .badge').all_text_contents()[2::3]
    ranks = {'基础': 1, '中等': 2, '提高': 3}
    verify(len(descending) == 40 and descending == sorted(descending, key=ranks.get, reverse=True)
           and ascending == sorted(ascending, key=ranks.get) and ranks[descending[0]] > ranks[ascending[0]], 'sort')
    verify(page.evaluate("!isAnswerCorrect(LOCAL_QUESTIONS[1], '正实数')"), 'reject unequal answer')
    verify(page.evaluate("['R', 'ℝ', '全体实数', '（−∞，+∞）'].every(a => isAnswerCorrect(LOCAL_QUESTIONS[1], a))"), 'accepted answers')
    verify(page.evaluate('state.questions.length === 5953 && new Set(state.questions.map(q => q.id)).size === 5953'), 'unique senior questions')
    verify(page.evaluate('GITHUB_SUBJECTS.every(s => PROGRESS_CATEGORIES.every(g => state.questions.some(q => q.subject === s && q.grade === g.id)))'), 'all 27 groups')
    assert not issues, issues



class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_args):
        pass


def check_snapshot_fallback(browser):
    handler = partial(QuietHandler, directory=str(ROOT))
    with ThreadingHTTPServer(('127.0.0.1', 0), handler) as server:
        worker = Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            page = browser.new_page()
            page.route('https://raw.githubusercontent.com/**', lambda route: route.abort())
            page.goto(f'http://127.0.0.1:{server.server_port}/')
            page.wait_for_function('remoteSubjectCache.size === 9')
            assert page.locator('#totalStat').inner_text() == '5953'
            print('PASS same-origin snapshot fallback')
            page.close()
        finally:
            server.shutdown()
            worker.join()

if __name__ == '__main__':
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel='chrome')
        page = browser.new_page()
        page.set_default_timeout(5000)
        check(page)
        page.close()
        check_snapshot_fallback(browser)
        browser.close()

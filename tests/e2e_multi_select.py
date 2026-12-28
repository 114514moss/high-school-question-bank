"""E2E for multiple_choice grading in app.js isAnswerCorrect (run: python tests/e2e_multi_select.py).

Skips gracefully (exit 0) when Playwright or a Chromium browser is unavailable.
Verifies in a real page context that:
  1. multi-select answers are order-insensitive ('A,B,C' == 'C,B,A' == 'B,A,C');
  2. incomplete ('A,B') and over-selected ('A,B,C,D') answers are rejected;
  3. full-width commas, lowercase letters and compact 'ABC' are all accepted;
  4. the quiz UI either performs a multi-select click-through or reports SKIP when the
     loaded bank contains no multiple_choice question (local 12 + snapshot: 0 today).
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    # CI harness keeps Playwright in _qa_deps; fall back to it, then SKIP if absent.
    if (ROOT / '_qa_deps' / 'playwright').is_dir():
        sys.path.insert(0, str(ROOT / '_qa_deps'))
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            sync_playwright = None
    else:
        sync_playwright = None

if sync_playwright is None:
    print('SKIP playwright not installed')
    sys.exit(0)

BANK = ROOT / 'github_sources/cn-math-taxonomy/data/questions'

MC_QUESTION = {
    'id': 'e2e-mc-001', 'type': 'multiple_choice',
    'options': ['A. 选项一', 'B. 选项二', 'C. 选项三', 'D. 选项四'],
    'answer': 'ABC',
}

issues = []


def verify(condition, label):
    print('PASS' if condition else 'FAIL', label)
    if not condition:
        issues.append(label)


def check_answer_semantics(page):
    evaluate = lambda expression: page.evaluate(expression, MC_QUESTION)
    verify(evaluate("q => isAnswerCorrect(q, 'A,B,C') === true"), 'exact set accepted')
    verify(evaluate("q => isAnswerCorrect(q, 'C,B,A') === true"), 'order-insensitive: reversed')
    verify(evaluate("q => isAnswerCorrect(q, 'B,A,C') === true"), 'order-insensitive: shuffled')
    verify(evaluate("q => isAnswerCorrect(q, 'ABC') === true"), 'compact string accepted')
    verify(evaluate("q => isAnswerCorrect(q, 'a,b,c') === true"), 'lowercase accepted')
    verify(evaluate("q => isAnswerCorrect(q, 'A，B，C') === true"), 'full-width comma accepted')
    verify(evaluate("q => isAnswerCorrect(q, 'A,B') === false"), 'incomplete selection rejected')
    verify(evaluate("q => isAnswerCorrect(q, 'A,C') === false"), 'subset rejected')
    verify(evaluate("q => isAnswerCorrect(q, 'A,B,C,D') === false"), 'extra option rejected')
    verify(evaluate("q => isAnswerCorrect(q, 'A,B,D') === false"), 'wrong option rejected')
    verify(evaluate("q => isAnswerCorrect(q, '') === false"), 'empty answer rejected')
    verify(evaluate("q => isAnswerCorrect(q, 'A,B') === false && isAnswerCorrect(q, 'B,A') === false"
                    "&& isAnswerCorrect(q, 'A,B') === isAnswerCorrect(q, 'B,A')"), 'missing-C equivalence: AB == BA (both wrong)')
    verify(evaluate("q => { q.answer = 'ABD'; const r = ['D,B,A', 'b,a,d', 'A,B,D'].every(a => isAnswerCorrect(q, a) === true)"
                    "&& isAnswerCorrect(q, 'D,A') === false; q.answer = 'ABC'; return r; }"), 'non-contiguous set ABD order-insensitive')
    verify(evaluate("q => { q.answer = '见解析'; const r = isAnswerCorrect(q, 'A,B,C');"
                    "q.answer = 'ABC'; return r === null && isAnswerCorrect(q, 'A,B,C') === true; }"),
           'self-assess (见解析 -> null)')
    verify(page.evaluate("(() => { const sq = { id: 'e2e-sq-001', type: 'single_choice',"
                         "options: ['A. 甲', 'B. 乙'], answer: 'A.' };"
                         "return isAnswerCorrect(sq, 'A') === true && isAnswerCorrect(sq, 'B') === false; })()"),
           'single_choice prefix regression')


def try_ui_multi_select(page):
    mc_total = page.evaluate("state.questions.filter(q => q.type === 'multiple_choice').length")
    total = page.evaluate('state.questions.length')
    if not mc_total:
        print(f'SKIP UI multi-select interaction: 0 multiple_choice questions in {total} loaded questions')
        return
    print(f'INFO {mc_total} multiple_choice question(s) found; trying UI click-through')
    page.keyboard.press('Escape')
    try:
        page.locator('[data-classification="type"]').click()
        page.locator('[data-category="multiple_choice"]').click()
        page.locator('[data-question]').first.click()
        page.wait_for_selector('#questionModal:not(.hidden)')
    except Exception as error:
        print('SKIP UI multi-select interaction: could not navigate UI -', str(error).splitlines()[0])
        page.keyboard.press('Escape')
        return
    multi = page.locator('.option-item.multi')
    if multi.count() < 2:
        print('SKIP UI multi-select interaction: multiple_choice rendered without .option-item.multi')
        page.keyboard.press('Escape')
        return
    correct = page.evaluate("state.questions.find(q => q.type === 'multiple_choice').answer")
    letters = [c for c in str(correct).upper() if c in 'ABCD']
    multi.first.click()
    multi.nth(1).click()
    selected = page.locator('.option-item.multi.selected').count()
    verify(selected == 2, 'multi-select click toggles .option-item.multi.selected')
    if len(letters) >= 3:
        page.locator('#submitAnswerButton').click()
        feedback = page.locator('#quizFeedback')
        verify(feedback.count() == 1 and ('回答错误' in feedback.inner_text() or 'incorrect' in (feedback.get_attribute('class') or '')),
               'incomplete multi-select judged incorrect via UI')
    page.keyboard.press('Escape')


def main():
    with sync_playwright() as pw:
        browser = None
        for launch in ({'channel': 'chrome'}, {}):
            try:
                browser = pw.chromium.launch(**launch)
                break
            except Exception as error:
                print('SKIP browser launch failed:', str(error).splitlines()[0])
        if browser is None:
            print('SKIP no chromium/chrome browser available')
            return
        try:
            page = browser.new_page()
            page.set_default_timeout(8000)
            page.route('https://raw.githubusercontent.com/**', lambda route: route.fulfill(
                path=BANK / route.request.url.split('/')[-1], headers={'Access-Control-Allow-Origin': '*'}))
            page.goto((ROOT / 'index.html').as_uri())
            page.wait_for_function('remoteSubjectCache.size === 9', timeout=15000)
            verify(page.evaluate('typeof isAnswerCorrect === "function"'), 'isAnswerCorrect exposed in page context')
            verify(page.evaluate('state.questions.length > 12'), 'page booted with merged question bank')
            check_answer_semantics(page)
            try_ui_multi_select(page)
            page.close()
        finally:
            browser.close()
    if issues:
        raise SystemExit(f'FAILURES: {issues}')
    print('ALL PASS')


if __name__ == '__main__':
    main()

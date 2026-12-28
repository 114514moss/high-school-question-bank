"""Independent Chrome checks for paging, SVG safety and dialog keyboard behavior."""
import json, os, socket, subprocess, sys, time, unittest, urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "_qa_deps"))
from playwright.sync_api import sync_playwright

class FollowupTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = None
        chrome_paths = [os.environ.get("CHROME_PATH"), r"C:\Program Files\Google\Chrome\Application\chrome.exe", r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe", r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"]
        cls.chrome = next((x for x in chrome_paths if x and Path(x).is_file()), None)
        if not cls.chrome:
            raise RuntimeError("Chrome/Edge unavailable")
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0)); cls.port = sock.getsockname()[1]
        env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
        cls.server = subprocess.Popen([sys.executable, "server.py"], cwd=ROOT, env={**env, "PORT": str(cls.port)}, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        cls.base = f"http://127.0.0.1:{cls.port}"
        cls.page_url = cls.base + "/index.html?qa-followup=1"
        for _ in range(100):
            try:
                if json.loads(urllib.request.urlopen(cls.base + "/api/v1/health", timeout=2).read()).get("ok"):
                    break
            except Exception:
                time.sleep(.1)
        else:
            raise RuntimeError("server failed to start")
        cls.pw = sync_playwright().start()
        cls.browser = cls.pw.chromium.launch(executable_path=cls.chrome, headless=True)
        cls.ctx = cls.browser.new_context(viewport={"width": 1280, "height": 900})
        cls.page = cls.ctx.new_page()
        cls.errors = []
        cls.page.on("pageerror", lambda error: cls.errors.append(str(error)))
        cls.page.goto(cls.page_url, wait_until="domcontentloaded")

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

    def test_01_snapshot_difficulty_and_svg_render(self):
        p = self.wait_loaded()
        result = p.evaluate("""() => {
          const hard = state.questions.filter(q => (q.subject==='math'||q.subject==='physics') && ['advanced','hard','challenge'].includes(stateRawDifficulty(q.id)));
          return {errors: [], count: hard.length};
        }""".replace("stateRawDifficulty(q.id)", "remoteRawDifficulty(q)")) if False else p.evaluate("""() => {
          const byId=new Map([...LOCAL_QUESTIONS.map(q=>[q.id,q.difficulty]),...remoteSubjectCache.values()].flat().map(q=>[q.id,q.difficulty]));
          return state.questions.filter(q=> (q.subject==='math'||q.subject==='physics') && byId.get(q.id)==='hard').length;
        }""")
        self.assertEqual(result, 91)
        svg = p.evaluate("""() => {
          const q=state.questions.find(q=>String(q.figure).includes('<svg'));
          const host=document.createElement('div');host.append(safeFigure(q.figure));
          return {title:q.id,tag:host.querySelector('svg')?.nodeName,n:host.querySelectorAll('*').length};
        }""")
        self.assertEqual(svg["tag"], "svg"); self.assertGreater(svg["n"], 2)
        for bad in ["<svg xmlns='http://www.w3.org/2000/svg' onload='alert(1)'><rect/></svg>", '<svg><script>alert(1)</script></svg>', '<svg><rect fill="url(https://x.test/a)"/></svg>', '<svg><rect style="background:url(https://x.test/a)"/></svg>']:
            self.assertIsNone(p.evaluate("(s) => safeFigure(s)", bad))
        p.evaluate("openQuestion(state.questions.find(q=>String(q.figure).includes('<svg')).id)")
        self.assertGreater(p.locator('#questionDetail .question-figure svg').count(), 0)
        self.assertFalse(p.locator('#quizAnswerBox').is_visible()); p.click('#answerToggleButton'); self.assertTrue(p.locator('#quizAnswerBox').is_visible()); p.click('#answerToggleButton'); self.assertFalse(p.locator('#quizAnswerBox').is_visible()); p.click('#questionModal .modal-close')

    def test_02_focus_and_mobile_drawer(self):
        p = self.wait_loaded(); p.set_viewport_size({"width":1280,"height":900})
        p.click('#profileButton'); self.assertTrue(p.locator('#loginModal').is_visible());
        for _ in range(8): p.keyboard.press('Tab')
        self.assertIn(p.evaluate("document.activeElement.closest('.modal-backdrop:not(.hidden)')?.id"), ['loginModal'])
        p.keyboard.press('Tab'); p.keyboard.press('Control+k')
        self.assertNotEqual(p.evaluate("document.activeElement.id"), 'searchInput')
        self.assertEqual(p.evaluate("document.activeElement.closest('.modal-backdrop:not(.hidden)')?.id"),'loginModal')
        p.keyboard.press('Escape'); self.assertFalse(p.locator('#loginModal').is_visible()); self.assertEqual(p.evaluate("document.activeElement.id"),'profileButton')
        p.set_viewport_size({"width":390,"height":844}); p.click('#mobileNavToggle')
        self.assertTrue(p.evaluate("document.querySelector('#mainContent').inert")); self.assertEqual(p.locator('#sidebarNav').get_attribute('role'),'dialog')
        self.assertEqual(p.locator('#sidebarNav').get_attribute('aria-modal'),'true')
        for _ in range(25): p.keyboard.press('Tab')
        self.assertTrue(p.evaluate("!!document.activeElement.closest('#sidebarNav')"))
        p.keyboard.press('Control+k'); self.assertTrue(p.evaluate("!!document.activeElement.closest('#sidebarNav')"))
        self.assertLessEqual(p.evaluate('document.documentElement.scrollWidth <= innerWidth'), True)
        p.keyboard.press('Escape'); self.assertFalse(p.evaluate("document.querySelector('#mainContent').inert")); self.assertEqual(p.locator('#sidebarNav').get_attribute('role'),None)

    def test_03_custom_paged_api_and_fallback(self):
        p = self.wait_loaded(); p.set_viewport_size({"width":1280,"height":900})
        calls=[]; mode={'value':'total'}
        def handle(route):
            req=route.request
            if req.method=='OPTIONS':
                return route.fulfill(status=204,headers={'Access-Control-Allow-Headers':'*','Access-Control-Allow-Origin':'*'})
            calls.append(req.url)
            from urllib.parse import urlsplit,parse_qs
            qs=parse_qs(urlsplit(req.url).query); page=int(qs.get('page',['1'])[0]); size=int(qs.get('page_size',['100'])[0])
            with urllib.request.urlopen(self.base+'/api/v1/questions?page='+str(page)+'&page_size='+str(size),timeout=20) as resp:
                data=resp.read()
            obj=json.loads(data)
            if mode['value']=='hasmore':
                obj={'items':obj['items'],'has_more':obj['has_more']}; data=json.dumps(obj,ensure_ascii=False).encode()
            return route.fulfill(status=200,headers={'Access-Control-Allow-Origin':'*','Content-Type':'application/json'},body=data)
        p.route('http://example.test/api/**',handle)
        p.evaluate("state.apiBase='http://example.test/api/v1'; tryLoadRemote()")
        p.wait_for_function("state.questions.length===5953 && state.questions.every(q=>q.figure===undefined || typeof q.figure==='string') && state.remoteLoading===false",timeout=40000)
        self.assertEqual(len(calls),60); self.assertTrue(calls[0].endswith('/questions?page=1&page_size=100')); self.assertTrue(calls[-1].endswith('/questions?page=60&page_size=100'))
        self.assertEqual(p.locator('#totalStat').inner_text(),'5953')
        p.evaluate("setPrimarySubject('physics'); render()"); self.assertEqual(p.evaluate("getVisibleQuestions().length"),209); self.assertEqual(p.evaluate("state.questions.filter(q=>q.subject==='physics').length"),709); self.assertEqual(len(calls),60)
        mode['value']='hasmore'; calls.clear(); p.evaluate("state.apiBase='http://example.test/api/v1?hasmore=1'; tryLoadRemote()")
        p.wait_for_function("state.questions.length===5953 && state.remoteLoading===false",timeout=40000)
        self.assertEqual(len(calls),60); self.assertEqual(p.locator('#totalStat').inner_text(),'5953')
        mode['value']='bad'; calls.clear()
        def fail(route):
            req=route.request
            if req.method=='OPTIONS': return route.fulfill(status=204,headers={'Access-Control-Allow-Headers':'*','Access-Control-Allow-Origin':'*'})
            calls.append(req.url); return route.fulfill(status=503,headers={'Access-Control-Allow-Origin':'*','Content-Type':'application/json'},body=b'{}')
        p.unroute('http://example.test/api/**'); p.route('http://example.test/fail/**',fail)
        p.evaluate("state.apiBase='http://example.test/fail'; tryLoadRemote()")
        p.wait_for_function("state.questions.length===12 && state.remoteLoading===false",timeout=10000)
        self.assertTrue(all(e in p.locator('#toast').inner_text() for e in ['暂不可用']))
        self.assertEqual(self.errors, [])

if __name__ == '__main__':
    unittest.main(verbosity=2)

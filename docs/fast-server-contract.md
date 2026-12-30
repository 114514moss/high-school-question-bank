# 服务端错误/分页契约（只读审查与实测记录）

> **状态说明（本次体验优化后）：** 本文是优化前的只读审查快照，用于追溯风险。P0 静态文件白名单绕过、裸 /api 与 HEAD /api 返回格式、4xx 缓存和难度筛选已在 server.py 修复；405/OPTIONS 的 `Allow: GET, HEAD, OPTIONS` 响应头与非 API 路径的 405 JSON（含 `no-store` 与统一错误体）也已修复，并以 tests/test_local_api.py 覆盖。以下旧实测结果不应视为当前行为或待办清单。


> 本文档为 `server.py` 的只读审查产物，记录**当前实现已实测的行为**与建议的稳定契约/测试断言。
> 实测环境：Windows + Python 3.12.8，`PORT=8977..8982 python -B server.py`，raw socket 发送 HTTP/1.1。
> 审查时基线：工作区已有未提交改动（`server.py`、`app.js`），未执行 git 提交/回滚。

## 1. 结论速览

- 分页、未知 API 404 JSON、`/api/*` 写方法 405 JSON、`/textbooks/` 路径穿越防护，**当前实现已可用**，可直接写断言锁定。
- 仍有 4 个契约漏洞（均实测复现，见 §5），其中 **Windows 大小写/ADS 绕过静态屏蔽导致 `server.py`、`README.md`、`.git/` 可被直接下载** 为高危问题，建议先修再冻结契约。

## 2. API 路由与错误 JSON 契约

统一错误体（`send_json`，`Content-Type: application/json; charset=utf-8`、`Cache-Control: no-store`、`Access-Control-Allow-Origin: *`、`Content-Length` 正确）：

```json
{"ok": false, "error": "<code>", "message": "<human readable>"}
```

| 场景 | 状态码 | `error` | 实测 |
|---|---|---|---|
| GET `/api/v1/health` | 200 | — | `{"ok":true,"service":"question-bank-site"}` |
| GET 未知 `/api/*`（含 `/api`、`/api/`、`/api/v1/questions/`） | 404 | `not_found` | JSON，符合契约 |
| POST/PUT/PATCH/DELETE `/api/*`（含裸 `/api`） | 405 | `method_not_allowed` | JSON，`Allow: GET, HEAD, OPTIONS`，`Cache-Control: no-store`（已修复） |
| POST/PUT/PATCH/DELETE 任意非 API 路径（如 `/index.html`、`/nope.html`、带查询串） | 405 | `method_not_allowed` | JSON，`Allow: GET, HEAD, OPTIONS`，`Cache-Control: no-store`（已修复） |
| HEAD `/api/*` | 200/404 | — | 按 GET 语义处理（已修复） |
| OPTIONS 任意路径 | 204 | — | 空体，`Allow: GET, HEAD, OPTIONS`，保留 CORS 头 `Allow-Methods: GET, OPTIONS`（已修复） |
| TRACE `/api/*` | 501 | — | 基类 HTML |
| 静态敏感路径（`server.py`、`README.md`、`/.git/*`、`/tests/*` 等） | 404 | — | 小写形式走 `send_error`，返回 HTML 404 |

### 建议契约（供测试锁定）

1. 任意路径（含 `/api`、`/api/`、`/api/v1/*`、静态路径及带查询串变体）的 POST/PUT/PATCH/DELETE 一律返回 405 JSON，并带 `Allow: GET, HEAD, OPTIONS` 与 `Cache-Control: no-store`（已修复）。
2. 所有 `/api/*` 未知路由返回 404 JSON `{"ok":false,"error":"not_found",...}`，含尾斜杠变体（当前已验证）。
3. `HEAD /api/*` 已按 GET 语义返回响应头（已修复）；OPTIONS 返回 204 空体并带 `Allow: GET, HEAD, OPTIONS` 及原有 CORS 头（已修复）。
4. 静态 404/403 可以是 HTML，但**敏感文件必须 404/403 且不可读出内容**（见 §5）。

## 3. 分页契约（`GET /api/v1/questions`）

响应字段：

```json
{"items": [...], "total": 5953, "page": 1, "page_size": 40, "has_more": true}
```

实测行为（以 5953 题为样本，纯函数 `filter_questions` 逻辑，`server.py:277-293`）：

| 输入 | 行为 | 实测结果 |
|---|---|---|
| `page=abc` / `page=2.7` / `page=1e3` / 超长数字 / 缺省 | 解析失败回退 `page=1`（**静默回退**） | `page=1`，200 |
| `page=-3` / `page=0` | 夹紧到 `page=1` | `page=1`，200 |
| `page=2` | 正常 | 第 2 页 40 条 |
| `page=999999999999` | 不夹紧，大整数原样回显 | `items:[]`、`page:999999999999`、`has_more:false`，200 |
| `page_size=abc` / `page_size=40.5` / 空 | 回退 40 | `page_size=40` |
| `page_size=0` / `page_size=-5` | 夹紧到 1 | `page_size=1`，1 条 |
| `page_size=1000`（及 `101`） | 夹紧到上限 100 | `page_size=100`，100 条 |
| `page_size=100` | 保持 | 100 条 |
| 重复参数 `page=2&page=5` | 取第一个 | `page=2` |
| `page=%202%20` | `int()` 容忍空白 | `page=2` |
| 无结果（`subject=nonexistent_subject`） | `items:[]`，`total:0` | `has_more:false` |

### 建议契约与断言

- **推荐稳定为“非法值静默回退 + 夹紧”**（当前实现，前端容错最简单）：`page` 非正整数→1；`page_size` 非正→1、上限 100；永不 400/500。
- 若要改成显式 400：需统一错误体并同步测试；当前未实现，不建议在不改代码的情况下按 400 断言。
- `has_more == (page * page_size < total)`；`len(items) == min(page_size, max(0, total - (page-1)*page_size))`。
- 额外护栏建议：`page` 上限（如 1_000_000）或拒绝超大整数，防止回显离谱分页；当前无上限。

## 4. 路径穿越审查

- `/textbooks/<path>`：`resolve()` 后要求 `TEXTBOOK_ROOT.resolve() in target.parents` 且 `.pdf` 后缀（`server.py:234-247`）。实测 `..%2f`、`%2e%2e%2f`、`%252e`、`%5c`、`::$DATA` 组合均 404，**未见穿越**。
- `textbook-link`：同样 `resolve()` + parents + `is_file`（`server.py:221-223`），映射来自本地 JSON，安全。
- 普通静态路由依赖基类 `translate_path`：`/../server.py`、`/..%2f..%2fWindows%2fwin.ini`、`/C:%5cWindows...` 等实测 404/301，**未越出 ROOT**。
- 静态“敏感文件屏蔽” `is_blocked_static` 是**黑名单**且未做 Windows 归一化，可被绕过，见 §5 — 这不属于已越出 ROOT 的目录穿越，但同样泄露仓库内容。

## 5. 实测发现的 4 个问题（按严重度）

### P0：Windows 下静态屏蔽可被大小写 / NTFS 尾随点 / ADS 绕过
`is_blocked_static`（`server.py:191-197`）先 `unquote` 再做大小写敏感比较；Windows 文件系统大小写不敏感，且忽略尾随点/空格、支持 `::$DATA` 备用流。raw socket 实测：

| 请求 | 结果 |
|---|---|
| `GET /SERVER.PY`、`/server.PY` | **200 OK，返回 server.py 源码** |
| `GET /README.MD` | **200 OK，返回 README 内容** |
| `GET /.GIT/config`、`/.Git/config`、`/.GIT/HEAD` | **200 OK，泄露 .git 配置/HEAD** |
| `GET /server.py::$DATA`、`/server.py.`、`/server.py%20`、`/server.py%2e` | **200 OK，返回 server.py 源码** |
| `GET /README.md::$DATA` | **200 OK，Content-Type: application/octet-stream，返回 README** |

后端测试/前端修复建议（二选一，优先第 1 种）：
1. **白名单**：只允许 `/`、已知静态资源后缀（`.html/.js/.css/.json/.svg/.png/.jpg/.webp/.ico/.woff2` 等）且路径 resolve 后在 ROOT 内；一律拒绝含 `\`、`:`、``..``、尾随点、ADS 的路径。
2. 在现有黑名单前做归一化：`casefold()`、去掉尾随点和空格、检查 `:`（ADS 分隔符）、`os.path.normpath` 后再比较；同时禁止 `.git` 任意大小写、`server.py` 任意大小写；对静态路径统一 `unquote` 一次并拒绝仍含 `%` 的值。
> pytest 断言建议（跨平台可写，Windows 上必须绿）：对 `/server.py`、`/server.py.`、`/server.py::$DATA`、`/SERVER.PY`、`/.GIT/config` 全部断言 `status in (403, 404)` 且响应体不含 `from __future__` / `repositoryformatversion`。

### P1：裸 `/api` 的写方法返回 HTML 405
`do_POST` 判断 `self.path.startswith("/api/")`（带斜杠），`POST /api` 落到 `send_error(405)`。`POST /api?x=1` 同样。应改为 `path == "/api" or path.startswith("/api/")`（建议先 `urlparse(self.path).path`，避免 `/api?x=1` 前缀误判）。

### P1：`HEAD /api/*` 落入静态 404 HTML
基类 `do_HEAD` 调用 `send_head` → `translate_path`，未走 API 路由。应覆写 `do_HEAD`：对 `/api` 前缀返回 JSON 405（带 `Content-Length` 的等价体）或按 GET 语义；对未知 API 返回 404 JSON 头。

### P2：静态 404 被错误标记为可缓存 1 小时
- 实测 `GET /nope.html` 和 `GET /server.py` 的 404 响应带 `Cache-Control: public, max-age=3600`（由 `end_headers` 为所有非 `/api/`、非 `/textbooks/` 路径统一设置，`server.py:150-158`）。404 被浏览器/CDN 缓存会让新增文件或修复后的静态资源最多 1 小时不可见；建议 4xx/5xx 一律 `no-store`（或至少 `no-cache`），仅 2xx 静态资源用长缓存。
- 同理，`POST /api` 的 HTML 405 也带 `public, max-age=3600`；修正 §P1 路由后自然消失。
- `end_headers` 用 `self.path.startswith("/api/")` 判断：`GET /api?...` 仍能命中（因下发 404 JSON），但裸 `/api`、`/apiXX` 等前缀判断脆弱，建议统一用已解析的 `parsed.path`。
- （建议项，非阻断）`GET /questions.json` 直接公开约 5953 题源数据（含 answer/analysis），这是站点数据文件本身，是否需屏蔽取决于产品策略（前端会 fetch 它，故默认应公开）。

## 6. 测试断言建议（可直接粘贴到 pytest / unittest）

```python
import json, urllib.request, urllib.error

def get(url):
    try:
        with urllib.request.urlopen(url) as r:
            return r.status, r.headers, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.headers, e.read()

def assert_json_error(status, headers, body, expect_status, expect_error):
    assert status == expect_status
    assert headers.get_content_type() == "application/json"
    payload = json.loads(body.decode("utf-8"))
    assert payload["ok"] is False
    assert payload["error"] == expect_error
    assert isinstance(payload["message"], str) and payload["message"]

# 1) 未知 API 404 JSON
s, h, b = get(base + "/api/v1/nope")
assert_json_error(s, h, b, 404, "not_found")

# 2) 非 GET 的 /api/* 405 JSON（含裸 /api）
for method, path in [("POST", "/api/v1/questions"), ("PUT", "/api/v1/health"),
                     ("DELETE", "/api/v1/questions"), ("PATCH", "/api/v1/health"),
                     ("POST", "/api")]:
    req = urllib.request.Request(base + path, method=method,
                                 data=b"{}" if method in ("POST", "PUT", "PATCH") else None)
    ...  # 读取 HTTPError -> 405，Content-Type application/json，error == method_not_allowed

# 3) 分页：非法/越界值不 500，且字段自洽
for qs, exp_page, exp_size in [
    ("page=abc", 1, 40), ("page=0", 1, 40), ("page=-3", 1, 40), ("page=2", 2, 40),
    ("page_size=abc", 1, 40), ("page_size=0", 1, 1), ("page_size=-5", 1, 1),
    ("page_size=1000", 1, 100), ("page=2&page_size=10", 2, 10),
]:
    s, h, b = get(base + "/api/v1/questions?" + qs)
    assert s == 200
    d = json.loads(b)
    assert d["page"] == exp_page and d["page_size"] == exp_size
    assert len(d["items"]) == min(d["page_size"], max(0, d["total"] - (d["page"] - 1) * d["page_size"]))
    assert d["has_more"] is ((d["page"] - 1) * d["page_size"] + len(d["items"]) < d["total"])

# 4) 路径穿越（static & textbooks）
for path in ["/textbooks/../server.py", "/textbooks/..%2fserver.py",
             "/textbooks/%2e%2e%2fserver.py", "/textbooks/%252e%252e%252fserver.py",
             "/textbooks/..%5cserver.py"]:
    s, h, b = get(base + path)
    assert s in (403, 404)
    assert b"from __future__" not in b

# 5) 静态敏感文件（修完后应绿；当前在 Windows 上会失败，正好暴露 P0）
for path in ["/server.py", "/SERVER.PY", "/server.py.", "/server.py::$DATA",
             "/README.md", "/README.MD", "/.git/config", "/.GIT/config",
             "/tests/e2e_multi_select.py", "/_qa_deps/"]:
    s, h, b = get(base + path)
    assert s in (403, 404), path
    assert b"from __future__" not in b
    assert b"repositoryformatversion" not in b
```

> 注意：`urllib` 对含 `..` 和某些编码路径会自动规范化/重试，做穿越断言建议用 `socket`/裸 HTTP 或 `http.client` 直接发原始请求路径（本次实测即用 raw socket）。

## 7. 变更记录

- 2026-12-28：只读审查 `server.py`（与 HEAD 的 diff 已核对）与 `tests/e2e_multi_select.py`（E2E 为前端多选交互测试，未覆盖服务端错误/分页边界）；启动临时实例完成 70+ 实测探针；新建本文档。**未修改 `server.py`、`app.js`、测试或其它任何既有文件。**
- 实测命令要点：`$env:PORT=8977; python -B server.py` 后 raw socket 发请求；当前 `server.py` 读取 5953 题。
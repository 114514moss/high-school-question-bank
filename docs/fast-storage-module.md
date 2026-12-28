# 快速存储模块契约（收藏 / 错题）

本文记录 `tests/test_storage_contract.py` 在真实 Chrome 中验证的浏览器存储行为，不修改应用代码。运行方式：

```powershell
python tests/test_storage_contract.py
```

## 存储键与数据格式

| 功能 | localStorage 键 | 值格式 | 说明 |
| --- | --- | --- | --- |
| 收藏题目 | `qbank_favorites_v1` | JSON 字符串数组，如 `["math-s1-001"]` | 由 `loadFavoriteIds()` 读取，`toggleFav()` 经 `writeStorage()` 写入 |
| 错题记录 | `qbank_wrong_ids_v1` | JSON 字符串数组，如 `["math-s1-001"]` | 答题后自动增删：错误加入、正确移除；未提交或未答时不写入 |

两个键在首次加载时均为空，读到 `null` 或坏数据时回退为空集合，不抛出异常；页面正常渲染并可通过“收藏题目 / 我的错题”视图查看。

## 正常读取、写入与跨刷新持久化

1. 点击题卡上的 `[data-favorite="<id>"]` 按钮：当前页立即切换 ☆/★，并写入 `qbank_favorites_v1`；有收藏时导航栏显示数量，取消收藏后写回 `[]`。刷新页面后收藏状态与数量保持，进入“收藏题目”视图只展示已收藏题目。
2. 在题库总览打开一道单选/多选/填空题并提交错误答案：反馈显示正确答案，`qbank_wrong_ids_v1` 包含该题 id，“我的错题”计数 +1；刷新后仍保持，错题视图可看到该题。之后答对同一道题会从存储中移除该 id。
3. 以上断言均通过应用自身的 UI 操作完成后读取 `localStorage` 与页面状态，不依赖直接调用内部函数。

## 坏 JSON 与非数组边界

- `qbank_favorites_v1` / `qbank_wrong_ids_v1` 为无法解析的字符串（例如 `{not valid json`、`[{broken json`）时：启动不崩溃，内存集合为空，计数为 0，对应视图显示空状态；下一次合法操作会写入可解析的 JSON 并恢复持久化。
- 值为非数组（如 `{"a": 1}`、`{"not": "array"}`）时按空集合处理。
- 数组中混入非字符串或非法 id（如 `[1, null, {}, "math-s1-001"]`）时，仅保留当前可用的字符串题目 id，渲染与计数不异常。

## 写入失败：QuotaExceeded 与隐私模式

`readStorage` / `writeStorage` 对 `localStorage` 访问整体 try/catch。已验证两类失败：

1. **配额/写入异常**：拦截 `Storage.prototype.setItem` 抛出 `QuotaExceededError`。收藏仍在当前页生效并显示“当前浏览器无法保存，仅本页有效”；错题提交反馈追加“当前浏览器无法保存，错题记录仅本页有效。”，内存计数更新但存储为空。页面无未捕获异常。
2. **隐私模式/源站存储被禁止**：启动时让 `window.localStorage` 的每次访问都抛出 `SecurityError`（在页面脚本执行前覆盖）。应用仍以空集合启动，收藏与答题均可在当前页完成并得到上述降级提示，不抛出未捕获异常。由于存储不可用，这两种失败场景下刷新后的持久化预期为不保留，不应当作缺陷。

## 失败边界与测试约定

- 测试通过真实 `server.py` 临时端口 + 本机 Chrome（Playwright，位于 `_qa_deps`）运行，并对 GitHub 请求使用本地题库快照响应、其余外部请求直接 abort，避免外网依赖。
- 缺少 Playwright 或本地 Chrome/Edge 时输出 SKIP 且退出码 0（与 `tests/e2e_multi_select.py` 同一约定）；只要浏览器可运行，用例失败即非零退出，不将功能缺失静默跳过。
- 独立排查发现：本次开始时 `data-favorite` 点击监听曾缺失（按钮存在但点击不改变状态）；并发代理在 `app.js` 中补上后，全部 10 项存储契约用例通过。该监听现位于 `app.js:237-244` 附近。

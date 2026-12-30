# 知题 · 高中题库网站原型

这是一个可直接运行的高中题库网站原型，包含登录窗口、题目浏览、答案解析，以及“先按学科、再按二级分类”的题库导航：先选择数学/物理/化学等学科，再按高一/高二/高三学习进度或题型分类。点击题目后进入全屏答题模式，作答前隐藏参考答案，提交后反馈对错并展示答案解析。还支持学科筛选、关键词搜索、难度排序、收藏，以及可配置远程 API / GitHub Raw JSON 数据源。

## 启动方式

要求 Python 3.9+：

```bash
cd high-school-question-bank
python server.py
```

浏览器打开：`http://127.0.0.1:8000`

本地 API：

```text
GET /api/v1/health
GET /api/v1/questions
GET /api/v1/questions?subject=math&grade=senior-1
GET /api/v1/questions?type=single_choice&keyword=函数
```

页面默认接入 [xiaoyang111222/cn-math-taxonomy](https://github.com/xiaoyang111222/cn-math-taxonomy) 的九科 Raw JSON（[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)，仅限非商业用途并须保留署名）。页面先显示 12 道样例题，再并行加载九科；Raw 不可用时尝试同站快照，仍不可用则保留样例。可在“配置数据源”切换自建 API 或其他 Raw JSON。演示登录不提供账号同步。

兼容返回格式：数组、`{"items": [...]}`、`{"questions": [...]}` 或 `{"data": [...]}`。远程字段支持 `stem/question/text/title`、`analysis/explanation/solution`、`knowledge_points/knowledgePoints/tags` 等常见命名。

默认题源按 `topicId` 和各科教材册次映射至高一、高二、高三；小学、初中及无法确认学段的题目不进入高中题库。学习进度分组不代表各校的统一教学安排。自定义源应提供 `grade: senior-1/senior-2/senior-3` 或等价的高中年级值。

## 使用体验与浏览器存储

### 界面风格

默认主题为学院报纸风“极繁主义视觉 × 极简主义操作”：奶油纸面网格、墨色侧栏、朱砂主行动色、硬阴影卡片与描边水印字，全部由独立的 [redesign.css](redesign.css) 以纯 CSS 覆盖层实现，加载于 styles.css、experience.css 之后。它不改变任何 DOM 结构、交互逻辑或存储键；删除 index.html 中对 redesign.css 的引用即可回退默认浅色主题。本地 server.py 的静态白名单已包含该文件，Cloudflare 静态部署直接随仓库发布。

- 先选学科，再在同一学科内切换学习进度或题型；搜索、难度、排序、收藏、错题和清空筛选联动。筛选变化时回到第 1 页，每页 40 道；题库并行加载时显示骨架，远程失败回退本地样例。
- 进入答题模式时隐藏参考答案与解析。点击“直接看答案”可以主动核对而不提交；直接查看不会自动判分或记入错题。“收起答案”再次隐藏。提交客观题后才反馈对错并记录错题，主观题提供自评入口。选项支持键盘 Enter / 空格。
- 收藏和错题仅保存在当前浏览器的 localStorage（qbank_favorites_v1、qbank_wrong_ids_v1），刷新仍保留；难度偏好保存在 qbank_difficulty_v1。无痕/禁存储或配额不足时降级为本次页面会话，并给出提示。不会跨设备同步。
- Ctrl/Cmd+K 聚焦搜索，Esc 关闭当前弹窗；窄屏使用左上菜单打开导航抽屉。登录、注册与 GitHub 登录是原型演示，不是正式账号系统；账号和密钥不会云同步。
- “配置数据源”只接受有效 http(s) 地址（且不含内嵌账号密码）。自定义 API 返回 total/has_more 时按每页 100 道自动翻页合并，读到完整题库后再筛选，切换学科不重复请求；普通静态 JSON 只请求一次。分页断流、空页、超过 100 页或题量不完整时保留本地样例。API 密钥如有需要仅保存在本机浏览器，不要在公共机器输入。默认公开题源无需密钥。

### 静态部署与本地运行

本地 python server.py 启动 Python 标准库服务，静态页面和 /api/v1/... 可使用同一端口。Cloudflare Workers 上的静态原型只交付前端页面与题库快照；不包含 Python API、本机教材 PDF 或自定义后端代理。远程数据直连由浏览器发起，端点的跨域（CORS）和认证需要自建方支持。

### 题目配图

远程题目中的内嵌 SVG 按绘图元素与属性白名单净化后显示，拒绝脚本、事件属性和外链引用。随站快照中的外部题图路径在当前部署中不包含图片资源，加载失败只省略该题配图，不影响题干、作答或解析。

## 当前数据


`questions.json` 是用于演示的本地样例数据，覆盖数学、物理、化学、生物、语文、英语、历史、地理、政治，包含高一、高二、高三，以及选择题、填空题、计算题、解答题、阅读理解、完形填空、材料题、写作题。

正式接入第三方数据时，建议保留每道题的 `source`、`source_url`、`license` 和 `review_status` 字段。

## 教材原著链接

打开题目并提交答案（或主动查看答案）后，解析区域优先提供已核实的人教社官方在线阅读链接（当前已接入数学 A 版必修第一册、物理必修第一册和思想政治必修 1—3）；其他册次提供[人教社官方电子教材目录](https://jc.pep.com.cn/)入口，请在官网选择高中、学科和册次。当前没有下载教材正文，官方在线阅读链接不代表授权复制或再发布。若项目同级的 `人教版高中教材` 目录包含对应的合法 PDF，解析区域还会显示本地教材链接；缺少文件时不会显示失效的本地链接。

教材册次映射文件为 `textbook_links.json`，官方在线阅读映射为 `textbook_official_links.json`（仅保存已核实地址），当前覆盖数学、物理、化学、生物、语文、英语、历史、地理、政治。合法本地 PDF 由本地 `server.py` 的 `/textbooks/...pdf` 路由提供，浏览器会以内嵌 PDF 方式打开。

对应接口：

```text
GET /api/v1/textbook-link?subject=math&grade=senior-3
```

如需调整可选的本地教材映射，可修改 `textbook_links.json`，并确保对应 PDF 文件存在于同级教材目录。本地链接定位到对应教材 PDF 文件，不含页码；题目知识点仍显示在解析下方。官方在线阅读映射与本地映射独立，需分别核实来源与授权。

## 本地 API 与验证

/api/v1/questions 合并 12 道本地样例及九科快照，默认 page=1&page_size=40（范围 1–100）。响应包含 items,total,page,page_size,has_more；支持 subject,grade,type,keyword,difficulty 筛选。非法页码回退到第一页。未知 API 返回 JSON 404，任意路径的非 GET 方法（POST/PUT/PATCH/DELETE）统一返回 JSON 405（带 `Cache-Control: no-store` 与 `Allow: GET, HEAD, OPTIONS`），OPTIONS 返回 204 空体并带同样 `Allow` 头与 CORS 头，静态服务只公开页面运行必需的白名单文件。

```bash
python tests/test_local_api.py
python tests/test_storage_contract.py
python tests/test_experience.py
python test_textbook_links.py
PYTHONPATH=_qa_deps python test_site.py
PYTHONPATH=_qa_deps python tests/e2e_multi_select.py
python tests/test_verify_followup.py
PYTHONPATH=_qa_deps python tests/test_phase1_browser.py
PYTHONPATH=_qa_deps python tests/test_category_scope_browser.py
```

浏览器测试需要 Playwright 与 Chrome/Edge；_qa_deps 是本机测试依赖目录（不提交）。e2e_multi_select.py 在现有快照没有多选题时跳过 UI 交互部分，只验证判分函数；没有用伪造题目充数。

- test_local_api.py：本地 API 的合并题量、分页与筛选、关键字匹配、静态访问限制和 404/405 响应。
- test_storage_contract.py / test_experience.py：真实 Chrome 下的收藏与错题持久化、存储失败降级、答案显隐、难度筛选、重置及移动导航。
- test_verify_followup.py：真实 Chrome 下的高难题覆盖、SVG 安全净化、弹窗与抽屉键盘焦点、total/has_more 两种分页契约及自定义源失败回退。
- test_phase1.py：阶段一结构断言（搜索、复习排程、自评、备份）与 `sample_bank/` 样例题包校验。
- test_phase1_browser.py：真实 Chrome 下的全库搜索与恢复入口、错题→复习卡到期、答对后箱位推进、开放题自评与 JSON 备份往返。
- test_category_scope_browser.py：真实 Chrome 下的学科题型范围回归（仅展示非零题型、切学科自动回退、全部题型按学科计数及搜索/错题/收藏/重置的状态一致性）。
- e2e_multi_select.py：多选判分的纯前端断言；真实 UI 多选交互在无多选数据时跳过，待有合规样例后再补测。

## 第一阶段新能力（已实现）

> 路线与阶段退出条件见 [docs/roadmap.md](docs/roadmap.md)，本阶段验收记录见 [docs/phase1-plan.md](docs/phase1-plan.md)。

> 本阶段以“先想一步，学会为止”为目标，先把一个学习闭环做对。以下为已经在仓库中实现并经自动化/真实 Chrome 验证的能力；产品效果仍需真实学生使用验证。

- 全库搜索：同时匹配题干、选项、解析、知识点与主题；多词需全部命中（AND），全角/半角与多余空格归一；命中选项时卡片显示命中提示；零结果提供“在全库搜索”与“清除关键词”恢复入口。
- 本地复习排程（`qbank_review_v2`）：答错 → 约 20 小时后到期；答对 → 箱号加一，依次按 3 / 7 / 14 天安排下次复习（最高箱为 14 天）。到期题从“今日复习”进入，单次最多 20 题。判分函数返回“未判定”时不会自动排程，由下方的自评动作决定。
- 开放作答的自我核对：参考答案为“见解析”或缺少可自动判定答案的题，提交后可点“仍不会，记入错题”或“已做对”；分别记错并安排约 20 小时后复习，或移出错题并安排下次复习。不会伪造自动评分。参考答案为具体文本的填空题仍按答案核对，不显示自评按钮。
- 学习数据备份：侧栏“导出学习档案 / 导入备份”，JSON（version 1，format 为 zhiti-qbank-backup）含错题、收藏、复习卡与难度偏好，不含 API Key；导入前先校验再整体写入，纯本地，无上传。
- 自编样例题包：`sample_bank/` 下按学科提供 42 道自编样例（数学、物理、化学各 10 道单选，英语阅读 6 道，语文材料题 6 道）。样例作为独立 JSON 交付与校验，尚未并入默认题源或界面题型计数；要试用可在“配置数据源”填入返回这些 JSON 的地址（跨域需由托管方允许）。题干表述与答案仅用于开发演示，未经教研审定。
- 透明标注：由 `topicId` 教材册序区间推断的年级在卡片与详情显示“（推断）”；该推断不是学校统一教学进度。

## 后续可扩展


- 接入正式账号系统和 OAuth
- 使用 PostgreSQL / SQLite 替代 JSON 文件
- 增加教师导入、审核和下架流程
- 使用 GitHub Actions 定时同步开放题库

## 数据字段与质量说明

### 当前数据概览

- 静态前端：12 道 questions.json 样例题 + 九科随站快照共 5941 道，合并去重后 5953 道；默认仅显示高中范围。快照来源、年级映射限制见下文。
- 数据文件：questions.json
- 根结构：JSON 数组，共 12 道题；每条记录使用稳定的 `id`。
- 年级分布：高一（`senior-1`）7 道、高二（`senior-2`）2 道、高三（`senior-3`）3 道。
- 学科枚举：`math`、`physics`、`chemistry`、`biology`、`chinese`、`english`、`history`、`geography`、`politics`，与页面筛选器保持一致。
- 难度枚举：`easy`/`medium`/`hard`，中文展示字段分别为“基础/中等/提高”。

## 记录字段约定

必填字段：

```text
id, subject, grade, type, difficulty, difficultyLabel,
title, answer, analysis, knowledgePoints, source
```

选择题（`single_choice`、`multiple_choice`）应额外提供 `options` 数组，选项文本建议带有 `A.`、`B.` 等前缀；非选择题可省略该字段。`knowledgePoints` 始终使用字符串数组，便于搜索和标签展示。

## 题型枚举

当前数据使用：

- `single_choice`：单选题
- `fill_blank`：填空题
- `calculation`：计算题
- `material_analysis`：材料题
- `solution`：解答题
- `reading`：阅读理解
- `cloze`：完形填空
- `writing`：写作题

已修正 `history-s2-001`：题干为材料分析题且没有选项，类型从 `single_choice` 改为 `material_analysis`，避免题型与数据内容矛盾。

## 页面联动检查结论

页面现在采用两级分类：

1. **一级：学科**。页面先展示全部学科、数学、物理、化学、生物、语文、英语、历史、地理、政治卡片；选择学科后，题目列表和二级分类数量都会同步收窄。
2. **二级：学习进度 / 题型分类**。在当前学科范围内继续选择高一、高二、高三，或单选、多选、填空、计算、解答、阅读、完形、写作、材料、实验等题型。

学科下拉框与学科卡片保持同步。题目每页 40 道，显示当前范围，切换筛选或排序时回到第一页。
可自动判定的题答错后进入“我的错题”，重复答错不重复计数，答对后移出；记录保存在当前浏览器。填空可配置 `acceptedAnswers`（或 `accepted_answers`），支持分数与小数等价；开放题提交后由学生对照参考答案自评。

桌面端回归：安装 Playwright 和 Chrome 后运行 `python test_site.py`。默认题源测试使用仓库内九科快照，不依赖外网。

## 文案与质量检查

- 中文题干、解析和知识点使用完整句式，公式中的上下标、单位和标点已保持可读格式。
- 英语学科题目保留英文原题，中文解析用于说明语法依据，符合双语题库场景。
- 数据通过 JSON 解析校验，无重复 `id`；所有记录均含必填字段。
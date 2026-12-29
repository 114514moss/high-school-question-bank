const SUBJECTS = {
  math: '数学', physics: '物理', chemistry: '化学', biology: '生物', chinese: '语文', english: '英语', history: '历史', geography: '地理', politics: '政治'
};

const SUBJECT_CATEGORIES = [
  { id: 'all', title: '全部学科', code: 'ALL SUBJECTS' },
  { id: 'math', title: '数学', code: 'MATH' },
  { id: 'physics', title: '物理', code: 'PHYSICS' },
  { id: 'chemistry', title: '化学', code: 'CHEMISTRY' },
  { id: 'biology', title: '生物', code: 'BIOLOGY' },
  { id: 'chinese', title: '语文', code: 'CHINESE' },
  { id: 'english', title: '英语', code: 'ENGLISH' },
  { id: 'history', title: '历史', code: 'HISTORY' },
  { id: 'geography', title: '地理', code: 'GEOGRAPHY' },
  { id: 'politics', title: '政治', code: 'POLITICS' }
];

const TYPE_LABELS = {
  single_choice: '单选题', multiple_choice: '多选题', fill_blank: '填空题', calculation: '计算题', solution: '解答题', reading: '阅读理解', cloze: '完形填空', writing: '写作题', material_analysis: '材料题', experiment: '实验题'
};

const TEXTBOOK_LINKS = {
  math: {'senior-1':'数学/数学（A版）必修 第一册.pdf','senior-2':'数学/数学（A版）选择性必修 第一册.pdf','senior-3':'数学/数学（A版）选择性必修 第三册.pdf'},
  physics: {'senior-1':'物理/物理必修 第一册.pdf','senior-2':'物理/物理选择性必修 第一册.pdf','senior-3':'物理/物理选择性必修 第三册.pdf'},
  chemistry: {'senior-1':'化学/化学必修 第一册.pdf','senior-2':'化学/化学选择性必修1 化学反应原理.pdf','senior-3':'化学/化学选择性必修3 有机化学基础.pdf'},
  biology: {'senior-1':'生物学/生物学必修1 分子与细胞.pdf','senior-2':'生物学/生物学选择性必修1 稳态与调节.pdf','senior-3':'生物学/生物学选择性必修3 生物技术与工程.pdf'},
  chinese: {'senior-1':'语文/语文必修 上册.pdf','senior-2':'语文/语文选择性必修 上册.pdf','senior-3':'语文/语文选择性必修 下册.pdf'},
  english: {'senior-1':'英语/英语必修 第一册.pdf','senior-2':'英语/英语选择性必修 第一册.pdf','senior-3':'英语/英语选择性必修 第三册.pdf'},
  history: {'senior-1':'历史/历史必修 中外历史纲要（上）.pdf','senior-2':'历史/历史选择性必修1 国家制度与社会治理.pdf','senior-3':'历史/历史选择性必修3 文化交流与传播.pdf'},
  geography: {'senior-1':'地理/地理必修 第一册.pdf','senior-2':'地理/地理选择性必修1 自然地理基础.pdf','senior-3':'地理/地理选择性必修3 资源、环境与国家安全.pdf'},
  politics: {'senior-1':'思想政治/思想政治必修1 中国特色社会主义.pdf','senior-2':'思想政治/思想政治必修4 哲学与文化.pdf','senior-3':'思想政治/思想政治选择性必修3 逻辑与思维.pdf'}
};

// 仅收录已核实的人教社在线阅读地址；未收录的册次仍跳转官方目录，避免猜测链接。
const OFFICIAL_TEXTBOOK_LINKS = {
  math: {
    "senior-1": { title: "数学（A版）必修第一册", url: "https://book.pep.com.cn/1421001121191/" }
  },
  physics: {
    "senior-1": { title: "物理必修第一册", url: "https://book.pep.com.cn/1441001121191/mobile/index.html#1" }
  },
  politics: {
    "senior-1": { title: "思想政治必修1 中国特色社会主义", url: "https://book.pep.com.cn/1433001111201/" },
    "senior-2": { title: "思想政治必修2 经济与社会", url: "https://book.pep.com.cn/1433001112211/" },
    "senior-3": { title: "思想政治必修3 政治与法治", url: "https://book.pep.com.cn/1433001113191/" }
  }
};

const PROGRESS_CATEGORIES = [
  { id: 'senior-1', title: '高一', code: 'SENIOR 1', desc: '基础学科与必修上册', subjects: ['math','physics','chemistry','biology','chinese','english','history','geography','politics'] },
  { id: 'senior-2', title: '高二', code: 'SENIOR 2', desc: '学科进阶与专题训练', subjects: ['math','physics','chemistry','biology','chinese','english','history','geography','politics'] },
  { id: 'senior-3', title: '高三', code: 'SENIOR 3', desc: '综合复习与高考真题', subjects: ['math','physics','chemistry','biology','chinese','english','history','geography','politics'] }
];

const TYPE_CATEGORIES = [
  { id: 'single_choice', title: '单选题', code: 'SINGLE CHOICE', desc: '从多个选项中选择一个正确答案' },
  { id: 'multiple_choice', title: '多选题', code: 'MULTIPLE CHOICE', desc: '选择全部符合题意的选项' },
  { id: 'fill_blank', title: '填空题', code: 'FILL IN THE BLANK', desc: '填写关键结论、公式或数值' },
  { id: 'calculation', title: '计算题', code: 'CALCULATION', desc: '展示步骤并完成计算过程' },
  { id: 'solution', title: '解答题', code: 'SOLUTION', desc: '综合运用知识完成完整解答' },
  { id: 'reading', title: '阅读理解', code: 'READING', desc: '基于文章或材料进行分析作答' },
  { id: 'cloze', title: '完形填空', code: 'CLOZE', desc: '结合上下文选择最恰当的词语' },
  { id: 'writing', title: '写作题', code: 'WRITING', desc: '根据要求完成结构完整的写作' },
  { id: 'material_analysis', title: '材料题', code: 'MATERIAL ANALYSIS', desc: '基于材料提取信息并组织答案' },
  { id: 'experiment', title: '实验题', code: 'EXPERIMENT', desc: '分析实验过程、现象与结论' }
];

const PAGE_SIZE = 40;
let loadCheckTimers = [];
const WRONG_KEY = 'qbank_wrong_ids_v1';
function loadWrongIds() {
  try {
    const ids = JSON.parse(readStorage(WRONG_KEY) || '[]');
    return new Set(Array.isArray(ids) ? ids.filter(id => typeof id === 'string') : []);
  } catch { return new Set(); }
}
const FAVORITE_KEY = 'qbank_favorites_v1';
const DIFFICULTY_KEY = 'qbank_difficulty_v1';
function loadFavoriteIds() {
  try {
    const ids = JSON.parse(readStorage(FAVORITE_KEY) || '[]');
    return new Set(Array.isArray(ids) ? ids.filter(id => typeof id === 'string') : []);
  } catch { return new Set(); }
}
const REVIEW_KEY = 'qbank_review_v2';
// 复习间隔按箱号索引：box0（刚答错）20 小时，box1→3 天，box2→7 天，box3→14 天；box4 夹取末项 14 天。
const REVIEW_INTERVALS = [20 * 3600e3, 3 * 86400e3, 7 * 86400e3, 14 * 86400e3];
const REVIEW_MAX_BOX = 4;
// 读取复习卡片：localStorage 存 JSON 数组 [{id, box, dueAt, lastResult}]，过滤非法项后返回 Map<id, card>。
function loadReviewCards() {
  const cards = new Map();
  try {
    const raw = JSON.parse(readStorage(REVIEW_KEY) || '[]');
    if (!Array.isArray(raw)) return cards;
    for (const item of raw) {
      if (!item || typeof item !== 'object') continue;
      const id = typeof item.id === 'string' ? item.id.trim() : '';
      const box = Number(item.box);
      if (!id || !Number.isInteger(box) || box < 0 || box > REVIEW_MAX_BOX) continue;
      const dueMs = typeof item.dueAt === 'string' ? Date.parse(item.dueAt) : NaN;
      if (!Number.isFinite(dueMs)) continue;
      const lastResult = item.lastResult === true ? true : item.lastResult === false ? false : null;
      cards.set(id, { id, box, dueAt: new Date(dueMs).toISOString(), lastResult });
    }
  } catch (_) { return new Map(); }
  return cards;
}
function saveReviewCards(cards) {
  const list = cards instanceof Map ? [...cards.values()] : [];
  return writeStorage(REVIEW_KEY, JSON.stringify(list));
}
// 答对升一箱（上限 box4），答错回 box0；dueAt 写 ISO 字符串。correct 为 null/undefined（自评未判分）时不改动。
function scheduleReview(id, correct) {
  if (!id || correct === null || correct === undefined) return null;
  const cards = loadReviewCards();
  const previous = cards.get(id);
  const box = correct ? Math.min((previous ? previous.box : 0) + 1, REVIEW_MAX_BOX) : 0;
  const dueAt = new Date(Date.now() + REVIEW_INTERVALS[Math.min(box, REVIEW_INTERVALS.length - 1)]).toISOString();
  const card = { id, box, dueAt, lastResult: Boolean(correct) };
  cards.set(id, card);
  saveReviewCards(cards);
  return card;
}
// 到期复习：只取 dueAt 已过期的卡片，最多 20 题。
function getDueReviewIds(limit = 20) {
  const now = Date.now();
  return [...loadReviewCards().values()]
    .filter(card => Date.parse(card.dueAt) <= now)
    .sort((a, b) => Date.parse(a.dueAt) - Date.parse(b.dueAt))
    .slice(0, Math.max(1, limit))
    .map(card => card.id)
    .filter(id => state.questions.some(question => question.id === id));
}
function startReviewSession() {
  const dueIds = getDueReviewIds();
  if (!dueIds.length) { showToast('今天没有到期的复习题'); return; }
  state.reviewMode = true;
  state.wrongOnly = false;
  state.favoritesOnly = false;
  setSecondaryClassification('progress');
  state.selectedCategory = 'review-due';
  $$('.nav-item').forEach(nav => nav.classList.toggle('active', nav.dataset.view === 'library'));
  render();
}
function endReviewSession() {
  if (!state.reviewMode) return;
  state.reviewMode = false;
  state.selectedCategory = 'senior-1';
  render();
}

const quizState = { questionId: null, selectedAnswer: '', submitted: false, selfGraded: false };

const LOCAL_QUESTIONS = [
  { id:'math-s1-001', subject:'math', grade:'senior-1', type:'single_choice', difficulty:'easy', difficultyLabel:'基础', title:'集合的基本运算：下列选项中，正确表示集合交集的是', options:['A. A∪B','B. A∩B','C. A−B','D. A∈B'], answer:'B', analysis:'交集表示同时属于集合 A 和集合 B 的元素组成的集合，因此应选择 A∩B。', knowledgePoints:['集合的交集','集合符号'], source:'cn-math-taxonomy · 本地示例' },
  { id:'math-s1-002', subject:'math', grade:'senior-1', type:'fill_blank', difficulty:'easy', difficultyLabel:'基础', title:'函数 f(x)=2x+1 的定义域为 ______。', answer:'R（全体实数）', acceptedAnswers:["R","ℝ","全体实数","实数集","所有实数","(-∞,+∞)","(-∞,∞)"], analysis:'一次函数没有分母、根号等限制，x 可以取任意实数，因此定义域为 R。', knowledgePoints:['函数概念','定义域'], source:'开放题库格式示例' },
  { id:'physics-s1-001', subject:'physics', grade:'senior-1', type:'calculation', difficulty:'medium', difficultyLabel:'中等', title:'一物体由静止开始做匀加速直线运动，加速度为 2 m/s²，求 5 s 末的速度。', answer:'10 m/s', analysis:'由 v=v₀+at，代入 v₀=0、a=2 m/s²、t=5 s，得 v=10 m/s。', knowledgePoints:['匀变速直线运动','速度公式'], source:'Study-Bundle · 本地示例' },
  { id:'chem-s1-001', subject:'chemistry', grade:'senior-1', type:'single_choice', difficulty:'medium', difficultyLabel:'中等', title:'在标准状况下，22.4 L 氧气的物质的量为', options:['A. 0.5 mol','B. 1 mol','C. 2 mol','D. 22.4 mol'], answer:'B', analysis:'标准状况下气体摩尔体积约为 22.4 L/mol，所以 n=V/Vm=22.4/22.4=1 mol。', knowledgePoints:['物质的量','气体摩尔体积'], source:'cn-math-taxonomy · 本地示例' },
  { id:'biology-s1-001', subject:'biology', grade:'senior-1', type:'single_choice', difficulty:'easy', difficultyLabel:'基础', title:'细胞膜的主要成分是', options:['A. 蛋白质和脂质','B. 糖类和核酸','C. 水和无机盐','D. DNA 和 RNA'], answer:'A', analysis:'细胞膜主要由脂质和蛋白质组成，此外还含有少量糖类。', knowledgePoints:['细胞膜','生物膜系统'], source:'LiveK12Bench · 本地示例' },
  { id:'chinese-s1-001', subject:'chinese', grade:'senior-1', type:'reading', difficulty:'medium', difficultyLabel:'中等', title:'现代文阅读：结合上下文，概括作者在第二段中表达的主要观点。', answer:'围绕文本信息概括中心观点，表述完整、准确即可。', analysis:'先定位第二段的中心句，再结合前后文筛选重复出现的关键词，最后用完整句子概括。', knowledgePoints:['现代文阅读','概括中心观点'], source:'NCR 中文阅读理解 · 本地示例' },
  { id:'english-s1-001', subject:'english', grade:'senior-1', type:'cloze', difficulty:'medium', difficultyLabel:'中等', title:'Cloze test: The students decided to ______ the project before Friday.', options:['A. complete','B. completing','C. completed','D. completes'], answer:'A', analysis:'decide to do sth. 表示“决定做某事”，to 后接动词原形，因此选 complete。', knowledgePoints:['非谓语动词','固定搭配'], source:'Study-Bundle · 本地示例' },
  { id:'history-s2-001', subject:'history', grade:'senior-2', type:'material_analysis', difficulty:'medium', difficultyLabel:'中等', title:'材料题：分析工业革命对近代社会生产方式产生的主要影响。', answer:'生产机械化程度提高，社会分工更加细化，城市化进程加快。', analysis:'回答影响类材料题时，可以从生产力、生产关系、社会结构和城市发展等角度分层作答。', knowledgePoints:['工业革命','近代社会转型'], source:'C-Eval / GAOKAO-Bench · 本地示例' },
  { id:'geography-s2-001', subject:'geography', grade:'senior-2', type:'material_analysis', difficulty:'hard', difficultyLabel:'提高', title:'读图与材料分析：说明该区域发展特色农业的有利自然条件。', answer:'从气候、地形、土壤、水源等方面结合区域特征作答。', analysis:'区域地理综合题要做到“自然条件+区域证据”，不能只罗列概念。建议按气候、地形、土壤、水源逐点组织答案。', knowledgePoints:['农业区位因素','区域地理'], source:'C-Eval · 本地示例' },
  { id:'politics-s3-001', subject:'politics', grade:'senior-3', type:'solution', difficulty:'hard', difficultyLabel:'提高', title:'结合材料，运用经济与社会知识，说明创新对高质量发展的作用。', answer:'创新推动技术进步、产业升级和效率提升，形成新动能，促进经济结构优化与高质量发展。', analysis:'先判断设问对应的知识模块，再围绕“创新—生产力—产业—发展质量”的逻辑链条作答，并结合材料落点。', knowledgePoints:['创新发展','高质量发展'], source:'GAOKAO-Bench · 本地示例' },
  { id:'math-s3-001', subject:'math', grade:'senior-3', type:'solution', difficulty:'hard', difficultyLabel:'提高', title:'导数综合：已知函数 f(x)=x³−3x，讨论其单调区间与极值。', answer:'f′(x)=3x²−3=3(x−1)(x+1)，在 (-∞,-1) 与 (1,+∞) 上递增，在 (-1,1) 上递减；极大值为 2，极小值为 -2。', analysis:'先求导并令 f′(x)=0，得到临界点 -1、1；再制作符号表判断单调性，最后代回原函数求极值。', knowledgePoints:['导数','函数单调性','极值'], source:'GAOKAO-Bench · 本地示例' },
  { id:'english-s3-001', subject:'english', grade:'senior-3', type:'writing', difficulty:'hard', difficultyLabel:'提高', title:'Writing: Write an application letter to join the school volunteer program.', answer:'一封结构完整、内容连贯、语言准确的英文申请信。', analysis:'应用文写作应包含称呼、申请目的、个人优势、可承担的工作和结尾署名；注意时态、语气和段落衔接。', knowledgePoints:['应用文写作','书信格式'], source:'GAOKAO-Bench · 本地示例' }
];

const readStorage = (key) => { try { return localStorage.getItem(key) || ''; } catch (_) { return ''; } };
const writeStorage = (key, value) => { try { localStorage.setItem(key, value); return true; } catch (_) { return false; } };

// 两级分类状态：primarySubject 负责一级学科，secondaryClassification 负责进度/题型二级分类。
// 保留 classification/subject 字段，兼容现有筛选、收藏和错题逻辑。
const GITHUB_QUESTION_BASE = 'https://raw.githubusercontent.com/xiaoyang111222/cn-math-taxonomy/main/data/questions/';
const GITHUB_SUBJECTS = Object.keys(SUBJECTS);
// 搜索归一：小写、全角转半角，再把各类空白折叠为单个空格，保证全/半角与多余空格不影响命中。
function normalizeSearchText(value) {
  return String(value ?? '')
    .toLowerCase()
    .replace(/[\uFF01-\uFF5E]/g, ch => String.fromCharCode(ch.charCodeAt(0) - 0xFEE0))
    .replace(/\s+/g, ' ')
    .trim();
}
// 全库搜索文本：题干 + 选项 + 解析 + 知识点 + 来源 + 主题，全部参与匹配。
function buildSearchableText(question) {
  return normalizeSearchText([
    question.title,
    ...(question.options || []),
    question.analysis,
    ...(question.knowledgePoints || []),
    question.topic,
    question.source
  ].join(' '));
}
const DIFFICULTY_RANK = { easy: 1, medium: 2, hard: 3 };
const remoteSubjectCache = new Map();
const remoteInflight = new Map();
const state = {
  page: 1, pageFilter: '', reviewMode: false, wrongIds: loadWrongIds(),
  difficulty: ['easy', 'medium', 'hard'].includes(readStorage(DIFFICULTY_KEY)) ? readStorage(DIFFICULTY_KEY) : 'all',
  classification: 'progress', secondaryClassification: 'progress', selectedCategory: 'senior-1', subject: 'all', primarySubject: 'all', search: '', sort: 'recommended', questions: LOCAL_QUESTIONS, favorites: loadFavoriteIds(), wrongOnly: false, favoritesOnly: false, apiBase: readStorage('qbank_api_base') || GITHUB_QUESTION_BASE, apiKey: readStorage('qbank_api_key'), remoteLoading: false };

function setPrimarySubject(subject) {
  state.primarySubject = subject || 'all';
  state.subject = state.primarySubject;
}

function setSecondaryClassification(classification) {
  state.secondaryClassification = classification;
  state.classification = classification;
}

function currentSubject() { return state.primarySubject || state.subject || 'all'; }
function currentClassification() { return state.secondaryClassification || state.classification || 'progress'; }
function getSelectedSubjectLabel() { return currentSubject() === 'all' ? '全部学科' : (SUBJECTS[currentSubject()] || currentSubject()); }

const $ = (selector) => document.querySelector(selector);
const $$ = (selector) => [...document.querySelectorAll(selector)];
const escapeHtml = (value) => String(value ?? '').replace(/[&<>'"]/g, (char) => ({'&':'&amp;','<':'&lt;','>':'&gt;',"'":'&#39;','"':'&quot;'}[char]));

let favoritePersistFailed = false;
function syncFavoriteCount() {
  const navItem = $$('.nav-item').find(item => item.dataset.view === 'favorites');
  let badge = navItem ? navItem.querySelector('.nav-count') : null;
  if (!badge && navItem) {
    badge = document.createElement('span');
    badge.className = 'nav-count';
    navItem.appendChild(badge);
  }
  if (badge) badge.textContent = state.favorites.size;
}
function toggleFav(id) {
  if (!id) return false;
  const favored = !state.favorites.has(id);
  if (favored) state.favorites.add(id);
  else state.favorites.delete(id);
  favoritePersistFailed = !writeStorage(FAVORITE_KEY, JSON.stringify([...state.favorites]));
  syncFavoriteCount();
  return favored;
}

function getDifficultyClass(question) { return question.difficulty === 'hard' ? 'hard' : question.difficulty === 'medium' ? 'medium' : 'easy'; }
function textbookHref(question) {
  const relative = TEXTBOOK_LINKS[question.subject]?.[question.grade];
  if (!relative) return '';
  return `./textbooks/${relative.split('/').map(encodeURIComponent).join('/')}`;
}
function textbookLabel(question) {
  const relative = TEXTBOOK_LINKS[question.subject]?.[question.grade];
  return relative ? relative.split('/').pop().replace(/\.pdf$/i, '') : '';
}
function officialTextbook(question) {
  return OFFICIAL_TEXTBOOK_LINKS[question.subject]?.[question.grade] || null;
}
function getCategoryList() { return currentClassification() === 'progress' ? PROGRESS_CATEGORIES : TYPE_CATEGORIES; }
function getVisibleQuestions() {
  const dueReviewIds = new Set(state.reviewMode ? getDueReviewIds() : []);
  let list = state.questions.filter((question) => {
    const classification = currentClassification();
    const categoryMatch = state.reviewMode || state.selectedCategory === 'all-category' ? true : classification === 'progress' ? question.grade === state.selectedCategory : classification === 'type' ? question.type === state.selectedCategory : true;
    const subjectMatch = currentSubject() === 'all' || question.subject === currentSubject();
    const query = normalizeSearchText(state.search);
    const terms = query ? query.split(' ').filter(Boolean) : [];
    const haystack = terms.length ? buildSearchableText(question) : '';
    const searchMatch = !terms.length || terms.every(term => haystack.includes(term));
    const reviewMatch = !state.reviewMode || dueReviewIds.has(question.id);
    const wrongMatch = !state.wrongOnly || state.wrongIds.has(question.id);
    const favoriteMatch = !state.favoritesOnly || state.favorites.has(question.id);
    const difficultyMatch = state.difficulty === 'all' || question.difficulty === state.difficulty;
    return categoryMatch && subjectMatch && searchMatch && wrongMatch && favoriteMatch && difficultyMatch && reviewMatch;
  });
  if (state.sort === 'difficulty-asc') list = list.sort((a,b) => ({easy:1,medium:2,hard:3}[a.difficulty] - {easy:1,medium:2,hard:3}[b.difficulty]));
  if (state.sort === 'difficulty-desc') list = list.sort((a,b) => ({easy:1,medium:2,hard:3}[b.difficulty] - {easy:1,medium:2,hard:3}[a.difficulty]));
  return list;
}

function renderSubjects() {
  const subjectGrid = $('#subjectGrid');
  if (!subjectGrid) return;
  subjectGrid.innerHTML = SUBJECT_CATEGORIES.map((subject) => {
    const count = subject.id === 'all'
      ? state.questions.length
      : state.questions.filter(question => question.subject === subject.id).length;
    return `<button class="subject-card ${currentSubject() === subject.id ? 'selected' : ''}" data-subject-card="${subject.id}"><div class="subject-card-top"><span class="subject-title">${escapeHtml(subject.title)}</span><span class="subject-code">${escapeHtml(subject.code)}</span></div><div class="subject-count">${count} 道题目</div></button>`;
  }).join('');
  $$('.subject-card').forEach((button) => button.addEventListener('click', () => {
    setPrimarySubject(button.dataset.subjectCard);
    if (currentSubject() !== 'all') tryLoadRemote(currentSubject());
    const subjectFilter = $('#subjectFilter');
    if (subjectFilter) subjectFilter.value = currentSubject();
    render();
  }));
  const subjectResultCount = $('#subjectResultCount');
  if (subjectResultCount) subjectResultCount.textContent = state.questions.filter(question => currentSubject() === 'all' || question.subject === currentSubject()).length;
}

function getTypeCategoryCounts(subject = currentSubject()) {
  const counts = new Map();
  for (const question of state.questions) {
    if (subject !== 'all' && question.subject !== subject) continue;
    counts.set(question.type, (counts.get(question.type) || 0) + 1);
  }
  return counts;
}

// 题型属于当前学科范围：若所选题型在本学科没有题目，回退到第一个可用题型，避免列表空白。
function normalizeCategorySelection() {
  if (currentClassification() !== 'type' || state.selectedCategory === 'all-category') return;
  const counts = getTypeCategoryCounts();
  if (counts.get(state.selectedCategory)) return;
  const fallback = TYPE_CATEGORIES.find(category => counts.get(category.id));
  state.selectedCategory = fallback ? fallback.id : 'all-category';
}

function renderCategories() {
  const classification = currentClassification();
  const subject = currentSubject();
  const scopedQuestions = subject === 'all' ? state.questions : state.questions.filter(q => q.subject === subject);
  const typeCounts = getTypeCategoryCounts(subject);
  // 题型卡片只展示当前学科实际拥有的题型：数学下不再出现写作、完形、阅读理解等零计数卡片。
  const categories = classification === 'type'
    ? [{ id: 'all-category', title: '全部题型', code: 'ALL TYPES', desc: '查看本学科的全部题型', count: scopedQuestions.length }, ...TYPE_CATEGORIES.filter(category => (typeCounts.get(category.id) || 0) > 0).map(category => ({ ...category, count: typeCounts.get(category.id) }))]
    : getCategoryList().map(category => ({ ...category, count: scopedQuestions.filter(q => classification === 'progress' ? q.grade === category.id : q.type === category.id).length }));
  $('#categoryGrid').classList.toggle('hidden', classification === 'favorites' || state.wrongOnly);
  $('#categoryGrid').innerHTML = categories.map((category) => {
    return `<button class="category-card ${state.selectedCategory === category.id ? 'selected' : ''}" data-category="${category.id}"><div class="category-top"><span class="category-title">${category.title}</span><span class="category-code">${category.code}</span></div><div class="category-desc">${category.desc}</div><div class="category-count">${category.count} 道题目</div></button>`;
  }).join('');
  $$('.category-card').forEach((button) => button.addEventListener('click', () => { state.selectedCategory = button.dataset.category; render(); }));
}

function renderQuestions() {
  // A completed render supersedes any pending skeleton / slow-network timers.
  if (typeof loadCheckTimers !== 'undefined') {
    for (const timer of loadCheckTimers) clearTimeout(timer);
    loadCheckTimers = [];
  }
  const list = getVisibleQuestions();
  syncFavoriteCount();
  const filter = JSON.stringify([currentSubject(), currentClassification(), state.selectedCategory, state.search, state.sort, state.apiBase, state.difficulty, [...state.favorites], [...state.wrongIds]]);
  if (filter !== state.pageFilter) {
    state.pageFilter = filter;
    state.page = 1;
  }
  const pages = Math.ceil(list.length / PAGE_SIZE);
  state.page = Math.min(state.page, pages || 1);
  const start = (state.page - 1) * PAGE_SIZE;
  const visibleList = list.slice(start, start + PAGE_SIZE);
  const terms = normalizeSearchText(state.search).split(' ').filter(Boolean);
  const searchHint = terms.length ? `<div class="search-hit-hint">命中关键词：${terms.map(term => `<mark>${escapeHtml(term)}</mark>`).join('、')}</div>` : '';
  $('#pageRange').textContent = list.length ? `第 ${start + 1}–${start + visibleList.length} 题 / 共 ${list.length} 题` : '';
  $('#pagination').classList.toggle('hidden', pages <= 1);
  $('#pageInfo').textContent = `第 ${state.page} / ${pages} 页`;
  $('#prevPage').disabled = state.page <= 1;
  $('#nextPage').disabled = state.page >= pages;
  $('#wrongCount').textContent = state.questions.filter(q => state.wrongIds.has(q.id)).length;
  $('#resultCount').textContent = list.length;
  $('#emptyState').classList.toggle('hidden', list.length > 0);
  renderEmptyState(list, Boolean(terms.length));
  $('#questionList').classList.toggle('hidden', list.length === 0);
  $('#questionList').innerHTML = visibleList.map((question) => `<article class="question-card"><div><div class="question-meta"><span class="badge subject">${escapeHtml(SUBJECTS[question.subject] || question.subject)}</span><span class="badge type">${escapeHtml(TYPE_LABELS[question.type] || question.type)}</span><span class="badge ${getDifficultyClass(question)}">${escapeHtml(question.difficultyLabel || question.difficulty)}</span><span>${escapeHtml(String(question.grade || '').replace('senior-', '高'))}${question.gradeInferred ? '（推断）' : ''} · ${escapeHtml(question.source)}</span></div><h3 class="question-title">${escapeHtml(question.title)}</h3>${searchHint}<div class="question-tags">${(question.knowledgePoints || []).map(tag => `<span class="question-tag">${escapeHtml(tag)}</span>`).join('')}</div></div><div class="question-actions"><button type="button" class="favorite-button" data-favorite="${escapeHtml(question.id)}" title="${state.favorites.has(question.id) ? '取消收藏' : '收藏'}" aria-label="${state.favorites.has(question.id) ? '取消收藏' : '收藏'}题目" aria-pressed="${state.favorites.has(question.id)}">${state.favorites.has(question.id) ? '★' : '☆'}</button><button type="button" class="primary-button" data-question="${escapeHtml(question.id)}">查看解析</button></div></article>`).join('');
}

function changePage(delta) {
  state.page = Math.max(1, state.page + delta);
  renderQuestions();
  $('.questions-header').scrollIntoView({ block: 'start' });
}
$('#prevPage').addEventListener('click', () => changePage(-1));
$('#nextPage').addEventListener('click', () => changePage(1));

function render() {
  const classification = currentClassification();
  normalizeCategorySelection();
  const progress = classification === 'progress';
  const favoritesView = classification === 'favorites';
  const selectedSubject = getSelectedSubjectLabel();
  syncReviewButton();
  $('#reviewListBanner')?.classList.toggle('hidden', !state.reviewMode);
  if ($('#reviewListBannerText')) $('#reviewListBannerText').textContent = state.reviewMode ? `复习模式：回忆解题思路后再核对答案，共 ${getDueReviewIds().length} 题到期。` : '复习模式：回忆解题思路后再核对答案。';
  $('#sectionTitle').textContent = state.reviewMode ? '今日复习' : progress ? `第二步 · ${selectedSubject}学习进度` : favoritesView ? '收藏题目' : state.wrongOnly ? '我的错题' : `第二步 · ${selectedSubject}题型分类`;
  $('#sectionSubtitle').textContent = progress ? '选择年级，查看对应章节与练习题' : favoritesView ? '查看已收藏的练习与解析' : state.wrongOnly ? '集中复习曾经做错的题目' : '按题型查看不同形式的练习与解析';
  $('#breadcrumbCurrent').textContent = `${selectedSubject} / ${progress ? PROGRESS_CATEGORIES.find(c => c.id === state.selectedCategory)?.title || '学习进度' : favoritesView ? '收藏题目' : state.wrongOnly ? '我的错题' : (state.selectedCategory === 'all-category' ? '全部题型' : TYPE_CATEGORIES.find(c => c.id === state.selectedCategory)?.title) || '题型分类'}`;
  $$('.classification-tab').forEach(tab => tab.classList.toggle('active', tab.dataset.classification === classification));
  $$('.classification-tab').forEach(tab => tab.setAttribute('aria-selected', String(tab.classList.contains('active'))));
  renderSubjects(); renderCategories(); renderQuestions(); $('#totalStat').textContent = state.questions.length;
}

let lastModalFocus = null;
function focusableIn(container) {
  return [...container.querySelectorAll('button:not([disabled]), a[href], input:not([disabled]), textarea:not([disabled]), select:not([disabled]), [tabindex="0"]')].filter(el => el.offsetParent !== null);
}
function openModal(id) {
  if (!$$('.modal-backdrop').some(m => !m.classList.contains('hidden'))) lastModalFocus = document.activeElement;
  const modal = $(id);
  modal.classList.remove('hidden');
  document.body.classList.add('modal-open');
  modal.querySelector('input:not([type="hidden"]), textarea, [tabindex="0"], button')?.focus();
}
function closeModal(id) {
  $(id).classList.add('hidden');
  if (!$$('.modal-backdrop').some(m => !m.classList.contains('hidden'))) {
    document.body.classList.remove('modal-open');
    if (lastModalFocus?.isConnected) lastModalFocus.focus();
    lastModalFocus = null;
  }
}
function syncAnswerToggle() {
  const toggle = $('#answerToggleButton');
  const box = $('#quizAnswerBox');
  if (!toggle || !box) return;
  const hidden = box.classList.contains('hidden-answer');
  toggle.textContent = hidden ? '直接看答案' : '收起答案';
  toggle.setAttribute('aria-pressed', String(!hidden));
}
function toggleAnswerVisibility(forceShow = false) {
  const box = $('#quizAnswerBox');
  if (!box) return;
  const show = forceShow || box.classList.contains('hidden-answer');
  box.classList.toggle('hidden-answer', !show);
  $('#quizAnalysisBox')?.classList.toggle('hidden-answer', !show);
  syncAnswerToggle();
}
$('#answerToggleButton').addEventListener('click', () => toggleAnswerVisibility());
let sidebarWasOpen = false;
function setSidebarOpen(open) {
  const sidebar = $('#sidebarNav');
  const backdrop = $('#mobileNavBackdrop');
  const toggle = $('#mobileNavToggle');
  if (!sidebar || !toggle) return;
  const next = Boolean(open);
  const wasOpen = sidebarWasOpen;
  sidebar.classList.toggle('mobile-open', next);
  if (backdrop) backdrop.classList.toggle('hidden', !next);
  toggle.setAttribute('aria-expanded', String(next));
  toggle.setAttribute('aria-label', next ? '关闭导航菜单' : '打开导航菜单');
  document.body.classList.toggle('nav-open', next);
  const drawerOpen = next && window.matchMedia('(max-width: 680px)').matches;
  if (drawerOpen) { sidebar.setAttribute('role', 'dialog'); sidebar.setAttribute('aria-modal', 'true'); }
  else { sidebar.removeAttribute('role'); sidebar.removeAttribute('aria-modal'); }
  $('#mainContent').inert = drawerOpen;
  sidebarWasOpen = next;
  if (next) sidebar.querySelector('button')?.focus();
  else if (wasOpen && (sidebar.contains(document.activeElement) || document.activeElement === backdrop)) toggle.focus();
}
$('#mobileNavToggle').addEventListener('click', () => setSidebarOpen(!sidebarWasOpen));
$('#mobileNavBackdrop').addEventListener('click', () => setSidebarOpen(false));
$('#sidebarNav').addEventListener('click', () => { if (window.matchMedia('(max-width: 680px)').matches) setSidebarOpen(false); });
window.addEventListener('resize', () => { if (window.innerWidth > 680) setSidebarOpen(false); });
function closeAllModals() {
  $$('.modal-backdrop').forEach(backdrop => backdrop.classList.add('hidden'));
  document.body.classList.remove('modal-open');
  if (lastModalFocus?.isConnected) lastModalFocus.focus();
  lastModalFocus = null;
  syncAnswerToggle();
}
function normalizeAnswer(value) {
  return String(value ?? '').trim().replace(/^答案[:：]?\s*/i, '').replace(/[.。]$/, '').replace(/[（），−]/g, c => ({ '（':'(', '）':')', '，':',', '−':'-' }[c]));
}

function isChoiceQuestion(question) {
  return Array.isArray(question.options) && question.options.length > 0;
}

function isAnswerCorrect(question, answer) {
  if (!question.answer || question.answer === '见解析') return null;
  const normalize = value => isChoiceQuestion(question) ? normalizeAnswer(value).toUpperCase() : normalizeAnswer(value);
  const expected = normalize(question.answer);
  const actual = normalize(answer);
  if (!actual) return false;
  if (question.type === 'multiple_choice') return expected.split(/[，,\s]+/).sort().join('') === actual.split(/[，,\s]+/).sort().join('');
  if (isChoiceQuestion(question)) return expected === actual || expected.startsWith(actual + '.') || expected.startsWith(actual + '、');
  if (question.type !== 'fill_blank' && !question.acceptedAnswers?.length) return null;
  if (question.type === 'fill_blank' && /[,，;；]/.test(expected)) {
    const expectedValues = expected.split(/[,，;；\s]+/).filter(Boolean);
    const actualValues = actual.split(/[,，;；\s]+/).filter(Boolean);
    const equalValue = (lhs, rhs) => lhs === rhs || numericAnswerEqual(lhs, rhs);
    return expectedValues.length === actualValues.length && expectedValues.every(value => actualValues.some(candidate => equalValue(value, candidate))) && actualValues.every(value => expectedValues.some(candidate => equalValue(value, candidate)));
  }
  return [question.answer, ...(question.acceptedAnswers || [])].some(value => normalizeAnswer(value) === actual || numericAnswerEqual(normalizeAnswer(value), actual));
}
// 填空题只比较十进制数或最简分数，不使用 eval，避免把普通文字误判为算式。
function numericAnswerEqual(expected, actual) {
  const parse = value => {
    const text = String(value).replace(/\s+/g, '');
    if (/^[+-]?\d+(?:\.\d+)?$/.test(text)) return Number(text);
    const fraction = /^([+-]?\d+)\/(\d+)$/.exec(text);
    return fraction && Number(fraction[2]) !== 0 ? Number(fraction[1]) / Number(fraction[2]) : null;
  };
  const left = parse(expected), right = parse(actual);
  return left !== null && right !== null && Math.abs(left - right) < 1e-9;
}

function submitAnswer() {
  const question = state.questions.find(q => q.id === quizState.questionId);
  if (!question || quizState.submitted || !String(quizState.selectedAnswer || '').trim()) return;
  quizState.submitted = true;
  const correct = isAnswerCorrect(question, quizState.selectedAnswer);
  const feedback = $('#quizFeedback');
  if (correct === null) {
    feedback.textContent = '请对照参考答案和解析自行核对，本题不自动判分。';
    feedback.className = 'quiz-feedback review';
  } else {
    feedback.textContent = correct ? '回答正确！继续保持。' : `回答错误，正确答案是 ${question.answer}`;
    feedback.className = `quiz-feedback ${correct ? 'correct' : 'incorrect'}`;
    if (correct) state.wrongIds.delete(question.id);
    else state.wrongIds.add(question.id);
    if (!writeStorage(WRONG_KEY, JSON.stringify([...state.wrongIds]))) {
      feedback.textContent += ' 当前浏览器无法保存，错题记录仅本页有效。';
    }
    scheduleReview(question.id, correct);
    renderQuestions();
  }
  feedback.classList.remove('hidden-answer');
  $$('.option-item[data-option]').forEach(option => {
    const optionValue = option.dataset.option;
    if (question.type === 'multiple_choice') {
      const expectedValues = new Set(normalizeAnswer(question.answer).split(/[，,\s]+/).filter(Boolean));
      const selectedValues = new Set(String(quizState.selectedAnswer || '').split(/[，,\s]+/).filter(Boolean));
      option.classList.toggle('correct', expectedValues.has(optionValue));
      option.classList.toggle('incorrect', selectedValues.has(optionValue) && !expectedValues.has(optionValue));
    } else {
      option.classList.toggle('correct', isAnswerCorrect(question, optionValue));
      option.classList.toggle('incorrect', optionValue === quizState.selectedAnswer && !correct);
    }
  });
  $('#quizAnswerBox').classList.remove('hidden-answer');
  $('#quizAnalysisBox').classList.remove('hidden-answer');
  $('#answerToggleButton').classList.remove('hidden');
  syncAnswerToggle();
  $('#submitAnswerButton').disabled = true;
  $('#submitAnswerButton').textContent = '已提交';
  if (correct === null) {
    $('#selfGradeButtons')?.classList.remove('hidden');
    $('#quizAnalysisBox')?.classList.remove('hidden-answer');
  }
  feedback.focus?.();
}

function selectAnswer(value) {
  if (quizState.submitted) return;
  const question = state.questions.find(q => q.id === quizState.questionId);
  if (question?.type === 'multiple_choice') {
    const picked = new Set(String(quizState.selectedAnswer || '').split(/[，,\s]+/).filter(Boolean));
    if (picked.has(value)) picked.delete(value); else picked.add(value);
    quizState.selectedAnswer = [...picked].sort().join(',');
    $$('.option-item[data-option]').forEach(option => option.classList.toggle('selected', picked.has(option.dataset.option)));
  } else {
    quizState.selectedAnswer = value;
    $$('.option-item[data-option]').forEach(option => option.classList.toggle('selected', option.dataset.option === value));
  }
  $('#submitAnswerButton').disabled = !quizState.selectedAnswer;
  $$('.option-item[data-option]').forEach(option => option.setAttribute('aria-checked', String(option.classList.contains('selected'))));
}

const SVG_SHAPE_TAGS = new Set(['svg','g','path','circle','ellipse','rect','line','polyline','polygon','text','tspan','title','desc','defs','clippath','lineargradient','radialgradient','stop','marker']);
const SVG_PAINT_ATTRS = new Set(['fill','fill-opacity','fill-rule','stroke','stroke-width','stroke-linecap','stroke-linejoin','stroke-dasharray','stroke-dashoffset','stroke-opacity','opacity','transform','x','y','x1','y1','x2','y2','cx','cy','r','rx','ry','dx','dy','points','width','height','d','viewbox','preserveaspectratio','text-anchor','dominant-baseline','font-size','font-weight','font-family','font-style','offset','stop-color','stop-opacity','marker-start','marker-mid','marker-end','markerwidth','markerheight','refx','refy','orient','markerunits','gradientunits','gradienttransform','id','class','role','aria-label']);
// 题图仅接受无脚本的 SVG 绘图元素；属性白名单拒绝事件、链接、外链与 CSS 注入。
function safeFigure(raw) {
  if (!raw || !/^\s*<svg\b/i.test(raw)) return null;
  const doc = new DOMParser().parseFromString(raw, 'image/svg+xml');
  const svg = doc.documentElement;
  if (svg.nodeName.toLowerCase() !== 'svg' || doc.querySelector('parsererror')) return null;
  const walk = (node) => {
    if (!SVG_SHAPE_TAGS.has(node.nodeName.toLowerCase())) return false;
    if (node.nodeName.toLowerCase() === 'font') return false;
    for (const attr of [...node.attributes]) {
      const name = attr.name.toLowerCase();
      const value = attr.value.trim();
      if (name === 'xmlns' && value === 'http://www.w3.org/2000/svg') continue;
      if (!SVG_PAINT_ATTRS.has(name) || /url\s*\(|expression\s*\(|javascript:|data:/i.test(value)) return false;
      if (name === 'id' && !/^[\w-]+$/.test(value)) return false;
      if (name === 'aria-label' && !/^[\w\s，。、：；！？()（）\-]+$/.test(value)) return false;
      if (name === 'font-family' && !/^[\w\s,\-'"]+$/.test(value)) return false;
    }
    return [...node.children].every(walk);
  };
  if (!walk(svg)) return null;
  const clone = document.importNode(svg, true);
  clone.removeAttribute('id');
  clone.removeAttribute('class');
  clone.setAttribute('role', 'img');
  clone.setAttribute('aria-label', '题目配图');
  clone.setAttribute('focusable', 'false');
  clone.setAttribute('width', '100%');
  clone.setAttribute('height', 'auto');
  // 若源 SVG 使用 style 或默认命名空间重复，DOM 序列化不会加入脚本或内联样式。
  const frame = document.createElement('figure');
  frame.className = 'question-figure';
  frame.appendChild(clone);
  return frame;
}

function openQuestion(id) {
  const question = state.questions.find(q => q.id === id); if (!question) return;
  quizState.questionId = id; quizState.selectedAnswer = ''; quizState.submitted = false; quizState.selfGraded = false;
  const options = isChoiceQuestion(question)
    ? `${question.type === 'multiple_choice' ? '<p class="multi-hint">多选题：可选择多项，再提交答案。</p>' : ''}<div class="option-list">${question.options.map((option, index) => {
        const raw = String(option);
        const value = (raw.match(/^([A-H])\s*[.．、:：)]?/i) || [null, String.fromCharCode(65 + index)])[1].toUpperCase();
        const multi = question.type === 'multiple_choice';
        return `<div class="option-item${multi ? ' multi' : ''}" data-option="${escapeHtml(value)}" role="${multi ? 'checkbox' : 'radio'}" aria-checked="false" tabindex="0" aria-label="${escapeHtml(raw)}">${escapeHtml(raw)}</div>`;
      }).join('')}</div>`
    : `<div class="quiz-free-answer"><textarea id="freeAnswerInput" aria-label="你的答案" placeholder="请先写下你的答案，再点击“提交答案”"></textarea></div>`;
  const textbookUrl = textbookHref(question);
  const textbookName = textbookLabel(question);
  const official = officialTextbook(question);
  const officialLink = official
    ? `<a class="textbook-link" href="${escapeHtml(official.url)}" target="_blank" rel="noopener noreferrer">打开人教社官方教材：${escapeHtml(official.title)} ↗</a>`
    : '<a class="textbook-link" href="https://jc.pep.com.cn/" target="_blank" rel="noopener noreferrer">人教社官方电子教材目录（请选择高中、学科及册次） ↗</a>';
  const textbookLink = `<div id="textbookLinks">${officialLink}</div>`;
  $('#questionDetail').innerHTML = `<div class="question-detail-head"><span class="badge subject">${escapeHtml(SUBJECTS[question.subject] || question.subject)}</span><span class="badge type">${escapeHtml(TYPE_LABELS[question.type] || question.type)}</span><span class="badge ${getDifficultyClass(question)}">${escapeHtml(question.difficultyLabel || question.difficulty)}</span><span class="question-tag">${escapeHtml(String(question.grade || '').replace('senior-', '高'))}${question.gradeInferred ? '（推断）' : ''}</span></div><h2 class="question-detail-title" id="questionModalTitle">${escapeHtml(question.title)}</h2>${options}<div class="quiz-actions"><button type="button" class="primary-button" id="submitAnswerButton" disabled>提交答案</button><span id="quizFeedback" role="status" aria-live="polite" class="quiz-feedback hidden-answer"></span><span id="selfGradeButtons" class="self-grade hidden"><button type="button" class="secondary-button self-wrong" id="selfGradeWrong">仍不会，记入错题</button><button type="button" class="secondary-button self-right" id="selfGradeRight">已做对</button></span></div><div id="quizAnswerBox" class="answer-box hidden-answer"><strong>参考答案</strong><p>${escapeHtml(question.answer)}</p></div><div id="quizAnalysisBox" class="analysis-box hidden-answer"><h4>答案解析</h4><p>${escapeHtml(question.analysis)}</p>${textbookLink}</div><div class="question-tags">${(question.knowledgePoints || []).map(tag => `<span class="question-tag">${escapeHtml(tag)}</span>`).join('')}</div><p style="font-size:10px;color:#94a0aa;margin:17px 0 0">来源：${escapeHtml(question.source)}</p>`;
  const figure = safeFigure(question.figure);
  if (figure) $('#questionDetail').querySelector('.question-detail-title').after(figure);
  else if (/^\/assets\/fig\/[\w-]+\.webp$/i.test(question.figure || '')) {
    const frame = document.createElement('figure');
    frame.className = 'question-figure';
    const img = document.createElement('img');
    img.src = question.figure; img.alt = '题目配图'; img.loading = 'lazy'; img.decoding = 'async';
    img.addEventListener('error', () => frame.remove());
    frame.appendChild(img);
    $('#questionDetail').querySelector('.question-detail-title').after(frame);
  }
  $$('.option-item[data-option]').forEach(option => option.addEventListener('click', () => selectAnswer(option.dataset.option)));
  $$('.option-item[data-option]').forEach(option => option.addEventListener('keydown', (event) => {
    if (event.key === 'Enter' || event.key === ' ') { event.preventDefault(); selectAnswer(option.dataset.option); }
  }));
  $('#freeAnswerInput')?.addEventListener('input', event => { quizState.selectedAnswer = event.target.value; $('#submitAnswerButton').disabled = !event.target.value.trim(); });
  $('#submitAnswerButton').addEventListener('click', submitAnswer);
  $('#selfGradeWrong')?.addEventListener('click', () => selfGradeWrong(question.id));
  $('#selfGradeRight')?.addEventListener('click', () => selfGradeRight(question.id));
  $('#answerToggleButton').classList.remove('hidden');
  syncAnswerToggle();
  {
    const query = new URLSearchParams({ subject: question.subject, grade: question.grade });
    fetch(`./api/v1/textbook-link?${query}`).then(response => response.ok ? response.json() : null).then(result => {
      const container = $('#textbookLinks');
      if (!container || quizState.questionId !== id) return;
      if (!official && result?.official?.url && result.official.url.startsWith("https://book.pep.com.cn/") && result.official.title) {
        const officialAnchor = document.createElement("a");
        officialAnchor.className = "textbook-link";
        officialAnchor.href = result.official.url;
        officialAnchor.target = "_blank";
        officialAnchor.rel = "noopener noreferrer";
        officialAnchor.textContent = `打开人教社官方教材：${result.official.title} ↗`;
        container.replaceChildren(officialAnchor);
      }
      if (!result?.ok) return;
      const link = document.createElement('a');
      link.className = 'textbook-link';
      link.href = textbookUrl;
      link.target = '_blank';
      link.rel = 'noopener noreferrer';
      link.textContent = `打开本地教材：${textbookName} ↗`;
      container.prepend(link);
    }).catch(() => {});
  }
  openModal('#questionModal');
}

// 侧栏“今日复习”按钮：有到期题时显示数量，没有时隐藏，不增加常驻干扰。
function syncReviewButton() {
  const dueCount = getDueReviewIds().length;
  const button = $('#reviewTodayButton');
  if (!button) return;
  button.classList.toggle('hidden', !dueCount && !state.reviewMode);
  button.classList.toggle('active', state.reviewMode);
  const count = button.querySelector('.nav-count');
  if (count) count.textContent = String(dueCount);
  button.setAttribute('aria-label', dueCount ? `今日复习 ${dueCount} 题到期` : '今日复习');
}

function showToast(message) { const toast = $('#toast'); toast.textContent = message; toast.classList.remove('hidden'); setTimeout(() => toast.classList.add('hidden'), 2200); }

function isGithubSource(value) {
  return value === GITHUB_QUESTION_BASE || /cn-math-taxonomy\/main\/data\/questions\/?$/i.test(value);
}

function mergeRemoteQuestions() {
  state.questions = [...LOCAL_QUESTIONS, ...GITHUB_SUBJECTS.flatMap(subject => remoteSubjectCache.get(subject) || [])];
}

async function fetchSubject(subject) {
  // A stalled Raw connection must not strand the card at its sample count.
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 8000);
  try {
    const response = await fetch(GITHUB_QUESTION_BASE + subject + '.json', { signal: controller.signal });
    if (!response.ok) throw new Error('GitHub unavailable');
    return await response.json();
  } catch {
    const snapshot = await fetch('./github_sources/cn-math-taxonomy/data/questions/' + subject + '.json');
    if (!snapshot.ok) throw new Error('Snapshot unavailable');
    return snapshot.json();
  } finally {
    clearTimeout(timeout);
  }
}

async function loadGithubSubject(subject, options = {}) {
  if (!Object.hasOwn(SUBJECTS, subject)) return;
  if (remoteSubjectCache.has(subject)) return;
  if (remoteInflight.has(subject)) return remoteInflight.get(subject);
  const request = fetchSubject(subject)
    .then(batch => {
      const normalized = batch.map((item, index) => normalizeRemoteQuestion(item, index, subject, true)).filter(Boolean);
      if (!normalized.length) throw new Error('empty GitHub payload');
      remoteSubjectCache.set(subject, normalized);
      if (!isGithubSource(state.apiBase)) return;
      mergeRemoteQuestions();
      render();
      if (!options.silent) showToast(`已加载${SUBJECTS[subject] || subject}题库：${normalized.length} 道`);
    })
    .finally(() => remoteInflight.delete(subject));
  remoteInflight.set(subject, request);
  return request;
}

let remoteLoadToken = 0;
let remoteLoadAbort = null;
const MAX_REMOTE_PAGES = 100;
function remoteItems(payload) {
  return Array.isArray(payload) ? payload : (payload?.items || payload?.questions || payload?.data || []);
}
function remotePageEndpoint(endpoint, page) {
  const url = new URL(endpoint);
  url.searchParams.set('page', String(page));
  url.searchParams.set('page_size', '100');
  return url.href;
}
// 分页是可选协议：静态 JSON 只请求一次；分页响应按 has_more / total 读完全部题。
async function loadCustomRows(endpoint, headers, signal) {
  const request = async (url) => {
    const response = await fetch(url, { headers, signal });
    if (!response.ok) throw new Error('remote response failed');
    return response.json();
  };
  // 首页也用同一页长，避免服务端按默认 40 条返回后第二页从 100 开始造成漏题。
  const first = await request(remotePageEndpoint(endpoint, 1));
  const rows = [...remoteItems(first)];
  if (!rows.length) throw new Error('empty payload');
  if (Array.isArray(first) || !Object.hasOwn(first, 'total') && !Object.hasOwn(first, 'has_more')) return rows;
  let more = typeof first.has_more === 'boolean' ? first.has_more : Number.isFinite(Number(first.total)) && rows.length < Number(first.total);
  let page = Number(first.page) >= 1 ? Math.trunc(Number(first.page)) : 1;
  let pages = more ? 1 : 0;
  while (more) {
    if (pages >= MAX_REMOTE_PAGES || page >= MAX_REMOTE_PAGES) throw new Error('remote page limit reached');
    page += 1; pages += 1;
    const next = await request(remotePageEndpoint(endpoint, page));
    const batch = remoteItems(next);
    if (!batch.length) throw new Error('remote pagination ended early');
    rows.push(...batch);
    more = typeof next.has_more === 'boolean' ? next.has_more : Number.isFinite(Number(next.total)) && rows.length < Number(next.total);
  }
  const total = Number.isFinite(Number(first.total)) ? Number(first.total) : null;
  if (total !== null && rows.length < total) throw new Error('remote pagination incomplete');
  return rows;
}
async function tryLoadRemote(subjectOverride) {
  const trimmedBase = state.apiBase.trim();
  if (!trimmedBase) { state.questions = LOCAL_QUESTIONS; render(); return; }
  if (isGithubSource(trimmedBase) && subjectOverride) { await loadGithubSubject(subjectOverride); return; }
  // 自定义题源一次载入整库，学科切换在本地筛选，不重复发起请求。
  if (!isGithubSource(trimmedBase) && subjectOverride) return;
  const token = ++remoteLoadToken;
  remoteLoadAbort?.abort();
  const controller = new AbortController();
  remoteLoadAbort = controller;
  state.remoteLoading = true;
  try {
    const headers = state.apiKey ? { 'X-API-Key': state.apiKey } : {};
    if (isGithubSource(trimmedBase)) {
      mergeRemoteQuestions(); render(); return await preloadSubjects();
    }
    const endpoint = /\.json(?:\?.*)?$/i.test(trimmedBase) || /\/questions(?:\?.*)?$/i.test(trimmedBase)
      ? trimmedBase
      : `${trimmedBase.replace(/\/$/, '')}/questions`;
    const incoming = await loadCustomRows(endpoint, headers, controller.signal);
    if (token !== remoteLoadToken || trimmedBase !== state.apiBase) return;
    const questions = incoming.map((item, index) => normalizeRemoteQuestion(item, index)).filter(Boolean);
    if (!questions.length) {
      state.questions = LOCAL_QUESTIONS; render();
      showToast('未找到标明高中年级的题目，已使用本地示例');
      return;
    }
    state.questions = questions; state.page = 1;
    showToast(`已接入远程题库：${state.questions.length} 道`); render();
  } catch {
    if (token !== remoteLoadToken || trimmedBase !== state.apiBase) return;
    if (!isGithubSource(trimmedBase)) { state.questions = LOCAL_QUESTIONS; render(); }
    showToast('题源暂不可用，已保留本地示例');
  } finally {
    if (token === remoteLoadToken) { state.remoteLoading = false; remoteLoadAbort = null; }
  }
}

function normalizeRemoteQuestion(item, index, subjectHint = currentSubject() === 'all' ? 'math' : currentSubject(), taxonomy = false) {
  const subjectMap = { '数学':'math','物理':'physics','化学':'chemistry','生物':'biology','语文':'chinese','英语':'english','历史':'history','地理':'geography','政治':'politics' };
  const typeMap = { '单选题':'single_choice','多选题':'multiple_choice','填空题':'fill_blank','计算题':'calculation','解答题':'solution','阅读理解':'reading','完形填空':'cloze','写作题':'writing','材料题':'material_analysis','实验题':'experiment', choice:'single_choice', numeric:'fill_blank', text:'solution', short_answer:'solution' };
  const subject = subjectMap[item.subject] || item.subject || item.course || subjectHint || 'math';
  const type = typeMap[item.questionType] || typeMap[item.type] || item.questionType || item.type || 'single_choice';
  const rawGrade = item.grade ?? item.level ?? item.stage;
  const topicId = String(item.topicId || item.topic_id || item.topic || '');
  if (/小学|初中|primary|junior|elementary|middle/i.test(item.stage || '')) return null;
  const grade = normalizeRemoteGrade(rawGrade, topicId, subject, taxonomy);
  const title = String(item.title || item.stem || item.question || item.prompt || item.text || '').trim();
  if (!grade || !title || !Object.hasOwn(SUBJECTS, subject)) return null;
  const aliases = item.acceptedAnswers ?? item.accepted_answers;
  const acceptedAnswers = Array.isArray(aliases) ? aliases.map(String) : [];
  const difficulty = item.difficulty === 'hard' || item.difficulty === 'challenge' || item.difficulty === 'advanced' || item.difficulty === 3 || item.difficulty === '提高' ? 'hard' : item.difficulty === 'medium' || item.difficulty === 'standard' || item.difficulty === 2 || item.difficulty === '中等' ? 'medium' : 'easy';
  const points = item.knowledge_points || item.knowledgePoints || item.tags || [];
  const rawOptions = item.options || item.choices || [];
  const options = Array.isArray(rawOptions) ? rawOptions.map(option => typeof option === 'string' ? option : `${option.key || option.label || ''}. ${option.text || option.value || ''}`.trim()) : Object.entries(rawOptions).map(([key,value]) => `${key}. ${value}`);
  const topic = item.topic || item.topicName || item.topicId || '';
  return { id: String(item.id || item.question_id || `remote-${index}`), subject, grade, gradeInferred: Boolean(taxonomy || /^cn[a-z]_h\d{3}$/i.test(topicId)), type, difficulty, difficultyLabel: item.difficultyLabel || ({easy:'基础', medium:'中等', hard:'提高'}[difficulty]), title, figure: typeof item.figure === 'string' ? item.figure : '', acceptedAnswers, options, answer: Array.isArray(item.answer) ? item.answer.join(', ') : String(item.answer ?? item.correct_answer ?? '见解析'), analysis: String(item.analysis || item.explanation || item.solution || '暂无解析'), knowledgePoints: Array.isArray(points) ? points : [String(points || topic)].filter(Boolean), source: String(item.source_name || item.source || 'GitHub cn-math-taxonomy') };
}

// 上游 _h 为高中；grade 10–16 是各科教材册序，不是统一的年级。
// 对照 data/topics.json，分别列出三个学习进度的末尾知识点编号。
const SENIOR_TOPICS = {
  math: ['cnm', 78, 196, 271], physics: ['cnp', 52, 143, 177],
  chemistry: ['cnk', 41, 78, 102], biology: ['cnb', 64, 112, 135],
  chinese: ['cnc', 70, 117, 144], english: ['cne', 117, 188, 259],
  history: ['cnh', 63, 104, 120], geography: ['cng', 55, 101, 119],
  politics: ['cnz', 46, 103, 153]
};

function normalizeRemoteGrade(rawGrade, topicId, subject, taxonomy) {
  const value = String(rawGrade ?? '').trim().toLowerCase().replace(/[ _]/g, '-');
  const match = /^(cn[a-z])_h(\d{3})$/i.exec(topicId);
  if (value && /^(?:[1-9]|grade-?[1-9]|小学|初[一二三]|primary|junior|middle)/i.test(value) && !/^(?:grade-?)?1[012]$/.test(value)) return null;
  if (taxonomy || /^cn[a-z]_/i.test(topicId)) {
    const limits = SENIOR_TOPICS[subject];
    if (!match || match[1].toLowerCase() !== limits?.[0]) return null;
    const number = Number(match[2]);
    if (!number || number > limits[3]) return null;
    return number <= limits[1] ? 'senior-1' : number <= limits[2] ? 'senior-2' : 'senior-3';
  }
  const chinese = /^高([一二三123])(?:年级)?[上下]?$/.exec(value);
  if (chinese) return 'senior-' + (Number(chinese[1]) || '一二三'.indexOf(chinese[1]) + 1);
  const senior = /^senior(?:-high)?-?([123])$/.exec(value);
  if (senior) return 'senior-' + senior[1];
  const grade = /^(?:grade-?)?(10|11|12)$/.exec(value);
  return grade ? 'senior-' + (Number(grade[1]) - 9) : null;
}

$$('.nav-item').forEach((item) => { if (item.id !== 'reviewTodayButton') item.addEventListener('click', () => {
  state.reviewMode = false;
  $$('.nav-item').forEach(nav => nav.classList.toggle('active', nav === item));
  state.wrongOnly = item.dataset.view === 'wrong';
  state.favoritesOnly = item.dataset.view === 'favorites';
  setSecondaryClassification(state.wrongOnly ? 'wrong' : state.favoritesOnly ? 'favorites' : 'progress');
  state.selectedCategory = 'senior-1';
  render();
  });
});

$('#reviewTodayButton')?.addEventListener('click', startReviewSession);
$('#exitReviewButton')?.addEventListener('click', endReviewSession);
$$('[data-close-modal]').forEach(button => button.addEventListener('click', () => closeModal(`#${button.dataset.closeModal}`)));
  $$('.modal-backdrop').forEach(backdrop => backdrop.addEventListener('click', (event) => { if (event.target === backdrop) closeModal('#' + backdrop.id); }));
// 题目列表点击事件委托：绑定一次，避免每次 renderQuestions 后重复为卡片按钮绑定监听。
$('#questionList').addEventListener('click', (event) => {
  const favoriteButton = event.target.closest('[data-favorite]');
  if (favoriteButton) {
    const favored = toggleFav(favoriteButton.dataset.favorite);
    renderQuestions();
    showToast((favored ? '已收藏题目' : '已取消收藏') + (favoritePersistFailed ? '（当前浏览器无法保存，仅本页有效）' : ''));
    return;
  }
  const questionButton = event.target.closest('[data-question]');
  if (questionButton) openQuestion(questionButton.dataset.question);
});
$$('.classification-tab').forEach(tab => tab.addEventListener('click', () => {
  state.wrongOnly = false; state.favoritesOnly = false;
  $$('.nav-item').forEach(nav => nav.classList.toggle('active', nav.dataset.view === 'library'));
  setSecondaryClassification(tab.dataset.classification); state.selectedCategory = currentClassification() === 'progress' ? 'senior-1' : 'single_choice'; render();
}));
$('#searchInput').addEventListener('input', (event) => { state.search = event.target.value; renderQuestions(); });
$('#subjectFilter').addEventListener('change', (event) => { setPrimarySubject(event.target.value); render(); if (currentSubject() !== 'all') tryLoadRemote(currentSubject()); });
$('#sortSelect').addEventListener('change', (event) => { state.sort = event.target.value; renderQuestions(); });
function clearFilters() {
  state.reviewMode = false;
  state.search = ''; setPrimarySubject('all'); state.sort = 'recommended'; state.difficulty = 'all';
  state.wrongOnly = false; state.favoritesOnly = false; setSecondaryClassification('progress'); state.selectedCategory = 'senior-1';
  $('#searchInput').value = ''; $('#difficultyFilter').value = 'all'; $('#subjectFilter').value = 'all'; $('#sortSelect').value = 'recommended';
  writeStorage(DIFFICULTY_KEY, 'all');
  $$('.nav-item').forEach(nav => nav.classList.toggle('active', nav.dataset.view === 'library'));
  render();
}
$('#resetFilters').addEventListener('click', clearFilters);
$('#advancedFilterButton').addEventListener('click', () => {
  clearFilters(); showToast('已清空搜索、学科、难度和排序条件');
});
$('#openSourceConfig').addEventListener('click', () => { $('#apiBaseInput').value = state.apiBase; $('#apiKeyInput').value = state.apiKey; $('#sourceError').textContent = ''; openModal('#sourceModal'); });
$('#exportBackupButton')?.addEventListener('click', downloadBackup);
$('#importBackupButton')?.addEventListener('click', () => $('#backupFileInput').click());
$('#backupFileInput')?.addEventListener('change', async (event) => {
  const file = event.target.files?.[0];
  if (!file) return;
  try {
    const text = await file.text();
    const result = restoreBackup(text);
    showToast(result.message);
  } catch {
    showToast('读取备份文件失败');
  } finally {
    event.target.value = '';
  }
});
$('#saveSourceConfig').addEventListener('click', () => {
  const base = $('#apiBaseInput').value.trim();
  const error = $('#sourceError');
  let valid = true;
  if (base) {
    try {
      const parsed = new URL(base);
      valid = /^https?:$/.test(parsed.protocol) && !parsed.username && !parsed.password;
    } catch { valid = false; }
  }
  if (!valid) { error.textContent = '请输入有效的 http:// 或 https:// 地址，且不要包含用户名或密码。'; $('#apiBaseInput').focus(); return; }
  error.textContent = '';
  state.apiBase = base || GITHUB_QUESTION_BASE;
  state.apiKey = $('#apiKeyInput').value.trim();
  if (!writeStorage('qbank_api_base', base) || !writeStorage('qbank_api_key', state.apiKey)) { error.textContent = '浏览器无法保存配置，本次会话仍然有效。'; }
  closeModal('#sourceModal');
  tryLoadRemote();
});
$('#profileButton').addEventListener('click', () => openModal('#loginModal'));
$('#loginForm').addEventListener('submit', (event) => { event.preventDefault(); const account = $('#loginAccount').value.trim(); const name = account.split('@')[0] || '学习者'; $('#profileName').textContent = name; $('#avatarText').textContent = name.slice(0,1).toUpperCase(); closeModal('#loginModal'); showToast('已进入演示账号，学习记录不会同步'); });
$('#githubLogin').addEventListener('click', () => { closeModal('#loginModal'); showToast('GitHub OAuth 需要在后端配置 Client ID（当前为演示入口）'); });
$$('.text-button').forEach((button) => button.addEventListener('click', () => showToast(button.textContent.includes('忘记') ? '演示登录不提供密码找回，请使用任意演示账号；学习记录仅保存在本机浏览器。' : '演示登录无需注册，点击登录即可进入学习。')));
$('#togglePassword').addEventListener('click', () => { const input = $('#loginPassword'); input.type = input.type === 'password' ? 'text' : 'password'; $('#togglePassword').textContent = input.type === 'password' ? '显示' : '隐藏'; $('#togglePassword').setAttribute('aria-label', input.type === 'password' ? '显示密码' : '隐藏密码'); });
$('#helpButton').addEventListener('click', () => showToast('先选学科和年级或题型，点击题目后提交答案，即可查看反馈与解析。'));
document.addEventListener('keydown', (event) => {
  const modalOpen = $$('.modal-backdrop').some(m => !m.classList.contains('hidden'));
  if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === 'k' && !modalOpen && !sidebarWasOpen) { event.preventDefault(); $('#searchInput').focus(); }
  if (event.key === 'Escape') { closeAllModals(); setSidebarOpen(false); }
  if (event.key === 'Tab' && (modalOpen || sidebarWasOpen)) {
    const scope = modalOpen ? $$('.modal-backdrop').find(m => !m.classList.contains('hidden')) : $('#sidebarNav.mobile-open');
    const focusable = scope ? focusableIn(scope) : [];
    if (!focusable.length) return;
    const first = focusable[0], last = focusable[focusable.length - 1];
    const index = focusable.indexOf(document.activeElement);
    if (index < 0) { event.preventDefault(); (event.shiftKey ? last : first).focus(); }
    else if (event.shiftKey && index === 0) { event.preventDefault(); last.focus(); }
    else if (!event.shiftKey && index === focusable.length - 1) { event.preventDefault(); first.focus(); }
  }
});

async function preloadSubjects() {
  const results = await Promise.allSettled(GITHUB_SUBJECTS.map(subject => loadGithubSubject(subject, { silent: true })));
  if (!isGithubSource(state.apiBase)) return;
  const failed = GITHUB_SUBJECTS.filter((_, i) => results[i].status === 'rejected');
  if (failed.length) showToast(`${failed.map(id => SUBJECTS[id]).join('、')}题库加载失败，暂显示示例题`);
}

const difficultyFilter = $('#difficultyFilter');
if (difficultyFilter) difficultyFilter.value = state.difficulty;
function renderLoadingSkeletons() {
  if (remoteSubjectCache.size || remoteInflight.size === 0) return;
  const list = $('#questionList');
  if (!list || !list.querySelector('.skeleton-card')) {
    list.innerHTML = Array.from({length: 5}, () => '<div class="skeleton-card" aria-hidden="true"><div class="skeleton-line title"></div><div class="skeleton-line"></div><div class="skeleton-line short"></div></div>').join('');
  }
  $('#totalStat').textContent = '加载中…';
  if ($('#pageRange')) $('#pageRange').textContent = '正在加载题库…';
  for (const fn of loadCheckTimers) clearTimeout(fn);
  loadCheckTimers = [setTimeout(renderLoadingSkeletons, 600), setTimeout(() => { if (!remoteSubjectCache.size && remoteInflight.size > 0) { render(); showToast('题库加载较慢，先显示本地示例'); } }, 9000)];
}
render();
if (difficultyFilter) difficultyFilter.addEventListener('change', () => { state.difficulty = difficultyFilter.value; writeStorage(DIFFICULTY_KEY, state.difficulty); state.page = 1; renderQuestions(); });
if (isGithubSource(state.apiBase)) { preloadSubjects(); renderLoadingSkeletons(); }
else tryLoadRemote();

// 空结果恢复入口：当前范围没有命中时，给出“在全库搜索”和“清除关键词”两个动作。
function renderEmptyState(list, hasQuery) {
  const box = $('#emptyState');
  if (!box || list.length > 0) return;
  const actions = hasQuery
    ? `<button type="button" class="secondary-button" id="searchAllButton">在全库搜索「${escapeHtml(state.search.trim())}」</button><button type="button" class="text-button" id="clearKeywordButton">清除关键词</button>`
    : '<button type="button" class="secondary-button" id="resetFilters">清除筛选</button>';
  const hint = hasQuery
    ? '当前学科/年级/题型范围内没有命中。'
    : '换一个关键词或清除筛选条件试试。';
  box.innerHTML = `<h3>没有找到匹配题目</h3><p>${hint}</p><div class="empty-state-actions">${actions}</div>`;
  $('#resetFilters')?.addEventListener('click', clearFilters);
  $('#searchAllButton')?.addEventListener('click', () => {
    state.reviewMode = false; state.wrongOnly = false; state.favoritesOnly = false;
    setPrimarySubject('all'); state.subject = 'all'; state.difficulty = 'all';
    $('#subjectFilter').value = 'all'; $('#difficultyFilter').value = 'all';
    writeStorage(DIFFICULTY_KEY, 'all');
    setSecondaryClassification('type'); state.selectedCategory = 'all-category';
    $$('.nav-item').forEach(nav => nav.classList.toggle('active', nav.dataset.view === 'library'));
    render();
  });
  $('#clearKeywordButton')?.addEventListener('click', () => {
    state.search = ''; $('#searchInput').value = ''; state.page = 1; render();
  });
}

// 自评仅服务于非选择题（无固定选项）：学生对照参考答案后选择“已做对 / 仍不会”。
// 结果只写本地错题与复习排程，不冒充自动判分。
function applySelfGrade(id, correct) {
  const question = state.questions.find(q => q.id === id);
  if (!question || !quizState.submitted || quizState.selfGraded) return;
  if (correct) { state.wrongIds.delete(id); } else { state.wrongIds.add(id); }
  const saved = writeStorage(WRONG_KEY, JSON.stringify([...state.wrongIds]));
  scheduleReview(id, correct);
  quizState.selfGraded = true;
  const box = $('#selfGradeButtons');
  if (box) box.classList.add('hidden');
  $('#wrongCount').textContent = state.questions.filter(q => state.wrongIds.has(q.id)).length;
  const feedback = $('#quizFeedback');
  if (feedback) { feedback.textContent = correct ? '已标记为掌握，已安排下次复习。' : '已记入错题，已安排明天复习。'; feedback.className = `quiz-feedback ${correct ? 'correct' : 'incorrect'}`; feedback.classList.remove('hidden-answer'); }
  renderQuestions();
  showToast(saved ? '已保存自评结果' : '当前浏览器无法保存，仅本页有效');
}
function selfGradeWrong(id) { applySelfGrade(id, false); }
function selfGradeRight(id) { applySelfGrade(id, true); }

// ===== 本地学习档案备份（版本 1）：只导出本人收藏、错题、复习卡片、难度偏好，不含 API Key。 =====
const BACKUP_FORMAT = 'zhiti-qbank-backup';
const BACKUP_VERSION = 1;
function buildBackup() {
  const review = [...loadReviewCards().values()];
  return JSON.stringify({
    format: BACKUP_FORMAT,
    version: BACKUP_VERSION,
    exportedAt: new Date().toISOString(),
    favorites: [...state.favorites],
    wrongIds: [...state.wrongIds],
    review,
    difficulty: state.difficulty
  }, null, 2);
}
function restoreBackup(raw) {
  let data;
  try { data = JSON.parse(raw); } catch { return { ok: false, message: '备份文件不是有效的 JSON。' }; }
  if (!data || data.format !== BACKUP_FORMAT || data.version !== BACKUP_VERSION) {
    return { ok: false, message: '无法识别该备份文件（需要知题学习档案 v1）。' };
  }
  const arrays = ['favorites', 'wrongIds', 'review'];
  if (!arrays.every(key => Array.isArray(data[key]))) return { ok: false, message: '备份内容不完整，未导入任何数据。' };
  const isId = value => typeof value === 'string' && value.trim().length > 0 && value.length <= 200;
  if (!data.favorites.every(isId) || !data.wrongIds.every(isId)) return { ok: false, message: '备份中的题目 ID 格式无效，未导入任何数据。' };
  const review = new Map();
  for (const card of data.review) {
    if (!card || !isId(card.id) || !Number.isInteger(card.box) || card.box < 0 || card.box > REVIEW_MAX_BOX || !Number.isFinite(Date.parse(card.dueAt))) {
      return { ok: false, message: '备份中的复习卡片格式无效，未导入任何数据。' };
    }
    review.set(card.id, { id: card.id, box: card.box, dueAt: new Date(Date.parse(card.dueAt)).toISOString(), lastResult: card.lastResult === true || card.lastResult === false ? card.lastResult : null });
  }
  state.favorites = new Set(data.favorites);
  state.wrongIds = new Set(data.wrongIds);
  if (['easy', 'medium', 'hard'].includes(data.difficulty)) { state.difficulty = data.difficulty; $('#difficultyFilter').value = data.difficulty; }
  const ok = writeStorage(FAVORITE_KEY, JSON.stringify([...state.favorites]))
    && writeStorage(WRONG_KEY, JSON.stringify([...state.wrongIds]))
    && saveReviewCards(review);
  render();
  return ok ? { ok: true, message: '已导入：' + state.favorites.size + ' 个收藏、' + state.wrongIds.size + ' 个错题。' } : { ok: false, message: '已应用到本页，但当前浏览器无法持久保存。' };
}
function downloadBackup() {
  const text = buildBackup();
  const blob = new Blob([text], { type: 'application/json;charset=utf-8' });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url; link.download = 'zhiti-learning-backup-' + new Date().toISOString().slice(0, 10) + '.json';
  document.body.appendChild(link); link.click(); link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
  showToast('已生成学习档案备份（不含 API 密钥）');
}

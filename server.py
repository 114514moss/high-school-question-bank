from __future__ import annotations

import json
import mimetypes
import os
import re
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, quote, unquote, urlparse

ROOT = Path(__file__).resolve().parent
TEXTBOOK_ROOT = ROOT.parent / "人教版高中教材"
DATA_FILE = ROOT / "questions.json"
SNAPSHOT_DIR = ROOT / "github_sources" / "cn-math-taxonomy" / "data" / "questions"
TEXTBOOK_LINKS_FILE = ROOT / "textbook_links.json"
OFFICIAL_TEXTBOOK_LINKS_FILE = ROOT / "textbook_official_links.json"
QUESTIONS_CACHE = None
SNAPSHOT_CACHE = None
TEXTBOOK_LINKS_CACHE = None
OFFICIAL_TEXTBOOK_LINKS_CACHE = None
PUBLIC_FILES = {"index.html", "styles.css", "experience.css", "redesign.css", "app.js", "questions.json", "textbook_links.json", "textbook_official_links.json"}
DIFFICULTY_MAP = {"basic": "easy", "standard": "medium", "challenge": "hard", "advanced": "hard"}

# 与前端 app.js 的 SENIOR_TOPICS 保持一致：快照 topicId 前缀 + 知识点编号区间
# 决定高一/高二/高三；小学初中题在快照层即被排除。
SENIOR_TOPICS = {
    "math": ("cnm", 78, 196, 271),
    "physics": ("cnp", 52, 143, 177),
    "chemistry": ("cnk", 41, 78, 102),
    "biology": ("cnb", 64, 112, 135),
    "chinese": ("cnc", 70, 117, 144),
    "english": ("cne", 117, 188, 259),
    "history": ("cnh", 63, 104, 120),
    "geography": ("cng", 55, 101, 119),
    "politics": ("cnz", 46, 103, 153),
}
TYPE_MAP = {
    "单选题": "single_choice", "多选题": "multiple_choice", "填空题": "fill_blank",
    "计算题": "calculation", "解答题": "solution", "阅读理解": "reading",
    "完形填空": "cloze", "写作题": "writing", "材料题": "material_analysis",
    "实验题": "experiment", "choice": "single_choice", "numeric": "fill_blank",
    "text": "solution", "short_answer": "solution",
}


def load_questions():
    global QUESTIONS_CACHE
    if QUESTIONS_CACHE is None:
        questions = []
        try:
            with DATA_FILE.open("r", encoding="utf-8") as file:
                questions.extend(json.load(file))
        except (OSError, json.JSONDecodeError):
            pass
        questions.extend(load_snapshot_questions())
        QUESTIONS_CACHE = questions
    return QUESTIONS_CACHE


def load_snapshot_questions():
    global SNAPSHOT_CACHE
    if SNAPSHOT_CACHE is None:
        snapshots = []
        try:
            for path in sorted(SNAPSHOT_DIR.glob("*.json")):
                subject = path.stem
                if subject not in SENIOR_TOPICS:
                    continue
                items = json.loads(path.read_text(encoding="utf-8"))
                if not isinstance(items, list):
                    continue
                for item in items:
                    question = normalize_snapshot_question(item, subject)
                    if question:
                        snapshots.append(question)
        except (OSError, json.JSONDecodeError):
            pass
        SNAPSHOT_CACHE = snapshots
    return SNAPSHOT_CACHE


def normalize_snapshot_question(item, subject):
    if not isinstance(item, dict):
        return None
    prefix, s1, s2, s3 = SENIOR_TOPICS[subject]
    match = re.match(rf"^{prefix}_h(\d{{3}})$", str(item.get("topicId") or ""), re.IGNORECASE)
    if not match:
        return None
    number = int(match.group(1))
    if number > s3:
        return None
    grade = "senior-1" if number <= s1 else "senior-2" if number <= s2 else "senior-3"
    title = str(item.get("prompt") or item.get("title") or item.get("stem") or item.get("question") or "").strip()
    if not title:
        return None
    raw_type = str(item.get("type") or "single_choice")
    question_type = TYPE_MAP.get(raw_type, TYPE_MAP.get(raw_type.lower(), raw_type))
    raw_options = item.get("choices") or item.get("options") or []
    if isinstance(raw_options, list):
        options = [o if isinstance(o, str) else f"{o.get('key', o.get('label', ''))}. {o.get('text', o.get('value', ''))}".strip() for o in raw_options]
    elif isinstance(raw_options, dict):
        options = [f"{key}. {value}" for key, value in raw_options.items()]
    else:
        options = []
    answer = item.get("answer")
    if isinstance(answer, list):
        answer = ", ".join(str(part) for part in answer)
    points = item.get("knowledge_points") or item.get("knowledgePoints") or item.get("tags") or []
    if not isinstance(points, list):
        points = [str(points)] if points else []
    return {
        "id": str(item.get("id") or f"snapshot-{subject}-{number}"),
        "subject": subject,
        "grade": grade,
        "type": question_type,
        "difficulty": DIFFICULTY_MAP.get(str(item.get("difficulty") or "easy").lower(), "easy"),
        "difficultyLabel": {"easy": "基础", "medium": "中等", "hard": "提高"}.get(DIFFICULTY_MAP.get(str(item.get("difficulty") or "easy").lower(), "easy"), "基础"),
        "title": title,
        "options": options,
        "answer": str(answer if answer not in (None, "") else "见解析"),
        "analysis": str(item.get("explanation") or item.get("analysis") or item.get("solution") or "暂无解析"),
        "knowledgePoints": points,
        "source": "cn-math-taxonomy",
    }


def load_textbook_links():
    global TEXTBOOK_LINKS_CACHE
    if TEXTBOOK_LINKS_CACHE is None:
        try:
            TEXTBOOK_LINKS_CACHE = json.loads(TEXTBOOK_LINKS_FILE.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            TEXTBOOK_LINKS_CACHE = {}
    return TEXTBOOK_LINKS_CACHE


def load_official_textbook_links():
    global OFFICIAL_TEXTBOOK_LINKS_CACHE
    if OFFICIAL_TEXTBOOK_LINKS_CACHE is None:
        try:
            OFFICIAL_TEXTBOOK_LINKS_CACHE = json.loads(
                OFFICIAL_TEXTBOOK_LINKS_FILE.read_text(encoding="utf-8")
            )
        except (OSError, json.JSONDecodeError):
            OFFICIAL_TEXTBOOK_LINKS_CACHE = {}
    return OFFICIAL_TEXTBOOK_LINKS_CACHE


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def send_response(self, code, message=None):
        self._response_status = code
        super().send_response(code, message)

    ALLOW_HEADER = "GET, HEAD, OPTIONS"

    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        if getattr(self, "_response_status", 200) == 405:
            self.send_header("Allow", self.ALLOW_HEADER)
        if self._is_api_path(urlparse(self.path).path) or getattr(self, "_response_status", 200) >= 400:
            self.send_header("Cache-Control", "no-store")
        elif self.path.startswith("/textbooks/"):
            self.send_header("Cache-Control", "public, max-age=86400")
        else:
            self.send_header("Cache-Control", "public, max-age=3600")
        super().end_headers()

    @staticmethod
    def _is_api_path(path):
        return path == "/api" or path.startswith("/api/")

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Allow", self.ALLOW_HEADER)
        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, X-API-Key")
        self.end_headers()

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path.startswith("/textbooks/"):
            self.serve_textbook(parsed.path[len("/textbooks/"):])
            return
        if self._is_api_path(parsed.path):
            return self.serve_api_get(parsed)
        if self.is_blocked_static(parsed.path):
            self.send_error(404, "File not found")
            return
        super().do_GET()

    def do_HEAD(self):
        parsed = urlparse(self.path)
        if parsed.path.startswith("/textbooks/"):
            self.serve_textbook(parsed.path[len("/textbooks/"):])
            return
        if self._is_api_path(parsed.path):
            return self.serve_api_get(parsed)
        if not self.is_public_file(parsed.path):
            self.send_error(404, "File not found")
            return
        super().do_HEAD()

    def serve_api_get(self, parsed):
        if parsed.path == "/api/v1/textbook-link":
            self.send_json(self.textbook_link(parse_qs(parsed.query)))
            return
        if parsed.path == "/api/v1/questions":

            self.send_json(self.filter_questions(parse_qs(parsed.query)))
            return
        if parsed.path == "/api/v1/health":
            self.send_json({"ok": True, "service": "question-bank-site"})
            return
        self.send_json({"ok": False, "error": "not_found", "message": "API endpoint not found"}, status=404)

    def is_blocked_static(self, path):
        return not self.is_public_file(path)

    def is_public_file(self, path):
        """Only explicitly listed files are served; no filesystem probing."""
        decoded = unquote(path)
        if decoded in ("/", ""):
            return True
        if "\x00" in decoded or "\\" in decoded or decoded.startswith("/") is False:
            return False
        name = decoded[1:] if decoded.startswith("/") else decoded
        return name in PUBLIC_FILES or re.fullmatch(r"github_sources/cn-math-taxonomy/data/questions/[a-z]+\.json", name) is not None

    def list_directory(self, path):
        self.send_error(404, "File not found")
        return None

    def do_POST(self):
        self.send_json({"ok": False, "error": "method_not_allowed", "message": "Only GET is supported"}, status=405)

    do_PUT = do_POST
    do_PATCH = do_POST
    do_DELETE = do_POST

    def textbook_link(self, query):
        subject = query.get("subject", [None])[0]
        grade = query.get("grade", [None])[0]
        mapping = load_textbook_links()
        official = load_official_textbook_links().get(subject, {}).get(grade, {})
        relative = mapping.get(subject, {}).get(grade)
        if not relative:
            return {"ok": False, "message": "没有找到对应教材", "official": official}
        target = (TEXTBOOK_ROOT / relative).resolve()
        if not target.is_file() or TEXTBOOK_ROOT.resolve() not in target.parents:
            return {"ok": False, "message": "教材文件不存在", "official": official}
        return {
            "ok": True,
            "subject": subject,
            "grade": grade,
            "title": target.stem,
            "url": "/textbooks/" + quote(relative.replace("\\", "/"), safe="/()（）·、，。_-"),
            "path": relative.replace("\\", "/"),
            "official": official,
        }

    def serve_textbook(self, encoded_relative):
        relative = unquote(encoded_relative).replace("/", os.sep)
        if "\x00" in relative or ":" in relative:
            self.send_error(404, "Textbook PDF not found")
            return
        try:
            target = (TEXTBOOK_ROOT / relative).resolve()
        except (OSError, ValueError):
            self.send_error(404, "Textbook PDF not found")
            return
        if not target.is_file() or TEXTBOOK_ROOT.resolve() not in target.parents or target.suffix.lower() != ".pdf":
            self.send_error(404, "Textbook PDF not found")
            return
        data = target.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "application/pdf")
        self.send_header("Content-Length", str(len(data)))
        safe_name = quote(target.name, safe="")
        self.send_header("Content-Disposition", f"inline; filename=\"textbook.pdf\"; filename*=UTF-8''{safe_name}")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)

    def filter_questions(self, query):
        questions = load_questions()
        subject = query.get("subject", [None])[0]
        grade = query.get("grade", [None])[0]
        question_type = query.get("type", [None])[0] or query.get("question_type", [None])[0]
        keyword = (query.get("keyword", [None])[0] or query.get("query", [None])[0] or "").lower()
        result = []
        for question in questions:
            if subject and subject != "all" and question.get("subject") != subject:
                continue
            if grade and question.get("grade") != grade:
                continue
            if question_type and question.get("type") != question_type:
                continue
            difficulty = (query.get("difficulty", [None])[0] or "").lower()
            if difficulty and difficulty != "all" and question.get("difficulty") != difficulty:
                continue
            points = question.get("knowledgePoints", question.get("knowledge_points", []))
            if isinstance(points, (list, tuple, set)):
                points_text = " ".join(str(point) for point in points)
            else:
                points_text = str(points or "")
            searchable = " ".join([
                str(question.get("title", "")),
                str(question.get("analysis", question.get("explanation", ""))),
                str(question.get("source", question.get("source_name", ""))),
                points_text,
            ]).lower()
            if keyword and keyword not in searchable:
                continue
            result.append(question)
        try:
            page = max(1, int(query.get("page", [1])[0]))
        except (TypeError, ValueError, IndexError):
            page = 1
        try:
            page_size = int(query.get("page_size", [40])[0] or 40)
        except (TypeError, ValueError, IndexError):
            page_size = 40
        page_size = min(max(page_size, 1), 100)
        offset = (page - 1) * page_size
        total = len(result)
        return {
            "items": result[offset:offset + page_size],
            "total": total,
            "page": page,
            "page_size": page_size,
            "has_more": offset + page_size < total,
        }

    def send_json(self, payload, status=200):
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"Question bank site: http://127.0.0.1:{port}")
    print(f"API endpoint:       http://127.0.0.1:{port}/api/v1/questions")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping server...")
        server.server_close()

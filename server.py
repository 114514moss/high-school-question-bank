from __future__ import annotations

import json
import mimetypes
import os
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, quote, unquote, urlparse

ROOT = Path(__file__).resolve().parent
TEXTBOOK_ROOT = ROOT.parent / "人教版高中教材"
DATA_FILE = ROOT / "questions.json"
TEXTBOOK_LINKS_FILE = ROOT / "textbook_links.json"
OFFICIAL_TEXTBOOK_LINKS_FILE = ROOT / "textbook_official_links.json"
QUESTIONS_CACHE = None
TEXTBOOK_LINKS_CACHE = None
OFFICIAL_TEXTBOOK_LINKS_CACHE = None


def load_questions():
    global QUESTIONS_CACHE
    if QUESTIONS_CACHE is None:
        with DATA_FILE.open("r", encoding="utf-8") as file:
            QUESTIONS_CACHE = json.load(file)
    return QUESTIONS_CACHE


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

    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        if self.path.startswith("/api/"):
            self.send_header("Cache-Control", "no-store")
        elif self.path.startswith("/textbooks/"):
            self.send_header("Cache-Control", "public, max-age=86400")
        else:
            self.send_header("Cache-Control", "public, max-age=3600")
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, X-API-Key")
        self.end_headers()

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path.startswith("/textbooks/"):
            self.serve_textbook(parsed.path[len("/textbooks/"):])
            return
        if parsed.path == "/api/v1/textbook-link":
            self.send_json(self.textbook_link(parse_qs(parsed.query)))
            return
        if parsed.path == "/api/v1/questions":

            self.send_json(self.filter_questions(parse_qs(parsed.query)))
            return
        if parsed.path == "/api/v1/health":
            self.send_json({"ok": True, "service": "question-bank-site"})
            return
        super().do_GET()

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
        target = (TEXTBOOK_ROOT / relative).resolve()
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
        return {"items": result, "total": len(result)}

    def send_json(self, payload):
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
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

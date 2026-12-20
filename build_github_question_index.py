from __future__ import annotations

import csv
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCES = ROOT / "github_sources"
REPORT = SOURCES / "INGEST_REPORT.json"
INDEX = SOURCES / "QUESTION_BANK_INDEX.json"
CATALOG = SOURCES / "SOURCE_CATALOG.md"

QUESTION_HINTS = (
    "question", "questions", "exam", "mcq", "open-ended", "cloze", "reading",
    "question-bank", "qbank", "gaokao", "exercise", "quiz", "test"
)
QUESTION_KEYS = {"question", "questions", "stem", "prompt", "text", "answer", "options", "analysis", "explanation"}


def inspect_json(path: Path) -> dict:
    record = {"format": "json", "valid_json": False, "top_level": None, "items": None, "sample_keys": [], "question_candidate": False}
    try:
        with path.open("r", encoding="utf-8", errors="replace") as f:
            data = json.load(f)
        record["valid_json"] = True
        record["top_level"] = "array" if isinstance(data, list) else "object" if isinstance(data, dict) else type(data).__name__
        if isinstance(data, list):
            record["items"] = len(data)
            if data and isinstance(data[0], dict):
                record["sample_keys"] = sorted(str(k) for k in data[0].keys())[:30]
        elif isinstance(data, dict):
            record["sample_keys"] = sorted(str(k) for k in data.keys())[:30]
            for key in ("questions", "items", "data", "records"):
                if isinstance(data.get(key), list):
                    record["items"] = len(data[key])
                    break
        keys = set(record["sample_keys"])
        record["question_candidate"] = bool(keys & QUESTION_KEYS)
    except Exception as exc:
        record["error"] = type(exc).__name__
    return record


def inspect_file(path: Path, repo_root: Path) -> dict | None:
    if not path.is_file() or ".git" in path.parts:
        return None
    suffix = path.suffix.lower()
    if suffix not in {".json", ".csv", ".parquet", ".arrow"}:
        return None
    relative = path.relative_to(repo_root).as_posix()
    record = {"path": relative, "bytes": path.stat().st_size, "format": suffix.lstrip(".")}
    lower = relative.lower()
    record["path_question_candidate"] = any(token in lower for token in QUESTION_HINTS)
    if suffix == ".json":
        record.update(inspect_json(path))
    elif suffix == ".csv":
        try:
            with path.open("r", encoding="utf-8", errors="replace", newline="") as f:
                reader = csv.reader(f)
                header = next(reader, [])
                record["sample_keys"] = header[:30]
                record["question_candidate"] = bool(set(header) & QUESTION_KEYS)
        except Exception as exc:
            record["error"] = type(exc).__name__
    return record


def main() -> int:
    report = json.loads(REPORT.read_text(encoding="utf-8"))
    repositories = []
    all_files = []
    for repo in report.get("repositories", []):
        repo_id = repo["id"]
        repo_root = SOURCES / repo_id
        if not repo_root.exists() and repo_id == "gaokao-bench":
            repo_root = SOURCES / "gaokao-bench-data"
        if not repo_root.exists():
            repositories.append({"id": repo_id, "status": "directory_missing", "files": []})
            continue
        files = []
        for path in repo_root.rglob("*"):
            item = inspect_file(path, repo_root)
            if item:
                item["repository"] = repo_id
                files.append(item)
                all_files.append(item)
        repositories.append({
            "id": repo_id,
            "homepage": repo.get("homepage"),
            "status": repo.get("status"),
            "license": repo.get("license"),
            "directory": str(repo_root),
            "file_count": len(files),
            "question_candidate_count": sum(1 for item in files if item.get("path_question_candidate") or item.get("question_candidate")),
            "files": files,
        })
    index = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "description": "GitHub public question-bank source index; original repositories are preserved separately.",
        "repository_count": len(repositories),
        "file_count": len(all_files),
        "question_candidate_count": sum(1 for item in all_files if item.get("path_question_candidate") or item.get("question_candidate")),
        "repositories": repositories,
    }
    INDEX.write_text(json.dumps(index, ensure_ascii=False, indent=2), encoding="utf-8")

    lines = ["# GitHub 题库来源目录", "", f"生成时间：{index['generated_at']}", "", "原始仓库保存在 `github_sources/<repo>`，本目录只做索引，不覆盖原始数据。", "", "| 仓库 | 状态 | 许可证文件 | 可疑题库文件数 | 文件总数 |", "|---|---|---|---:|---:|"]
    for repo in repositories:
        license_info = repo.get("license") or {}
        license_text = license_info.get("first_line") or license_info.get("status") or "待核验"
        lines.append(f"| {repo['id']} | {repo.get('status', '')} | {license_text} | {repo.get('question_candidate_count', 0)} | {repo.get('file_count', 0)} |")
    lines += ["", "## 使用说明", "", "- `QUESTION_BANK_INDEX.json` 记录原始文件路径、大小、JSON 顶层结构、样例字段和题库候选标记。", "- `question_candidate` 仅代表文件看起来像题库文件，正式导入前仍需按来源和许可证人工复核。", "- GAOKAO-Bench 因 Windows 长路径问题保留了 Git 仓库目录，并额外恢复了 `gaokao-bench-data` 的 Data、README 和 LICENSE。", "- 题庄仓库主要是 API 适配器，下载结果不等于题目正文。"]
    CATALOG.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"index={INDEX}")
    print(f"catalog={CATALOG}")
    print(f"repositories={len(repositories)} files={len(all_files)} candidates={index['question_candidate_count']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

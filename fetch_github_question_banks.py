from __future__ import annotations

import json
import os
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RAW_ROOT = ROOT / "github_sources"
MANIFEST_PATH = ROOT / "repos.json"
REPORT_PATH = ROOT / "github_sources" / "INGEST_REPORT.json"


def run(command: list[str], cwd: Path | None = None) -> tuple[int, str]:
    process = subprocess.run(command, cwd=cwd, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return process.returncode, process.stdout[-6000:]


def read_license(repo_dir: Path) -> dict[str, str | None]:
    candidates = ["LICENSE", "LICENSE.md", "LICENSE.txt", "COPYING", "COPYING.md"]
    for name in candidates:
        path = repo_dir / name
        if path.exists():
            text = path.read_text(encoding="utf-8", errors="replace")
            return {"file": str(path.relative_to(repo_dir)), "first_line": text.splitlines()[0][:240] if text else "", "status": "found"}
    return {"file": None, "first_line": None, "status": "missing_or_named_differently"}


def count_files(repo_dir: Path) -> dict[str, int]:
    counts = {"json": 0, "csv": 0, "parquet": 0, "pdf": 0, "markdown": 0, "images": 0, "other": 0}
    for path in repo_dir.rglob("*"):
        if not path.is_file() or ".git" in path.parts:
            continue
        suffix = path.suffix.lower()
        if suffix == ".json": counts["json"] += 1
        elif suffix == ".csv": counts["csv"] += 1
        elif suffix in {".parquet", ".arrow"}: counts["parquet"] += 1
        elif suffix == ".pdf": counts["pdf"] += 1
        elif suffix in {".md", ".markdown"}: counts["markdown"] += 1
        elif suffix in {".png", ".jpg", ".jpeg", ".webp", ".gif"}: counts["images"] += 1
        else: counts["other"] += 1
    return counts


def main() -> int:
    RAW_ROOT.mkdir(parents=True, exist_ok=True)
    repos = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    report = {"generated_at": datetime.now(timezone.utc).isoformat(), "root": str(RAW_ROOT), "repositories": []}
    seen_urls: set[str] = set()
    for entry in repos:
        repo_id = entry["id"]
        target = RAW_ROOT / repo_id
        record = {**entry, "directory": str(target), "status": "pending"}
        if entry["url"] in seen_urls:
            record["status"] = "skipped_duplicate_url"
            report["repositories"].append(record)
            continue
        seen_urls.add(entry["url"])
        if (target / ".git").exists():
            code, output = run(["git", "-C", str(target), "pull", "--ff-only"])
            record["status"] = "updated" if code == 0 else "update_failed"
            record["git_output"] = output
        else:
            if target.exists():
                shutil.rmtree(target)
            code, output = run(["git", "clone", "--depth", "1", entry["url"], str(target)])
            record["status"] = "downloaded" if code == 0 else "clone_failed"
            record["git_output"] = output
        if target.exists():
            record["license"] = read_license(target)
            record["file_counts"] = count_files(target)
            head_code, head_output = run(["git", "-C", str(target), "rev-parse", "HEAD"])
            record["commit"] = head_output.strip() if head_code == 0 else None
        report["repositories"].append(record)
        print(f"[{record['status']}] {repo_id}")
    REPORT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Report: {REPORT_PATH}")
    return 0 if all(r["status"] not in {"clone_failed", "update_failed"} for r in report["repositories"]) else 1


if __name__ == "__main__":
    raise SystemExit(main())

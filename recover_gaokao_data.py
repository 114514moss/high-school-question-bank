from __future__ import annotations

import subprocess
import tarfile
from io import BytesIO
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT / "github_sources" / "gaokao-bench"
TARGET = ROOT / "github_sources" / "gaokao-bench-data"


def main() -> int:
    if not (REPO / ".git").exists():
        print("GAOKAO-Bench git repository is missing")
        return 1
    TARGET.mkdir(parents=True, exist_ok=True)
    process = subprocess.run(
        ["git", "-C", str(REPO), "archive", "--format=tar", "HEAD", "Data", "README.md", "README_EN.md", "LICENSE"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    if process.returncode != 0:
        print(process.stderr.decode("utf-8", errors="replace"))
        return process.returncode
    with tarfile.open(fileobj=BytesIO(process.stdout), mode="r:") as archive:
        archive.extractall(TARGET)
    print(f"Recovered GAOKAO data into {TARGET}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

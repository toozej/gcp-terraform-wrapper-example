#!/usr/bin/env python3
import subprocess
from pathlib import Path

def git(cmd, cwd=None):
    subprocess.run(cmd, cwd=cwd, check=True)

def fetch_repo(url: str, dest: Path, ref: str, dry_run: bool):
    if dry_run:
        print(f"DRY-RUN: would fetch {url} @ {ref}")
        return

    if not dest.exists():
        git(["git", "clone", url, str(dest)])
    git(["git", "fetch", "--tags"], cwd=dest)
    git(["git", "checkout", ref], cwd=dest)

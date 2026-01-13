#!/usr/bin/env python3
from pathlib import Path
from semver import Bump

def parse_version(s):
    major, minor, patch = map(int, s.strip().split("."))
    return major, minor, patch

def bump_version(current, bump: Bump):
    major, minor, patch = parse_version(current)
    if bump == Bump.MAJOR:
        return f"{major+1}.0.0"
    if bump == Bump.MINOR:
        return f"{major}.{minor+1}.0"
    return f"{major}.{minor}.{patch+1}"

def read_version(module_dir: Path):
    vfile = module_dir / "VERSION"
    if not vfile.exists():
        return "0.1.0"
    return vfile.read_text().strip()

def write_version(module_dir: Path, version: str, dry_run: bool):
    vfile = module_dir / "VERSION"
    if dry_run:
        print(f"DRY-RUN: would write VERSION {version} in {module_dir}")
        return
    vfile.write_text(version + "\n")

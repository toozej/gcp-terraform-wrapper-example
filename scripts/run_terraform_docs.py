#!/usr/bin/env python3
import subprocess
from pathlib import Path

def run_terraform_docs(module_dir: Path, dry_run=False):
    cmd = ["terraform-docs", "markdown", "table", "--output-file", "README.md", "--output-mode", "inject", str(module_dir)]
    if dry_run:
        print(f"DRY-RUN: would run terraform-docs in {module_dir}")
        return
    subprocess.run(cmd, check=True)
    print(f"terraform-docs updated README.md in {module_dir}")

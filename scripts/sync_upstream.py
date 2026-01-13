#!/usr/bin/env python3
import argparse
import json
from pathlib import Path

from fetch_upstream import fetch_repo
from extract_variables import parse_variables_tf
from versioning import read_version, write_version
from semver import classify_change, Bump
from generate_changelog import render_changelog
from run_terraform_docs import run_terraform_docs

MODULES_JSON = Path(__file__).resolve().parents[1] / "modules.json"

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--modules", help="Comma-separated list of modules")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    selected = args.modules.split(",") if args.modules else None
    registry = json.loads(MODULES_JSON.read_text())["modules"]
    targets = {k: v for k, v in registry.items() if not selected or k in selected}

    for name, cfg in targets.items():
        print(f"Processing {name}")
        # Fetch upstream
        cache_dir = Path(__file__).resolve().parents[1] / "upstream_cache" / name
        fetch_repo(cfg["repo"], cache_dir, cfg["ref"], args.dry_run)
        vars_tf = cache_dir / "variables.tf"
        variables = parse_variables_tf(vars_tf)
        spec_new = {"module_name": name, "upstream_source": cfg["repo"], "upstream_version": cfg["ref"], "variables": variables, "outputs": []}
        # Read previous spec if exists
        specs_dir = Path(__file__).resolve().parents[1] / "upstream_specs"
        specs_dir.mkdir(exist_ok=True)
        spec_path = specs_dir / f"{name}.json"
        spec_old = json.loads(spec_path.read_text()) if spec_path.exists() else None
        if not args.dry_run:
            spec_path.write_text(json.dumps(spec_new, indent=2))
        # Version bump
        module_dir = Path(__file__).resolve().parents[1] / "modules" / name
        current_version = read_version(module_dir)
        bump = classify_change(spec_old, spec_new) if spec_old else Bump.MINOR
        # Compute new version
        from versioning import bump_version
        new_version = bump_version(current_version, bump)
        write_version(module_dir, new_version, args.dry_run)
        # Changelog
        overrides = {}  # Could populate from policy
        render_changelog(module_dir, spec_old or {"variables": {}}, spec_new, overrides, args.dry_run)
        # Terraform-docs
        run_terraform_docs(module_dir, args.dry_run)

if __name__ == "__main__":
    main()

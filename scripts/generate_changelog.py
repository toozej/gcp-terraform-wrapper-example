#!/usr/bin/env python3
from datetime import date
from pathlib import Path

def diff_specs(old, new):
    added = set(new.get("variables", {})) - set(old.get("variables", {}))
    removed = set(old.get("variables", {})) - set(new.get("variables", {}))
    changed = []
    for k in set(old.get("variables", {})) & set(new.get("variables", {})):
        old_v = old["variables"][k]
        new_v = new["variables"][k]
        diffs = {}
        for f in ("type", "default"):
            if old_v.get(f) != new_v.get(f):
                diffs[f] = (old_v.get(f), new_v.get(f))
        if diffs:
            changed.append((k, diffs))
    return {"added": added, "removed": removed, "changed": changed}

def render_changelog(module_dir: Path, old, new, overrides={}, dry_run=False):
    changes = diff_specs(old, new)
    if not any(changes.values()):
        print("No changes detected")
        return
    today = date.today().isoformat()
    lines = [f"## [{today}]", "### Upstream"]
    for var in changes["added"]:
        lines.append(f"- Added variable `{var}`")
    for var in changes["removed"]:
        lines.append(f"- Removed variable `{var}`")
    for var, diffs in changes["changed"]:
        for field, (o, n) in diffs.items():
            lines.append(f"- Changed `{var}` {field}: `{o}` → `{n}`")
    if overrides:
        lines.append("### Wrapper Overrides")
        for var, note in overrides.items():
            lines.append(f"- `{var}`: {note}")
    changelog = module_dir / "CHANGELOG.md"
    if dry_run:
        print(f"DRY-RUN: would update {changelog}")
        return
    if changelog.exists():
        existing = changelog.read_text()
    else:
        existing = "# Changelog\n\n"
    changelog.write_text(existing + "\n".join(lines) + "\n")
    print(f"Updated {changelog}")

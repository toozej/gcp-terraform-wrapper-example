#!/usr/bin/env python3
from enum import IntEnum

class Bump(IntEnum):
    PATCH = 1
    MINOR = 2
    MAJOR = 3

def classify_change(old, new):
    bump = Bump.PATCH
    old_vars = old.get("variables", {})
    new_vars = new.get("variables", {})

    removed = set(old_vars) - set(new_vars)
    if removed:
        return Bump.MAJOR

    added = set(new_vars) - set(old_vars)
    if added:
        bump = max(bump, Bump.MINOR)

    for name in old_vars.keys() & new_vars.keys():
        old_v = old_vars[name]
        new_v = new_vars[name]
        if old_v.get("type") != new_v.get("type"):
            return Bump.MAJOR
        if old_v.get("default") != new_v.get("default"):
            bump = max(bump, Bump.MINOR)

    return bump

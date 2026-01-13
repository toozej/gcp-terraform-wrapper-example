#!/usr/bin/env python3
import re
from pathlib import Path
from typing import Dict, Any

VAR_START = re.compile(r'^variable\s+\"([^\"]+)\"')
ATTR = re.compile(r'^\s*(\w+)\s*=\s*(.+)$')

def parse_variables_tf(path: Path) -> Dict[str, Any]:
    variables: Dict[str, Any] = {}
    current: Dict[str, Any] = None
    brace_depth = 0

    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue

        if current is None:
            match = VAR_START.match(line)
            if match:
                current = {"type": None, "description": "", "default": None, "required": True}
                name = match.group(1)
                variables[name] = current
                brace_depth = 1
            continue

        brace_depth += line.count("{") - line.count("}")

        attr = ATTR.match(line)
        if attr:
            key, value = attr.groups()
            value = value.strip().rstrip(",")

            if key == "type":
                current["type"] = value
            elif key == "description":
                current["description"] = value.strip('"')
            elif key == "default":
                current["default"] = value
                current["required"] = False

        if brace_depth == 0:
            current = None

    return variables

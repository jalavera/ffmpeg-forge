#!/usr/bin/env python3
"""Bundle a MacPorts libgdiplus (+x11) and its /opt/local dylib dependencies."""
from pathlib import Path
import re
import shutil
import subprocess
import sys

source = Path(sys.argv[1]).resolve()
destination = Path(sys.argv[2]).resolve()
destination.mkdir(parents=True, exist_ok=True)

def dependencies(path):
    out = subprocess.check_output(["otool", "-L", str(path)], text=True)
    result = []
    for line in out.splitlines()[1:]:
        match = re.match(r"\s+(.+?) \(compatibility version", line)
        if match:
            result.append(match.group(1))
    return result

queue = [source]
copied = {}
while queue:
    current = queue.pop()
    if current in copied:
        continue
    target = destination / current.name
    if not target.exists():
        shutil.copy2(current, target)
    copied[current] = target
    for dep in dependencies(current):
        candidate = None
        if dep.startswith("/opt/local/"):
            p = Path(dep)
            if p.is_file():
                candidate = p
        elif dep.startswith("@rpath/"):
            p = Path("/opt/local/lib") / dep.split("/", 1)[1]
            if p.is_file():
                candidate = p
        if candidate and candidate not in copied:
            queue.append(candidate)

# Rewrite all MacPorts absolute install names to sibling-relative references.
for original, bundled in copied.items():
    for dep in dependencies(original):
        name = None
        if dep.startswith("/opt/local/") and Path(dep).name in {p.name for p in copied}:
            name = Path(dep).name
        elif dep.startswith("@rpath/"):
            base = dep.split("/", 1)[1]
            if any(p.name == base for p in copied):
                name = base
        if name:
            subprocess.check_call([
                "install_name_tool", "-change", dep, "@loader_path/" + name,
                str(bundled)
            ])
    subprocess.check_call([
        "install_name_tool", "-id", "@rpath/" + bundled.name, str(bundled)
    ])

print(f"Bundled {len(copied)} MacPorts dylibs into {destination}")

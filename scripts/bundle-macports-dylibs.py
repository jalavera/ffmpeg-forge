#!/usr/bin/env python3
"""Bundle non-system Mach-O dylib dependencies from MacPorts and Intel Homebrew."""
from pathlib import Path
import os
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

def resolve(dep):
    if dep.startswith(("/opt/local/", "/usr/local/")):
        p = Path(dep)
        if p.is_file():
            return p.resolve()
    if dep.startswith("@rpath/"):
        name = dep.split("/", 1)[1]
        candidates = [Path("/opt/local/lib") / name, Path("/usr/local/lib") / name]
        candidates += list(Path("/usr/local/opt").glob("*/lib/" + name))
        candidates += list(Path("/usr/local/Cellar").glob("*/*/lib/" + name))
        for p in candidates:
            if p.is_file():
                return p.resolve()
    return None

queue = [(source, True)]
copied = {}
while queue:
    current, is_root = queue.pop()
    if current in copied:
        continue
    is_dylib = "dynamically linked shared library" in subprocess.check_output(
        ["file", str(current)], text=True
    )
    target = current if is_root else destination / current.name
    if not is_root:
        if not target.exists():
            shutil.copy2(current, target)
    copied[current] = (target, is_dylib)
    for dep in dependencies(current):
        candidate = resolve(dep)
        if candidate and candidate not in copied:
            queue.append((candidate, False))

# Rewrite references to bundled dependencies to relative install names. A root outside the
# destination (Runtime/bin/ffmpeg) points into it, so no DYLD_LIBRARY_PATH is needed.
def reference(target, name):
    folder = os.path.relpath(destination, target.parent)
    return "@loader_path/" + (name if folder == "." else f"{folder}/{name}")

names = {original.name for original, (target, _) in copied.items() if target != original}
for original, (target, is_dylib) in copied.items():
    for dep in dependencies(original):
        candidate = resolve(dep)
        if candidate and candidate.name in names:
            subprocess.check_call([
                "install_name_tool", "-change", dep, reference(target, candidate.name),
                str(target)
            ])
    if is_dylib:
        subprocess.check_call([
            "install_name_tool", "-id", "@rpath/" + target.name, str(target)
        ])

print(f"Bundled {len(names)} non-system dylibs for {source.name} into {destination}")

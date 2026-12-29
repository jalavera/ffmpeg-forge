#!/usr/bin/env python3
"""Assemble the macOS base package of FFmpeg Forge.

Upstream published 2027.0 for Windows x64 only. The program itself is the same
AnyCPU C# assembly on every system and keeps its macOS code paths, so the base is:
  - the two programs compiled from the 2027.0 source (Source/build.sh);
  - the portable data files and source of the 2027.0 package;
  - the included AI models, with a helper compiled for Intel and the Intel ONNX Runtime;
  - the macOS launcher and .app wrappers of the 4.2 Apple Silicon package.

usage: prepare-base-package.py <2027.0 dir> <4.2 macOS dir> <compiled dir> <output dir> <version>
The compiled dir holds the two .exe files, ForgeWinky, libonnxruntime.dylib and libforgesound.dylib.
"""
from pathlib import Path
import plistlib
import shutil
import sys

windows, mac, compiled, out = map(Path, sys.argv[1:5])
version = sys.argv[5]
LAUNCHER_VERSION = "4.2"

if out.exists():
    raise SystemExit(f"{out} already exists")
out.mkdir(parents=True)

for name in ("FFmpegForge.exe", "ForgeDownloader.exe"):
    shutil.copy2(compiled / name, out / name)

# Portable, platform-independent files (no Windows executables or .bat installers).
for name in ("Pipelines", "Plugins", "VE-presets", "models", "steppe", "mirnet", "Source"):
    shutil.copytree(windows / name, out / name)
for name in ("portable.txt", "LICENSE-GPL-3.0.txt", "SECURITY.md", "SHADER_LICENSES.txt",
             "THIRD-PARTY-NOTICES.txt", "RELEASE-NOTES-5.0.md", "RELEASE-NOTES-5.1.md", f"RELEASE-NOTES-{version}.md"):
    shutil.copy2(windows / name, out / name)

# WinkyUpscaler 2: models and licences of upstream, without the Windows binaries.
shutil.copytree(windows / "winky", out / "winky", ignore=shutil.ignore_patterns("*.dll", "*.exe"))
for name in ("ForgeWinky", "libonnxruntime.dylib"):
    shutil.copy2(compiled / name, out / "winky" / name)
    (out / "winky" / name).chmod(0o755)

# Files of this repository: installer of the AI runtime and live sound for Intel Macs.
repo = Path(__file__).resolve().parent.parent
shutil.copytree(repo / "installers", out / "installers")
shutil.copy2(compiled / "libforgesound.dylib", out / "libforgesound.dylib")
shutil.copy2(repo / "native/FFmpegForge.exe.config", out / "FFmpegForge.exe.config")
(out / "Source/macos-intel").mkdir()
shutil.copy2(repo / "native/forgesound.c", out / "Source/macos-intel/forgesound.c")

for name in ("FFmpeg Forge.app", "Forge Downloader.app"):
    shutil.copytree(mac / name, out / name)
    plist = out / name / "Contents/Info.plist"
    data = plistlib.loads(plist.read_bytes())
    data["CFBundleVersion"] = data["CFBundleShortVersionString"] = version
    plist.write_bytes(plistlib.dumps(data))

text = (mac / "FFmpegForge.command").read_text()
marker = f"FFmpeg Forge {LAUNCHER_VERSION}"
if marker not in text:
    raise SystemExit("Could not locate the version in the upstream launcher")
(out / "FFmpegForge.command").write_text(text.replace(marker, f"FFmpeg Forge {version}"))

# The Windows archive marks many files read-only, which makes "xattr -dr" fail on macOS.
for path in out.rglob("*"):
    path.chmod(path.stat().st_mode | 0o200)
print(f"Base package {version} ready in {out}")

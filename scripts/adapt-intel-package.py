#!/usr/bin/env python3
from pathlib import Path
import plistlib
import sys

app = Path(sys.argv[1])
launcher = app / "FFmpegForge.command"
s = launcher.read_text()

s = s.replace("Apple Silicon", "Intel x86_64")
s = s.replace("M1 to M5 and later", "Intel processors")
old_arch = 'if [ "$(uname -m)" != "arm64" ] && [ "$(sysctl -n hw.optional.arm64 2>/dev/null)" != "1" ]; then'
if old_arch not in s:
    raise SystemExit("Could not locate upstream architecture guard")
s = s.replace(old_arch, 'if [ "$(uname -m)" != "x86_64" ]; then', 1)

start = s.index("# 1. Mono")
end = s.index("# 2. XQuartz", start)
mono_block = """# 1. Bundled Mono runtime (Intel x86_64)
MONO_PREFIX="$HERE/Runtime/Mono.framework/Versions/Current"
MONO="$MONO_PREFIX/bin/mono"
if [ ! -x "$MONO" ]; then
  alert "The bundled Mono runtime is missing or incomplete. Re-download the FFmpeg Forge Intel package."
  exit 1
fi
if ! file -L "$MONO" 2>/dev/null | grep -q "x86_64"; then
  alert "The bundled Mono runtime is not an Intel x86_64 build."
  exit 1
fi
export MONO_PREFIX
export MONO_CFG_DIR="$MONO_PREFIX/etc"
export MONO_GAC_PREFIX="$MONO_PREFIX"
export PATH="$MONO_PREFIX/bin:$PATH"
# The stock macOS WinForms backend uses Carbon and is not usable by 64-bit Mono.
# Force the X11 backend; the bundled libgdiplus is built with MacPorts +x11.
export MONO_MWF_MAC_FORCE_X11=1
export DYLD_LIBRARY_PATH="$HERE/Runtime/lib:$MONO_PREFIX/lib:/opt/X11/lib:${DYLD_LIBRARY_PATH:-}"

"""
s = s[:start] + mono_block + s[end:]

old_install = "  brew install mono mono-libgdiplus ffmpeg || return 1\n  brew install --cask xquartz || return 1"
new_install = "  brew install ffmpeg || return 1\n  brew install --cask xquartz || return 1"
if old_install not in s:
    raise SystemExit("Could not locate dependency installer block")
s = s.replace(old_install, new_install, 1)
s = s.replace("install Mono, libgdiplus, FFmpeg and XQuartz with Homebrew",
              "install FFmpeg and XQuartz with Homebrew")
# Remove any upstream fallback assignment; the bundled path is set in mono_block.
s = "\n".join(
    line for line in s.splitlines()
    if not line.strip().startswith("export DYLD_FALLBACK_LIBRARY_PATH=")
) + "\n"
fallback_anchor = 'export DYLD_LIBRARY_PATH="$HERE/Runtime/lib:$MONO_PREFIX/lib:/opt/X11/lib:${DYLD_LIBRARY_PATH:-}"'
if fallback_anchor not in s:
    raise SystemExit("Could not locate bundled DYLD library path")
s = s.replace(
    fallback_anchor,
    fallback_anchor + '\\nexport DYLD_FALLBACK_LIBRARY_PATH="$HERE/Runtime/lib:$MONO_PREFIX/lib:/opt/X11/lib:/usr/local/lib:/usr/lib"',
    1,
)
s = s.replace("native Intel x86_64 build from Homebrew first", "bundled Intel x86_64 runtime")
if "/opt/homebrew" in s or "brew install mono" in s or "mono-libgdiplus" in s:
    raise SystemExit("Launcher still contains an external Mono/Homebrew dependency")
launcher.write_text(s)

for relative in (
    "FFmpeg Forge.app/Contents/Info.plist",
    "Forge Downloader.app/Contents/Info.plist",
):
    path = app / relative
    data = plistlib.loads(path.read_bytes())
    data["LSArchitecturePriority"] = ["x86_64"]
    path.write_bytes(plistlib.dumps(data))

readme = """FFmpeg Forge 4.2 — macOS Intel x86_64 (experimental)
===================================================

Mono 6.12.0 is bundled inside Runtime/Mono.framework. Homebrew is not needed
to install Mono or libgdiplus.

Requirements:
  - Intel Mac (x86_64), macOS 14 or newer
  - XQuartz (required by the upstream Windows Forms/X11 interface)
  - FFmpeg and ffprobe (Homebrew can install these with: brew install ffmpeg)

First start:
  1. Install XQuartz from https://www.xquartz.org and log out/in once.
  2. Install FFmpeg, or configure an existing FFmpeg location in the app.
  3. Remove quarantine if macOS blocks the downloaded folder:
     xattr -dr com.apple.quarantine /path/to/FFmpegForge-4.2-macOS-Intel
  4. Open FFmpeg Forge.app.

--install-deps installs only FFmpeg and XQuartz; Mono is already bundled.

This is an experimental Intel adaptation, not an upstream-supported build.
The bundled Mono framework is Intel x86_64. Windows Forms is forced onto the
X11 backend. libgdiplus is built with MacPorts' +x11 variant and its MacPorts
dylib dependencies are bundled. GUI startup still needs a real Intel Mac test.
AI/CUDA, NVIDIA and Windows-only features remain unavailable as documented
upstream. The downloader's Deno component may be Apple-Silicon-specific and
is not verified.

Upstream: https://github.com/Aaronstanley78/FFmpeg-Forge-Desktop
Release: 4.2
"""
(app / "README-INTEL-SELF-CONTAINED.txt").write_text(readme)

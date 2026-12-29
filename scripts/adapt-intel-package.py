#!/usr/bin/env python3
from pathlib import Path
import plistlib
import sys

app = Path(sys.argv[1])
version = sys.argv[2]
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
export PATH="$HERE/Runtime/bin:$MONO_PREFIX/bin:$PATH"
# The stock macOS WinForms backend uses Carbon and is not usable by 64-bit Mono.
# Force the X11 backend; the bundled libgdiplus is built with MacPorts +x11.
export MONO_MWF_MAC_FORCE_X11=1
# Runtime/override holds only libgdiplus and libX11. Never put Runtime/lib or ffmpeg-lib
# here: their libiconv would replace the system one and Mono aborts (_iconv not found).
export DYLD_LIBRARY_PATH="$HERE/Runtime/override"

"""
s = s[:start] + mono_block + s[end:]

old_install = "  brew install mono mono-libgdiplus ffmpeg || return 1\n  brew install --cask xquartz || return 1"
new_install = "  brew install --cask xquartz || return 1"
if old_install not in s:
    raise SystemExit("Could not locate dependency installer block")
s = s.replace(old_install, new_install, 1)
s = s.replace("install Mono, libgdiplus, FFmpeg and XQuartz with Homebrew",
              "install XQuartz with Homebrew")
# Remove any upstream fallback assignment; the bundled path is set in mono_block.
s = "\n".join(
    line for line in s.splitlines()
    if not line.strip().startswith("export DYLD_FALLBACK_LIBRARY_PATH=")
) + "\n"
fallback_anchor = 'export DYLD_LIBRARY_PATH="$HERE/Runtime/override"'
if fallback_anchor not in s:
    raise SystemExit("Could not locate bundled DYLD library path")
s = s.replace(
    fallback_anchor,
    fallback_anchor + '\nexport DYLD_FALLBACK_LIBRARY_PATH="$HERE/Runtime/lib:$MONO_PREFIX/lib:/opt/X11/lib:/usr/lib"',
    1,
)
s = s.replace("native Intel x86_64 build from Homebrew first", "bundled Intel x86_64 runtime")
old_ffmpeg = """# 3. FFmpeg: native Intel x86_64 build from Homebrew (ffmpeg + ffprobe)
if [ -x /opt/homebrew/bin/ffmpeg ] && [ -x /opt/homebrew/bin/ffprobe ]; then
  export FORGE_FFMPEG=/opt/homebrew/bin/ffmpeg
else
  alert "FFmpeg is not installed. FFmpeg Forge uses the native Intel x86_64 FFmpeg from Homebrew:
  brew install ffmpeg

FFmpeg Forge starts now; choose \\"FFmpeg location...\\" if you have FFmpeg somewhere else."
fi"""
new_ffmpeg = """# 3. Bundled native Intel x86_64 FFmpeg and ffprobe
FORGE_FFMPEG="$HERE/Runtime/bin/ffmpeg"
FORGE_FFPROBE="$HERE/Runtime/bin/ffprobe"
if [ ! -x "$FORGE_FFMPEG" ] || [ ! -x "$FORGE_FFPROBE" ]; then
  alert "The bundled Intel FFmpeg/ffprobe tools are missing. Re-download the complete FFmpeg Forge Intel package."
  exit 1
fi
if ! file -L "$FORGE_FFMPEG" 2>/dev/null | grep -q "x86_64"; then
  alert "The bundled FFmpeg executable is not an Intel x86_64 build."
  exit 1
fi
if ! file -L "$FORGE_FFPROBE" 2>/dev/null | grep -q "x86_64"; then
  alert "The bundled ffprobe executable is not an Intel x86_64 build."
  exit 1
fi
export FORGE_FFMPEG"""
if old_ffmpeg not in s:
    raise SystemExit("Could not locate FFmpeg launcher text template")
s = s.replace(old_ffmpeg,new_ffmpeg,1)
if "brew install ffmpeg" in s or "/opt/homebrew/bin/ffmpeg" in s:
    raise SystemExit("External FFmpeg reference remains in adapter")
if "brew install mono" in s or "brew install mono-libgdiplus" in s:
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

readme = """FFmpeg Forge @VERSION@ — macOS Intel x86_64 (experimental)
===================================================

Mono 6.12.0, FFmpeg and ffprobe are bundled inside Runtime. Homebrew is not needed
to install these components.

Requirements:
  - Intel Mac (x86_64), macOS 14 or newer
  - XQuartz (required by the upstream Windows Forms/X11 interface)

First start:
  1. Install XQuartz from https://www.xquartz.org and log out/in once.
  2. FFmpeg and ffprobe are supplied in Runtime/bin.
  3. Remove quarantine if macOS blocks the downloaded folder:
     xattr -dr com.apple.quarantine /path/to/FFmpegForge-@VERSION@-macOS-Intel
  4. Open FFmpeg Forge.app.

--install-deps installs only XQuartz; Mono, FFmpeg and ffprobe are bundled.

This is an experimental Intel adaptation, not an upstream-supported build.
The bundled Mono framework is Intel x86_64. Windows Forms is forced onto the
X11 backend. libgdiplus is built with MacPorts' +x11 variant and its MacPorts
dylib dependencies are bundled. Each build is started on an Intel Mac runner
with a virtual display before it is published.
CUDA, NVIDIA and Windows-only features remain unavailable as documented
upstream. The downloader installs yt-dlp_macos and the x86_64 build of Deno.

Upstream published 2027.0 for Windows only (its own macOS edition stops at 5.0). FFmpegForge.exe and ForgeDownloader.exe
are compiled from the 2027.0 source (in Source) with small changes for Intel Macs: the
AI runtime can be installed, the live sound works, and the rounded cards no longer
use a window region, which made libgdiplus run out of memory and closed the program.
The launcher and the .app wrappers come from the 4.2 macOS package.

Included AI models: WinkyUpscaler 2, Steppe 2.1 and MIRNet-v2 (non-commercial use
only). They run on the processor: fine for pictures, very slow for videos. They need
macOS 13.4 or newer. Their helper, winky/ForgeWinky, is compiled for Intel from
Source/winkyhelper and uses ONNX Runtime 1.23.2 (Microsoft, MIT).

OpenModelDB (664 models) and Stem Studio need the AI runtime (Python and PyTorch 2.2.2,
the last version for Intel Macs; about 500 MB to download). FFmpeg Forge offers to
install it in Terminal the first time, or run installers/install_ai_runtime_macos.sh.
Everything stays in this folder (AI-Denoiser, AI-Shared, models). These tools also run
on the processor: separating a song can take much longer than the song itself. Each
model keeps the licence of its author; many are for non-commercial use only.

Not available on macOS: Forge Player, forge-engine, dovi_tool and the AI engines that
need Windows or an NVIDIA GPU. The changes are listed in RELEASE-NOTES-5.0.md,
RELEASE-NOTES-5.1.md and RELEASE-NOTES-2027.0.md.

Upstream: https://github.com/Aaronstanley78/FFmpeg-Forge-Desktop
Release: @VERSION@
""".replace("@VERSION@", version)
(app / "README-INTEL-SELF-CONTAINED.txt").write_text(readme)

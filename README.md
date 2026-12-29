# FFmpeg Forge — macOS Intel

Work in progress: prepare and validate an Intel (x86_64) macOS package based on the upstream FFmpeg Forge 2027.0 source.

## Current investigation

- Upstream release: [2027.0](https://github.com/Aaronstanley78/FFmpeg-Forge-Desktop/releases/tag/2027.0), published for Windows x64 only.
- Both programs are compiled here from the 2027.0 source shipped inside `FFmpegForge-2027.0-Portable-Windows-x64.rar`, with the fixes in `patches/`.
- The AI helper `ForgeWinky` is compiled for Intel and uses ONNX Runtime 1.23.2, the last version with an official Intel Mac library.
- `installers/install_ai_runtime_macos.sh` installs Python 3.12 and PyTorch 2.2.2 (the last version for Intel Macs) inside the program folder, for OpenModelDB, Stem Studio and the AI Denoiser. It is optional.
- `native/forgesound.c` is the live sound of the 5.0 macOS package of upstream, compiled for Intel.
- The macOS launcher and `.app` wrappers come from `FFmpegForge-4.2-Portable-macOS-AppleSilicon.rar` and are adapted to Intel. The 5.0 macOS package of upstream uses a native arm64 runtime instead of Mono, so it is not used.
- The upstream C# application targets .NET Framework 4.5 / C# 5 and is built as `AnyCPU`; the build script uses Mono reference assemblies.
- The application source contains macOS-specific paths and platform detection. That is encouraging, but it does not prove that the published ARM64 package can be reproduced unchanged on Intel.
- Native executables and libraries (FFmpeg, FFprobe, libmpv if bundled, and the Rust process engine if used) must be checked separately for x86_64 compatibility.

## Build

The GitHub Actions workflow runs on an Intel macOS runner. It checks the hashes of the upstream packages, compiles the programs, bundles Mono, libgdiplus, FFmpeg and ffprobe, and packs everything as one `.7z`. If the finished package starts, converts a clip, installs the AI runtime and runs the AI models on the runner, it is published in [Releases](https://github.com/jalavera/ffmpeg-forge/releases).

## Target

A portable macOS x86_64 package, tested on an Intel Mac, with its runtime requirements and unsupported hardware-specific features documented.

## Upstream project and licence

Source project: https://github.com/Aaronstanley78/FFmpeg-Forge-Desktop

The upstream project is distributed under GNU GPL v3. This repository's porting work will retain the upstream copyright notices and applicable licence files when source code is added.

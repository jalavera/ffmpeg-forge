# FFmpeg Forge — macOS Intel

Work in progress: prepare and validate an Intel (x86_64) macOS package based on the upstream FFmpeg Forge 4.3 source.

## Current investigation

- Upstream release: [4.3](https://github.com/Aaronstanley78/FFmpeg-Forge-Desktop/releases/tag/4.3), published for Windows x64 only.
- Both programs are compiled here from the 4.3 source shipped inside `FFmpegForge-4.3-Portable-Windows-x64.rar`, with the fixes in `patches/`. The `4.3` git tag upstream still holds older sources (3.0.1.5), so it is not used.
- The macOS launcher and `.app` wrappers come from `FFmpegForge-4.2-Portable-macOS-AppleSilicon.rar`, the last macOS package upstream, and are adapted to Intel.
- The upstream C# application targets .NET Framework 4.5 / C# 5 and is built as `AnyCPU`; the build script uses Mono reference assemblies.
- The application source contains macOS-specific paths and platform detection. That is encouraging, but it does not prove that the published ARM64 package can be reproduced unchanged on Intel.
- Native executables and libraries (FFmpeg, FFprobe, libmpv if bundled, and the Rust process engine if used) must be checked separately for x86_64 compatibility.

## Build

The GitHub Actions workflow runs on an Intel macOS runner. It checks the hashes of the upstream packages, compiles the programs, bundles Mono, libgdiplus, FFmpeg and ffprobe, validates the package and uploads it as the artifact `FFmpegForge-4.3-bN-macOS-Intel-self-contained.7z` (N is the build number). The package is only uploaded if it starts and converts a clip on the runner.

## Target

A portable macOS x86_64 package, tested on an Intel Mac, with its runtime requirements and unsupported hardware-specific features documented.

## Upstream project and licence

Source project: https://github.com/Aaronstanley78/FFmpeg-Forge-Desktop

The upstream project is distributed under GNU GPL v3. This repository's porting work will retain the upstream copyright notices and applicable licence files when source code is added.

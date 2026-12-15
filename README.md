# FFmpeg Forge — macOS Intel

Work in progress: prepare and validate an Intel (x86_64) macOS package based on the upstream FFmpeg Forge 4.2 source.

## Current investigation

- Upstream release: [4.2](https://github.com/Aaronstanley78/FFmpeg-Forge-Desktop/releases/tag/4.2).
- Published macOS package: `FFmpegForge-4.2-Portable-macOS-AppleSilicon.rar` (2,787,687 bytes).
- The upstream C# application targets .NET Framework 4.5 / C# 5 and is built as `AnyCPU`; the build script uses Mono reference assemblies.
- The application source contains macOS-specific paths and platform detection. That is encouraging, but it does not prove that the published ARM64 package can be reproduced unchanged on Intel.
- Native executables and libraries (FFmpeg, FFprobe, libmpv if bundled, and the Rust process engine if used) must be checked separately for x86_64 compatibility.

## First milestone

The initial GitHub Actions workflow downloads and inventories the official ARM64 archive and checks the architecture of the binaries produced by the upstream build on an Intel macOS runner. It is an investigation workflow, not yet a distributable release.

No upstream release asset is modified or redistributed by this repository at this stage.

## Target

A portable macOS x86_64 package, tested on an Intel Mac, with its runtime requirements and unsupported hardware-specific features documented.

## Upstream project and licence

Source project: https://github.com/Aaronstanley78/FFmpeg-Forge-Desktop

The upstream project is distributed under GNU GPL v3. This repository's porting work will retain the upstream copyright notices and applicable licence files when source code is added.

Unofficial build of [FFmpeg Forge 5.1](https://github.com/Aaronstanley78/FFmpeg-Forge-Desktop/releases/tag/5.1) for Intel Macs. The upstream author publishes 5.1 for Windows only.

**Install**

1. Install [XQuartz](https://www.xquartz.org), then log out and back in (only once).
2. Extract `@FILE@`.
3. Remove the quarantine in Terminal: `xattr -dr com.apple.quarantine /path/to/FFmpegForge-5.1-macOS-Intel`
4. Open `FFmpeg Forge.app`.

Mono, FFmpeg and ffprobe are included.

**New since 4.3**

- The new interface and studios of 5.0.
- Three AI models included: WinkyUpscaler 2, Steppe 2.1 and MIRNet-v2 (**non-commercial use only**). On a Mac they run on the processor: fine for pictures, very slow for videos. macOS 13.4 or later.

**Not available on macOS:** Forge Player, and the AI engines that need Windows or an NVIDIA card.

**Tested before publishing** on an Intel Mac runner with a virtual display: the window opens, a clip is converted, and each AI model enlarges a picture.

Licence: GNU GPL v3. The source, with the small macOS fix from `patches/`, is in the `Source` folder of the package.

SHA-256: `@SHA@`

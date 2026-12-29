Unofficial build of [FFmpeg Forge 2027.0](https://github.com/Aaronstanley78/FFmpeg-Forge-Desktop/releases/tag/2027.0) for Intel Macs. The upstream author publishes this version for Windows only.

**Install**

1. Install [XQuartz](https://www.xquartz.org), then log out and back in (only once).
2. Extract `@FILE@`.
3. Remove the quarantine in Terminal: `xattr -dr com.apple.quarantine /path/to/FFmpegForge-2027.0-macOS-Intel`
4. Open `FFmpeg Forge.app`.

Mono, FFmpeg and ffprobe are included.

**New since 5.1**

- **OpenModelDB:** 664 AI models to enlarge and repair pictures and videos, downloaded one by one.
- **Stem Studio:** separates the voices and instruments of a song.
- Both need the **AI runtime**, which is optional: the program offers to install it the first time you use them (about 500 MB, in Terminal). Everything stays inside the program folder.
- Live sound now works on the Mac in Stem Studio and Forge Studio.

**Good to know**

- On an Intel Mac, all the AI runs on the processor: fine for pictures, very slow for videos. Separating a song can take much longer than the song itself.
- PyTorch 2.2.2 is used, the last version for Intel Macs. Not every OpenModelDB model has been tried with it.
- Each model keeps the licence of its author. Many are for **non-commercial use only**, MIRNet-v2 (included) among them.
- Needs macOS 14 or later.
- Not available on macOS: Forge Player, the Explorer menu, and the AI engines that need Windows or an NVIDIA card.

**Tested before publishing** on an Intel Mac runner with a virtual display: the window opens, a clip is converted, the included AI models run, the AI runtime is installed, an OpenModelDB model enlarges a picture, and Stem Studio separates a sound. Sound output itself could not be listened to there.

Licence: GNU GPL v3. The source, with the changes from `patches/`, is in the `Source` folder of the package.

SHA-256: `@SHA@`

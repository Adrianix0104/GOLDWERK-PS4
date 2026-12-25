# PS4 video hardware integration – research, not shipped

Current GOLDWERK v0.2 CPU package decodes in software with GStreamer/FFmpeg. Source for this conclusion: OrbisWeb v1.10 scripts/build-media.sh and scripts/build-webkit.sh. Video decode acceleration is distinct from page GPU composition; enabling WebGL alone will not enable a hardware decoder.

A potential native decoder API is libSceVideodec2. The MIT-licensed Jaja Video Player reports hardware H.264/HEVC playback on PS4 Pro (https://github.com/dartheniak/jaja-video-player, README.md, src/player.h). It resolves the module's API at runtime, manages CPU/GPU memory and frame buffers, and uses its own playback pipeline. This is evidence of a candidate interface, not proof it works inside WebKit's child processes or on the user's PS4 Slim firmware. No player source or proprietary library is being copied into this update.

Proposed milestones:
1. Independent PS4 test program: check official system module availability and required H.264 symbols, cleanly return if unavailable. No firmware modifications, no account, no network.
2. With a generated, non-copyrighted short H.264 test clip, verify decoder lifecycle, frame count, timestamps, allocation bounds and clean release. Measure dropped frames on the actual Slim.
3. Build a static GStreamer video decoder element, negotiate H.264 access units and supported output pixel format, manage bounded frame buffers and timestamps, implement flush, seek and format changes; ensure software fallback if initialization fails.
4. Register the element in the static GStreamer build and test MSE via WebKit in the proper child process. Confirm safe allocation and cleanup across tabs. Keep CPU software decoding for unsupported formats.
5. Separately test GPU composition and video upload/readback costs. Only then consider WebRTC; current WebKit build disables MediaStream, WebCodecs and GStreamer WebRTC.

GPU source preflight: .github/workflows/goldwerk-gpu-probe.yml checks generic Zink driver patches against the pinned Mesa and OrbisWeb source. Passing it will not establish GPU rendering, video decode or cloud gaming functionality.

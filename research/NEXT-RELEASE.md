# GOLDWERK – next bundled release (target 0.3)

The user wants fewer full builds because the WebKit compilation is slow. Let 0.2 finish (run 51862291614); do not trigger another full browser build until the staged changes and prerequisite tests are ready.

## Planned bundle
- German main menu: Browser, YouTube, Xbox Cloud Gaming, media player, file manager, settings (existing local features only where available).
- Native cloud-client launch option for separately installed Nexo X4 (NEXO00001). First verify normal PS4 application launch from GOLDWERK, handle missing app or failed launch, and avoid arbitrary title IDs or launching from ordinary websites. Never bundle account tokens or proprietary code. No claim that the browser closes/frees RAM until verified on hardware.
- Browser/cache management: keep only required active modules, close/sleep inactive tabs, maintain optional diagnostic RAM and video counters. Preserve user data and settings. Test the actual Slim before claiming memory savings.
- GPU acceleration: source compatibility probe 51862551725 passed for Mesa/Zink and OrbisWeb EGL patches. Next compile/link in a distinct GPU test stage. Only enable GPU in release if validated, retaining CPU fallback.
- Hardware video decode: separate native H.264 proof on PS4, then GStreamer integration only if supported and tested. GPU graphics alone is not hardware decoding.
- 0.2 YouTube test results inform quality caps and playback changes.

## Build strategy
Stage changes without changing the active full-build workflow. Use low-cost source/JS/host checks first, then one frozen release candidate full build after prerequisites. The current workflow skipped saving the full CPU WebKit tree in 0.1 because it exceeded the cache threshold. Investigate packaging the necessary compiled archives and generated headers in a smaller reusable cache; verify linking and correct invalidation before relying on it. Do not promise faster builds until measured. Prefer an explicit workflow dispatch for the full build after staging. No changes to the running 0.2 workflow in this planning commit.

GPU source patch success is not a GPU compile, PKG or PS4 run. Unfinished hardware or cloud functionality must be accurately labeled. No new build was started by creating this document.

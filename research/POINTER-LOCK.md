# GOLDWERK Gaming: Pointer Lock compatibility (research, not shipped)

User test of 0.3.0 on PS4 Slim, 2026-12-29: a browser game reports missing Pointer Lock for mouse aiming and separately warns about GPU acceleration. Do not copy or modify game assets, spoof support, or bypass a site's checks. Implement the standard browser capability itself.

## Verified source findings
- GOLDWERK Gaming builds WPE WebKit 2.54.2; its upstream PS4 build command does not explicitly enable ENABLE_POINTER_LOCK.
- WPE WebKit 2.54 introduced initial, opt-in support. In the exact 2.54.2 source, Source/cmake/WebKitFeatures.cmake defines ENABLE_POINTER_LOCK PRIVATE OFF; OptionsWPE.cmake does not override it.
- OrbisWeb v1.10 app/src/ui/browser.cpp already allows the WebKit pointer-lock permission request, but this alone cannot enable the browser API or perform the lock.
- Its custom WispView in app/src/ui/platform.cpp subclass of WPEView has no lock_pointer/unlock_pointer hooks. WPEView's native contract requires both hooks to report real success and deliver relative movement.
- Current page_pointer computes movement as differences between current and previous pointer coordinates. Native uncapped mouse deltas must be routed to the locked active view so the cursor reaching a screen edge does not stop aiming.
- The GPU warning is independent. First check real context and pixel result in Options > GOLDWERK Gaming; CPU + GPU (or GPU) plus WebGL 1 and 2 enabled, then restart within the app. A site may still report software rendering or misidentify an anonymized renderer.

## Proposed staged implementation
1. Add small isolated host tests for lock ownership, failed requests, relative deltas, focus/tab transitions and release. No fake JavaScript requestPointerLock implementation.
2. Native WispView lock/unlock callbacks: permit only current visible focused page following the WebKit permission/user-gesture path; lock owner tracked explicitly; hide the cursor when locked; route unclamped relative mouse motion and buttons to this view. Do not grant unrelated permissions.
3. Release gracefully on Escape/Circle, focus loss, tab change, overlay/menu opening, navigation/view destruction, shutdown. Reset delta/button state to avoid stuck input. Keep an unambiguous exit path.
4. Configure both compatible WebKit builds with ENABLE_POINTER_LOCK=ON; verify CMake cache and matching engine/child IPC features before linking. First run a generic standards-based API/delta test page, not a game. Validate on a real Slim with USB mouse and keyboard (Chiaki/controller mapping is a separate test). Do not assume exposing the method means functional capture.
5. Rerun existing CPU fallback, WebGL, tab, fullscreen, and YouTube tests. Only then try browser gaming. Do not trigger a full engine build until the staged input tests and prerequisites are ready.

Potential future WPE upgrade: 2.55.1 development release lists improved/added Pointer Lock support, but migrating to it may invalidate PS4-specific patches. First assess the pinned 2.54.2 opt-in implementation rather than assume a version upgrade fixes the custom platform.

Sources:
- https://wpewebkit.org/blog/2026-09-16-wpewebkit-2.54.html
- https://github.com/WebKit/WebKit/blob/wpewebkit-2.54.2/Source/cmake/WebKitFeatures.cmake
- https://github.com/WebKit/WebKit/blob/wpewebkit-2.54.2/Source/cmake/OptionsWPE.cmake
- https://github.com/WebKit/WebKit/blob/wpewebkit-2.54.2/Source/WebKit/WPEPlatform/wpe/WPEView.cpp
- https://github.com/iHaiDeeZ/OrbisWeb/blob/v1.10/app/src/ui/platform.cpp
- https://github.com/iHaiDeeZ/OrbisWeb/blob/v1.10/app/src/ui/browser.cpp
- https://github.com/iHaiDeeZ/OrbisWeb/blob/v1.10/scripts/build-webkit.sh

This change records research only. No engine build or device fix has been performed.

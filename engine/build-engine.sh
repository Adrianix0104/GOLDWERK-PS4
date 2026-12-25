#!/usr/bin/env bash
# Build the engine with the tested PS4 dependencies, CPU-only first package.
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true ]] || { echo "CI runner only"; exit 1; }
export WISP="$HOME/goldwerk-ps4/OrbisWeb"
export WB="$HOME/wisp-build" WISP_SYSROOT="$HOME/wisp-build/sysroot"
export WISP_JOBS=4 WISP_WITH_UNRAR=0
export WISP_WEBKIT_MEDIA=1 WISP_WEBKIT_WEBGPU=0 WISP_WEBKIT_WEBGL=0
export GIT_COMMITTER_NAME="GOLDWERK build" GIT_COMMITTER_EMAIL="goldwerk-ci@example.invalid"
export GIT_AUTHOR_NAME="$GIT_COMMITTER_NAME" GIT_AUTHOR_EMAIL="$GIT_COMMITTER_EMAIL"
test -f "$HOME/goldwerk-ps4/.prepared-v0.1.0"
test -f "$WISP_SYSROOT/lib/libglib-2.0.a"
test -f "$WB/media/lib/libgstreamer-full-1.0.a"
test -f "$WB/fonts/noto/NotoNaskhArabic-Regular.ttf"
test -f "$WB/fonts/noto/NotoSansCJK-Regular.ttc"
if [[ ! -e "$HOME/wisp" && ! -L "$HOME/wisp" ]]; then ln -s "$WISP" "$HOME/wisp"; fi
[[ "$(readlink -f "$HOME/wisp")" == "$WISP" ]] || { echo "Unexpected wisp symlink"; exit 1; }
mkdir -p "$WB/src" "$WB/logs" "$WB/host/bin"
touch "$WB/.goldwerk-owned"
ln -sf /usr/bin/glib-compile-resources "$WB/host/bin/glib-compile-resources"
bash "$WISP/scripts/setup-tree.sh"
WEBKIT_TAR="$WB/src/wpewebkit-2.54.2.tar.xz"
curl --proto '=https' --proto-redir '=https' --retry 3 -fLsS https://wpewebkit.org/releases/wpewebkit-2.54.2.tar.xz -o "$WEBKIT_TAR"
echo "f3284e19e47fcb5ac8c63c2e1c113dbd65b2423eb8a545f5b345707829004f56  $WEBKIT_TAR" | sha256sum -c
mkdir -p "$WB/src/WebKit"
tar -xJf "$WEBKIT_TAR" -C "$WB/src/WebKit" --strip-components=1
git -C "$WB/src/WebKit" init -q -b wisp
git -C "$WB/src/WebKit" add -f .
git -C "$WB/src/WebKit" commit -qm "WPE WebKit 2.54.2 release"
git -C "$WB/src/WebKit" am -q "$WISP"/patches/webkit/*.patch
/usr/bin/python3 engine/cpu-package-patch.py "$WISP"
git -C "$WISP" diff --check
echo "### CPU-only Engine vorbereitet" >> "$GITHUB_STEP_SUMMARY"
echo "WebKit 2.54.2 mit Medienbibliotheken, JIT und WebAssembly, ohne WebGL/WebGPU." >> "$GITHUB_STEP_SUMMARY"
# Fresh runner + restored exact build paths. A valid cached engine may be reused.
if [[ -f "$WB/build/webkit-wasm/libwisp-webkit.a" && -f "$WB/build/webkit-jit/libwisp-webkit.a" && -f "$WB/build/.goldwerk-cpu-engine-v1" ]]; then
    echo "Both completed engine builds restored from cache."
else
    echo "=== Main WebKit build: UI/network ==="
    WISP_WEBKIT_JIT=0 bash "$WISP/scripts/build-webkit.sh"
    WISP_WEBKIT_JIT=0 bash "$WISP/scripts/pack-webkit.sh"
    test -f "$WB/build/webkit-wasm/libwisp-webkit.a"
    echo "=== JIT WebKit build: web process ==="
    WISP_WEBKIT_JIT=1 bash "$WISP/scripts/build-webkit.sh"
    WISP_WEBKIT_JIT=1 bash "$WISP/scripts/pack-webkit.sh"
    test -f "$WB/build/webkit-jit/libwisp-webkit.a"
    touch "$WB/build/.goldwerk-cpu-engine-v1"
fi
echo "### WebKit engine compiled and archived" >> "$GITHUB_STEP_SUMMARY"
du -sh "$WB/build/webkit-wasm" "$WB/build/webkit-jit"
df -h

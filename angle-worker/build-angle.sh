#!/usr/bin/env bash
# GOLDWERK standalone ANGLE probe: exact patched browser source, only ANGLE/GLESv2 targets.
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true ]] || { echo "CI runner only"; exit 1; }
export WISP="$HOME/goldwerk-ps4/OrbisWeb"
export WB="$HOME/wisp-build" WISP_SYSROOT="$HOME/wisp-build/sysroot"
export WISP_JOBS=4 WISP_WITH_UNRAR=0
export WISP_WEBKIT_MEDIA=1 WISP_WEBKIT_WEBGPU=0
export GIT_COMMITTER_NAME="GOLDWERK build" GIT_COMMITTER_EMAIL="goldwerk-ci@example.invalid"
export GIT_AUTHOR_NAME="$GIT_COMMITTER_NAME" GIT_AUTHOR_EMAIL="$GIT_COMMITTER_EMAIL"
test -f "$HOME/goldwerk-ps4/.prepared-v0.1.0"
test -f "$WISP_SYSROOT/lib/libglib-2.0.a"
test -f "$WB/media/lib/libgstreamer-full-1.0.a"
test -f "$WB/fonts/noto/NotoNaskhArabic-Regular.ttf"
test -f "$WB/fonts/noto/NotoSansCJK-Regular.ttc"
test -s "$WB/build/mesa/src/egl/libEGL.a"
[[ "$(readlink -f "$HOME/wisp")" == "$WISP" ]]
mkdir -p "$WB/src" "$WB/logs" "$WB/host/bin"
touch "$WB/.goldwerk-owned"
ln -sf /usr/bin/glib-compile-resources "$WB/host/bin/glib-compile-resources"
bash "$WISP/scripts/setup-tree.sh"
WEBKIT_TAR="$WB/src/wpewebkit-2.54.2.tar.xz"
curl --proto '=https' --proto-redir '=https' --retry 3 -fLsS https://wpewebkit.org/releases/wpewebkit-2.54.2.tar.xz -o "$WEBKIT_TAR"
echo "f3284e19e47fcb5ac8c63c2e1c113dbd65b2423eb8a545f5b345707829004f56  $WEBKIT_TAR" | sha256sum -c
mkdir "$WB/src/WebKit"
tar -xJf "$WEBKIT_TAR" -C "$WB/src/WebKit" --strip-components=1
git -C "$WB/src/WebKit" init -q -b wisp
git -C "$WB/src/WebKit" add -f .
git -C "$WB/src/WebKit" commit -qm "WPE WebKit 2.54.2 release"
git -C "$WB/src/WebKit" am -q "$WISP"/patches/webkit/*.patch
git -C "$WISP" diff --check
# Compile only the two ANGLE targets with the exact patched PS4 source.
export WISP_WEBKIT_DIR="$WB/build/angle-only"
WISP_WEBKIT_WEBGL=1 WISP_WEBKIT_JIT=1 bash "$WISP/scripts/build-webkit.sh" ANGLE GLESv2
grep -qx 'ENABLE_WEBGL:BOOL=ON' "$WISP_WEBKIT_DIR/CMakeCache.txt"
mkdir -p "$WB/angle-probe-lib"
for lib in libANGLE.a libGLESv2.a; do
    mapfile -t libs < <(find "$WISP_WEBKIT_DIR" -type f -name "$lib")
    [[ ${#libs[@]} -eq 1 ]] || { echo "Expected exactly one $lib, found ${#libs[@]}" >&2; exit 1; }
    test -s "${libs[0]}"
    llvm-ar-21 t "${libs[0]}" >/dev/null
    cp "${libs[0]}" "$WB/angle-probe-lib/$lib"
done
ls -lh "$WB/angle-probe-lib/"

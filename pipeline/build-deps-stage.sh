#!/usr/bin/env bash
# Native GOLDWERK dependency stage. Not a browser package by itself.
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true ]] || { echo "CI runner only"; exit 1; }
export WISP="$HOME/goldwerk-ps4/OrbisWeb"
export WB="$HOME/wisp-build"
export WISP_SYSROOT="$WB/sysroot"
export WISP_JOBS=4 WISP_MEDIA_JOBS=4 WISP_WITH_UNRAR=0
export GIT_COMMITTER_NAME="GOLDWERK build" GIT_COMMITTER_EMAIL="goldwerk-ci@example.invalid"
export GIT_AUTHOR_NAME="$GIT_COMMITTER_NAME" GIT_AUTHOR_EMAIL="$GIT_COMMITTER_EMAIL"
test -f "$HOME/goldwerk-ps4/.prepared-v0.1.0"
if [[ ! -e "$HOME/wisp" && ! -L "$HOME/wisp" ]]; then ln -s "$WISP" "$HOME/wisp"; fi
[[ "$(readlink -f "$HOME/wisp")" == "$WISP" ]] || { echo "Unexpected wisp symlink"; exit 1; }
mkdir -p "$WB" "$WB/logs"
touch "$WB/.goldwerk-owned"
export PATH="$HOME/ps4kit-build/mesa-venv/bin:/usr/bin:$PATH"
mkdir -p "$HOME/ps4kit-build/host-tools/bin"
if [[ ! -x "$HOME/ps4kit-build/mesa-venv/bin/meson" ]]; then
  /usr/bin/python3 -m venv "$HOME/ps4kit-build/mesa-venv"
  "$HOME/ps4kit-build/mesa-venv/bin/pip" install 'meson>=1.5,<2' mako pyyaml packaging jinja2 markupsafe
fi
# Recreate resource compiler in expected host path (not a PS4 executable).
test -x /usr/bin/glib-compile-resources
mkdir -p "$WB/host/bin"
ln -sf /usr/bin/glib-compile-resources "$WB/host/bin/glib-compile-resources"
bash "$WISP/scripts/setup-tree.sh"
bash pipeline/fetch-browser-sources.sh
# Mesa headers for the dependency builder; prepare the complete pinned kit source tree
# so the next phase can also build the GPU backend.
mesa="$HOME/ps4kit-build/src/mesa"
mkdir -p "$mesa"
tar -xJf "$WB/src/mesa-26.0.8.tar.xz" -C "$mesa" --strip-components=1
git -C "$mesa" init -q -b ps4-kit
git -C "$mesa" add -f .
git -C "$mesa" commit -qm "Mesa 26.0.8 release"
git -C "$mesa" tag mesa-26.0.8
git -C "$mesa" am -q "$HOME/ps4-kit"/gpu/mesa-patches/*.patch
test -d "$mesa/include/EGL"
# The upstream also assumes an already patched WebKit tree.
webkit="$WB/src/WebKit"
mkdir -p "$webkit"
tar -xJf "$WB/src/wpewebkit-2.54.2.tar.xz" -C "$webkit" --strip-components=1
git -C "$webkit" init -q -b wisp
git -C "$webkit" add -f .
git -C "$webkit" commit -qm "WPE WebKit 2.54.2 release"
git -C "$webkit" am -q "$WISP"/patches/webkit/*.patch
echo "### Mesa und WebKit: Quellpatches angewendet" >> "$GITHUB_STEP_SUMMARY"
# ICU's cross-build uses native host utilities. Recreate the path expected by upstream.
mkdir -p "$WB/src/icu" "$HOME/pschrome-build/build/icu-host"
tar -xzf "$WB/src/icu4c-77_1-src.tgz" -C "$WB/src/icu" --strip-components=1
(
 cd "$HOME/pschrome-build/build/icu-host"
 "$WB/src/icu/source/runConfigureICU" Linux --disable-tests --disable-samples --disable-extras --disable-layoutex
 make -j4
) > "$WB/logs/icu-host.log" 2>&1 || { tail -60 "$WB/logs/icu-host.log"; exit 1; }
test -x "$HOME/pschrome-build/build/icu-host/bin/icupkg"
# Actual target builds: the complete GLib/ICU/font/network stack and decoder libraries.
bash "$WISP/scripts/build-deps.sh"
bash "$WISP/scripts/build-media.sh"
bash "$WISP/scripts/get-noto-fonts.sh"
test -f "$WB/sysroot/lib/libglib-2.0.a"
test -f "$WB/media/lib/libgstreamer-full-1.0.a"
echo "### Browser-Abhängigkeiten für PS4 kompiliert" >> "$GITHUB_STEP_SUMMARY"
echo "Noch kein WebKit-Engine-Link und keine PKG." >> "$GITHUB_STEP_SUMMARY"
df -h

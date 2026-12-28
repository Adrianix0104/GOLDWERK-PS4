#!/usr/bin/env bash
# GOLDWERK Gaming: build the pinned Mesa EGL / GLES / Zink / RADV driver.
# This is a PS4 graphics cross-build, not video hardware decoding or a runtime test.
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true ]] || { echo "CI runner only"; exit 1; }
export WISP="$HOME/goldwerk-ps4/OrbisWeb"
export WB="$HOME/wisp-build" WISP_SYSROOT="$HOME/wisp-build/sysroot"
export WISP_JOBS=4 WISP_WITH_UNRAR=0
export GIT_COMMITTER_NAME="GOLDWERK build" GIT_COMMITTER_EMAIL="goldwerk-ci@example.invalid"
export GIT_AUTHOR_NAME="$GIT_COMMITTER_NAME" GIT_AUTHOR_EMAIL="$GIT_COMMITTER_EMAIL"
if [[ ! -e "$HOME/wisp" && ! -L "$HOME/wisp" ]]; then ln -s "$WISP" "$HOME/wisp"; fi
[[ "$(readlink -f "$HOME/wisp")" == "$WISP" ]]
source "$WISP/scripts/env.sh"
mkdir -p "$WB/src" "$WB/build" "$WB/logs" "$PSB/src" "$PSB/host-tools/bin"

fetch() {
  local url="$1" file="$2" sha="$3"; shift 3
  if ! curl --proto '=https' --proto-redir '=https' --retry 3 -fLsS "$url" -o "$file"; then
    [[ $# -gt 0 ]] || return 1
    curl --proto '=https' --proto-redir '=https' --retry 3 -fLsS "$1" -o "$file"
  fi
  printf '%s  %s\n' "$sha" "$file" | sha256sum -c
}

# Reproduce the successful source compatibility probe, using only the general
# Zink patches (not the single-game frontend or shader cache modification).
mesa="$WB/src/mesa"
[[ ! -e "$mesa" && ! -e "$PSB/src/mesa" && ! -L "$PSB/src/mesa" ]]
fetch https://archive.mesa3d.org/mesa-26.0.8.tar.xz "$WB/src/mesa-26.0.8.tar.xz" \
  caf1c0061a68e88dfa74967a7e780c0e85d65b6c4e334cd69095a5dc54ad78bc \
  https://archive.mesa3d.org/older-versions/26.x/mesa-26.0.8.tar.xz
mkdir "$mesa"
tar -xJf "$WB/src/mesa-26.0.8.tar.xz" -C "$mesa" --strip-components=1
git -C "$mesa" init -q -b ps4-kit
git -C "$mesa" add -f .
git -C "$mesa" commit -qm "Mesa 26.0.8 release"
git -C "$mesa" tag mesa-26.0.8
git -C "$mesa" am -q "$HOME/ps4-kit"/gpu/mesa-patches/*.patch
git -C "$mesa" checkout -qb wisp-egl
candidate="$WB/src/zink-candidate.patch"
curl --proto '=https' --proto-redir '=https' --retry 3 -fLsS \
  https://raw.githubusercontent.com/iHaiDeeZ/OpenCE-PS4/dcf1b836085829999a004afef86bb3c45d361642/patches/mesa-opence.patch -o "$candidate"
test "$(git hash-object "$candidate")" = a12840abbc262f8a99c314147a7afecd5c8e3a10
test "$(git hash-object "$WISP/patches/mesa/wisp-egl-uncommitted.patch")" = c7423783daea0c3c149922ba9493174b8ec76bd4
parts="$WB/src/zink-parts"
mkdir "$parts"
git mailsplit --mboxrd -o"$parts" "$candidate"
git -C "$mesa" am -q --exclude='src/gallium/frontends/ps4/*' --exclude=meson.options --exclude=src/gallium/meson.build \
  "$parts/0001" "$parts/0002" "$parts/0004"
git -C "$mesa" apply --check "$WISP/patches/mesa/wisp-egl-uncommitted.patch"
git -C "$mesa" apply "$WISP/patches/mesa/wisp-egl-uncommitted.patch"
git -C "$mesa" diff --check
git -C "$mesa" add -A
git -C "$mesa" commit -qm "OrbisWeb static EGL"
ln -s "$mesa" "$PSB/src/mesa"

# Headers only. Exact release and published SHA256; the PS4 has no Linux DRM.
fetch https://dri.freedesktop.org/libdrm/libdrm-2.4.125.tar.xz "$WB/src/libdrm-2.4.125.tar.xz" \
  d4bae92797a50f81a93524762e0410a49cd84cfa0f997795bc0172ac8fb1d96a
mkdir "$PSB/src/libdrm"
tar -xJf "$WB/src/libdrm-2.4.125.tar.xz" -C "$PSB/src/libdrm" --strip-components=1

# Ask the exact pinned kit to generate its cross file and dependencies, without
# compiling the kit's separate Vulkan-only driver. Keep the helper alongside
# the original so its relative SDK/overlay paths resolve correctly.
kit_prepare="$HOME/ps4-kit/gpu/.goldwerk-prepare-mesa.sh"
python3 - "$HOME/ps4-kit/gpu/build-mesa.sh" "$kit_prepare" <<'PY'
from pathlib import Path
import sys
source = Path(sys.argv[1]).read_text()
marker = "# --- configure + build ---"
assert source.count(marker) == 1, "unexpected kit GPU builder"
Path(sys.argv[2]).write_text(source.split(marker)[0] + '\nexit 0\n')
PY
bash "$kit_prepare"
rm "$kit_prepare"
test -s "$PSB/mesa-ps4-cross.ini"
export PATH="$PSB/mesa-venv/bin:$PSB/host-tools/bin:$PATH"

# Build the upstream browser's full static EGL/GLES + Zink/RADV archives. The
# upstream build uses exactly this cross file.
bash "$WISP/scripts/setup-tree.sh"
# The optional PS4-GL frontend was deliberately excluded along with its
# meson.options declaration. Drop only the now-unknown "-Dps4-gl=false"
# argument from the pinned browser builder; keep Zink, EGL and RADV enabled.
python3 - "$mesa/meson.options" "$WISP/scripts/build-mesa.sh" <<'PY'
from pathlib import Path
import re, sys
options = Path(sys.argv[1]).read_text()
builder = Path(sys.argv[2])
text = builder.read_text()
flag = "-Dps4-gl=false "
assert text.count(flag) == 1, "unexpected upstream Mesa configure invocation"
if not re.search(r"option\s*\(\s*['\"]ps4-gl['\"]", options):
    text = text.replace(flag, "", 1)
    builder.write_text(text)
    print("GOLDWERK: removed unavailable optional PS4-GL frontend option; EGL/Zink/RADV retained")
else:
    print("GOLDWERK: PS4-GL frontend option exists and remains disabled")
PY
bash "$WISP/scripts/build-mesa.sh" 2>&1 | tee "$WB/logs/gaming-mesa-build.log"
# Validate all archives specifically needed for the browser's GPU link.
python3 - "$WISP/app/CMakeLists.txt" "$WB/build/mesa" <<'PY'
from pathlib import Path
import subprocess, re, sys
cmake = Path(sys.argv[1]).read_text()
build = Path(sys.argv[2])
libs = set()
for key in ("WISP_GL_LIBS", "WISP_RADV_LIBS"):
    part = re.search(r"set\(" + key + r"\s+([^)]*)\)", cmake)
    if not part:
        raise SystemExit("Missing " + key)
    libs.update(part[1].split())
libs.update(("src/vulkan/util/libvulkan_util.a", "src/vulkan/runtime/libvulkan_lite_runtime.a"))
for rel in sorted(libs):
    p = build / rel
    if not p.is_file() or p.stat().st_size < 8:
        raise SystemExit("Missing GPU archive: " + str(p))
    subprocess.run(["llvm-ar-21", "t", str(p)], stdout=subprocess.DEVNULL, check=True)
print(f"Verified {len(libs)} Mesa GPU static archives for link")
PY
cp "$WB/build/mesa.setup.log" "$WB/logs/gaming-mesa-configure.log" 2>/dev/null || true
echo "### Mesa GPU-Archive für PS4 kompiliert (Gerätetest offen)" >> "$GITHUB_STEP_SUMMARY"
df -h

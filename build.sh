#!/usr/bin/env bash
# GOLDWERK PS4 — build starter; no root, no changes to PS4 firmware/files.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$HOME/goldwerk-ps4"
SRC="$ROOT/OrbisWeb"
KIT="$ROOT/ps4-kit"
WB="$HOME/wisp-build"
BASE_TREE=fe99bc0cc7aa9cd86466762413559357101c5888
KIT_COMMIT=a4f7bfb54a08f6a217cc7129800b60078052e3ad
PKG_VERSION=00.10
fail(){ echo "STOP: $*" >&2; exit 1; }
[[ "$HOME" != *" "* ]] || fail "Home-Pfad darf keine Leerzeichen enthalten."
owned_link(){
    local link="$1" target="$2"
    if [[ -e "$link" || -L "$link" ]]; then
        [[ -L "$link" && "$(readlink -f "$link")" == "$(readlink -f "$target")" ]] || fail "$link ist bereits belegt. Nichts wurde überschrieben."
    else
        ln -s "$target" "$link"
    fi
}
doctor() {
    local missing=0
    echo "=== GOLDWERK PS4: Rechnerprüfung ==="
    uname -sm; free -h || true; df -h "$HOME"
    for t in git python3 cmake ninja meson pkg-config clang-21 clang++-21 ld.lld-21 llvm-ar-21 llvm-ranlib-21 llvm-nm-21 llvm-strip-21 llvm-objcopy-21 make curl wget tar bison flex gperf nasm; do
        if ! command -v "$t" >/dev/null; then echo "FEHLT: $t"; missing=1; fi
    done
    python3 -c 'from PIL import Image, ImageDraw, ImageFont' 2>/dev/null || { echo "FEHLT: Python Pillow"; missing=1; }
    [[ "$(uname -m)" == x86_64 ]] || { echo "FEHLT: x86_64 Linux-Rechner"; missing=1; }
    if [[ ! -f "$HOME/ps4-kit/toolchain/env.sh" ]]; then echo "FEHLT: ps4-kit (siehe README)"; missing=1; fi
    [[ -d "${OPENORBIS:-/opt/pacbrew/ps4/openorbis}/include" ]] || { echo "FEHLT: OpenOrbis SDK"; missing=1; }
    [[ -f "${PS4_SYSROOT:-$HOME/ps4kit-build/sysroot}/lib/libc++.a" ]] || { echo "FEHLT: ps4-kit sysroot/libc++.a"; missing=1; }
    if [[ $(df -Pk "$HOME" | awk 'END {print $4}') -lt 62914560 ]]; then echo "WARNUNG: Weniger als 60 GiB frei. Vollbuild kann zu groß werden."; fi
    if (( missing )); then echo "Noch nicht buildbereit."; return 1; fi
    echo "Grundprüfung OK. Weitere Voraussetzungen können beim Upstream-Build notwendig sein."
}
prepare() {
    command -v git >/dev/null || fail "git fehlt"
    command -v python3 >/dev/null || fail "python3 fehlt"
    python3 -c 'import PIL' || fail "Pillow fehlt (Ubuntu: sudo apt install python3-pil)"
    mkdir -p "$ROOT"
    [[ ! -e "$SRC" && ! -L "$SRC" ]] || fail "$SRC existiert bereits; prepare überschreibt nichts."
    git clone --depth 1 --branch v1.10 https://github.com/iHaiDeeZ/OrbisWeb.git "$SRC"
    [[ "$(git -C "$SRC" rev-parse 'HEAD^{tree}')" == "$BASE_TREE" ]] || fail "Upstream-Baum stimmt nicht mit der geprüften Version überein."
    python3 "$HERE/patch-browser.py" "$SRC"
    python3 "$HERE/make-art.py" "$SRC/app"
    git -C "$SRC" diff --check
    git -C "$SRC" diff --stat
    git -C "$SRC" status --porcelain
    touch "$ROOT/.prepared-v0.1.0"
    echo "Quellcode vorbereitet: $SRC"
    echo "Nächster Schritt: bash build.sh kit-source (oder bestehendes passendes ps4-kit nutzen)."
}
kit_source() {
    [[ -f "$ROOT/.prepared-v0.1.0" ]] || fail "Zuerst prepare ausführen"
    [[ ! -e "$KIT" ]] || fail "$KIT existiert bereits; nichts überschrieben."
    [[ ! -e "$HOME/ps4-kit" && ! -L "$HOME/ps4-kit" ]] || fail "~/ps4-kit ist belegt; vorhandene Toolchain nicht überschrieben"
    git clone https://github.com/iHaiDeeZ/ps4-kit.git "$KIT"
    git -C "$KIT" checkout --detach "$KIT_COMMIT"
    git -C "$KIT" apply --check "$SRC/patches/ps4-kit/ps4-kit-wisp.patch"
    git -C "$KIT" apply "$SRC/patches/ps4-kit/ps4-kit-wisp.patch"
    owned_link "$HOME/ps4-kit" "$KIT"
    echo "Kit-Quellen vorbereitet. SDK und Sysroot gemäß $KIT/README.md installieren, dann doctor."
}
build() {
    [[ -f "$ROOT/.prepared-v0.1.0" && -d "$SRC/.git" ]] || fail "Zuerst prepare ausführen."
    doctor || fail "Fehlende Voraussetzungen beheben"
    [[ "$(git -C "$SRC" rev-parse 'HEAD^{tree}')" == "$BASE_TREE" ]] || fail "Falsche OrbisWeb-Version"
    [[ "$(git -C "$HOME/ps4-kit" rev-parse HEAD)" == "$KIT_COMMIT" ]] || fail "ps4-kit Commit muss $KIT_COMMIT sein"
    git -C "$HOME/ps4-kit" apply --reverse --check "$SRC/patches/ps4-kit/ps4-kit-wisp.patch" || fail "Wisp-Toolchain-Patch fehlt oder ist abweichend."
    owned_link "$HOME/wisp" "$SRC"
    if [[ -e "$WB" && ! -f "$WB/.goldwerk-owned" ]]; then fail "$WB ist bereits belegt. Kein fremder Build wird geändert."; fi
    mkdir -p "$WB"
    touch "$WB/.goldwerk-owned"
    export WISP="$SRC" WB WISP_SYSROOT="$WB/sysroot" WISP_JOBS="${WISP_JOBS:-2}" WISP_WITH_UNRAR=0
    export WISP_WEBKIT_MEDIA=1
    export GIT_COMMITTER_NAME="GOLDWERK local build" GIT_COMMITTER_EMAIL="goldwerk-local@example.invalid"
    export GIT_AUTHOR_NAME="$GIT_COMMITTER_NAME" GIT_AUTHOR_EMAIL="$GIT_COMMITTER_EMAIL"
    run(){ echo "=== $* ==="; "$@"; }
    run bash "$SRC/scripts/setup-tree.sh"
    run bash "$SRC/scripts/get-noto-fonts.sh"
    run bash "$SRC/scripts/build-deps.sh"
    run bash "$SRC/scripts/build-media.sh"
    run bash "$SRC/scripts/build-mesa.sh"
    run bash "$SRC/scripts/build-dawn.sh"
    run bash "$SRC/scripts/build-webkit.sh"
    run bash "$SRC/scripts/pack-webkit.sh"
    WISP_WEBKIT_JIT=1 run bash "$SRC/scripts/build-webkit.sh"
    WISP_WEBKIT_JIT=1 run bash "$SRC/scripts/pack-webkit.sh"
    WISP_VERSION="$PKG_VERSION" run bash "$SRC/app/build.sh"
    pkg="$SRC/out/GOLDWERK-PS4-v$PKG_VERSION.pkg"
    python3 - "$pkg" <<'PY'
import os, sys
p=sys.argv[1]
with open(p,"rb") as f:
    if f.read(4) != b"\x7fCNT" or os.path.getsize(p)<1024:
        sys.exit("Kein plausibler PS4-PKG-Header!")
PY
    sha256sum "$pkg" | tee "$pkg.sha256"
    echo "Gebaut: $pkg (Header geprüft; Geräte-Funktion noch nicht geprüft)."
}
case "${1:-doctor}" in
    doctor) doctor ;;
    prepare) prepare ;;
    kit-source) kit_source ;;
    build) build ;;
    *) echo "Aufruf: bash build.sh {doctor|prepare|kit-source|build}"; exit 2 ;;
esac

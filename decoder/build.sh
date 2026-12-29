#!/usr/bin/env bash
# Small C-only cross-build. No WebKit, Mesa, FFmpeg or additional C++ sysroot.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TC="${OPENORBIS:-/opt/pacbrew/ps4/openorbis}"
KIT="${PS4_KIT:?Set PS4_KIT to the pinned ps4-kit checkout}"
BUILD="$(mktemp -d)"
trap 'rm -rf "$BUILD"' EXIT
STAGE="$BUILD/stage"
mkdir -p "$STAGE/sce_sys" "$BUILD/pkg" "$ROOT/dist-decoder"
export OPENORBIS="$TC" OO_PS4_TOOLCHAIN="$TC"
CC="${CC_PS4:-clang}"
LD="${LD_PS4:-ld.lld}"
"$CC" --target=x86_64-pc-freebsd12-elf -fPIC -funwind-tables -O2 -Wall -Wextra \
    -isysroot "$TC" -isystem "$TC/include" -c "$ROOT/decoder/main.c" -o "$BUILD/probe.o"
"$LD" -m elf_x86_64 -pie --script "$TC/link.x" --eh-frame-hdr -L"$TC/lib" \
    "$TC/lib/crt1.o" "$BUILD/probe.o" --start-group -lc -lkernel -lSceSysmodule -lSceLibcInternal --end-group -o "$BUILD/probe.elf"
FSELF="$TC/bin/linux/create-fself"
[[ -x "$FSELF" ]] || FSELF="$TC/bin/create-fself"
"$FSELF" -in="$BUILD/probe.elf" -out="$BUILD/probe.oelf" -eboot="$STAGE/eboot.bin" -paid=0x3800000000000011
python3 - "$STAGE/sce_sys/icon0.png" <<'PY'
from PIL import Image, ImageDraw, ImageFont
import sys
im=Image.new("RGB",(512,512),"#150f0a")
d=ImageDraw.Draw(im)
d.rounded_rectangle((38,38,474,474),radius=60,outline="#8c693b",width=4)
d.arc((132,63,380,311),35,330,fill="#e8bd68",width=22)
d.line([(256,187),(370,187),(370,246)],fill="#e8bd68",width=22)
font=lambda n: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",n)
d.text((256,364),"GOLDWERK",font=font(48),fill="#f7f0e2",anchor="mm")
d.text((256,419),"DECODER TEST",font=font(27),fill="#e8bd68",anchor="mm")
im.save(sys.argv[1])
PY
PKG="$(NO_RIGHT_SPRX=1 bash "$KIT/scripts/make-pkg.sh" "$STAGE" GLDW00003 "GOLDWERK Decoder Test" 00.10 GOLDWERKDECODER "$BUILD/pkg" | tail -1)"
test -s "$PKG"
cp "$PKG" "$ROOT/dist-decoder/GOLDWERK-Decoder-PS4-v00.10.pkg"
cd "$ROOT/dist-decoder"
python3 - <<'PY'
from pathlib import Path
p=Path("GOLDWERK-Decoder-PS4-v00.10.pkg")
with p.open("rb") as f:
    assert f.read(4)==b"\x7fCNT" and p.stat().st_size>=1024, "invalid PKG header"
print("PKG header OK, bytes:", p.stat().st_size)
PY
cp "$ROOT/decoder/TEST-DECODER.md" .
sha256sum GOLDWERK-Decoder-PS4-v00.10.pkg > SHA256SUMS.txt

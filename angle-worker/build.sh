#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export WISP="$HOME/goldwerk-ps4/OrbisWeb" WB="$HOME/wisp-build" WISP_SYSROOT="$HOME/wisp-build/sysroot"
export WISP_JOBS=4 WISP_WITH_UNRAR=0
source "$WISP/scripts/env.sh"
# Pillow was installed by apt, not in the build environment\'s Python.
# Use Ubuntu\'s interpreter explicitly for every packaging-side Python call.
/usr/bin/python3 -c "from PIL import Image, ImageDraw, ImageFont"
work="$WB/build/goldwerk-angle-worker"
cmake -S "$ROOT/angle-worker" -B "$work" -G Ninja -DCMAKE_TOOLCHAIN_FILE="$WISP/scripts/wisp-toolchain.cmake" -DWISP_NO_POISON=ON -DCMAKE_BUILD_TYPE=Release -DCMAKE_POLICY_VERSION_MINIMUM=3.5
ninja -C "$work" -j4
stage="$work/stage"
mkdir -p "$stage/sce_sys" "$work/pkg" "$ROOT/dist-angle-worker"
cp "$work/gw_angle_worker_eboot/eboot.bin" "$stage/eboot.bin"
# Preserve the validated executable in the always-uploaded build diagnostics,
# in case a later packaging-only error occurs.
mkdir -p "$WB/logs"
cp "$stage/eboot.bin" "$WB/logs/angle-worker-validated-eboot.bin"
/usr/bin/python3 - "$stage/sce_sys/icon0.png" <<'PY'
from PIL import Image, ImageDraw, ImageFont
import sys
im=Image.new('RGB',(512,512),'#150f0a'); d=ImageDraw.Draw(im)
d.rounded_rectangle((38,38,474,474),radius=60,outline='#8c693b',width=4)
d.rounded_rectangle((143,89,369,285),radius=18,outline='#e8bd68',width=18)
for i in range(4):
    n=160+55*i; d.line((n,63,n,89),fill='#e8bd68',width=8); d.line((n,285,n,311),fill='#e8bd68',width=8)
    n=113+48*i; d.line((115,n,143,n),fill='#e8bd68',width=8); d.line((369,n,397,n),fill='#e8bd68',width=8)
font=lambda n:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',n)
d.text((256,185),'ANGLE',font=font(43),fill='#e8bd68',anchor='mm')
d.text((256,364),'GOLDWERK',font=font(48),fill='#f7f0e2',anchor='mm'); d.text((256,419),'WORKER TEST',font=font(27),fill='#e8bd68',anchor='mm'); im.save(sys.argv[1])
PY
pkg="$(PATH="/usr/bin:$PATH" NO_RIGHT_SPRX=1 bash "$HOME/ps4-kit/scripts/make-pkg.sh" "$stage" GLDW00005 'GOLDWERK ANGLE Worker Test' 00.10 GOLDWERKANGLEWORKER "$work/pkg" | tail -1)"
test -s "$pkg"
cp "$pkg" "$ROOT/dist-angle-worker/GOLDWERK-ANGLE-Worker-PS4-v00.10.pkg"
cd "$ROOT/dist-angle-worker"
/usr/bin/python3 - <<'PY'
from pathlib import Path
p=Path('GOLDWERK-ANGLE-Worker-PS4-v00.10.pkg')
with p.open('rb') as f: assert f.read(4)==b'\x7fCNT' and p.stat().st_size>=1024
print('PKG header validated:', p.stat().st_size, 'bytes')
PY
cp "$ROOT/angle-worker/TEST-ANGLE-WORKER.md" .
sha256sum GOLDWERK-ANGLE-Worker-PS4-v00.10.pkg > SHA256SUMS.txt

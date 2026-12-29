#!/usr/bin/env python3
"""Fast source/JS regression checks; real PS4 capture and content blocking are hardware tests."""
from pathlib import Path
import json
import re
import subprocess
import sys
import tempfile

root = Path(sys.argv[1])
browser = (root / "app/src/ui/browser.cpp").read_text()
platform = (root / "app/src/ui/platform.cpp").read_text()
inp = (root / "app/src/ui/shell/input.cpp").read_text()
ext = (root / "app/src/ui/ext/extensions.cpp").read_text()

assert "view_class->lock_pointer = view_lock_pointer;" in platform
assert "view_class->unlock_pointer = view_unlock_pointer;" in platform
assert "wpe_view_get_has_focus(view)" in platform
assert inp.index("state.relative_x = dx;") < inp.index("const float nx = std::clamp(state.x + dx,")
assert "in.relative_x, in.relative_y" in browser
assert "document.exitPointerLock()" in browser
assert browser.index("if (handle_locked_input(in, dt))") < browser.index("S.pointer_x = in.x;", browser.index("void handle_input("))
assert "-DENABLE_POINTER_LOCK=ON" in (root / "scripts/build-webkit.sh").read_text()
assert "cache load failed for %s; recompiling" in ext
assert ext.index("write_text(request->stamp_path, request->stamp);") > ext.index("if (!filter)")
assert 'std::string("v2:") + checksum' in ext
assert "adblock_status()" in ext and "__ADBLOCK_STATUS__" in browser
html = browser.split('R"GWGAME(', 1)[1].split(')GWGAME"', 1)[0]
assert 'v0.3.1 Pointer-Lock-Test' in html
script = re.search(r'<script>(.*?)</script>', html, re.S).group(1)
mock = """
const assert = require('node:assert/strict');
const target = {handlers:{}, addEventListener(n,f){this.handlers[n]=f;},requestPointerLock(){document.pointerLockElement=this;}};
const result = {textContent:''};
const document = {pointerLockElement:null, events:{}, getElementById(id){return id==='pointer-results'||id==='results'?result:target;},addEventListener(n,f){this.events[n]=f;}};
"""
checks = """
target.handlers.click();
document.events.pointerlockchange();
assert.match(result.textContent,/Gesperrt/);
document.events.mousemove({movementX:17,movementY:-5});
document.events.mousemove({movementX:19,movementY:8});
assert.match(result.textContent,/Bewegungen: 2; X: 36; Y: 3/);
document.pointerLockElement=null;
document.events.pointerlockchange();
assert.match(result.textContent,/Freigegeben/);
console.log('Pointer Lock test page event logic passed (mock DOM, not PS4)');
"""
with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp) / 'test.cjs'
    path.write_text(mock + script + checks)
    subprocess.run(["node", str(path)], check=True)
for path in sorted((root / "app/data/adblock").glob("*.json")):
    rules = json.loads(path.read_text())
    assert isinstance(rules, list) and rules, path
    assert all("trigger" in r and "action" in r for r in rules), path
    print(path.name, len(rules), "packaged rule objects")
print("GOLDWERK 0.3.1 host checks passed; no physical console test")

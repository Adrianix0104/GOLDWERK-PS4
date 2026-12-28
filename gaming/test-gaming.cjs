const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const path = require('node:path');
const src = fs.readFileSync(path.join(process.argv[2], 'app/src/ui/browser.cpp'), 'utf8');
const packageScript = fs.readFileSync(path.join(process.argv[2], 'app/package.sh'), 'utf8');
const settings = fs.readFileSync(path.join(process.argv[2], 'app/src/common/wisp_settings.cpp'), 'utf8');
const cmake = fs.readFileSync(path.join(process.argv[2], 'app/CMakeLists.txt'), 'utf8');
assert.match(packageScript, /GLDW00002 "GOLDWERK Gaming"/);
assert.match(packageScript, /wisp-web-gpu\.bin/);
assert.match(cmake, /ps4_kit_app\(wisp_\$\{child\}\)/);
assert.match(cmake, /target_link_libraries\(wisp_web_gpu PRIVATE --whole-archive/);
assert.match(settings, /wisp_setting\("rendering", "cpu"\)/);
assert.match(src, /case M_GAMING: open_own_page\("orbisweb:\/\/gaming"\)/);
assert.match(src, /gpu_recovery \|\| !want_restore/);
assert.match(src, /empty\(\) \? "chrome_windows" : "custom"/);
assert.match(fs.readFileSync(path.join(process.argv[2], 'app/src/common/wisp.h'), 'utf8'), /#define WISP_DATA "\/data\/GoldwerkGaming"/);

const page = src.match(/R"GWGAME\(([\s\S]*?)\)GWGAME"/);
assert.ok(page, "embedded local gaming page");
const script = page[1].match(/<script>([\s\S]*?)<\/script>/)[1];
let click, results = {}, lost = 0;
const gl = (correct) => ({
  COLOR_BUFFER_BIT:1, RGBA:2, UNSIGNED_BYTE:3, NO_ERROR:0, RENDERER:4,
  clearColor(){}, clear(){}, readPixels(x,y,w,h,format,type,pixel){pixel.set(correct?[255,0,0,255]:[0,0,0,255]);},
  getError(){return 0;}, getParameter(){return 'Mock renderer';},
  getExtension(name){return name==='WEBGL_lose_context'?{loseContext(){lost++;}}:null;}
});
const calls=[];
function contextFactory(type) {
  calls.push(type);
  return type==='webgl'?gl(true):null;
}
const document={
  createElement(){return {getContext(type,options){assert.equal(options.failIfMajorPerformanceCaveat,true); return contextFactory(type);}};},
  getElementById(id){return id==='results'?results:{addEventListener(event,cb){assert.equal(event,'click');click=cb;}};}
};
vm.runInNewContext(script,{document,navigator:{userAgent:'Test agent',getGamepads:()=>[]},WebAssembly:{}});
assert.equal(calls.length,0,'no automatic GPU test');
click();
assert.deepEqual(calls,['webgl','webgl2']);
assert.match(results.textContent,/webgl: Pixeltest bestanden/);
assert.match(results.textContent,/webgl2: kein Kontext/);
assert.match(results.textContent,/Gamepad-API: vorhanden/);
assert.match(results.textContent,/WebRTC: nicht verfügbar/);
assert.equal(lost,1);
const result2 = vm.runInNewContext(script+'\ngoldwerkWebGL("webgl2")', {
  document:{...document,createElement(){return {getContext:()=>gl(false)};}},
  navigator:{userAgent:'Test'},WebAssembly:{}
});
assert.match(result2,/Pixeltest fehlgeschlagen/);
assert.equal(lost,2);
console.log('Gaming hub host tests passed (mock WebGL, not PS4 hardware).');

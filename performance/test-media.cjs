// Run with node performance/test-media.cjs /path/to/OrbisWeb
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const path = require('node:path');
const src = fs.readFileSync(path.join(process.argv[2], 'app/src/ui/browser.cpp'), 'utf8');
function extract(name) {
  const re = new RegExp('const char \\*const ' + name + ' = R"JS\\(([\\s\\S]*?)\\)JS";');
  const found = src.match(re);
  assert.ok(found, name);
  return found[1];
}
function setup(h264, max, mse = true) {
  const media = function () {};
  media.prototype.canPlayType = type => type.includes('native-unsupported') ? '' : 'probably';
  const context = {
    HTMLMediaElement: media,
    navigator: {mediaCapabilities: {decodingInfo: async () => ({supported: true, smooth: true, powerEfficient: false})}}
  };
  if (mse) context.MediaSource = {isTypeSupported: type => !type.includes('native-unsupported')};
  vm.runInNewContext(extract('YOUTUBE_LIMITS').replace('__H264_ONLY__', String(h264)).replace('__MAX_HEIGHT__', String(max)), context);
  return context;
}
(async () => {
  const c = setup(true, 360);
  const supports = c.MediaSource.isTypeSupported;
  assert.equal(supports('video/mp4; codecs="avc1.42001e"; height="360"; framerate=30000/1001'), true);
  assert.equal(supports('video/mp4; codecs="avc1.42001e"; height = "480"'), false);
  assert.equal(supports('video/mp4; codecs="avc1.42001e"; framerate=60000/1001'), false);
  assert.equal(supports('video/webm; codecs="vp09.00.10.08"'), false);
  assert.equal(supports('video/webm; codecs="vp08"'), false);
  assert.equal(supports('video/mp4; codecs="av01.0.04M.08"'), false);
  assert.equal(supports('video/mp4; codecs="hvc1"'), false);
  assert.equal(supports('audio/mp4; codecs="mp4a.40.2"'), true);
  assert.equal(supports('native-unsupported'), false);
  const info = c.navigator.mediaCapabilities.decodingInfo;
  assert.equal((await info({video:{contentType:'video/mp4',height:720,framerate:30}})).supported,false);
  assert.equal((await info({video:{contentType:'video/mp4',height:360,framerate:30}})).supported,true);
  assert.equal((await info({audio:{contentType:'audio/mp4'}})).supported,true);
  assert.equal(new c.HTMLMediaElement().canPlayType('video/mp4; codecs="av01"'),'');
  assert.equal(new c.HTMLMediaElement().canPlayType('native-unsupported'),'');
  const free = setup(false, 0);
  assert.equal(free.MediaSource.isTypeSupported('video/webm; codecs="vp9"; height=1080'),true);
  assert.equal(free.MediaSource.isTypeSupported('native-unsupported'),false);
  const noMSE = setup(true, 360, false);
  assert.equal(new noMSE.HTMLMediaElement().canPlayType('video/mp4; codecs="av01"'),'');
  // Exercise the bounded, opt-in measurement script with a synthetic video.
  let tick;
  const logs = [];
  let quality = {totalVideoFrames:50,droppedVideoFrames:2};
  const video = {paused:false,ended:false,videoWidth:640,videoHeight:360,currentTime:1,
    readyState:4,buffered:{length:1,start:()=>0,end:()=>25},getVideoPlaybackQuality:()=>quality};
  vm.runInNewContext(extract('GOLDWERK_VIDEO_LOG'), {
    document:{hidden:false,querySelectorAll:()=>[video],addEventListener:()=>{}},
    setInterval: (cb, ms) => {assert.equal(ms,10000); tick=cb; return 1;},
    clearInterval:()=>{}, console:{info:line=>logs.push(line)}
  });
  tick();
  video.currentTime = 11;
  quality = {totalVideoFrames:350,droppedVideoFrames:7};
  tick();
  assert.equal(logs.length,1);
  assert.match(logs[0], /640x360 frames=300 dropped=5 progress=10.0s buffer=14.0s/);
  console.log('Media preference and diagnostic tests passed.');
})().catch(err=>{console.error(err);process.exitCode=1;});

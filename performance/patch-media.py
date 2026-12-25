#!/usr/bin/env python3
"""GOLDWERK 0.2 CPU media tuning on top of the pinned OrbisWeb 1.10.
GPL-2.0-or-later, same as the browser. Hardware decoding is not implemented here."""
import argparse
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("source", type=Path)
root = parser.parse_args().source

def exact(s, old, new, n=1):
    if s.count(old) != n:
        raise ValueError(f"Expected {n} matches for {old[:100]!r}, got {s.count(old)}")
    return s.replace(old, new)

browser_path = root / "app/src/ui/browser.cpp"
pages_path = root / "app/src/ui/pages.cpp"
browser = browser_path.read_text(encoding="utf-8")
pages = pages_path.read_text(encoding="utf-8")

# Keep the existing user's explicit preferences. Change both fallback sites.
browser = exact(browser, 'wisp_setting_int("video_max_height", 720)',
                'wisp_setting_int("video_max_height", 360)', 2)
pages = exact(pages, '''"Video quality cap", "The largest video a page gets offered (the console decodes in software)", Kind::Choice, "720",
         {{"480", "480p"}, {"720", "720p"}, {"1080", "1080p"}, {"0", "No cap"}}''',
              '''"YouTube-Videoqualität", "Bevorzugte Maximalauflösung (CPU-Dekodierung; die Webseite kann die Begrenzung ignorieren)", Kind::Choice, "360",
         {{"144", "144p"}, {"240", "240p"}, {"360", "360p"}, {"480", "480p"}, {"720", "720p"}, {"1080", "1080p"}, {"0", "Unbegrenzt"}}''')
pages = exact(pages, '"H.264 video only", "Sites that offer several kinds (YouTube) send H.264, the lightest to decode"',
              '"H.264 bevorzugen", "YouTube: VP8, VP9, AV1 und HEVC bei der Formatauswahl ablehnen. H.264 ist leichter zu dekodieren."')
# Optional mobile site, not a different user agent or a proxy.
pages = exact(pages, '<a href="https://www.youtube.com/">YouTube</a>', '<a href="https://m.youtube.com/">YouTube (mobil)</a>')
pages = exact(pages, '        {"Diagnostics", "console_log",',
              '        {"Diagnostics", "goldwerk_video_log", "YouTube-Wiedergabe messen", "Bildaussetzer, Auflösung und Puffer in logs/web.log; benötigt Page messages in the log", Kind::Toggle, "0", {}, Applies::NewPages},\n        {"Diagnostics", "console_log",')

# Rewrite just the YouTube-scoped capability restrictions, preserving native
# answers for every advertised format we have not deliberately restricted.
start = browser.index('const char *const YOUTUBE_LIMITS = R"JS(')
end = browser.index(')JS";', start) + len(')JS";')
script = r'''const char *const YOUTUBE_LIMITS = R"JS((() => {
  'use strict';
  const H264_ONLY = __H264_ONLY__, MAX_HEIGHT = __MAX_HEIGHT__;
  const number = (type, key) => {
    const m = new RegExp('(?:^|[;\\s])' + key + '\\s*=\\s*["\\\']?(\\d+(?:\\.\\d+)?)(?:\\s*/\\s*(\\d+(?:\\.\\d+)?))?', 'i').exec(type);
    if (!m) return 0;
    return Number(m[1]) / (m[2] ? Number(m[2]) : 1);
  };
  const refuse = (type, height = 0, rate = 0) => {
    const t = String(type || '');
    if (H264_ONLY && /vp0?9|vp0?8|av01|hev1|hvc1/i.test(t)) return true;
    if (!MAX_HEIGHT) return false;
    return Math.max(Number(height) || 0, number(t, 'height')) > MAX_HEIGHT ||
        Math.max(Number(rate) || 0, number(t, 'framerate')) > 30;
  };
  if (typeof MediaSource !== 'undefined' && typeof MediaSource.isTypeSupported === 'function') {
    const nativeSupport = MediaSource.isTypeSupported.bind(MediaSource);
    MediaSource.isTypeSupported = (type) => !refuse(type) && nativeSupport(type);
  }
  if (typeof HTMLMediaElement !== 'undefined') {
    const nativePlay = HTMLMediaElement.prototype.canPlayType;
    HTMLMediaElement.prototype.canPlayType = function (type) {
      return refuse(type) ? '' : nativePlay.call(this, type);
    };
  }
  if (navigator.mediaCapabilities && typeof navigator.mediaCapabilities.decodingInfo === 'function') {
    const nativeInfo = navigator.mediaCapabilities.decodingInfo.bind(navigator.mediaCapabilities);
    navigator.mediaCapabilities.decodingInfo = (config) => {
      const v = config && config.video;
      if (v && refuse(v.contentType, v.height, v.framerate))
        return Promise.resolve({ supported: false, smooth: false, powerEfficient: false });
      return nativeInfo(config);
    };
  }
})();)JS";

const char *const GOLDWERK_VIDEO_LOG = R"JS((() => {
  'use strict';
  let previous = null, total = 0, dropped = 0, position = 0, waiting = 0, stalled = 0, samples = 0;
  document.addEventListener('waiting', e => { if (e.target === previous) waiting++; }, true);
  document.addEventListener('stalled', e => { if (e.target === previous) stalled++; }, true);
  const timer = setInterval(() => {
    if (document.hidden) return;
    const videos = Array.from(document.querySelectorAll('video'));
    const v = videos.find(v => !v.paused && !v.ended && v.videoWidth > 0);
    if (!v) { previous = null; return; }
    const q = typeof v.getVideoPlaybackQuality === 'function' ? v.getVideoPlaybackQuality() : null;
    const frames = q ? q.totalVideoFrames : 0, lost = q ? q.droppedVideoFrames : 0;
    if (v !== previous || frames < total || lost < dropped || v.currentTime < position) {
      previous = v; total = frames; dropped = lost; position = v.currentTime; waiting = stalled = 0;
      return;
    }
    let buffer = 0;
    for (let i = 0; i < v.buffered.length; i++) {
      if (v.buffered.start(i) <= v.currentTime && v.buffered.end(i) >= v.currentTime) {
        buffer = v.buffered.end(i) - v.currentTime; break;
      }
    }
    console.info('[GOLDWERK video] ' + v.videoWidth + 'x' + v.videoHeight +
      ' frames=' + (q ? frames - total : 'n/a') + ' dropped=' + (q ? lost - dropped : 'n/a') +
      ' progress=' + (v.currentTime - position).toFixed(1) + 's buffer=' + buffer.toFixed(1) +
      's ready=' + v.readyState + ' waiting=' + waiting + ' stalled=' + stalled);
    total = frames; dropped = lost; position = v.currentTime; waiting = stalled = 0;
    if (++samples >= 60) clearInterval(timer);
  }, 10000);
})();)JS";'''
browser = browser[:start] + script + browser[end:]
browser = exact(browser, '    // YouTube\'s ads end as they start while the ad blocker is on',
                '''    if (wisp_setting_int("goldwerk_video_log", 0)) {
        static const char *const youtube[] = { "https://*.youtube.com/*", "https://youtube.com/*", "https://*.youtube-nocookie.com/*", nullptr };
        WebKitUserScript *log = webkit_user_script_new(GOLDWERK_VIDEO_LOG, WEBKIT_USER_CONTENT_INJECT_ALL_FRAMES,
            WEBKIT_USER_SCRIPT_INJECT_AT_DOCUMENT_START, youtube, nullptr);
        webkit_user_content_manager_add_script(ucm, log);
        webkit_user_script_unref(log);
    }
    // YouTube's ads end as they start while the ad blocker is on''')
# All checks before modifying the checkout.
browser_path.write_text(browser, encoding="utf-8")
pages_path.write_text(pages, encoding="utf-8")
print("GOLDWERK 0.2: CPU playback profile and optional diagnostics patched")

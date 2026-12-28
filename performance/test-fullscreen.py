#!/usr/bin/env python3
"""Host regression test for the actual patched C++ fullscreen functions.
Mocks GLib and WebKit; does not emulate a PS4 or validate its rendering.
"""
import argparse
import os
from pathlib import Path
import subprocess
import tempfile

parser = argparse.ArgumentParser()
parser.add_argument("source", type=Path)
source = (parser.parse_args().source / "app/src/ui/browser.cpp").read_text(encoding="utf-8")
start = source.index("void set_fullscreen(bool on)\n{")
end = source.index("// --- Downloads", start)
functions = source[start:end]
assert "g_idle_add_full(G_PRIORITY_DEFAULT" in functions
assert "for (auto &tab : S.tabs)" not in functions
assert "else if ((in.pressed & shell::BTN_BACK) && S.fullscreen)" in source
assert "if (S.fullscreen) {\n                set_fullscreen(false);" in source

harness = r'''
#include <cassert>
#include <vector>
#include <cstddef>
using gpointer = void*;
using gboolean = int;
constexpr int G_PRIORITY_DEFAULT = 0, G_SOURCE_REMOVE = 0, FALSE = 0;
constexpr int W = 1920, H = 1080, TOOLBAR_H = 108;
struct WebKitWebView {};
struct WPEView { int id; };
struct Tab { WebKitWebView* view; WPEView* wpe; };
struct {
    bool fullscreen = false, toolbar_dirty = false, dirty = false;
    WebKitWebView* page_fullscreen_view = nullptr;
    bool fullscreen_before_page = false;
} S;
Tab* active = nullptr;
Tab* active_tab() { return active; }
int content_h() { return H - (S.fullscreen ? 0 : TOOLBAR_H); }
using Callback = gboolean (*)(gpointer);
std::vector<Callback> queued;
void g_idle_add_full(int priority, Callback cb, gpointer data, gpointer destroy) {
    assert(priority == G_PRIORITY_DEFAULT && !data && !destroy);
    queued.push_back(cb);
}
struct Resize {WPEView* view; int w,h;};
std::vector<Resize> resizes;
void platform_set_content_size(WPEView* view, int w, int h) { resizes.push_back({view,w,h}); }
WPEView w1 {1}, w2 {2};
WebKitWebView v1, v2;
Tab t1 {&v1,&w1}, t2 {&v2,&w2};
WPEView* webkit_web_view_get_wpe_view(WebKitWebView* v) { return v == &v1 ? &w1 : &w2; }
int leaves = 0;
void platform_leave_fullscreen(WPEView*) { ++leaves; }
void wisp_log(const char*, ...) {}
void toast(const char*) {}
void drain() {
    assert(queued.size() == 1);
    auto cb = queued.back(); queued.clear();
    assert(cb(nullptr) == G_SOURCE_REMOVE);
}
'''
checks = r'''
int main() {
    active = &t1;
    // Page signal must return before any viewport resize.
    assert(on_enter_fullscreen(&v1, nullptr) == FALSE);
    assert(S.fullscreen && S.page_fullscreen_view == &v1 && resizes.empty());
    set_fullscreen(true); // redundant request must not schedule another callback
    drain();
    assert(resizes.size() == 1 && resizes.back().view == &w1 && resizes.back().h == H);
    leave_page_fullscreen();
    assert(!S.fullscreen && !S.page_fullscreen_view && leaves == 1);
    assert(resizes.size() == 1);
    drain();
    assert(resizes.back().h == H-TOOLBAR_H);

    // Rapid enter/leave/enter: one resize to the last state.
    resizes.clear();
    set_fullscreen(true);
    set_fullscreen(false);
    set_fullscreen(true);
    assert(resizes.empty());
    // Tab can switch or be closed before dispatch; only current view is sized.
    active = &t2;
    drain();
    assert(resizes.size() == 1 && resizes.back().view == &w2 && resizes.back().h == H);

    // A native fullscreen entered while already in browser fullscreen restores it.
    assert(on_enter_fullscreen(&v2, nullptr) == FALSE);
    assert(S.fullscreen_before_page && queued.empty());
    assert(on_leave_fullscreen(&v2, nullptr) == FALSE);
    assert(S.fullscreen && !S.page_fullscreen_view && queued.empty());
    set_fullscreen(false);
    active = nullptr;
    drain();
    assert(resizes.size() == 1 && !S.fullscreen);

    // Inactive page signal cannot change the active viewport.
    active = &t1;
    assert(on_enter_fullscreen(&v2, nullptr) == FALSE);
    assert(!S.fullscreen && queued.empty());
    set_fullscreen(true);
    drain();
    assert(resizes.back().view == &w1 && resizes.back().h == H);
}
'''
with tempfile.TemporaryDirectory() as directory:
    cpp = Path(directory) / "fullscreen.cpp"
    binary = Path(directory) / "fullscreen-test"
    cpp.write_text(harness + functions + checks, encoding="utf-8")
    subprocess.run([os.environ.get("CXX", "g++"), "-std=c++17", "-Wall", "-Wextra", "-Werror", str(cpp), "-o", str(binary)], check=True)
    subprocess.run([str(binary)], check=True)
print("GOLDWERK fullscreen host regression tests passed (mocked GLib/WebKit)")

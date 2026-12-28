#!/usr/bin/env python3
"""GOLDWERK 0.2.1: defer and coalesce fullscreen viewport changes.
GPL-2.0-or-later, same as OrbisWeb 1.10.
"""
import argparse
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("source", type=Path)
path = parser.parse_args().source / "app/src/ui/browser.cpp"
s = path.read_text(encoding="utf-8")

def exact(old, new):
    global s
    if s.count(old) != 1:
        raise ValueError(f"Expected one fullscreen patch anchor: {old[:100]!r}")
    s = s.replace(old, new, 1)

# WebKit emits enter/leave-fullscreen from its own transition. Don't resize
# every view synchronously from that signal: apply only the current tab on
# the next main-loop dispatch. activate() already sizes a newly shown tab.
exact('''void set_fullscreen(bool on)
{
    S.fullscreen = on;
    for (auto &tab : S.tabs)
        platform_set_content_size(tab.wpe, W, content_h());
    S.toolbar_dirty = S.dirty = true;
}''', '''void set_fullscreen(bool on)
{
    if (S.fullscreen == on)
        return;
    S.fullscreen = on;
    S.toolbar_dirty = S.dirty = true;
    static bool resize_pending = false;
    if (resize_pending)
        return;
    resize_pending = true;
    g_idle_add_full(G_PRIORITY_DEFAULT, +[](gpointer) -> gboolean {
        resize_pending = false;
        // Look up the current tab now; never retain a view across dispatch.
        if (Tab *tab = active_tab()) {
            wisp_log("GOLDWERK fullscreen viewport begin: %dx%d (fullscreen=%d)", W, content_h(), S.fullscreen);
            platform_set_content_size(tab->wpe, W, content_h());
            wisp_log("GOLDWERK fullscreen viewport end");
        }
        S.toolbar_dirty = S.dirty = true;
        return G_SOURCE_REMOVE;
    }, nullptr, nullptr);
}''')

# A browser-side fullscreen can now be left independently of the page's
# fullscreen state. Preserve the existing priority of the find bar and
# page fullscreen; don't consume Escape/Circle if already windowed.
exact('''            if (S.page_fullscreen_view) {
                leave_page_fullscreen();
                return true;
            }
            if (tab && tab->loading)''', '''            if (S.page_fullscreen_view) {
                leave_page_fullscreen();
                return true;
            }
            if (S.fullscreen) {
                set_fullscreen(false);
                return true;
            }
            if (tab && tab->loading)''')
exact('''    else if ((in.pressed & shell::BTN_BACK) && S.page_fullscreen_view)
        leave_page_fullscreen();
    else if (in.pressed & shell::BTN_BACK && tab && webkit_web_view_can_go_back(tab->view))''',
      '''    else if ((in.pressed & shell::BTN_BACK) && S.page_fullscreen_view)
        leave_page_fullscreen();
    else if ((in.pressed & shell::BTN_BACK) && S.fullscreen)
        set_fullscreen(false);
    else if (in.pressed & shell::BTN_BACK && tab && webkit_web_view_can_go_back(tab->view))''')

path.write_text(s, encoding="utf-8")
print("GOLDWERK 0.2.1: deferred active-tab fullscreen resize and exit controls patched")

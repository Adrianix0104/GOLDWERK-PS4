#!/usr/bin/env python3
"""Gaming 0.3.1: native WPE Pointer Lock and reliable content-filter caching.
Apply after the existing performance/gaming/cloud patches. GPL-2.0-or-later.
"""
import argparse
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("source", type=Path)
root = parser.parse_args().source
planned = {}

def edit(path, old, new):
    s = planned.get(path, (root / path).read_text(encoding="utf-8"))
    if s.count(old) != 1:
        raise ValueError(f"{path}: expected one anchor, found {s.count(old)}: {old[:100]!r}")
    planned[path] = s.replace(old, new, 1)

build = "scripts/build-webkit.sh"
edit(build, '-DENABLE_WPE_PLATFORM=ON -DENABLE_WPE_PLATFORM_DRM=OFF',
     '-DENABLE_POINTER_LOCK=ON -DENABLE_WPE_PLATFORM=ON -DENABLE_WPE_PLATFORM_DRM=OFF')
edit(build, 'if ! grep -qx "ENABLE_VIDEO:BOOL=$MEDIA_SWITCH" "$B/CMakeCache.txt"',
     '''if ! grep -qx "ENABLE_POINTER_LOCK:BOOL=ON" "$B/CMakeCache.txt"; then
    cmake -S "$SRC" -B "$B" -DENABLE_POINTER_LOCK=ON >> "$WISP_LOGS/$(basename "$B")-configure.log" 2>&1
fi
grep -qx "ENABLE_POINTER_LOCK:BOOL=ON" "$B/CMakeCache.txt"
if ! grep -qx "ENABLE_VIDEO:BOOL=$MEDIA_SWITCH" "$B/CMakeCache.txt"''')

header = "app/src/ui/platform.h"
edit(header, 'void platform_leave_fullscreen(WPEView *view);',
     '''void platform_leave_fullscreen(WPEView *view);
WPEView *platform_locked_pointer();
void platform_release_pointer(WPEView *view);''')
platform = "app/src/ui/platform.cpp"
edit(platform, 'std::string g_cursor = "default";',
     '''std::string g_cursor = "default";
WPEView *g_locked_pointer = nullptr; // non-owning; cleared on disposal, hide or focus loss''')
edit(platform, 'static gboolean view_can_be_mapped(WPEView *) { return TRUE; }',
     '''static gboolean view_lock_pointer(WPEView *view)
{
    if (!wpe_view_get_visible(view) || !wpe_view_get_has_focus(view)
        || (g_locked_pointer && g_locked_pointer != view))
        return FALSE;
    g_locked_pointer = view;
    redraw();
    return TRUE;
}

static gboolean view_unlock_pointer(WPEView *view)
{
    if (g_locked_pointer == view) {
        g_locked_pointer = nullptr;
        redraw();
    }
    return TRUE;
}

static gboolean view_can_be_mapped(WPEView *) { return TRUE; }''')
edit(platform, 'static void view_dispose(GObject *object)\n{\n    auto *self = WISP_VIEW(object);',
     '''static void view_dispose(GObject *object)
{
    view_unlock_pointer(WPE_VIEW(object));
    auto *self = WISP_VIEW(object);''')
edit(platform, '    view_class->can_be_mapped = view_can_be_mapped;',
     '''    view_class->can_be_mapped = view_can_be_mapped;
    view_class->lock_pointer = view_lock_pointer;
    view_class->unlock_pointer = view_unlock_pointer;''')
edit(platform, '''    if (view)
        wpe_view_set_visible(view, visible);''',
     '''    if (view) {
        if (!visible && g_locked_pointer == view) {
            wpe_view_focus_out(view);
            view_unlock_pointer(view);
        }
        wpe_view_set_visible(view, visible);
    }''')
edit(platform, '''    else
        wpe_view_focus_out(view);
    // hidden:''',
     '''    else {
        wpe_view_focus_out(view);
        view_unlock_pointer(view);
    }
    // hidden:''')
edit(platform, 'const std::string &platform_cursor_name() { return g_cursor; }',
     '''const std::string &platform_cursor_name() { return g_cursor; }
WPEView *platform_locked_pointer() { return g_locked_pointer; }
void platform_release_pointer(WPEView *view)
{
    if (!view || g_locked_pointer != view)
        return;
    // Focus loss informs WebKit (including cross-origin frames); also release native capture.
    const bool focused = wpe_view_get_has_focus(view);
    if (focused)
        wpe_view_focus_out(view);
    view_unlock_pointer(view);
    if (focused && wpe_view_get_visible(view))
        wpe_view_focus_in(view);
}''')

inp = "app/src/ui/shell/input.h"
edit(inp, '    bool moved = false;', '    float relative_x = 0, relative_y = 0; // deltas before screen clamping\n    bool moved = false;')
inp = "app/src/ui/shell/input.cpp"
edit(inp, '    const float nx = std::clamp(state.x + dx,',
     '    state.relative_x = dx;\n    state.relative_y = dy;\n    const float nx = std::clamp(state.x + dx,')

browser = "app/src/ui/browser.cpp"
edit(browser, '    // the page that had the controller goes:', '''    if (event == WEBKIT_LOAD_STARTED && active_tab() && active_tab()->view == view)
        platform_release_pointer(active_tab()->wpe);
    // the page that had the controller goes:''')
edit(browser, '    if (WEBKIT_IS_WEBSITE_DATA_ACCESS_PERMISSION_REQUEST(request) || WEBKIT_IS_POINTER_LOCK_PERMISSION_REQUEST(request) || WEBKIT_IS_DEVICE_INFO_PERMISSION_REQUEST(request)) {',
     '''    // Never grant capture to a background tab or while browser UI is in use.
    if (WEBKIT_IS_POINTER_LOCK_PERMISSION_REQUEST(request)) {
        const Tab *tab = active_tab();
        if (!tab || tab->view != view || !tab->wpe || S.overlay != Overlay::None || S.editing
            || shell::keyboard_active() || !wpe_view_get_visible(tab->wpe) || !wpe_view_get_has_focus(tab->wpe)) {
            webkit_permission_request_deny(request);
            return TRUE;
        }
    }
    if (WEBKIT_IS_WEBSITE_DATA_ACCESS_PERMISSION_REQUEST(request) || WEBKIT_IS_POINTER_LOCK_PERMISSION_REQUEST(request) || WEBKIT_IS_DEVICE_INFO_PERMISSION_REQUEST(request)) {''')
edit(browser, 'void draw_pointer(float px, float py)\n{',
     'void draw_pointer(float px, float py)\n{\n    if (platform_locked_pointer())\n        return;')
edit(browser, 'void handle_input(const shell::Input &in, float dt)\n{', '''// A locked page receives only relative mouse events, even at screen edges.
uint32_t locked_buttons()
{
    return (S.pointer_down ? WPE_MODIFIER_POINTER_BUTTON1 : 0)
        | (S.middle_down ? WPE_MODIFIER_POINTER_BUTTON2 : 0)
        | (S.right_down ? WPE_MODIFIER_POINTER_BUTTON3 : 0);
}

void locked_button(WPEView *view, WPEEventType type, guint button)
{
    const double x = W / 2.0, y = content_h() / 2.0;
    const guint count = type == WPE_EVENT_POINTER_DOWN ? wpe_view_compute_press_count(view, x, y, button, now_ms()) : 0;
    if (WPEEvent *ev = wpe_event_pointer_button_new(type, view, WPE_INPUT_SOURCE_MOUSE, now_ms(),
            modifiers(locked_buttons()), button, x, y, count)) {
        wpe_view_event(view, ev);
        wpe_event_unref(ev);
    }
}

void end_locked_input(WPEView *view)
{
    if (S.pointer_down) { S.pointer_down = false; locked_button(view, WPE_EVENT_POINTER_UP, 1); }
    if (S.middle_down) { S.middle_down = false; locked_button(view, WPE_EVENT_POINTER_UP, 2); }
    if (S.right_down) { S.right_down = false; locked_button(view, WPE_EVENT_POINTER_UP, 3); }
    platform_release_pointer(view);
    S.last_x = S.last_y = -1;
    S.dirty = true;
}

bool handle_locked_input(const shell::Input &in, float dt)
{
    WPEView *view = platform_locked_pointer();
    if (!view)
        return false;
    Tab *tab = active_tab();
    if (!tab || tab->wpe != view || S.overlay != Overlay::None || S.editing || shell::keyboard_active()) {
        end_locked_input(view);
        return false;
    }
    const auto keys = shell::hwkeyboard_poll(dt);
    bool escape = (in.pressed & (shell::BTN_BACK | shell::BTN_START)) != 0;
    for (const auto &key : keys) {
        update_modifiers(key);
        if (key.down && key.vkey == 0x1b)
            escape = true;
    }
    if (escape) {
        // Explicit DOM exit too: the focus change handles frame-level capture.
        webkit_web_view_evaluate_javascript(tab->view, "document.exitPointerLock()", -1, nullptr, nullptr, nullptr, nullptr, nullptr);
        end_locked_input(view);
        return true;
    }
    if (in.relative_x != 0 || in.relative_y != 0) {
        if (WPEEvent *ev = wpe_event_pointer_move_new(WPE_EVENT_POINTER_MOVE, view, WPE_INPUT_SOURCE_MOUSE,
                now_ms(), modifiers(locked_buttons()), W / 2.0, content_h() / 2.0, in.relative_x, in.relative_y)) {
            wpe_view_event(view, ev);
            wpe_event_unref(ev);
        }
    }
    auto button = [&](uint32_t bit, bool &down, guint number) {
        if ((in.released & bit) && down) {
            down = false; locked_button(view, WPE_EVENT_POINTER_UP, number);
        }
        if ((in.pressed & bit) && !down) {
            down = true; locked_button(view, WPE_EVENT_POINTER_DOWN, number);
        }
    };
    button(shell::BTN_CLICK, S.pointer_down, 1);
    button(shell::BTN_MOUSE_MIDDLE, S.middle_down, 2);
    button(shell::BTN_MOUSE_RIGHT, S.right_down, 3);
    if (in.scroll || in.scroll_x) {
        if (WPEEvent *ev = wpe_event_scroll_new(view, WPE_INPUT_SOURCE_MOUSE, now_ms(), modifiers(locked_buttons()),
                -in.scroll_x * 48.0, -in.scroll * 48.0, TRUE, FALSE, W / 2.0, content_h() / 2.0)) {
            wpe_view_event(view, ev);
            wpe_event_unref(ev);
        }
    }
    for (const auto &key : keys) {
        const guint keyval = key_keyval(key);
        page_key(hardware_keycode(key), keyval, key.down, altgr() && wpe_keyval_to_unicode(keyval) >= 0x20 ? MOD_ALT : 0);
    }
    return true;
}

void handle_input(const shell::Input &in, float dt)
{
    if (handle_locked_input(in, dt))
        return;''')

# Don't mark a filter as compiled before WebKit has actually saved its bytecode.
ext = "app/src/ui/ext/extensions.cpp"
edit(ext, '    double started;\n};\n\nvoid filter_saved', '''    double started;
    std::string stamp_path;
    std::string stamp;
    std::string source;
};

void filter_saved''')
edit(ext, '    wisp_log("ext: content rules %s ready', '''    if (!request->stamp_path.empty())
        write_text(request->stamp_path, request->stamp);
    wisp_log("ext: content rules %s ready''')
edit(ext, '''    const std::string stamp = std::to_string(std::hash<std::string>{}(json)) + ":" + std::to_string(json.size());''',
     '''    gchar *checksum = g_compute_checksum_for_string(G_CHECKSUM_SHA256, json.data(), json.size());
    const std::string stamp = std::string("v2:") + checksum;
    g_free(checksum);''')
edit(ext, '        auto *request = new SaveRequest { id, wisp_seconds() };',
     '        auto *request = new SaveRequest { id, wisp_seconds(), stamp_path, stamp, json };')
edit(ext, '''            if (!filter) {
                g_clear_error(&error);
                return;
            }
            filters[request->id] = filter;''',
     '''            if (!filter) {
                wisp_log("ext: cache load failed for %s; recompiling: %s", request->id.c_str(), error ? error->message : "?");
                g_clear_error(&error);
                GBytes *bytes = g_bytes_new(request->source.data(), request->source.size());
                request->source.clear();
                const std::string id = request->id;
                webkit_user_content_filter_store_save(WEBKIT_USER_CONTENT_FILTER_STORE(store), id.c_str(),
                    bytes, nullptr, filter_saved, request.release());
                g_bytes_unref(bytes);
                return;
            }
            if (filters.count(request->id)) {
                remove_filter_everywhere(request->id);
                webkit_user_content_filter_unref(filters[request->id]);
            }
            filters[request->id] = filter;''')
edit(ext, '''    webkit_user_content_filter_store_save(filter_store, id.c_str(), bytes, nullptr, filter_saved, new SaveRequest { id, wisp_seconds() });
    g_bytes_unref(bytes);
    write_text(stamp_path, stamp);''',
     '''    webkit_user_content_filter_store_save(filter_store, id.c_str(), bytes, nullptr, filter_saved,
        new SaveRequest { id, wisp_seconds(), stamp_path, stamp, {} });
    g_bytes_unref(bytes);''')

# Report actual WebKit content-filter objects, not just the checkbox.
edit(ext, 'std::set<int> ads_allowed_tabs;', 'std::set<int> ads_allowed_tabs;\nstd::set<std::string> failed_adblock_filters;')
edit(ext, '        wisp_log("ext: content rules %s did not compile:', 
     '''        if (request->id.rfind("adblock-", 0) == 0)
            failed_adblock_filters.insert(request->id);
        wisp_log("ext: content rules %s did not compile:''')
edit(ext, '    if (!request->stamp_path.empty())', 
     '    failed_adblock_filters.erase(request->id);\n    if (!request->stamp_path.empty())')
edit(ext, '            wisp_log("ext: content rules %s loaded", request->id.c_str());',
     '            failed_adblock_filters.erase(request->id);\n            wisp_log("ext: content rules %s loaded", request->id.c_str());')
edit(ext, '        if (!json.empty())\n            compile_rules(id, json);',
     '''        if (!json.empty())
            compile_rules(id, json);
        else {
            failed_adblock_filters.insert(id);
            wisp_log("ext: built-in list %s missing", id.c_str());
        }''')
edit(ext, 'bool adblock() { return adblock_on; }', '''bool adblock() { return adblock_on; }

std::string adblock_status()
{
    std::string result = adblock_on ? "An" : "Aus";
    for (const char *name : { "easylist", "easyprivacy" }) {
        const std::string id = std::string("adblock-") + name;
        result += "; " + std::string(name) + ": ";
        if (filters.count(id))
            result += "geladen";
        else if (failed_adblock_filters.count(id))
            result += "Fehler";
        else
            result += adblock_on ? "wird geladen" : "nicht geladen";
    }
    return result;
}''')
edit("app/src/ui/ext/extensions.h", 'bool adblock();', 'bool adblock();\nstd::string adblock_status();')
edit(browser, '<tr><td>Ad blocking</td><td>EasyList and EasyPrivacy (GPL 3, CC BY-SA 3.0)</td></tr>',
     '<tr><td>Werbeblocker</td><td>__ADBLOCK_STATUS__ (EasyList / EasyPrivacy; kein uBlock Origin)</td></tr>')
edit(browser, '    put("__VERSION__", html_text(WISP_VERSION_STRING));',
     '    put("__VERSION__", html_text(WISP_VERSION_STRING));\n    put("__ADBLOCK_STATUS__", html_text(ext::adblock_status()));')
# Gaming-specific HTML is embedded by gaming/patch-gaming.py and patch-cloud.py.
# Keep the existing WebGL test and add a real event-based pointer-lock test.
if 'v0.3.0 GPU-Test' in (root / browser).read_text(encoding="utf-8"):
    edit(browser, 'v0.3.0 GPU-Test', 'v0.3.1 Pointer-Lock-Test')
    edit(browser, '<section><h2>Gaming-Einstellungen</h2>', '''<section><h2>Pointer Lock / Maus testen</h2>
<p>Knopf anklicken, Maus mehrmals an den Bildschirmrand und weiter bewegen. Escape oder Kreis beendet die Sperre.</p>
<button type="button" id="pointer-test">Maus erfassen</button>
<pre id="pointer-results" role="status">Noch nicht getestet.</pre>
<p class="note">Browserstatus zeigt, ob EasyList und EasyPrivacy wirklich geladen sind. Xbox-Ausnahme bleibt bestehen.</p>
</section>
<section><h2>Gaming-Einstellungen</h2>''')
    edit(browser, "document.getElementById('run').addEventListener('click', goldwerkTest);", '''document.getElementById('run').addEventListener('click', goldwerkTest);
const gwTarget = document.getElementById('pointer-test');
const gwOut = document.getElementById('pointer-results');
let gwMoves = 0, gwX = 0, gwY = 0;
function gwPointerStatus() {
  gwOut.textContent = (document.pointerLockElement === gwTarget ? 'Gesperrt' : 'Freigegeben') +
    '; Bewegungen: ' + gwMoves + '; X: ' + gwX + '; Y: ' + gwY;
}
gwTarget.addEventListener('click', function () {
  if (typeof gwTarget.requestPointerLock !== 'function') {
    gwOut.textContent = 'Pointer Lock API nicht verfuegbar'; return;
  }
  gwMoves = gwX = gwY = 0;
  try {
    const result = gwTarget.requestPointerLock();
    if (result && result.catch) result.catch(err => { gwOut.textContent = String(err); });
  } catch (err) { gwOut.textContent = String(err); }
});
document.addEventListener('pointerlockchange', gwPointerStatus);
document.addEventListener('pointerlockerror', () => { gwOut.textContent = 'Pointer Lock fehlgeschlagen'; });
document.addEventListener('mousemove', event => {
  if (document.pointerLockElement !== gwTarget) return;
  if (event.movementX || event.movementY) ++gwMoves;
  gwX += event.movementX; gwY += event.movementY;
  gwPointerStatus();
});''')

for rel, s in planned.items():
    (root / rel).write_text(s, encoding="utf-8")
print("GOLDWERK 0.3.1: WPE Pointer Lock, relative input, release and filter-cache recovery patched")

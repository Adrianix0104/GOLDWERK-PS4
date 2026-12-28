#!/usr/bin/env python3
"""Xbox Cloud playback compatibility and explicit adblock controls.
No ad bypass, no fabricated APIs. WebRTC remains a separate cross-port.
GPL-2.0-or-later.
"""
import argparse
from pathlib import Path
p = argparse.ArgumentParser()
p.add_argument("source", type=Path)
root = p.parse_args().source
browser_path = root / "app/src/ui/browser.cpp"
pages_path = root / "app/src/ui/pages.cpp"
s = browser_path.read_text(encoding="utf-8")
pages = pages_path.read_text(encoding="utf-8")

def exact(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f"Expected one cloud patch anchor: {old[:90]!r}, got {text.count(old)}")
    return text.replace(old, new, 1)

# Explicit scope: HTTPS Xbox.com and its subdomains only, never lookalikes.
anchor = "// Copies every setting (and WebKit feature) of from into to:"
s = exact(s, anchor, '''bool goldwerk_xbox_host(std::string host)
{
    std::transform(host.begin(), host.end(), host.begin(), [](unsigned char c) { return static_cast<char>(g_ascii_tolower(c)); });
    const std::string suffix = ".xbox.com";
    return host == "xbox.com" || (host.size() > suffix.size() && host.compare(host.size() - suffix.size(), suffix.size(), suffix) == 0);
}

bool goldwerk_xbox_ads_allowed(const std::string &uri)
{
    return uri.rfind("https://", 0) == 0 && goldwerk_xbox_host(page_host(uri)) && wisp_setting_int("goldwerk_xbox_ads", 1) != 0;
}

bool goldwerk_should_block_ads(const std::string &uri)
{
    return !goldwerk_xbox_ads_allowed(uri) && !site_of(page_host(uri)).ads;
}

void goldwerk_refresh_adblock()
{
    for (auto &tab : S.tabs) {
        const char *uri = tab.view ? webkit_web_view_get_uri(tab.view) : nullptr;
        ext::set_tab_adblock(tab.id, goldwerk_should_block_ads(uri ? uri : tab.uri));
    }
}

''' + anchor)
s = exact(s, '''    if (event == WEBKIT_LOAD_STARTED && webkit_web_view_get_uri(view))
        if (const int i = tab_index(view); i >= 0)
            ext::set_tab_adblock(S.tabs[i].id, !site_of(page_host(webkit_web_view_get_uri(view))).ads);''',
          '''    if ((event == WEBKIT_LOAD_STARTED || event == WEBKIT_LOAD_REDIRECTED) && webkit_web_view_get_uri(view))
        if (const int i = tab_index(view); i >= 0)
            ext::set_tab_adblock(S.tabs[i].id, goldwerk_should_block_ads(webkit_web_view_get_uri(view)));''')
# The action updates all tab filters, keeps user exceptions and leaves existing
# sessions open. Reload manually when ready, not during the cloud queue.
s = exact(s, '"Mobile layout", "Block ads here", "Picture in picture"',
          '"Mobile layout", "Werbung auf dieser Seite", "Werbeblocker", "Picture in picture"')
s = exact(s, 'M_MOBILE, M_ADS, M_PIP, M_FULLSCREEN',
          'M_MOBILE, M_ADS, M_ADBLOCK_GLOBAL, M_PIP, M_FULLSCREEN')
s = exact(s, 'MENU_W = 520, MENU_ROW = 43;', 'MENU_W = 520, MENU_ROW = 41;')
s = exact(s, '''        else if (i == M_ADS && page && ext::adblock())
            value = site_of(page_host(page->uri)).ads ? "Off" : "On";''',
          '''        else if (i == M_ADS && page && ext::adblock())
            value = goldwerk_xbox_ads_allowed(page->uri) ? "Xbox: erlaubt" : goldwerk_should_block_ads(page->uri) ? "Sperren" : "Erlaubt";
        else if (i == M_ADBLOCK_GLOBAL)
            value = ext::adblock() ? "An" : "Aus";''')
s = exact(s, '''    case M_ADS: {   // (v1.04) the built-in ad blocker on or off for the page's site, then the page again''',
          '''    case M_ADBLOCK_GLOBAL: {
        const bool on = !ext::adblock();
        goldwerk_refresh_adblock();
        ext::set_adblock(on);
        S.ext_buttons_dirty = S.toolbar_dirty = true;
        toast(on ? "Werbeblocker an (Xbox-Ausnahme beachten). Seite bei Bedarf neu laden."
                 : "Werbeblocker aus. Seite bei Bedarf neu laden.");
        break;
    }
    case M_ADS: {   // (v1.04) the built-in ad blocker on or off for the page's site, then the page again''')
s = exact(s, '''        if (!ext::adblock()) {
            toast("Ad blocking is off for every site (Settings > Privacy)");''',
          '''        if (tab && goldwerk_xbox_ads_allowed(tab->uri)) {
            toast("Xbox-Werbung ist erlaubt (Einstellungen > Datenschutz > Xbox-Werbung zulassen)");
            break;
        }
        if (!ext::adblock()) {
            toast("Werbeblocker ist global aus");''')
s = exact(s, '''        ext::set_tab_adblock(tab->id, !site.ads);''',
          '''        ext::set_tab_adblock(tab->id, goldwerk_should_block_ads(tab->uri));''')
s = exact(s, '''    else if (key == "cookies")
        apply_cookie_policy();''',
          '''    else if (key == "cookies")
        apply_cookie_policy();
    else if (key == "goldwerk_xbox_ads") {
        goldwerk_refresh_adblock();
        toast("Xbox-Werbeausnahme geändert. Seite bei Bedarf neu laden.");
    }''')
s = exact(s, '''    pages_host.set_adblock = [](bool on) {
        ext::set_adblock(on);''',
          '''    pages_host.set_adblock = [](bool on) {
        goldwerk_refresh_adblock();
        ext::set_adblock(on);''')

# Opt-in bounded media event log, only Xbox-owned HTTPS frames, no media URLs,
# ad IDs, account details, tokens or attempts to fake completed advertisements.
anchor = 'const char *const GOLDWERK_VIDEO_LOG = R"JS('
s = exact(s, anchor, '''const char *const GOLDWERK_XBOX_MEDIA_LOG = R"JS((() => {
  'use strict';
  let count = 0;
  const events = ['loadstart','loadedmetadata','canplay','playing','waiting','stalled','error','ended'];
  for (const name of events) document.addEventListener(name, e => {
    const v = e.target;
    if (!v || (v.tagName !== 'VIDEO' && v.tagName !== 'AUDIO') || count >= 40) return;
    count++;
    console.info('[GOLDWERK Xbox media] ' + name + ' ' + v.tagName +
      ' ready=' + v.readyState + ' network=' + v.networkState +
      ' error=' + (v.error ? Number(v.error.code) : 0));
  }, true);
})();)JS";

''' + anchor)
s = exact(s, '''    if (wisp_setting_int("goldwerk_video_log", 0)) {''',
          '''    if (wisp_setting_int("goldwerk_xbox_media_log", 0)) {
        static const char *const xbox[] = { "https://xbox.com/*", "https://*.xbox.com/*", nullptr };
        WebKitUserScript *log = webkit_user_script_new(GOLDWERK_XBOX_MEDIA_LOG, WEBKIT_USER_CONTENT_INJECT_ALL_FRAMES,
            WEBKIT_USER_SCRIPT_INJECT_AT_DOCUMENT_START, xbox, nullptr);
        webkit_user_content_manager_add_script(ucm, log);
        webkit_user_script_unref(log);
    }
    if (wisp_setting_int("goldwerk_video_log", 0)) {''')

pages = exact(pages, '''        {"Privacy", "adblock", "Ad blocking", "EasyList and EasyPrivacy (they compile for a minute the first time)", Kind::Toggle, "0", {}, Applies::Now},''',
              '''        {"Privacy", "adblock", "Werbeblocker", "EasyList und EasyPrivacy. Globaler Schalter auch im Options-Menü.", Kind::Toggle, "0", {}, Applies::Now},
        {"Privacy", "goldwerk_xbox_ads", "Xbox-Werbung zulassen", "Integrierten Werbeblocker auf HTTPS Xbox.com und Subdomains auslassen; andere Seiten unverändert. Kein Werbe-Bypass.", Kind::Toggle, "1", {}, Applies::Now},''')
pages = exact(pages, '''        {"Diagnostics", "goldwerk_video_log",''',
              '''        {"Diagnostics", "goldwerk_xbox_media_log", "Xbox-Werbeplayer messen", "Medienereignisse und Fehlercodes auf Xbox-Seiten in web.log; benötigt Page messages in the log. Tab neu öffnen.", Kind::Toggle, "0", {}, Applies::NewPages},
        {"Diagnostics", "goldwerk_video_log",''')
browser_path.write_text(s, encoding="utf-8")
pages_path.write_text(pages, encoding="utf-8")
print("GOLDWERK cloud: global adblock switch, Xbox allow-list, bounded media event diagnostics")

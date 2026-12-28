#!/usr/bin/env python3
"""GOLDWERK Gaming 0.3.0: dedicated test package on the pinned OrbisWeb 1.10.
GPL-2.0-or-later. Apply after brand/media/fullscreen patches; NOT CPU-only package patch.
"""
import argparse
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("source", type=Path)
root = parser.parse_args().source
planned = {}

def exact(s, old, new):
    if s.count(old) != 1:
        raise ValueError(f"Expected one anchor, found {s.count(old)}: {old[:90]!r}")
    return s.replace(old, new, 1)

def read(rel):
    return planned.get(rel, (root / rel).read_text(encoding="utf-8"))

pkg = "app/package.sh"
s = read(pkg)
s = exact(s, 'GLDW00001 "GOLDWERK Browser" "$VERSION" GOLDWERKBROWSER',
             'GLDW00002 "GOLDWERK Gaming" "$VERSION" GOLDWERKGAMING')
s = exact(s, 'NAME="GOLDWERK-PS4-v$VERSION.pkg"', 'NAME="GOLDWERK-Gaming-PS4-v$VERSION.pkg"')
planned[pkg] = s

settings = "app/src/common/wisp_settings.cpp"
s = read(settings)
s = exact(s, 'wisp_setting("rendering", "hybrid")', 'wisp_setting("rendering", "cpu")')
planned[settings] = s

pages = "app/src/ui/pages.cpp"
s = read(pages)
s = exact(s, 'grid-template-columns:repeat(4,1fr); gap:18px;', 'grid-template-columns:repeat(5,1fr); gap:18px;')
s = exact(s, '<a href="https://m.youtube.com/">YouTube (mobil)</a>',
             '<a href="https://m.youtube.com/">YouTube (mobil)</a>\n<a href="orbisweb://gaming">Gaming</a>')
s = exact(s, '"Who draws pages. CPU + GPU: the CPU paints, the GPU composites and scrolls", Kind::Choice, "hybrid"',
             '"CPU: sicherer Start. CPU + GPU: erste WebGL-Tests. GPU: experimentell. Neustart erforderlich.", Kind::Choice, "cpu"')
s = exact(s, '"What sites are told this browser is (its user agent; for Chrome and Edge also what scripts read). Safari suits the engine best",\n         Kind::Choice, "safari_mac"',
             '"Kompatibilitätsprofil (nur Browserkennung, die Engine bleibt WPE WebKit). Chrome Windows für Gaming-Tests, Safari als Alternative.",\n         Kind::Choice, "chrome_windows"')
planned[pages] = s

browser = "app/src/ui/browser.cpp"
s = read(browser)
s = exact(s, 'std::string(wisp_setting("user-agent", "")).empty() ? "safari_mac" : "custom"',
             'std::string(wisp_setting("user-agent", "")).empty() ? "chrome_windows" : "custom"')
# No startup fallback marker for intentionally CPU-first Gaming profile.
s = exact(s, '''        if (wisp_rendering() == WispRendering::Cpu)
            wisp_setting_set("fallback_rendering", "1");
        wisp_setting_remove("gpu");''',
          '''        // CPU is this experimental package's deliberate safe default.
        wisp_setting_remove("gpu");''')
# Keep the CPU fallback after a GPU process crash rather than retrying GPU
# automatically on the next launch.
s = exact(s, '''        wisp_setting_remove(key);
        wisp_setting_remove(mark.c_str());
        if (!strcmp(key, "rendering"))
            toast("Drawing is on the GPU again (CPU + GPU): it fell back to the CPU last time");''',
          '''        if (!strcmp(key, "rendering")) {
            wisp_set_rendering(WispRendering::Cpu);
            toast("GOLDWERK: CPU-Sicherheitsmodus nach GPU-Fehler");
        } else {
            wisp_setting_remove(key);
        }
        wisp_setting_remove(mark.c_str());''')
# The upstream state records menu restart versus any unclean/PS-menu exit.
# On an unclean GPU exit the next run opens CPU mode on a clean home tab.
anchor = "// Starts Wisp again, as the GPU setting is read at the start:"
s = exact(s, anchor, '''bool goldwerk_recover_gpu(const std::string &last_run)
{
    if (last_run != "running" || (wisp_rendering() == WispRendering::Cpu && !wisp_setting_int("fallback_rendering", 0)))
        return false;
    wisp_set_rendering(WispRendering::Cpu);
    wisp_setting_remove("fallback_rendering");
    wisp_log("GOLDWERK Gaming: CPU safe start after unclean GPU exit");
    return true;
}

''' + anchor)
s = exact(s, '    const std::string last_run = check_last_run();',
             '    const std::string last_run = check_last_run();\n    const bool gpu_recovery = goldwerk_recover_gpu(last_run);')
s = exact(s, '    if (!want_restore || !restore_session())',
             '    if (gpu_recovery || !want_restore || !restore_session())')
s = exact(s, '        new_tab(wisp_setting("home", HOME_DEFAULT), nullptr, true);\n\n    S.loop = g_main_loop_new',
             '        new_tab(gpu_recovery ? "orbisweb://gaming" : wisp_setting("home", HOME_DEFAULT), nullptr, true);\n    if (gpu_recovery)\n        toast("GOLDWERK: CPU-Sicherheitsmodus; GPU in Einstellungen erneut aktivierbar");\n\n    S.loop = g_main_loop_new')
# Local HTML is served by the existing internal scheme, not by a web server.
html = Path(__file__).with_name("gaming-page.html").read_text(encoding="utf-8")
if ')GWGAME"' in html:
    raise ValueError("Unexpected raw-string delimiter")
s = exact(s, '    if (page == "about") {\n        const std::string html = about_html();',
             '    if (page == "about" || page == "gaming") {\n        const std::string html = page == "gaming" ? R"GWGAME(' + html + ')GWGAME" : about_html();')
s = exact(s, '"Files", "Extensions", "Settings", "About OrbisWeb", "Restart OrbisWeb", "Leave OrbisWeb" };',
             '"Files", "Extensions", "GOLDWERK Gaming", "Settings", "About GOLDWERK", "Restart OrbisWeb", "Leave OrbisWeb" };')
s = exact(s, 'M_DOWNLOADS, M_FILES, M_EXTENSIONS, M_SETTINGS, M_ABOUT, M_RESTART, M_LEAVE };',
             'M_DOWNLOADS, M_FILES, M_EXTENSIONS, M_GAMING, M_SETTINGS, M_ABOUT, M_RESTART, M_LEAVE };')
s = exact(s, 'MENU_W = 520, MENU_ROW = 46;', 'MENU_W = 520, MENU_ROW = 43;')
s = exact(s, '    case M_SETTINGS: open_own_page(pages::SETTINGS_URI); break;',
             '    case M_GAMING: open_own_page("orbisweb://gaming"); break;\n    case M_SETTINGS: open_own_page(pages::SETTINGS_URI); break;')
s = exact(s, '<h1>GOLDWERK Browser</h1>', '<h1>GOLDWERK Gaming</h1>')
planned[browser] = s

# Keep the stable Browser's data wholly separate (including font config and JS extension path).
candidates = [p for p in (root / "app/src").rglob("*")
              if p.is_file() and p.suffix in {".cpp", ".c", ".h", ".hpp"} and "third_party" not in p.parts]
candidates += [root / "app/data/fonts.conf", root / "app/data/ext/api.js"]
for p in candidates:
    if p.exists():
        rel = p.relative_to(root).as_posix()
        s = read(rel)
        if "/data/Goldwerk" in s:
            planned[rel] = s.replace("/data/Goldwerk", "/data/GoldwerkGaming")
if '#define WISP_DATA "/data/GoldwerkGaming"' not in planned.get("app/src/common/wisp.h", ""):
    raise ValueError("Gaming profile isolation not applied")
if "wisp-web-gpu.bin" not in planned[pkg]:
    raise ValueError("GPU process not packaged: use unmodified GPU-capable CMake/package")
for rel, s in planned.items():
    (root / rel).write_text(s, encoding="utf-8")
print("GOLDWERK Gaming: separate Title ID, local hub, desktop profile, CPU-first recovery patched")

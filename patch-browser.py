#!/usr/bin/env python3
"""GOLDWERK additions to OrbisWeb v1.10 (GPL-2.0-or-later)."""
import argparse
from pathlib import Path
import re
import sys

parser = argparse.ArgumentParser()
parser.add_argument("source", type=Path)
args = parser.parse_args()
root = args.source.resolve()
changes = {}

def read(rel):
    p = root / rel
    return changes.get(rel, p.read_text(encoding="utf-8"))

def set_text(rel, content):
    changes[rel] = content

def replace_once(s, old, new):
    if s.count(old) != 1:
        raise ValueError(f"Expected exactly one occurrence of {old[:80]!r}")
    return s.replace(old, new, 1)

def replace_count(s, old, new, count):
    if s.count(old) != count:
        raise ValueError(f"Unexpected count for {old!r}: {s.count(old)}")
    return s.replace(old, new)

def main():
    version = "app/package.sh"
    p = read(version)
    p = replace_once(p, 'WISP00001 "OrbisWeb" "$VERSION" WISPBROWSER0000',
                     'GLDW00001 "GOLDWERK Browser" "$VERSION" GOLDWERKBROWSER')
    p = replace_once(p, 'NAME="OrbisWeb-v$VERSION.pkg"', 'NAME="GOLDWERK-PS4-v$VERSION.pkg"')
    set_text(version, p)

    page = "app/src/ui/pages.cpp"
    s = read(page)
    start = s.index("std::string newtab_html()")
    end = s.index("// --- Saved logins", start)
    t = s[start:end]
    t = replace_once(t, '<html lang="en">', '<html lang="de">')
    t = replace_once(t, '<title>New tab</title>', '<title>GOLDWERK Browser</title>')
    t = replace_once(t, 'padding: 70px 48px;', 'padding: 46px 48px;')
    t = replace_once(t, 'margin-bottom: 56px;', 'margin-bottom: 28px;')
    for old, new in {
        '#1d2b4a':'#33291d', '#202124':'#100e0c', '#e8eaed':'#f7f0e2',
        '#3c4043':'#665235', '#2b2c30':'#24201a', '#8ab4f8':'#e8bd68',
        'rgba(43,44,48,.85)':'#24201a', '#9aa0a6':'#c5b9a5'
    }.items():
        t = t.replace(old, new)
    t = replace_once(t, '</style></head><body><main>', '''
h1 { margin: 0 0 22px; text-align:center; font-size: 46px; letter-spacing: 3px; color:#e8bd68; }
.quick { display:grid; grid-template-columns:repeat(4,1fr); gap:18px; margin-bottom:30px; }
.quick a { padding:22px 10px; text-align:center; text-decoration:none; color:#f7f0e2; background:#24201a; border:2px solid #665235; border-radius:16px; }
.quick a:focus,.quick a:hover { outline:3px solid #e8bd68; background:#3b3020; }
h2 { font-size:22px; font-weight:normal; color:#c5b9a5; margin:0 0 12px; }
</style></head><body><main>
<h1>GOLDWERK</h1>''')
    t = replace_once(t, 'placeholder="Search or type an address"', 'placeholder="Suchen oder Adresse eingeben"')
    t = replace_once(t, '<div class="grid">)HTML"', '''<nav class="quick" aria-label="Schnellzugriff">
<a href="https://www.xbox.com/play">Xbox Cloud Gaming</a>
<a href="https://www.youtube.com/">YouTube</a>
<a href="https://duckduckgo.com/">DuckDuckGo</a>
<a href="https://de.wikipedia.org/">Wikipedia</a>
</nav>
<h2>Deine Seiten</h2>
<div class="grid">)HTML"''')
    t = replace_once(t, 'Sites you bookmark or visit often show here.', 'Deine Lesezeichen und häufig besuchten Seiten erscheinen hier.')
    s = s[:start] + t + s[end:]
    s = replace_once(s, 'Kind::Choice, "https://www.google.com/search?q=",\n',
                        'Kind::Choice, "https://duckduckgo.com/?q=",\n')
    s = replace_once(s, 'wisp_setting("search", "https://www.google.com/search?q=")',
                        'wisp_setting("search", "https://duckduckgo.com/?q=")')
    s, n = re.subn(r'("save_logins", "Saved logins"[^\n]*\n\s*Kind::Toggle, )"1"', r'\g<1>"0"', s)
    if n != 1:
        raise ValueError("Saved logins preference not found")
    s = replace_once(s, '"With ad blocking on, an ad YouTube still plays ends as it starts", Kind::Toggle, "1"',
                        '"With ad blocking on, an ad YouTube still plays ends as it starts", Kind::Toggle, "0"')
    set_text(page, s)

    browser = "app/src/ui/browser.cpp"
    s = read(browser)
    s = replace_once(s, 'wisp_setting("search", "https://www.google.com/search?q=")',
                        'wisp_setting("search", "https://duckduckgo.com/?q=")')
    s = replace_count(s, 'wisp_setting_int("save_logins", 1)', 'wisp_setting_int("save_logins", 0)', 2)
    s = replace_once(s, 'wisp_setting_int("youtube_ad_skip", 1)', 'wisp_setting_int("youtube_ad_skip", 0)')
    s = replace_once(s, '<title>About OrbisWeb</title>', '<title>Über GOLDWERK</title>')
    s = replace_once(s, '<h1>OrbisWeb</h1>', '<h1>GOLDWERK Browser</h1>')
    s = replace_once(s, 'A web browser for the PS4 &middot; version __VERSION__',
                     'PS4-Browser &middot; GOLDWERK __VERSION__ &middot; basierend auf OrbisWeb 1.10')
    set_text(browser, s)
    # Keep upstream names, scheme, binary paths and credit intact. Only isolate writable path.
    candidates = [p for p in (root / "app/src").rglob("*")
                  if p.is_file() and p.suffix in {".cpp", ".c", ".h", ".hpp"} and "third_party" not in p.parts]
    candidates += [root / "app/data/fonts.conf", root / "app/data/ext/api.js"]
    for f in candidates:
        if not f.exists():
            continue
        rel = f.relative_to(root).as_posix()
        s = read(rel)
        if "/data/Wisp" in s:
            set_text(rel, s.replace("/data/Wisp", "/data/Goldwerk"))
    if '#define WISP_DATA "/data/Goldwerk"' not in changes.get("app/src/common/wisp.h", ""):
        raise ValueError("Profile isolation not applied")
    # All checks before writes; source checkout must be clean and owned by this project.
    for rel, content in changes.items():
        (root / rel).write_text(content, encoding="utf-8")
    print("GOLDWERK: patched", len(changes), "source files.")
    for rel in sorted(changes):
        print("  " + rel)

if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as exc:
        sys.exit(f"Patch stopped: {exc}")

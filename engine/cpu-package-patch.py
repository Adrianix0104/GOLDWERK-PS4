#!/usr/bin/env python3
"""Experimental CPU-only first package of GOLDWERK (OrbisWeb 1.10).
Preserve the CPU web, UI and network processes; GPU backend deliberately absent.
Licensed as OrbisWeb, GPL-2.0-or-later.
"""
import argparse
from pathlib import Path
import re

parser = argparse.ArgumentParser()
parser.add_argument("source", type=Path)
root = parser.parse_args().source
planned = {}

def exact(text, old, new, count=1):
    if text.count(old) != count:
        raise ValueError(f"Unexpected occurrence count for {old[:100]!r}: {text.count(old)}")
    return text.replace(old, new)

def change(path, transform):
    f = root / path
    planned[f] = transform(f.read_text(encoding="utf-8"))

def cmake(s):
    # The upstream GPU executable needs the unreleased Etterna Mesa branch.
    start = s.index("# Mesa for the web process: EGL")
    stop = s.index("# wisp_web: the web process", start)
    s = s[:start] + "# GOLDWERK initial CPU build: GPU backend excluded.\n" + s[stop:]
    s = exact(s, "foreach (child web web_gpu net)", "foreach (child web net)")
    s = exact(s, "foreach (child web web_gpu)", "foreach (child web)", 3)
    s = exact(s, 'target_compile_definitions(wisp_web_gpu PRIVATE WISP_VERSION="${WISP_VERSION}" WISP_CHILD_WEB WISP_WEB_GPU)\n', "")
    start = s.index("# RADV and the kit's presenter as ps4_kit_link_mesa links them")
    s = s[:start] + "# GOLDWERK CPU build: no Mesa / Dawn link targets.\n"
    if re.search(r"^\s*(target_\w+\(wisp_web_gpu|ps4_kit_app\(wisp_web_gpu)", s, re.M):
        raise ValueError("Unexpected GPU target remains")
    return s

def settings(s):
    # Force CPU even if an old preference file contains GPU settings.
    old = '''WispRendering wisp_rendering()
{
    const char *value = wisp_setting("rendering", "hybrid");
    if (!strcmp(value, "cpu"))
        return WispRendering::Cpu;
    if (!strcmp(value, "gpu"))
        return WispRendering::Gpu;
    return WispRendering::Hybrid;
}'''
    s = exact(s, old, '''WispRendering wisp_rendering()
{
    // GOLDWERK first test build: no GPU child is packaged.
    return WispRendering::Cpu;
}''')
    s = exact(s, 'wisp_setting_set("rendering", mode == WispRendering::Cpu ? "cpu" : mode == WispRendering::Gpu ? "gpu" : "hybrid");',
              '(void)mode;\n    wisp_setting_set("rendering", "cpu");')
    return s

def pages(s):
    old = '''{"Drawing and memory", "rendering", "Drawing", "Who draws pages. CPU + GPU: the CPU paints, the GPU composites and scrolls", Kind::Choice, "hybrid",
         {{"cpu", "CPU"}, {"hybrid", "CPU + GPU"}, {"gpu", "GPU"}}, Applies::Restart},'''
    new = '''{"Drawing and memory", "rendering", "Drawing", "GOLDWERK test version: CPU rendering only. GPU support is not included in this package.", Kind::Choice, "cpu",
         {{"cpu", "CPU"}}, Applies::Restart},'''
    s = exact(s, old, new)
    s = exact(s, '        {"Drawing and memory", "canvas_gpu", "Canvases on the GPU", "2D canvases drawn by Skia on the GPU", Kind::Toggle, "0", {}, Applies::NewPages},\n', "")
    return s

def package(s):
    s = exact(s, 'cp "$B/wisp_web_gpu_eboot/eboot.bin" "$STAGE/wisp-web-gpu.bin"\n', "")
    s = exact(s, "for t in wisp wisp_web wisp_web_gpu wisp_net; do", "for t in wisp wisp_web wisp_net; do")
    return s

change("app/CMakeLists.txt", cmake)
change("app/src/common/wisp_settings.cpp", settings)
change("app/src/ui/pages.cpp", pages)
change("app/package.sh", package)
for f, s in planned.items():
    f.write_text(s, encoding="utf-8")
    print("CPU build:", f)

#!/usr/bin/env python3
"""Exercise the actual C++ startup recovery function with settings mocks."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
src = (Path(sys.argv[1]) / "app/src/ui/browser.cpp").read_text(encoding="utf-8")
a = src.index("bool goldwerk_recover_gpu(")
b = src.index("// Starts Wisp again", a)
body = src[a:b]
harness = r'''
#include <cassert>
#include <string>
enum class WispRendering { Cpu, Hybrid, Gpu };
WispRendering mode = WispRendering::Cpu;
int fallback = 0;
int clears = 0;
WispRendering wisp_rendering(){return mode;}
int wisp_setting_int(const char*, int){return fallback;}
void wisp_set_rendering(WispRendering m){mode=m;}
void wisp_setting_remove(const char*){fallback=0;clears++;}
void wisp_log(const char*, ...){}
'''
tests = r'''
int main(){
    assert(!goldwerk_recover_gpu("running"));
    assert(clears==0);
    mode=WispRendering::Hybrid;
    assert(!goldwerk_recover_gpu("restart")); // intentional Settings restart
    assert(mode==WispRendering::Hybrid);
    assert(goldwerk_recover_gpu("running"));
    assert(mode==WispRendering::Cpu && clears==1);
    mode=WispRendering::Gpu;
    assert(!goldwerk_recover_gpu("ended")); // normal menu close
    assert(mode==WispRendering::Gpu);
    assert(goldwerk_recover_gpu("running"));
    assert(mode==WispRendering::Cpu && clears==2);
    fallback=1;
    assert(goldwerk_recover_gpu("running"));
    assert(fallback==0 && clears==3);
}
'''
with tempfile.TemporaryDirectory() as d:
    p=Path(d)/"recovery.cpp"
    binary=Path(d)/"recovery"
    p.write_text(harness+body+tests)
    subprocess.run([os.environ.get("CXX", "g++"), "-std=c++17", "-Wall", "-Wextra", "-Werror", str(p), "-o", str(binary)], check=True)
    subprocess.run([str(binary)], check=True)
print("GOLDWERK Gaming CPU startup recovery host tests passed.")

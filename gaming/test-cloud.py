"""Test actual domain matching and ad exception helpers with URI/settings mocks."""
from pathlib import Path
import tempfile, subprocess, sys
s = (Path(sys.argv[1]) / "app/src/ui/browser.cpp").read_text()
a = s.index("bool goldwerk_xbox_host(")
b = s.index("void goldwerk_refresh_adblock(", a)
body = s[a:b]
assert "M_ADBLOCK_GLOBAL" in s and "WEBKIT_LOAD_REDIRECTED" in s
assert 'case M_ADBLOCK_GLOBAL:' in s
base = r'''
#include <algorithm>
#include <cassert>
#include <cctype>
#include <string>
int g_ascii_tolower(unsigned char c){return std::tolower(c);}
int xbox_exception = 1;
bool site_allow = false;
std::string page_host(const std::string &uri){
    auto start = uri.find("://"); if(start==std::string::npos)return "";
    start+=3; return uri.substr(start,uri.find('/',start)-start);
}
struct Site{bool ads;};
Site site_of(const std::string &){return {site_allow};}
int wisp_setting_int(const char*,int){return xbox_exception;}
'''
checks = r'''
int main(){
    assert(goldwerk_xbox_host("xbox.com"));
    assert(goldwerk_xbox_host("PLAY.XBOX.COM"));
    assert(!goldwerk_xbox_host("evilxbox.com"));
    assert(!goldwerk_xbox_host("xbox.com.evil.example"));
    assert(!goldwerk_xbox_host(".xbox.com"));
    assert(!goldwerk_should_block_ads("https://play.xbox.com/"));
    assert(goldwerk_should_block_ads("http://xbox.com/"));
    assert(goldwerk_should_block_ads("https://xbox.com.evil.example/"));
    xbox_exception=0;
    assert(goldwerk_should_block_ads("https://xbox.com/"));
    site_allow=true;
    assert(!goldwerk_should_block_ads("https://example.com/"));
}
'''
with tempfile.TemporaryDirectory() as d:
    cpp, exe = Path(d)/"cloud.cpp", Path(d)/"cloud"
    cpp.write_text(base+body+checks)
    subprocess.run(["g++","-std=c++17","-Wall","-Wextra","-Werror",str(cpp),"-o",str(exe)],check=True)
    subprocess.run([str(exe)],check=True)
print("Xbox ad exception host tests passed.")

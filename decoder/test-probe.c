#include "probe.h"
#include <assert.h>

static int initial_find, next_find, load_rc, unload_rc, missing;
static unsigned finds, loads, unloads, resolutions;
static int finds_mock(uint32_t *handle) {
    *handle = 42;
    return finds++ ? next_find : initial_find;
}
static int load_mock(void) { ++loads; return load_rc; }
static int unload_mock(void) { ++unloads; return unload_rc; }
static int resolve_mock(uint32_t handle, const char *name) {
    assert(handle == 42 && name);
    return (int)resolutions++ != missing;
}
static GWResult run(int initial, int next, int load, int unload, int missing_index) {
    initial_find=initial; next_find=next; load_rc=load; unload_rc=unload; missing=missing_index;
    finds=loads=unloads=resolutions=0;
    const GWBackend backend={finds_mock,load_mock,unload_mock,resolve_mock};
    return gw_probe(&backend, NULL);
}
int main(void) {
    GWResult r=run(1,1,0,0,-1);
    assert(r.status==GW_SYMBOLS_OK && r.found==8 && loads==0 && unloads==0 && resolutions==11);
    r=run(0,1,0,0,-1);
    assert(r.status==GW_SYMBOLS_OK && loads==1 && unloads==1);
    r=run(0,0,-1,0,-1);
    assert(r.status==GW_NO_MODULE && loads==1 && unloads==0 && resolutions==0);
    r=run(0,0,0,0,-1);
    assert(r.status==GW_NO_MODULE && unloads==1);
    r=run(0,1,0,0,3);
    assert(r.status==GW_INCOMPLETE && r.found==7 && unloads==1);
    r=run(1,1,0,0,9);
    assert(r.status==GW_SYMBOLS_OK && r.found==8); /* optional HEVC absent */
    r=run(-1,1,0,0,-1);
    assert(r.status==GW_ENUM_FAILED && loads==0 && resolutions==0);
    r=run(0,-1,0,0,-1);
    assert(r.status==GW_ENUM_FAILED && unloads==1 && resolutions==0);
    r=run(0,1,0,-1,-1);
    assert(r.status==GW_SYMBOLS_OK && r.unload_failed);
    r=run(0,1,-1,0,-1);
    assert(r.status==GW_SYMBOLS_OK && loads==1 && unloads==0);
    puts("10 decoder discovery mock tests passed.");
    return 0;
}

#ifndef GOLDWERK_DECODER_PROBE_H
#define GOLDWERK_DECODER_PROBE_H
#include <stdio.h>
#include <stdint.h>

typedef struct {
    int (*find)(uint32_t *handle); /* 1 found, 0 absent, <0 enumeration failure */
    int (*load)(void);
    int (*unload)(void);
    int (*resolve)(uint32_t handle, const char *name);
} GWBackend;

typedef enum { GW_NO_MODULE, GW_INCOMPLETE, GW_SYMBOLS_OK, GW_ENUM_FAILED } GWStatus;
typedef struct { GWStatus status; unsigned found, total; int unload_failed; } GWResult;

static const char *const gw_required[] = {
    "sceVideodec2QueryDecoderMemoryInfo",
    "sceVideodec2CreateDecoder",
    "sceVideodec2Decode",
    "sceVideodec2Flush",
    "sceVideodec2DeleteDecoder",
    "sceVideodec2QueryComputeMemoryInfo",
    "sceVideodec2AllocateComputeQueue",
    "sceVideodec2ReleaseComputeQueue"
};
static const char *const gw_optional[] = {
    "sceVideodec2QueryHevcDecoderMemoryInfo",
    "sceVideodec2CreateHevcDecoder",
    "sceVideodec2GetHevcPictureInfo"
};

#define GW_LOG(...) do { if (log) { fprintf(log, __VA_ARGS__); fflush(log); } } while (0)
static GWResult gw_probe(const GWBackend *api, FILE *log) {
    GWResult result = { GW_NO_MODULE, 0, sizeof(gw_required)/sizeof(gw_required[0]), 0 };
    uint32_t handle = 0;
    int owned = 0, found = api->find(&handle);
    GW_LOG("Initial module lookup: %d\n", found);
    if (found < 0) { result.status = GW_ENUM_FAILED; goto done; }
    if (!found) {
        GW_LOG("Requesting normal VIDEODEC2 system module (no firmware writes)\n");
        int rc = api->load();
        GW_LOG("Module load: 0x%08x\n", (unsigned)rc);
        owned = rc == 0;
        found = api->find(&handle);
        GW_LOG("Module lookup after load: %d\n", found);
        if (found < 0) { result.status = GW_ENUM_FAILED; goto done; }
        if (!found) goto done;
    }
    GW_LOG("Checking H.264 and compute-queue entry points; no decoder calls\n");
    for (unsigned i = 0; i < result.total; ++i) {
        int ok = api->resolve(handle, gw_required[i]);
        result.found += ok == 1;
        GW_LOG("%s: %s\n", gw_required[i], ok == 1 ? "FOUND" : "MISSING");
    }
    for (unsigned i = 0; i < sizeof(gw_optional)/sizeof(gw_optional[0]); ++i) {
        int ok = api->resolve(handle, gw_optional[i]);
        GW_LOG("optional %s: %s\n", gw_optional[i], ok == 1 ? "FOUND" : "MISSING");
    }
    result.status = result.found == result.total ? GW_SYMBOLS_OK : GW_INCOMPLETE;
done:
    if (owned) {
        int rc = api->unload();
        result.unload_failed = rc != 0;
        GW_LOG("Release own module load: 0x%08x\n", (unsigned)rc);
    }
    GW_LOG("SUMMARY status=%d symbols=%u/%u release_failed=%d\n",
           (int)result.status, result.found, result.total, result.unload_failed);
    GW_LOG("No video decoded. No GPU allocations or decoder ABI calls.\n");
    return result;
}
#undef GW_LOG

#endif

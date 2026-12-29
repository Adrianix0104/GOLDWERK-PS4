/* GOLDWERK PS4: independent decoder discovery. No decoder functions are invoked.
 * Candidate module/symbol names documented by OpenOrbis and Jaja Video Player;
 * see TEST-DECODER.md. No proprietary modules or video files are shipped.
 */
#include "probe.h"
#include <orbis/libkernel.h>
#include <orbis/Sysmodule.h>
#include <string.h>
#include <sys/stat.h>

static int find_decoder(uint32_t *handle) {
    OrbisKernelModule modules[256];
    size_t count = 0;
    if (sceKernelGetModuleList(modules, 256, &count) != 0 || count > 256)
        return -1;
    int incomplete = 0;
    for (size_t i = 0; i < count; ++i) {
        OrbisKernelModuleInfo info;
        memset(&info, 0, sizeof(info));
        info.size = sizeof(info);
        if (sceKernelGetModuleInfo(modules[i], &info) != 0) {
            incomplete = 1;
            continue;
        }
        info.name[sizeof(info.name)-1] = '\0';
        const char *base = strrchr(info.name, '/');
        base = base ? base + 1 : info.name;
        if (!strcmp(base, "libSceVideodec2.sprx") ||
            !strcmp(base, "libSceVideodec2") ||
            !strcmp(base, "SceVideodec2")) {
            *handle = modules[i];
            return 1;
        }
    }
    return incomplete ? -1 : 0;
}
static int load_decoder(void) {
    return sceSysmoduleLoadModule((enum OrbisSysModule)0xcf);
}
static int release_decoder(void) {
    return sceSysmoduleUnloadModule((enum OrbisSysModule)0xcf);
}
static int resolve_decoder(uint32_t handle, const char *name) {
    void *symbol = NULL;
    int rc = sceKernelDlsym((int32_t)handle, name, &symbol);
    return rc == 0 && symbol != NULL;
}
static void notify(const char *text) {
    OrbisNotificationRequest req;
    memset(&req, 0, sizeof(req));
    req.type = NotificationRequest;
    req.targetId = -1;
    snprintf(req.message, sizeof(req.message), "%s", text);
    sceKernelSendNotificationRequest(0, &req, sizeof(req), 0);
}
int main(void) {
    const char *directory = "/data/GoldwerkDecoder";
    (void)mkdir(directory, 0777);
    FILE *log = fopen("/data/GoldwerkDecoder/probe.txt", "w");
    if (log) { fputs("GOLDWERK Decoder Probe 0.1.0\n", log); fflush(log); }
    notify("GOLDWERK Decoder: Schnittstellen-Test startet.");
    const GWBackend backend = {find_decoder, load_decoder, release_decoder, resolve_decoder};
    GWResult result = gw_probe(&backend, log);
    const char *verdict;
    switch (result.status) {
        case GW_SYMBOLS_OK: verdict = "Schnittstellen gefunden"; break;
        case GW_INCOMPLETE: verdict = "Schnittstellen fehlen"; break;
        case GW_ENUM_FAILED: verdict = "Modulliste nicht vollstaendig lesbar"; break;
        default: verdict = "Decoder-Modul nicht gefunden"; break;
    }
    char summary[256];
    snprintf(summary, sizeof(summary), "GOLDWERK: %s (%u/%u). %s%s Kein Videotest.",
             verdict, result.found, result.total, log ? "Log in GoldwerkDecoder/probe.txt." : "Log nicht speicherbar.",
             result.unload_failed ? " Modulfreigabe fehlgeschlagen." : "");
    if (log) { fprintf(log, "%s\n", summary); fclose(log); }
    notify(summary);
    /* Let the shell display its toast, then return normally. No spin loops. */
    sceKernelUsleep(5000000);
    return 0;
}

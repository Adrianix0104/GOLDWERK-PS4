// Standalone ANGLE-on-Mesa probe; no WebKit engine or browser process.
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstdarg>
#include <pthread.h>
#include <sys/stat.h>
#include <unistd.h>
#ifndef GW_HOST_TEST
#include <ps4_kit.h>
#include <orbis/libkernel.h>
#include <cstring>
extern "C" {
void *ps4kit_vk_get_instance_proc_addr(void);
void *zink_ps4_vk_get_instance_proc_addr(void) { return ps4kit_vk_get_instance_proc_addr(); }
struct pipe_screen;
struct pipe_screen *kmsro_drm_screen_create(int, const void *) { return nullptr; }
void _ZTH23_mesa_glapi_tls_Context(void) { }
}
extern "C" void ps4_kit_configure_heap(ps4_kit_heap_options* options) {
    options->log_tag="goldwerk-angle";
    options->direct_max=768ULL<<20;
    options->overflow_direct_max=128ULL<<20;
    options->source_order=PS4_KIT_HEAP_DIRECT_FIRST;
    ps4_kit_set_min_thread_stack(256<<10);
    ps4_kit_set_default_thread_stack(256<<10);
    ps4_kit_set_thread_stacks_from_heap(1);
}
#endif
// Minimal EGL declarations, also usable on the host without development headers.
using EGLDisplay=void*; using EGLConfig=void*; using EGLContext=void*; using EGLSurface=void*;
using EGLint=int; using EGLBoolean=unsigned int; using EGLenum=unsigned int; using EGLAttrib=intptr_t;
using Proc=void(*)();
extern "C" {
// Native functions are only used for the Mesa bridge and initial display.
EGLDisplay eglGetPlatformDisplay(EGLenum, void*, const EGLAttrib*);
EGLBoolean eglInitialize(EGLDisplay,EGLint*,EGLint*);
EGLBoolean eglTerminate(EGLDisplay);
EGLDisplay EGL_GetPlatformDisplayEXT(EGLenum,void*,const EGLint*);
EGLBoolean EGL_Initialize(EGLDisplay,EGLint*,EGLint*);
EGLBoolean EGL_BindAPI(EGLenum);
EGLBoolean EGL_ChooseConfig(EGLDisplay,const EGLint*,EGLConfig*,EGLint,EGLint*);
EGLSurface EGL_CreatePbufferSurface(EGLDisplay,EGLConfig,const EGLint*);
EGLContext EGL_CreateContext(EGLDisplay,EGLConfig,EGLContext,const EGLint*);
EGLBoolean EGL_MakeCurrent(EGLDisplay,EGLSurface,EGLSurface,EGLContext);
EGLBoolean EGL_DestroyContext(EGLDisplay,EGLContext);
EGLBoolean EGL_DestroySurface(EGLDisplay,EGLSurface);
EGLBoolean EGL_Terminate(EGLDisplay);
EGLBoolean EGL_ReleaseThread();
EGLint EGL_GetError();
Proc eglGetProcAddress(const char*);
void GL_ClearColor(float,float,float,float);
void GL_Clear(unsigned);
void GL_ReadPixels(int,int,int,int,unsigned,unsigned,void*);
unsigned GL_GetError();
const unsigned char* GL_GetString(unsigned);
}
extern "C" void* wisp_angle_egl_lookup(const char* name) {
    return reinterpret_cast<void*>(eglGetProcAddress(name));
}
static FILE* report;
static void record(const char* fmt, ...) {
    va_list ap; va_start(ap,fmt); va_list cp; va_copy(cp,ap);
    vprintf(fmt,ap); fflush(stdout);
    if(report) { vfprintf(report,fmt,cp); fflush(report); }
    va_end(cp); va_end(ap);
}
static bool fail(const char* label,const char* stage) {
    record("FAIL | %s | %s | EGL=0x%x\n",label,stage,EGL_GetError()); return false;
}
static void notify(const char* msg) {
#ifndef GW_HOST_TEST
    OrbisNotificationRequest req{}; req.type=NotificationRequest; req.targetId=-1;
    snprintf(req.message,sizeof(req.message),"%s",msg);
    sceKernelSendNotificationRequest(0,&req,sizeof(req),0);
#else
    puts(msg);
#endif
}
struct Context { EGLDisplay d; EGLContext c=nullptr; EGLSurface s=nullptr; };
static constexpr EGLint NONE=0x3038;
static bool setup(Context& x,int version,const char* label,bool webgl) {
    record("BEGIN | %s | bind API / choose config\n",label);
    if(!EGL_BindAPI(0x30a0)) return fail(label,"EGL_BindAPI");
    const EGLint attr[]={0x3033,1,0x3040,4,0x3024,8,0x3023,8,0x3022,8,0x3021,8,NONE};
    EGLConfig cfg=nullptr; EGLint n=0;
    if(!EGL_ChooseConfig(x.d,attr,&cfg,1,&n)||n<1) return fail(label,"EGL_ChooseConfig");
    const EGLint surf[]={0x3057,16,0x3056,16,NONE};
    record("STEP | %s | create pbuffer\n",label);
    x.s=EGL_CreatePbufferSurface(x.d,cfg,surf); if(!x.s) return fail(label,"EGL_CreatePbufferSurface");
    // The same WebGL compatibility restrictions used by TextureMapper ANGLE.
    // Plain contexts are a separate control; strict ES2 prevents automatic ES3 upgrade.
    EGLint ctx[24]={0x3098,version}; int at=2;
    if(version==2) { ctx[at++]=0x3483; ctx[at++]=0; }
    if(webgl) {
        ctx[at++]=0x33ac; ctx[at++]=1; // WebGL compatibility
        ctx[at++]=0x3453; ctx[at++]=1; // robust resource initialization
        ctx[at++]=0x3452; ctx[at++]=0; // client arrays disabled
        ctx[at++]=0x33ad; ctx[at++]=0; // implicit names disabled
        ctx[at++]=0x3481; ctx[at++]=0; // virtualization group (same browser setting)
    }
    ctx[at]=NONE;
    record("STEP | %s | create context\n",label);
    x.c=EGL_CreateContext(x.d,cfg,nullptr,ctx); if(!x.c) return fail(label,"EGL_CreateContext");
    return true;
}
static bool draw(Context& x,const char* label) {
    record("STEP | %s | make current\n",label);
    if(!EGL_BindAPI(0x30a0)||!EGL_MakeCurrent(x.d,x.s,x.s,x.c)) return fail(label,"EGL_MakeCurrent");
    auto clearColor=&GL_ClearColor;
    auto clear=&GL_Clear;
    auto read=&GL_ReadPixels;
    auto error=&GL_GetError;
    auto str=&GL_GetString;
    bool ok=false;
    {
        const auto* renderer=str(0x1f01); const auto* version=str(0x1f02);
        record("INFO | %s | renderer=%s | version=%s\n",label,renderer?reinterpret_cast<const char*>(renderer):"(null)",version?reinterpret_cast<const char*>(version):"(null)");
        unsigned char p[4]={};
        record("STEP | %s | clear / read pixel\n",label);
        clearColor(0.25f,0.5f,0.75f,1.f); clear(0x4000); read(0,0,1,1,0x1908,0x1401,p);
        unsigned e=error();
        ok=e==0&&abs(int(p[0])-64)<=2&&abs(int(p[1])-128)<=2&&abs(int(p[2])-191)<=2&&p[3]==255;
        record("%s | %s | RGBA=%u,%u,%u,%u | GL=0x%x\n",ok?"PASS":"FAIL",label,unsigned(p[0]),unsigned(p[1]),unsigned(p[2]),unsigned(p[3]),e);
    }
    if(!EGL_MakeCurrent(x.d,nullptr,nullptr,nullptr)) return fail(label,"unbind");
    return ok;
}
static void cleanup(Context& x) {
    if(x.c) EGL_DestroyContext(x.d,x.c);
    if(x.s) EGL_DestroySurface(x.d,x.s);
    EGL_ReleaseThread();
}
struct Job { EGLDisplay display; int version; const char* label; bool webgl; bool passed=false; };
static void* worker(void* opaque) {
    auto& j=*static_cast<Job*>(opaque); Context x{j.display};
    j.passed=setup(x,j.version,j.label,j.webgl)&&draw(x,j.label); cleanup(x); return nullptr;
}
static bool run(EGLDisplay d,int version,const char* label,bool threaded,bool webgl) {
    Job j{d,version,label,webgl};
    if(!threaded) { worker(&j); return j.passed; }
    pthread_t tid; int e=pthread_create(&tid,nullptr,worker,&j);
    if(e) { record("FAIL | %s | pthread_create=%d\n",label,e); return false; }
    e=pthread_join(tid,nullptr);
    if(e) { record("ERROR | %s | pthread_join=%d\n",label,e); std::abort(); }
    return j.passed;
}
int main() {
#ifndef GW_HOST_TEST
    mkdir("/data/GoldwerkANGLEWorker",0777);
    mkdir("/data/GoldwerkANGLEWorker/cache",0777);
    setenv("MESA_LOADER_DRIVER_OVERRIDE","zink",1);
    setenv("EGL_PLATFORM","surfaceless",1);
    setenv("MESA_SHADER_CACHE_DIR","/data/GoldwerkANGLEWorker/cache",1);
    setenv("mesa_glthread","false",1);
    report=fopen("/data/GoldwerkANGLEWorker/probe.txt","w");
#else
    report=fopen("angle-worker-syntax-only.txt","w");
#endif
    notify("GOLDWERK ANGLE Worker: Test startet.");
    record("GOLDWERK ANGLE GPU worker v0.1.0\nReport: %s\n",report?"open":"UNAVAILABLE");
    record("STEP | initialize native Mesa surfaceless EGL\n");
    auto native=eglGetPlatformDisplay(0x31dd,nullptr,nullptr);
    EGLint major=0,minor=0;
    if(!native||!eglInitialize(native,&major,&minor)) {
        record("FAIL | native Mesa EGL initialization\n");
        notify("GOLDWERK ANGLE Worker: Mesa EGL fehlgeschlagen.");
        if(report) fclose(report);
#ifndef GW_HOST_TEST
        sleep(5);
#endif
        return 1;
    }
    record("INFO | native Mesa EGL %d.%d\n",major,minor);
    record("STEP | initialize ANGLE GLES backend, native EGL surfaceless\n");
    const EGLint platform[]={0x3203,0x320e,0x3209,0x348e,0x348f,0x31dd,NONE};
    auto d=EGL_GetPlatformDisplayEXT(0x3202,nullptr,platform);
    if(!d||!EGL_Initialize(d,&major,&minor)) {
        fail("ANGLE","initialize");
        eglTerminate(native);
        notify("GOLDWERK ANGLE Worker: ANGLE Initialisierung fehlgeschlagen.");
        if(report) fclose(report);
#ifndef GW_HOST_TEST
        sleep(5);
#endif
        return 1;
    }
    record("INFO | ANGLE EGL %d.%d\n",major,minor);
    int pass=0;
    pass+=run(d,2,"main plain ES2",false,false);
    pass+=run(d,3,"main plain ES3",false,false);
    pass+=run(d,2,"worker plain ES2",true,false);
    pass+=run(d,3,"worker plain ES3",true,false);
    pass+=run(d,2,"main WebGL profile ES2",false,true);
    pass+=run(d,3,"main WebGL profile ES3",false,true);
    pass+=run(d,2,"worker WebGL profile ES2",true,true);
    pass+=run(d,3,"worker WebGL profile ES3",true,true);
    pass+=run(d,3,"main WebGL profile ES3 recheck",false,true);
    record("STEP | terminate ANGLE EGL\n");
    EGL_Terminate(d); EGL_ReleaseThread();
    eglTerminate(native);
    record("RESULT | %d/9 passed | ANGLE on Mesa, no WebKit\n",pass);
    if(report) fclose(report);
    char msg[160]; snprintf(msg,sizeof(msg),"GOLDWERK ANGLE Worker: %d/9 bestanden. Log: /data/GoldwerkANGLEWorker/probe.txt",pass); notify(msg);
 #ifndef GW_HOST_TEST
    sleep(5);
 #endif
    return pass==9?0:1;
}

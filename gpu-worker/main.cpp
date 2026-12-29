// Standalone EGL/GLES driver test, deliberately no WebKit or ANGLE.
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
    options->log_tag="goldwerk-gpu";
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
EGLDisplay eglGetPlatformDisplay(EGLenum, void*, const EGLAttrib*);
EGLBoolean eglInitialize(EGLDisplay,EGLint*,EGLint*);
EGLBoolean eglBindAPI(EGLenum);
EGLBoolean eglChooseConfig(EGLDisplay,const EGLint*,EGLConfig*,EGLint,EGLint*);
EGLSurface eglCreatePbufferSurface(EGLDisplay,EGLConfig,const EGLint*);
EGLContext eglCreateContext(EGLDisplay,EGLConfig,EGLContext,const EGLint*);
EGLBoolean eglMakeCurrent(EGLDisplay,EGLSurface,EGLSurface,EGLContext);
EGLBoolean eglDestroyContext(EGLDisplay,EGLContext);
EGLBoolean eglDestroySurface(EGLDisplay,EGLSurface);
EGLBoolean eglTerminate(EGLDisplay);
EGLBoolean eglReleaseThread();
EGLint eglGetError();
Proc eglGetProcAddress(const char*);
}
static FILE* report;
static void record(const char* fmt, ...) {
    va_list ap; va_start(ap,fmt); va_list cp; va_copy(cp,ap);
    vprintf(fmt,ap); fflush(stdout);
    if(report) { vfprintf(report,fmt,cp); fflush(report); }
    va_end(cp); va_end(ap);
}
static bool fail(const char* label,const char* stage) {
    record("FAIL | %s | %s | EGL=0x%x\n",label,stage,eglGetError()); return false;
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
static bool setup(Context& x,int version,const char* label) {
    record("BEGIN | %s | bind API / choose config\n",label);
    if(!eglBindAPI(0x30a0)) return fail(label,"eglBindAPI");
    const EGLint attr[]={0x3033,1,0x3040,version==2?4:0x40,0x3024,8,0x3023,8,0x3022,8,0x3021,8,NONE};
    EGLConfig cfg=nullptr; EGLint n=0;
    if(!eglChooseConfig(x.d,attr,&cfg,1,&n)||n<1) return fail(label,"eglChooseConfig");
    const EGLint surf[]={0x3057,16,0x3056,16,NONE};
    record("STEP | %s | create pbuffer\n",label);
    x.s=eglCreatePbufferSurface(x.d,cfg,surf); if(!x.s) return fail(label,"eglCreatePbufferSurface");
    const EGLint ctx[]={0x3098,version,NONE};
    record("STEP | %s | create context\n",label);
    x.c=eglCreateContext(x.d,cfg,nullptr,ctx); if(!x.c) return fail(label,"eglCreateContext");
    return true;
}
static bool draw(Context& x,const char* label) {
    record("STEP | %s | make current\n",label);
    if(!eglBindAPI(0x30a0)||!eglMakeCurrent(x.d,x.s,x.s,x.c)) return fail(label,"eglMakeCurrent");
    auto clearColor=reinterpret_cast<void(*)(float,float,float,float)>(eglGetProcAddress("glClearColor"));
    auto clear=reinterpret_cast<void(*)(unsigned)>(eglGetProcAddress("glClear"));
    auto read=reinterpret_cast<void(*)(int,int,int,int,unsigned,unsigned,void*)>(eglGetProcAddress("glReadPixels"));
    auto error=reinterpret_cast<unsigned(*)()>(eglGetProcAddress("glGetError"));
    auto str=reinterpret_cast<const unsigned char*(*)(unsigned)>(eglGetProcAddress("glGetString"));
    bool ok=false;
    if(clearColor&&clear&&read&&error&&str) {
        const auto* renderer=str(0x1f01); const auto* version=str(0x1f02);
        record("INFO | %s | renderer=%s | version=%s\n",label,renderer?reinterpret_cast<const char*>(renderer):"(null)",version?reinterpret_cast<const char*>(version):"(null)");
        unsigned char p[4]={};
        record("STEP | %s | clear / read pixel\n",label);
        clearColor(0.25f,0.5f,0.75f,1.f); clear(0x4000); read(0,0,1,1,0x1908,0x1401,p);
        unsigned e=error();
        ok=e==0&&abs(int(p[0])-64)<=2&&abs(int(p[1])-128)<=2&&abs(int(p[2])-191)<=2&&p[3]==255;
        record("%s | %s | RGBA=%u,%u,%u,%u | GL=0x%x\n",ok?"PASS":"FAIL",label,unsigned(p[0]),unsigned(p[1]),unsigned(p[2]),unsigned(p[3]),e);
    } else record("FAIL | %s | missing GLES function\n",label);
    if(!eglMakeCurrent(x.d,nullptr,nullptr,nullptr)) return fail(label,"unbind");
    return ok;
}
static void cleanup(Context& x) {
    if(x.c) eglDestroyContext(x.d,x.c);
    if(x.s) eglDestroySurface(x.d,x.s);
    eglReleaseThread();
}
struct Job { EGLDisplay display; int version; const char* label; bool passed=false; };
static void* worker(void* opaque) {
    auto& j=*static_cast<Job*>(opaque); Context x{j.display};
    j.passed=setup(x,j.version,j.label)&&draw(x,j.label); cleanup(x); return nullptr;
}
static bool run(EGLDisplay d,int version,const char* label,bool threaded) {
    Job j{d,version,label};
    if(!threaded) { worker(&j); return j.passed; }
    pthread_t tid; int e=pthread_create(&tid,nullptr,worker,&j);
    if(e) { record("FAIL | %s | pthread_create=%d\n",label,e); return false; }
    e=pthread_join(tid,nullptr);
    if(e) { record("ERROR | %s | pthread_join=%d\n",label,e); std::abort(); }
    return j.passed;
}
int main() {
#ifndef GW_HOST_TEST
    mkdir("/data/GoldwerkGPUWorker",0777);
    mkdir("/data/GoldwerkGPUWorker/cache",0777);
    setenv("MESA_LOADER_DRIVER_OVERRIDE","zink",1);
    setenv("EGL_PLATFORM","surfaceless",1);
    setenv("MESA_SHADER_CACHE_DIR","/data/GoldwerkGPUWorker/cache",1);
    setenv("mesa_glthread","false",1);
    report=fopen("/data/GoldwerkGPUWorker/probe.txt","w");
#else
    report=fopen("gpu-worker-host.txt","w");
#endif
    notify("GOLDWERK GPU Worker: Test startet.");
    record("GOLDWERK native EGL/GLES GPU worker v0.1.0\nReport: %s\n",report?"open":"UNAVAILABLE");
    record("STEP | initialize surfaceless EGL\n");
    auto d=eglGetPlatformDisplay(0x31dd,nullptr,nullptr); EGLint major=0,minor=0;
    if(!d||!eglInitialize(d,&major,&minor)) { fail("EGL","initialize"); notify("GOLDWERK GPU Worker: EGL Initialisierung fehlgeschlagen."); if(report) fclose(report);
#ifndef GW_HOST_TEST
        sleep(5);
#endif
        return 1; }
    record("INFO | EGL %d.%d\n",major,minor);
    int pass=0;
    pass+=run(d,2,"main GLES2",false); pass+=run(d,3,"main GLES3",false);
    pass+=run(d,2,"worker GLES2",true); pass+=run(d,3,"worker GLES3",true);
    pass+=run(d,3,"main GLES3 recheck",false);
    record("STEP | terminate EGL\n");
    eglTerminate(d); eglReleaseThread();
    record("RESULT | %d/5 passed | no ANGLE or WebKit involved\n",pass);
    if(report) fclose(report);
    char msg[160]; snprintf(msg,sizeof(msg),"GOLDWERK GPU Worker: %d/5 bestanden. Log: /data/GoldwerkGPUWorker/probe.txt",pass); notify(msg);
 #ifndef GW_HOST_TEST
    sleep(5);
 #endif
    return pass==5?0:1;
}

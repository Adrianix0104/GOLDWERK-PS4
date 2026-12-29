cmake_minimum_required(VERSION 3.20)
project(goldwerk_angle_worker C CXX ASM)
set(WB $ENV{HOME}/wisp-build)
set(PS4_MESA_BUILD ${WB}/build/mesa CACHE PATH "Pinned GOLDWERK Mesa build")
set(PS4_MESA_SRC ${WB}/src/mesa CACHE PATH "Pinned GOLDWERK Mesa source")
set(PS4_KIT_NETFS OFF CACHE BOOL "No network file services in standalone probe")
include($ENV{HOME}/ps4-kit/ps4-kit.cmake)
# Same section garbage collection rule as the browser's proven build.
file(READ ${PS4_LINK_SCRIPT} link_script)
string(REPLACE "KEEP(*(.data.rel.ro .data.rel.ro.*))" "*(.data.rel.ro .data.rel.ro.*)" link_script "${link_script}")
file(WRITE ${PS4_LINK_SCRIPT} "${link_script}")
add_executable(gw_angle_worker main.cpp)
target_compile_features(gw_angle_worker PRIVATE cxx_std_17)
target_compile_options(gw_angle_worker PRIVATE -O2)
# ps4-kit wraps DNS even for this offline probe. Force the real libc definition
# into the static link so create-fself cannot mistake it for a kernel import.
target_link_options(gw_angle_worker PRIVATE --gc-sections --undefined=getaddrinfo)
# The previously hardware-validated Mesa backend, with targeted ANGLE libraries above it.
set(WISP_GL_LIBS src/egl/libEGL.a src/gallium/targets/dri/libgallium-26.0.8.a src/gallium/drivers/zink/libzink.a
    src/gallium/auxiliary/libgallium.a src/gallium/auxiliary/pipe-loader/libpipe_loader_static.a
    src/gallium/winsys/sw/null/libws_null.a src/gallium/winsys/sw/wrapper/libwsw.a src/gallium/winsys/sw/dri/libswdri.a
    src/gallium/auxiliary/libgalliumvl.a src/mesa/libmesa.a src/mesa/libmesa_sse41.a
    src/mesa/glapi/glapi/libglapi_bridge.a src/mesa/glapi/shared-glapi/libglapi.a src/compiler/glsl/libglsl.a
    src/compiler/glsl/glcpp/libglcpp.a src/loader/libloader.a)
set(WISP_RADV_LIBS src/amd/vulkan/libvulkan_radeon.a src/amd/common/libamd_common.a src/amd/compiler/libaco.a
    src/amd/addrlib/libaddrlib.a src/compiler/spirv/libvtn.a src/compiler/nir/libnir.a src/compiler/libcompiler.a
    src/util/libxmlconfig.a src/util/libmesa_util.a src/util/libmesa_util_simd.a src/util/libmesa_util_clflush.a
    src/util/libmesa_util_clflushopt.a src/util/libparson.a src/util/blake3/libblake3.a src/c11/impl/libmesa_util_c11.a)
list(TRANSFORM WISP_GL_LIBS PREPEND "${PS4_MESA_BUILD}/")
list(TRANSFORM WISP_RADV_LIBS PREPEND "${PS4_MESA_BUILD}/")
target_sources(gw_angle_worker PRIVATE ${PS4_KIT_DIR}/gpu/ps4_vk_wsi.cpp)
target_include_directories(gw_angle_worker PRIVATE ${PS4_KIT_DIR}/gpu ${PS4_MESA_SRC}/include)
ps4_kit_app(gw_angle_worker)
set(ANGLE_LIB_DIR ${WB}/angle-probe-lib CACHE PATH "Targeted ANGLE archives")
foreach(lib libANGLE.a libGLESv2.a)
    if(NOT EXISTS ${ANGLE_LIB_DIR}/${lib})
        message(FATAL_ERROR "Missing ${ANGLE_LIB_DIR}/${lib}")
    endif()
endforeach()
# Link the prefixed EGL_ and GL_ entry points, not Mesa's EGL/GL entry points.
# OpenOrbis already wraps the complete link in --start-group/--end-group.
# A nested group is rejected by ld.lld; the outer group resolves the archives.
target_link_libraries(gw_angle_worker PRIVATE ${ANGLE_LIB_DIR}/libGLESv2.a ${ANGLE_LIB_DIR}/libANGLE.a)
target_link_libraries(gw_angle_worker PRIVATE --whole-archive ${WISP_RADV_LIBS} ${WISP_GL_LIBS} --no-whole-archive
    ${PS4_MESA_BUILD}/src/vulkan/util/libvulkan_util.a ${PS4_MESA_BUILD}/src/vulkan/runtime/libvulkan_lite_runtime.a
    ${PS4_SYSROOT}/lib/libz.a -lSceVideoOut -lSceSystemService)
if(EXISTS ${WB}/sysroot/lib/libexpat.a)
    target_link_libraries(gw_angle_worker PRIVATE ${WB}/sysroot/lib/libexpat.a)
elseif(EXISTS ${PS4_SYSROOT}/lib/libexpat.a)
    target_link_libraries(gw_angle_worker PRIVATE ${PS4_SYSROOT}/lib/libexpat.a)
else()
    target_link_libraries(gw_angle_worker PRIVATE -lexpat)
endif()

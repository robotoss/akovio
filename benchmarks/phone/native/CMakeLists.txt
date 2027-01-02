# libbench: the C interface in bench.h over all engines. Called by build.sh, which passes
# PLATFORM = android, iphoneos, iphonesimulator or macos. The engines are built beforehand.
cmake_minimum_required(VERSION 3.22.1)
project(akovio_bench LANGUAGES C CXX)
set(CMAKE_CXX_STANDARD 17)
set(ENGINES ${CMAKE_CURRENT_SOURCE_DIR}/../../.cache/engines CACHE PATH "")

if(PLATFORM STREQUAL android)
    set(RUST aarch64-linux-android/release)
    set(TRANSCRIBE build-android)
elseif(PLATFORM STREQUAL iphoneos)
    set(RUST aarch64-apple-ios/release)
    set(TRANSCRIBE build-iphoneos)
elseif(PLATFORM STREQUAL iphonesimulator)
    set(RUST aarch64-apple-ios-sim/release)
    set(TRANSCRIBE build-iphonesimulator)
else()
    set(RUST aarch64-apple-darwin/release)
    set(TRANSCRIBE build)
endif()

file(GLOB_RECURSE GGML ${ENGINES}/transcribe.cpp/${TRANSCRIBE}/ggml/*.a)
set(LIBS ${ENGINES}/transcribe.cpp/${TRANSCRIBE}/src/libtranscribe.a ${GGML}
         ${CMAKE_CURRENT_SOURCE_DIR}/../build/rust/${RUST}/libbench_rust.a)
include_directories(${ENGINES}/tinyasr/include ${ENGINES}/tinytranslate/include
                    ${ENGINES}/transcribe.cpp/include ${ENGINES}/translate-kit/core/include)

if(PLATFORM STREQUAL android)
    add_subdirectory(${ENGINES}/translate-kit/core translatekit_core)
    add_library(bench SHARED bench.cpp jni.cpp ${ENGINES}/translate-kit/android/translate-kit/src/main/cpp/demangle_stub.cpp)
    target_link_libraries(bench PRIVATE -Wl,--start-group ${LIBS} -Wl,--end-group translatekit_core log)
    target_link_options(bench PRIVATE -Wl,--exclude-libs,ALL -Wl,--gc-sections -Wl,--icf=all -Wl,-z,max-page-size=16384)
elseif(PLATFORM STREQUAL macos)
    add_executable(bench cli.cpp bench.cpp)
    target_link_libraries(bench PRIVATE ${LIBS} ${ENGINES}/translate-kit/apple/build/lib/macos-arm64/libtranslatekit.a
        iconv "-framework Accelerate" "-framework Metal" "-framework MetalKit" "-framework Foundation")
else()
    add_library(bench STATIC bench.cpp)
endif()

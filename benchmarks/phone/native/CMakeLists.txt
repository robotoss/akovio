# libbench: the C interface in bench.h over all engines. Called by build.sh, which passes
# PLATFORM = android, iphoneos, iphonesimulator or macos. The engines are built beforehand.
cmake_minimum_required(VERSION 3.22.1)
project(akovio_bench LANGUAGES C CXX)
set(CMAKE_CXX_STANDARD 17)
set(ENGINES ${CMAKE_CURRENT_SOURCE_DIR}/../../.cache/engines CACHE PATH "")

if(PLATFORM STREQUAL android)
    set(RUST aarch64-linux-android/release)
    set(TRANSCRIBE build-android)
    set(ONNX ${ENGINES}/onnxruntime/android/jni/arm64-v8a/libonnxruntime.so)
elseif(PLATFORM STREQUAL iphoneos)
    set(RUST aarch64-apple-ios/release)
    set(TRANSCRIBE build-iphoneos)
elseif(PLATFORM STREQUAL iphonesimulator)
    set(RUST aarch64-apple-ios-sim/release)
    set(TRANSCRIBE build-iphonesimulator)
else()
    set(RUST aarch64-apple-darwin/release)
    set(TRANSCRIBE build)
    file(GLOB ONNX ${ENGINES}/../venv/lib/python3*/site-packages/onnxruntime/capi/libonnxruntime.*.dylib)
endif()

file(GLOB_RECURSE GGML ${ENGINES}/transcribe.cpp/${TRANSCRIBE}/ggml/*.a)
set(LIBS ${ENGINES}/transcribe.cpp/${TRANSCRIBE}/src/libtranscribe.a ${GGML}
         ${CMAKE_CURRENT_SOURCE_DIR}/../build/rust/${RUST}/libbench_rust.a)
include_directories(${ENGINES}/tinyasr/include ${ENGINES}/tinytranslate/include
                    ${ENGINES}/transcribe.cpp/include ${ENGINES}/translate-kit/core/include
                    ${ENGINES}/onnxruntime/android/headers)  # the same version on every platform

if(PLATFORM STREQUAL android)
    add_subdirectory(${ENGINES}/translate-kit/core translatekit_core)
    add_library(bench SHARED bench.cpp voices.cpp live.cpp textprep.cpp jni.cpp ${ENGINES}/translate-kit/android/translate-kit/src/main/cpp/demangle_stub.cpp)
    target_link_libraries(bench PRIVATE -Wl,--start-group ${LIBS} -Wl,--end-group translatekit_core ${ONNX} log)
    target_link_options(bench PRIVATE -Wl,--exclude-libs,ALL -Wl,--gc-sections -Wl,--icf=all -Wl,-z,max-page-size=16384)
elseif(PLATFORM STREQUAL macos)
    add_executable(bench cli.cpp bench.cpp voices.cpp live.cpp textprep.cpp)
    file(CREATE_LINK ${ONNX} ${CMAKE_CURRENT_BINARY_DIR}/libonnxruntime.1.dylib SYMBOLIC)  # the name the library looks for
    set_target_properties(bench PROPERTIES BUILD_RPATH @executable_path)
    target_link_libraries(bench PRIVATE ${LIBS} ${ONNX} ${ENGINES}/translate-kit/apple/build/lib/macos-arm64/libtranslatekit.a
        iconv "-framework Accelerate" "-framework Metal" "-framework MetalKit" "-framework Foundation")
else()
    add_library(bench STATIC bench.cpp voices.cpp live.cpp textprep.cpp)
endif()

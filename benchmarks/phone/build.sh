#!/bin/zsh
# Build Akovio Bench from the engines in benchmarks/.cache/engines. Nothing is downloaded.
#     ./build.sh android | iphonesimulator | macos
#     ./build.sh iphoneos TEAM    registers org.akovio.bench in that Apple developer team
set -euo pipefail
cd "${0:A:h}"
unset LDFLAGS CPPFLAGS  # paths to Mac libraries must not get into phone builds
what=$1
sdk=$HOME/Library/Android/sdk
ndk=$sdk/ndk/28.2.13676358
tools=$sdk/cmake/3.22.1/bin
engines=$PWD/../.cache/engines
export JAVA_HOME=${JAVA_HOME:-"/Applications/Android Studio.app/Contents/jbr/Contents/Home"}
# Gradle below runs with --no-watch-fs: on an external disk it misses changes and packs old code
gradle=(~/.gradle/wrapper/dists/gradle-9.7.1-bin/*/gradle-9.7.1/bin/gradle)
echo "sdk.dir=$sdk" > local.properties

typeset -A rust=(android aarch64-linux-android iphoneos aarch64-apple-ios iphonesimulator aarch64-apple-ios-sim macos aarch64-apple-darwin)
(cd native/rust && CARGO_TARGET_DIR=../../build/rust \
    CARGO_TARGET_AARCH64_LINUX_ANDROID_LINKER=$ndk/toolchains/llvm/prebuilt/darwin-x86_64/bin/aarch64-linux-android29-clang \
    cargo build -q --release --offline --target $rust[$what])

flags=(-G Ninja -DCMAKE_MAKE_PROGRAM=$tools/ninja -DCMAKE_BUILD_TYPE=Release -DPLATFORM=$what)
case $what in
    android) flags+=(-DCMAKE_TOOLCHAIN_FILE=$ndk/build/cmake/android.toolchain.cmake -DANDROID_ABI=arm64-v8a -DANDROID_PLATFORM=android-29 -DTRANSLATEKIT_WITH_ENGINE=ON) ;;
    iphone*) flags+=(-DCMAKE_SYSTEM_NAME=iOS -DCMAKE_OSX_SYSROOT=$what -DCMAKE_OSX_ARCHITECTURES=arm64 -DCMAKE_OSX_DEPLOYMENT_TARGET=17.0) ;;
esac
$tools/cmake -Wno-dev -S native -B build/$what $flags > build/$what.log 2>&1
$tools/ninja -C build/$what bench >> build/$what.log 2>&1

case $what in
    android)
        mkdir -p android/src/main/jniLibs/arm64-v8a
        $ndk/toolchains/llvm/prebuilt/darwin-x86_64/bin/llvm-strip build/android/libbench.so -o android/src/main/jniLibs/arm64-v8a/libbench.so
        cp $engines/onnxruntime/android/jni/arm64-v8a/libonnxruntime.so android/src/main/jniLibs/arm64-v8a/
        $gradle --offline --no-watch-fs -q :shared:testAndroidHostTest :android:assembleDebug
        ls -l android/build/outputs/apk/debug/*.apk android/src/main/jniLibs/arm64-v8a/libbench.so ;;
    iphone*)
        slice=$([[ $what == iphoneos ]] && echo ios-arm64 || echo iossim-arm64)
        target=$([[ $what == iphoneos ]] && echo IosArm64 || echo IosSimulatorArm64)
        libtool -static -no_warning_for_no_symbols -o build/$what/libbench_all.a build/$what/libbench.a build/rust/$rust[$what]/release/libbench_rust.a \
            $engines/transcribe.cpp/build-$what/src/libtranscribe.a $engines/transcribe.cpp/build-$what/ggml/**/*.a \
            $engines/translate-kit/apple/build/lib/$slice/libtranslatekit.a \
            $engines/onnxruntime/ios/onnxruntime.xcframework/ios-arm64$([[ $what == iphoneos ]] || echo _x86_64-simulator)/onnxruntime.framework/onnxruntime
        $gradle --offline --no-watch-fs -q :shared:linkReleaseFramework$target
        xcodebuild -quiet -project ios/AkovioBench.xcodeproj -scheme AkovioBench -configuration Release -derivedDataPath build/xcode \
            -destination "generic/platform=${${what/iphoneos/iOS}/iphonesimulator/iOS Simulator}" ${2:+-allowProvisioningUpdates} ${2:+DEVELOPMENT_TEAM=$2} build
        du -sh build/xcode/Build/Products/Release-$what/AkovioBench.app ;;
esac

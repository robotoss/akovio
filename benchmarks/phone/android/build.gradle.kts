plugins { id("com.android.application") }

android {
    namespace = "org.akovio.bench.app"
    compileSdk = 37
    defaultConfig {
        applicationId = "org.akovio.bench"
        minSdk = 29
        targetSdk = 37
        versionCode = 1
        versionName = "1"
        ndk { abiFilters += "arm64-v8a" }
    }
    buildTypes { debug { isJniDebuggable = false } }
}

dependencies {
    implementation(project(":shared"))
    implementation("org.jetbrains.kotlinx:kotlinx-coroutines-android:1.11.0")
}

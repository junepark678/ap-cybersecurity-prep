import java.util.Properties
import org.jetbrains.kotlin.gradle.dsl.JvmTarget

plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
    id("org.jetbrains.kotlin.plugin.compose")
    id("org.jetbrains.kotlin.plugin.serialization")
    id("rust")
}

val tauriProperties = Properties().apply {
    val propFile = file("tauri.properties")
    if (propFile.exists()) {
        propFile.inputStream().use { load(it) }
    }
}

android {
    // Compose 1.13 asks for the APIs of Android 17 QPR2 to compile against. The app still targets 36.
    compileSdk {
        version = release(37) { minorApiLevel = 2 }
    }
    ndkVersion = "29.0.13846066"
    namespace = "dev.apcyprep.practice"
    defaultConfig {
        applicationId = "dev.apcyprep.practice"
        minSdk = 26
        targetSdk = 36
        // tools/android.sh sets it, so that each release is above the last (#544).
        versionCode = (System.getenv("APCY_VERSION_CODE")
            ?: tauriProperties.getProperty("tauri.android.versionCode", "1")).toInt()
        versionName = tauriProperties.getProperty("tauri.android.versionName", "1.0")
    }
    buildTypes {
        getByName("debug") {
            isDebuggable = true
            isJniDebuggable = true
            isMinifyEnabled = false
            packaging {
                jniLibs.keepDebugSymbols.add("*/arm64-v8a/*.so")
                jniLibs.keepDebugSymbols.add("*/armeabi-v7a/*.so")
                jniLibs.keepDebugSymbols.add("*/x86/*.so")
                jniLibs.keepDebugSymbols.add("*/x86_64/*.so")
            }
        }
        getByName("release") {
            optimization {
               enable = true
            }
            proguardFiles(
                *fileTree(".") {
                  include("**/*.pro")
                  exclude("build/**")
                }.files.toTypedArray()
            )
        }
    }
    // No encrypted dependency report for a store in the APK signing block.
    dependenciesInfo {
        includeInApk = false
        includeInBundle = false
    }
    // The app is in English: the libraries' strings in 74 other languages are 143 KB of the resource table.
    androidResources {
        localeFilters += "en"
    }
    // Files that only kotlin-reflect and a debugger read.
    packaging {
        resources {
            excludes += listOf("kotlin/**", "DebugProbesKt.bin", "kotlin-tooling-metadata.json")
        }
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_11
        targetCompatibility = JavaVersion.VERSION_11
    }
    buildFeatures {
        buildConfig = true
        compose = true
    }
    // A debug build can show the screens without the engine: `am start ... --ez fixture true` (docs/android-ui.md).
    sourceSets["debug"].assets.srcDir("../../../../src/shell/phone/fixtures")
    testOptions {
        unitTests.all { it.systemProperty("phone.fixtures", file("../../../../src/shell/phone/fixtures").path) }
    }
}

kotlin {
    compilerOptions {
        jvmTarget = JvmTarget.JVM_11
    }
}

rust {
    rootDirRel = "../../../"
}

dependencies {
    implementation("androidx.webkit:webkit:1.14.0")
    implementation("androidx.appcompat:appcompat:1.7.1")
    implementation("androidx.activity:activity-ktx:1.13.1")
    implementation("androidx.activity:activity-compose:1.13.1")
    implementation(platform("androidx.compose:compose-bom:2026.12.00"))
    // By the names that are in the APK, which tests/test_project_notices.py looks for.
    implementation("androidx.compose.material3:material3-android:1.5.0")
    implementation("org.jetbrains.kotlinx:kotlinx-serialization-json-jvm:1.9.0")
    testImplementation("junit:junit:4.13.2")
    implementation("com.google.android.material:material:1.12.0")
    implementation("androidx.lifecycle:lifecycle-process:2.10.0")
}

apply(from = file("tauri.build.gradle.kts"))

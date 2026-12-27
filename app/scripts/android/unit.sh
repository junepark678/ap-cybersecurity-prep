#!/bin/sh
# Runs inside the Android build image, started by `tools/android.sh unit`: the
# JVM tests of the phone's native screens (#706), on the source copy that `dev`
# keeps, with no network. They need no emulator and compile no Rust. The copy
# must have been built by `dev` once: Tauri writes part of the Gradle project.
set -eu
export GRADLE_USER_HOME=/cache/gradle GRADLE_OPTS=-Dorg.gradle.daemon=false
cd /work/app/src-tauri/gen/android
[ -f tauri.settings.gradle ] || { echo "run tools/android.sh dev once first" >&2; exit 1; }
exec gradle ${APCY_GRADLE_FLAGS:---offline} :app:testX86_64DebugUnitTest "$@"

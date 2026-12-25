#!/usr/bin/env bash
# Runs a command beside a keyring of its own (#544): a new home, a new D-Bus
# session and GNOME Keyring in it, all removed afterwards. The command starts
# from an empty environment, so it cannot reach the keyring of your session.
# For the signing tests (sign.test.mjs), never for the key the app is released
# with: that keyring is gone when the command ends. `keygen` and `sign --test`
# work there only in a checkout with no committed fingerprint.
# Usage: app/scripts/android/throwaway-keyring.sh COMMAND [ARG...]
set -euo pipefail

dir=$(mktemp -d /dev/shm/apcy-keyring.XXXXXXXX)
trap 'rm -rf -- "$dir"' EXIT
mkdir -m 700 "$dir/home" "$dir/run"

# No display either: a locked keyring cannot put a prompt on your screen.
env -i PATH="$PATH" HOME="$dir/home" XDG_RUNTIME_DIR="$dir/run" LANG=C.UTF-8 \
  ANDROID_HOME="${ANDROID_HOME:-$HOME/Android/Sdk}" \
  APCY_ANDROID_CACHE="${APCY_ANDROID_CACHE:-${XDG_CACHE_HOME:-$HOME/.cache}/apcy-android}" \
  dbus-run-session -- bash -c '
    printf throwaway > "$HOME/password"
    gnome-keyring-daemon --foreground --unlock --components=secrets < "$HOME/password" > /dev/null &
    daemon=$!
    trap "kill $daemon 2>/dev/null || true" EXIT
    for _ in $(seq 100); do
      busctl --user status org.freedesktop.secrets > /dev/null 2>&1 && break
      sleep 0.1
    done
    busctl --user status org.freedesktop.secrets > /dev/null || { echo "the throwaway keyring did not start" >&2; exit 1; }
    "$@"
  ' bash "$@"

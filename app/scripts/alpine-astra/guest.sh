#!/bin/sh
set -eu
ulimit -c 0
cat /etc/os-release
. /etc/os-release
case "$ID" in
  debian|ubuntu) dpkg-query -W ;;
  fedora) rpm -qa ;;
  alpine) apk --no-network info ;;
esac > /out/packages
if grep -Ei 'webkit|javascriptcore|^libgtk|^gtk[234]|libsoup' /out/packages; then exit 1; fi
find /usr \( -iname 'libgtk*.so*' -o -iname '*WebKit*' -o -iname '*javascriptcore*' \) >/out/preflight
test ! -s /out/preflight
touch /out/checked
export HOME=/tmp/home XDG_RUNTIME_DIR=/tmp/runtime
mkdir -p "$HOME/Downloads" "$HOME/.config" "$XDG_RUNTIME_DIR"
chmod 700 "$XDG_RUNTIME_DIR"
echo 'XDG_DOWNLOAD_DIR="$HOME/Downloads"' >"$HOME/.config/user-dirs.dirs"
export WEBKIT_INSPECTOR_SERVER=127.0.0.1:9222 TAURI_WEBVIEW_AUTOMATION=true
for n in 1 2; do
  while [ ! -e "/out/go$n" ]; do sleep 0.05; done
  /image/Practice.AppImage --appimage-extract-and-run >"/out/app$n.log" 2>&1 &
  p=$!
  while [ ! -e "/out/maps$n" ]; do kill -0 "$p"; sleep 0.1; done
  for f in /proc/[0-9]*/maps; do
    if grep -q 'appimage_extracted_.*ld-musl-' "$f"; then
      cp "$f" "/out/maps-$n-$(basename "$(dirname "$f")")"
    fi
  done
  cp -r "$HOME/Downloads" "/out/Downloads$n"
  touch "/out/mapped$n"
  wait "$p"
  sleep 0.5
  if grep -l 'appimage_extracted_.*ld-musl-' /proc/[0-9]*/maps 2>/dev/null; then exit 1; fi
  touch "/out/closed$n"
done

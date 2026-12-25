#!/bin/bash
# Runs inside one clean launch host (#132): checks that the host has no GTK or
# WebKitGTK, brings up an off-screen X server and a session bus, and runs the
# probe. Mounts: /in (AppImage, ro), /kit, /smoke, /matrix, /node (ro), /out.
set -euo pipefail
ulimit -c 0
export HOME=/root TMPDIR=/tmp XDG_RUNTIME_DIR=/tmp/xdg-runtime OUT=/out KIT=/kit
mkdir -p "$XDG_RUNTIME_DIR" "$HOME"; chmod 700 "$XDG_RUNTIME_DIR"
{ . /etc/os-release; echo "$PRETTY_NAME"; } | tee /out/os.txt
(ldd --version 2>&1 || true) | head -1 | tee -a /out/os.txt
uname -r | tee -a /out/os.txt

scan() { find / -xdev \( -path /proc -o -path /sys -o -path /in -o -path /kit -o -path /out -o -path /tmp -o -path /node \) -prune -o \( "$@" \) -print 2>/dev/null || true; }
scan -iname '*webkit*' -o -iname '*javascriptcore*' -o -iname 'libgtk-*' -o -iname 'libgdk-*' -o -iname 'libgdk_pixbuf*' -o -iname 'libsoup*' > /out/preflight.txt
scan -iname 'libgio-2*' -o -iname 'libglib-2*' > /out/preflight-glib.txt
if [ "${EXPECT_CLEAN:-1}" = 1 ]; then
  if [ -s /out/preflight.txt ]; then echo "host is not clean:"; cat /out/preflight.txt; exit 10; fi
  echo "preflight: no GTK, GDK, gdk-pixbuf, libsoup, JavaScriptCore or WebKit file on this host"
else
  echo "preflight: $(wc -l < /out/preflight.txt) GTK or WebKit files on this host (recorded, a desktop session needs some)"
fi
if [ -s /out/preflight-glib.txt ]; then echo "preflight: the host has its own GLib ($(head -1 /out/preflight-glib.txt))"; else echo "preflight: no GLib on this host"; fi
test ! -e /dev/fuse && echo "no /dev/fuse: the AppImage runs with --appimage-extract-and-run"

NODE=/node/bin/node; command -v node >/dev/null && NODE=$(command -v node)
"$NODE" --version

export DISPLAY=:88
screen=1440x960x24
if [ "${SMOKE:-0}" = 1 ]; then screen=1920x1080x24; fi
Xvfb :88 -screen 0 "$screen" -nolisten tcp > /out/xvfb.log 2>&1 &
xvfb=$!
trap 'kill "$xvfb" 2>/dev/null || true' EXIT
for _ in $(seq 100); do [ -S /tmp/.X11-unix/X88 ] && break; sleep 0.1; done
test -S /tmp/.X11-unix/X88

if [ "${SMOKE:-0}" = 1 ]; then
  work=$(mktemp -d)
  cd "$work"
  "$APPIMAGE_FILE" --appimage-extract >/dev/null
  dbus-run-session -- "$NODE" /smoke/smoke.mjs --appdir "$work/squashfs-root" \
    --webkit-driver /kit/webdriver --drop-source /kit/drop-source --fail-on-gap \
    --report /out/report.json --artifacts-dir /out
  "$NODE" /scripts/desktop-ci/check-smoke.mjs /out/report.json
  dbus-run-session -- "$NODE" /smoke/trainer.mjs --appdir "$work/squashfs-root" \
    --webkit-driver /kit/webdriver --artifacts-dir /out
  exit
fi

if [ -n "${APPDIR_VARIANT:-}" ]; then
  work=$(mktemp -d)
  (cd "$work" && "$APPIMAGE_FILE" --appimage-extract >/dev/null)
  # Exercise the resolved AppDir path, including the musl separators that
  # must fail before the loader is started.
  for name in 'Practice:Exam' $'Practice\nExam'; do
    mv "$work/squashfs-root" "$work/$name"
    status=0
    "$work/$name/AppRun" > /out/separator.txt 2>&1 || status=$?
    if [ "$status" != 127 ] || ! grep -Fq 'must not contain a colon or newline' /out/separator.txt; then
      echo "AppRun did not reject a library-path separator" >&2
      exit 1
    fi
    mv "$work/$name" "$work/squashfs-root"
  done
  case $APPDIR_VARIANT in
    space) name='Practice Exam' ;;
    tab) name=$'Practice\tExam' ;;
    *) exit 2 ;;
  esac
  export LAUNCH_APPDIR="$work/$name"
  mv "$work/squashfs-root" "$LAUNCH_APPDIR"
fi

status=0
dbus-run-session -- "$NODE" /matrix/probe.mjs || status=$?
rm -f /out/.shot.xwd
exit "$status"

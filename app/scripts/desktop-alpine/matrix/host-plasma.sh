#!/bin/bash
# Runs inside the Plasma launch host (#132): an off-screen KDE Plasma 6
# session (KWin's virtual Wayland backend plus plasmashell, no Xwayland, so a
# window that appears is a native Wayland client), then the same probe.
set -euo pipefail
ulimit -c 0
export HOME=/root TMPDIR=/tmp XDG_RUNTIME_DIR=/tmp/xdg-runtime OUT=/out KIT=/kit
mkdir -p "$XDG_RUNTIME_DIR" "$HOME"; chmod 700 "$XDG_RUNTIME_DIR"
{ . /etc/os-release; echo "$PRETTY_NAME"; } | tee /out/os.txt
(ldd --version 2>&1 || true) | head -1 | tee -a /out/os.txt
(rpm -q kwin kwin-wayland plasma-workspace spectacle 2>&1 | grep -v "not installed" || true) | tee -a /out/os.txt
find / -xdev \( -path /proc -o -path /sys -o -path /in -o -path /kit -o -path /out -o -path /tmp -o -path /node \) -prune -o \
  \( -iname '*webkit*' -o -iname '*javascriptcore*' -o -iname 'libgtk-*' -o -iname 'libgdk-*' -o -iname 'libsoup*' \) -print > /out/preflight.txt 2>/dev/null || true
echo "preflight: $(grep -ci webkit /out/preflight.txt || true) WebKit and $(grep -ciE 'libgtk-|libgdk-' /out/preflight.txt || true) GTK files on this desktop host (recorded)"

cat > /tmp/session.sh <<'SESSION'
set -euo pipefail
export XDG_SESSION_TYPE=wayland XDG_CURRENT_DESKTOP=KDE KDE_FULL_SESSION=true KDE_SESSION_VERSION=6
export LIBGL_ALWAYS_SOFTWARE=1 KWIN_SCREENSHOT_NO_PERMISSION_CHECKS=1 KWIN_LOG=/out/kwin.log
export QT_LOGGING_RULES='kwin_scripting.debug=true;js.debug=true' QT_FORCE_STDERR_LOGGING=1
kwin_wayland --virtual --width 1440 --height 960 --no-lockscreen --socket wayland-apcy > /out/kwin.log 2>&1 &
kwin=$!
for _ in $(seq 200); do [ -S "$XDG_RUNTIME_DIR/wayland-apcy" ] && break; sleep 0.1; done
test -S "$XDG_RUNTIME_DIR/wayland-apcy" || { echo "KWin did not start its Wayland socket" >&2; exit 1; }
unset QT_LOGGING_RULES QT_FORCE_STDERR_LOGGING
export WAYLAND_DISPLAY=wayland-apcy QT_QPA_PLATFORM=wayland
unset DISPLAY
# Services the shell starts over D-Bus (kactivitymanagerd, kded) need the display too.
dbus-update-activation-environment WAYLAND_DISPLAY QT_QPA_PLATFORM XDG_SESSION_TYPE XDG_CURRENT_DESKTOP KDE_FULL_SESSION KDE_SESSION_VERSION LIBGL_ALWAYS_SOFTWARE
plasmashell > /out/plasmashell.log 2>&1 &
shell=$!
trap 'kill "$shell" "$kwin" 2>/dev/null || true' EXIT
require_session() {
  kill -0 "$kwin" || { echo "KWin exited $1" >&2; return 1; }
  kill -0 "$shell" || { echo "plasmashell exited $1" >&2; return 1; }
}
sleep 15
require_session "during startup"
echo "session: kwin_wayland --virtual and plasmashell are running"
/matrix/plasma-tools.sh shot /out/desktop-before.png || { echo "Plasma baseline screenshot failed" >&2; exit 1; }
test -s /out/desktop-before.png || { echo "Plasma baseline screenshot is missing" >&2; exit 1; }
echo "session: desktop captured"
status=0
SESSION_KIND=wayland WAYLAND_TOOLS=/matrix/plasma-tools.sh /node/bin/node /matrix/probe.mjs || status=$?
require_session "during the probe"
exit "$status"
SESSION
status=0
dbus-run-session -- bash /tmp/session.sh || status=$?
rm -f /out/.shot.png
exit "$status"

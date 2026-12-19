#!/bin/bash
set -eu
export XDG_RUNTIME_DIR=/tmp/runtime
mkdir -m700 "$XDG_RUNTIME_DIR"
mkdir -p /root/.config
Xvfb :55 -screen 0 1440x960x24 -nolisten tcp >/out/xvfb.log 2>&1 &
dbus-daemon --session --address="$DBUS_SESSION_BUS_ADDRESS" --fork
for i in {1..100}; do if xdpyinfo >/dev/null 2>&1; then break; fi; sleep .1; done
if [[ "$1" == plasma ]]; then
  echo -e '[General]\nsystemdBoot=false' > /root/.config/startkderc
  export KWIN_COMPOSE=N LIBGL_ALWAYS_SOFTWARE=1
  startplasma-x11 >/out/plasma.log 2>&1 &
  for i in {1..200}; do
    if pidof plasmashell && pidof kwin_x11; then break; fi
    sleep .2
  done
  sleep 3
  pidof plasmashell && pidof kwin_x11 || exit 1
  xwininfo -root -tree >/out/plasma.windows
  import -window root /out/plasma.png
fi
touch /out/ready
if [[ "$1" == plasma ]]; then
  until test -e /out/maps1; do sleep .1; done
  pidof plasmashell; pidof kwin_x11
  import -window root /out/desktop.png
  xwininfo -root -tree > /out/app.windows
fi
exec sleep 300

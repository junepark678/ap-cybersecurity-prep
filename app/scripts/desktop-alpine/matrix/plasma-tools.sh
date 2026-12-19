#!/bin/bash
# Window operations on an off-screen KWin Wayland session for probe.mjs (#132):
#   window <title>   print "<id> <w>x<h>+<x>+<y> <frame w>x<frame h> <class>" for the window, exit 1 if none
#   names <id>       print the window's caption
#   close <title>    ask the window to close, as the title bar button does
#   shot <file.png>  capture the whole virtual screen
# KWin scripts do the first three; their print() output is read back from
# KWin's log through a one-time marker.
set -euo pipefail
LOG=${KWIN_LOG:-/out/kwin.log}

kwin_script() {   # body of a KWin script on stdin; prints the lines it print()ed
  local nonce="APCY$RANDOM$RANDOM" file id
  file=$(mktemp /tmp/apcy-kwin-XXXXXX.js)
  { echo "const mark = '$nonce';"; cat; echo "print(mark + ' END');"; } > "$file"
  id=$(dbus-send --session --print-reply --dest=org.kde.KWin /Scripting org.kde.kwin.Scripting.loadScript \
        "string:$file" "string:$nonce" | awk '/int32/ { print $2 }')
  dbus-send --session --print-reply --dest=org.kde.KWin "/Scripting/Script$id" org.kde.kwin.Script.run > /dev/null
  for _ in $(seq 50); do grep -q "$nonce END" "$LOG" && break; sleep 0.1; done
  dbus-send --session --print-reply --dest=org.kde.KWin "/Scripting/Script$id" org.kde.kwin.Script.stop > /dev/null || true
  rm -f "$file"
  grep -a "$nonce" "$LOG" | sed "s/.*$nonce //" | grep -v '^END$' || true
}

case $1 in
  window)
    out=$(kwin_script <<JS
for (const w of workspace.windowList()) {
  if (w.caption === '$2' && w.normalWindow) {
    const c = w.clientGeometry, f = w.frameGeometry;
    print(mark + ' ' + w.internalId + ' ' + Math.round(c.width) + 'x' + Math.round(c.height) + '+' + Math.round(c.x) + '+' + Math.round(c.y)
      + ' ' + Math.round(f.width) + 'x' + Math.round(f.height) + ' ' + w.resourceClass);
  }
}
JS
)
    [ -n "$out" ] || exit 1
    echo "$out" | head -1 ;;
  names)
    kwin_script <<JS
for (const w of workspace.windowList()) if (String(w.internalId) === '$2') print(mark + ' ' + w.caption);
JS
    ;;
  close)
    out=$(kwin_script <<JS
for (const w of workspace.windowList()) if (w.caption === '$2' && w.normalWindow) { w.closeWindow(); print(mark + ' closed'); }
JS
)
    [ "$out" = closed ] ;;
  shot)
    rm -f "$2"
    spectacle --background --nonotify --fullscreen --output "$2" > /dev/null 2>&1
    for _ in $(seq 50); do [ -s "$2" ] && exit 0; sleep 0.1; done
    exit 1 ;;
  *) exit 2 ;;
esac

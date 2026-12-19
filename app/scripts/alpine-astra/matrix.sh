#!/bin/bash
set -euo pipefail
D=${D:-$HOME/.cache/apcy-132-alpine-astra}
S=$(cd "$(dirname "$0")" && pwd)
run=$(mktemp -d "$D/matrix.XXXXXXXX")
echo "$run"
name=apcy-astra-$$
cleanup() { podman rm -f -t 0 --ignore "$name-driver" "$name-guest" >/dev/null; podman rm -f -t 0 --ignore "$name-x" >/dev/null; }
trap cleanup EXIT
for guest in "${@:-}"; do
  case $guest in
    ubuntu) image=8e9535ad1abbecf1f8f7b41afd69df511aea86a0b908a53c73118c21e6c4c50f ;;
    debian) image=b1cc73e64d14d8ef890b767427fe0cc67eb4b78ee513cc7166e739f25e2de095 ;;
    alpine) image=846446f1570e732233d3026bfa80b922f2b2dee4a2bc9f0bf57825171ef9bd49 ;;
    fedora) image=e2534584b951c62a863a5ae189fda51f981010d2e37f2a70a5a3bcda895b64a2 ;;
    *) exit 2 ;;
  esac
  out=$run/$guest
  mkdir -p "$out/x"
  session=xvfb
  if [[ $guest == debian ]]; then session=plasma; fi
  common=(--pull=never --hostname exam-test -e DISPLAY=:55 -e DBUS_SESSION_BUS_ADDRESS=unix:path=/out/bus -v "$out:/out" -v "$out/x:/tmp/.X11-unix" -v "$S:/tests:ro")
  podman run -d --name "$name-x" --network=none "${common[@]}" 39bb718300ea0e970a6b1a8eaf2776d3ec73fad89881740d277a614549e01a63 bash /tests/display.sh "$session"
  for _ in {1..250}; do [[ -f "$out/ready" ]] && break; sleep .2; done
  podman logs "$name-x" > "$out/display.log" 2>&1
  test -f "$out/ready"
  podman run -d --name "$name-guest" --network="container:$name-x" "${common[@]}" -v "$D/Practice.AppImage:/image/Practice.AppImage:ro" "$image" sh /tests/guest.sh
  for _ in {1..100}; do [[ -f "$out/checked" ]] && break; sleep .1; done
  podman logs "$name-guest" >"$out/guest.log" 2>&1
  podman logs "$name-x" >"$out/display.log" 2>&1
  test -f "$out/checked"
  result=0
  timeout 100 podman run --name "$name-driver" --network="container:$name-x" "${common[@]}" -v "$S/../../desktop-smoke/png.mjs:/png.mjs:ro" 205782b63c8a4e223c008e1795fcc1fc52a7ce82857dcbe1b8b4015027851059 sh -ec 'cc /tests/close.c -o /tmp/close -lX11; node /tests/drive.mjs' >"$out/test.log" 2>&1 || result=$?
  podman logs "$name-guest" >"$out/guest.log" 2>&1
  podman logs "$name-x" >"$out/display.log" 2>&1
  cat "$out/test.log"
  test "$result" = 0
  test "$(podman wait "$name-guest")" = 0
  cleanup
done

#!/bin/sh
# Seal the checked AppDir after its dependency and notice gates have passed.
set -eu
: "${CONTENT:?}" "${SOURCE_DATE_EPOCH:=1767225600}"
export SOURCE_DATE_EPOCH
NAME="Practice_Exam-$CONTENT-x86_64"
WORK=/out/work-$CONTENT
A=$WORK/AppDir
R=$WORK/report

echo "== seal"
echo "${APK_LOCK_SHA:?}  /spike/apk.lock" | sha256sum -c -
find "$A" -exec touch -h -d "@$SOURCE_DATE_EPOCH" {} +
( cd "$A" && find . -type f -print0 | LC_ALL=C sort -z | xargs -0 sha256sum ) > "$R/payload.sha256"
( cd "$A" && find . -type l -exec sh -c 'printf "%s -> %s\n" "$1" "$(readlink "$1")"' _ {} \; | LC_ALL=C sort ) > "$R/payload.links"
du -sk "$A" | cut -f1 > "$R/appdir-kib"
# Small blocks: the runtime decompresses and keeps whole blocks, so 1 MiB ones cost
# 60 MB of memory and 300 ms of the start.
mksquashfs "$A" "$WORK/payload.squashfs" -root-owned -noappend -no-xattrs -comp zstd -Xcompression-level 19 -b 128K \
  -quiet -no-progress   # timestamps come from SOURCE_DATE_EPOCH
image="/out/$NAME.AppImage.tmp"
cat /tools/runtime-x86_64 "$WORK/payload.squashfs" > "$image"
chmod 755 "$image"

verify_tree() (
  cd "$1"
  find . -type f -print0 | LC_ALL=C sort -z | xargs -0 sha256sum | cmp - "$R/payload.sha256"
  find . -type l -exec sh -c 'printf "%s -> %s\n" "$1" "$(readlink "$1")"' _ {} \; | LC_ALL=C sort | cmp - "$R/payload.links"
)
temp=$(mktemp -d)
trap 'rm -rf "$temp"' EXIT
unsquashfs -strict-errors -no-progress -q -offset "$(wc -c </tools/runtime-x86_64)" -d "$temp/unsquashfs" "$image"
verify_tree "$temp/unsquashfs"
(cd "$temp" && "$image" --appimage-extract >/dev/null)
verify_tree "$temp/squashfs-root"
echo "independent SquashFS and AppImage runtime extractions match the checked AppDir"

rm "$WORK/payload.squashfs"
mv "$image" "/out/$NAME.AppImage"
( cd /out && sha256sum "$NAME.AppImage" ) | tee "$R/appimage.sha256"
ls -l "/out/$NAME.AppImage"
echo "files: $(wc -l < "$R/payload.sha256"), AppDir $(cat "$R/appdir-kib") KiB"

jq -n --arg appimage "$(cut -d' ' -f1 "$R/appimage.sha256")" \
  --arg apkLock "$APK_LOCK_SHA" \
  --arg commit "$(cat /src/REVISION)" \
  --argjson clean "$(if [ -s /src/CHANGED ]; then echo false; else echo true; fi)" \
  --arg inputManifest "${APCY_DESKTOP_INPUTS_SHA256:?}" \
  --arg runtime "$(sha256sum </tools/runtime-x86_64 | cut -d' ' -f1)" \
  '$ARGS.named' > "$R/appimage-build.json"

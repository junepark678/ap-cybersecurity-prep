#!/bin/sh
set -eu
cd /w/src/app
dir=/w/Practice.AppDir
rm -rf "$dir"
mkdir -p "$dir/usr/bin" "$dir/usr/lib" "$dir/usr/libexec/webkit2gtk-4.1" "$dir/empty"
cp src-tauri/target/release/practice-exam "$dir/usr/bin/"
cp dist/THIRD-PARTY-LICENSES.txt "$dir/"
cp src-tauri/icons/128x128.png "$dir/practice-exam.png"
cat >"$dir/practice-exam.desktop" <<'DESKTOP'
[Desktop Entry]
Type=Application
Name=Practice Exam
Exec=practice-exam
Icon=practice-exam
Categories=Education;
DESKTOP
cat >"$dir/fonts.conf" <<'FONTS'
<fontconfig>
  <dir prefix="relative">usr/share/fonts</dir>
  <cachedir prefix="xdg">fontconfig</cachedir>
</fontconfig>
FONTS
cc -Os -static -s -o "$dir/AppRun" scripts/alpine-astra/entry.c
# In this spike /usr is the common prefix of libexec, the injected bundle
# and the module caches. APCY_ALPINE limits the redirected subdirectories.
cc -Os -fPIC -shared -o "$dir/usr/lib/redirect.so" -DAPCY_ALPINE -DPREFIX='"/usr"' -DNAME='"redirect.so"' scripts/desktop-ci/apcy-webkit-paths.c -ldl -lpthread
: >/w/files
for x in /usr/libexec/webkit2gtk-4.1/WebKit*Process; do
  cp "$x" "$dir$x.bin"
  cp "$dir/AppRun" "$dir$x"
  echo "$x" >>/w/files
done
for x in /usr/lib/webkit2gtk-4.1/injected-bundle/*.so /usr/lib/gio/modules/*.so \
         /usr/lib/gtk-3.0/3.0.0/immodules/*.so /usr/lib/gdk-pixbuf-2.0/*/loaders/*.so; do
  mkdir -p "$dir${x%/*}"
  cp "$x" "$dir$x"
  echo "$x" >>/w/files
done
for x in /usr/lib/gio/modules/giomodule.cache /usr/lib/gtk-3.0/3.0.0/immodules.cache \
         /usr/lib/gdk-pixbuf-2.0/*/loaders.cache; do
  cp "$x" "$dir$x"
done
for x in /usr/share/glib-2.0/schemas/*.xml /usr/share/fonts/dejavu/DejaVuSans.ttf \
         /usr/share/icu/*/*.dat /usr/share/mime/packages/freedesktop.org.xml; do
  mkdir -p "$dir${x%/*}"
  cp "$x" "$dir$x"
  echo "$x" >>/w/files
done
glib-compile-schemas "$dir/usr/share/glib-2.0/schemas"
update-mime-database "$dir/usr/share/mime"
# Only the compiled database is used.
mv "$dir/usr/share/mime/mime.cache" /w/mime.cache
rm -rf "$dir/usr/share/mime"
mkdir "$dir/usr/share/mime"
mv /w/mime.cache "$dir/usr/share/mime/"
node scripts/alpine-astra/closure.mjs
node scripts/alpine-astra/inventory.mjs
du -sh "$dir"
export ARCH=x86_64 PATH=/w/appimagetool/usr/bin:$PATH
appimagetool --runtime-file /w/runtime-x86_64 --no-appstream --comp zstd \
  --mksquashfs-opt=-processors --mksquashfs-opt=3 --mksquashfs-opt=-Xcompression-level --mksquashfs-opt=8 \
  "$dir" /w/Practice.AppImage
node --input-type=module <<'END'
import { readFileSync as read } from 'node:fs';
import { runtimePrefix, checkDigest, sha256 } from './scripts/desktop-ci/linux-library-bytes.mjs';
const image = read('/w/Practice.AppImage');
runtimePrefix(image,{prefixBytes:944632,sha256:'617aa77314d57c8b8e4fae9c3f0b35af7b30d5529cb69e98f64f92510ed98a46'});
console.log(image.length, sha256(image), checkDigest(image));
END

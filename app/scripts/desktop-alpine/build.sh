#!/bin/sh
# Runs inside the Alpine build image (#132): compiles the shell, assembles the
# AppDir by hand before the licence gate and seal step.
#
# Mounts: /spike (this folder, ro), /src (source tree, rw), /in (web content,
# icons and runtime-x86_64 from the Node stage, ro), /cargo, /target, /out.
#   CONTENT   dev | release   which dist/ is embedded
set -eu
: "${CONTENT:=dev}" "${SOURCE_DATE_EPOCH:=1767225600}"
export SOURCE_DATE_EPOCH
PROGRAM=practice-exam
WORK=/out/work-$CONTENT
A=$WORK/AppDir
rm -rf "$WORK"; mkdir -p "$A" "$WORK/report"
R=$WORK/report

say() { printf '== %s\n' "$*"; }

say "pins"
cat /etc/alpine-release
pin=$(sed -n 's/^channel *= *"\(.*\)"/\1/p' /src/app/src-tauri/rust-toolchain.toml)
have=$(rustc --version | cut -d' ' -f2)
[ "$pin" = "$have" ] || { echo "rustc $have does not match rust-toolchain.toml $pin" >&2; exit 1; }
[ "$(cargo --version | cut -d' ' -f2)" = "$pin" ] || { echo "cargo does not match rust-toolchain.toml $pin" >&2; exit 1; }
echo "rustc and cargo $have (match rust-toolchain.toml)"
(cd /in && sha256sum -c SHA256SUMS >/dev/null)
echo "617aa77314d57c8b8e4fae9c3f0b35af7b30d5529cb69e98f64f92510ed98a46  /tools/runtime-x86_64" | sha256sum -c -

say "compile ($CONTENT content)"
cd /src/app
rm -rf dist src-tauri/icons
cp -a "/in/dist-$CONTENT" dist
cat /out/rust-notices.txt >> dist/THIRD-PARTY-LICENSES.txt
cp -a /in/icons src-tauri/icons
cd src-tauri
before=$(sha256sum Cargo.lock)
[ "$CONTENT" = dev ] && export TAURI_CONFIG="$(cat tauri.dev.conf.json)"
CARGO_TARGET_DIR=/target/$CONTENT cargo build --release --locked --offline
[ "$before" = "$(sha256sum Cargo.lock)" ]
BIN=/target/$CONTENT/release/$PROGRAM
cp /out/rust-crates.json "$R/rust-crates.json"

say "AppDir skeleton"
mkdir -p "$A/lib" "$A/etc/fonts" "$A/usr/bin" "$A/usr/lib" "$A/usr/share"
: > "$R/files.tsv"   # AppDir path <TAB> source path in the build image (or "built")

# ship SRC DEST: copy one file (following links) and record where it came from.
ship() {
  mkdir -p "$(dirname "$A/$2")"
  cp -L "$1" "$A/$2"
  printf '%s\t%s\n' "$2" "$(readlink -f "$1")" >> "$R/files.tsv"
}
# shiptree SRCDIR DESTDIR: every regular file and link target under a folder.
shiptree() {
  ( cd "$1" && find . \( -type f -o -type l \) | sed 's|^\./||' ) | while read -r f; do
    [ -e "$1/$f" ] || continue   # dangling link
    ship "$1/$f" "$2/$f"
  done
}
resolve() { for d in /usr/lib /lib; do [ -e "$d/$1" ] && { echo "$d/$1"; return 0; }; done; return 1; }
# closure ELF: ship every DT_NEEDED library, recursively, under its soname.
closure() {
  for n in $(scanelf -qF '%n#F' "$1" | tr ',' ' '); do
    case $n in libc.musl-x86_64.so.1) continue ;; esac
    [ -e "$A/usr/lib/$n" ] && continue
    p=$(resolve "$n") || { echo "unresolved $n needed by $1" >&2; exit 1; }
    ship "$p" "usr/lib/$n"
    closure "$p"
  done
}
root() { ship "$1" "$2"; closure "$1"; }
# stand_in LIB [gcc flags]: instead of a library the linker wants and the app
# never runs, ship one with its name and symbols whose functions return 0.
# It is put in place first, so closure() does not follow what LIB itself needs.
stand_in() {
  lib=$1; name=${lib##*/}; shift
  [ -f "$lib" ] || { echo "stand-in: there is no $lib" >&2; exit 1; }
  readelf -W --dyn-syms "$lib" | awk '$7 != "UND" && ($5 == "GLOBAL" || $5 == "WEAK") {
    split($8, v, "@")
    if (v[1] == "_init" || v[1] == "_fini") next   # the compiler adds its own
    if ($4 == "FUNC") print "long " v[1] "(void) { return 0; }"
    else if ($4 == "TLS") print "__thread char " v[1] "[" $3 "];"
    else if ($4 == "OBJECT" && $7 != "ABS") print "char " v[1] "[" $3 "];"
  }' > "$WORK/stand-in.c"
  [ -s "$WORK/stand-in.c" ] || { echo "stand-in: no symbols in $lib" >&2; exit 1; }
  gcc -Os -shared -fPIC -fno-builtin -Wl,-soname,"$name" "$@" -o "$A/usr/lib/$name" "$WORK/stand-in.c"
  strip "$A/usr/lib/$name"
  printf 'usr/lib/%s\tbuilt\n' "$name" >> "$R/files.tsv"
}

say "loader, launcher, shim"
ship /lib/ld-musl-x86_64.so.1 lib/ld-musl-x86_64.so.1
# The loader reads <prefix>/etc/ld-musl-x86_64.path, where <prefix> is two
# levels above its own path. A negative descriptor under procfs cannot open
# a library and replaces the default host search folders.
printf '/proc/self/fd/-1\n' > "$A/etc/ld-musl-x86_64.path"
ICU=$(basename "$(ls -d /usr/share/icu/*/ | head -1)")
gcc -Os -static-pie -Wall -Wextra -Werror -DPROGRAM="\"$PROGRAM\"" -DICU_VERSION="\"$ICU\"" \
  -o "$A/AppRun" /spike/launcher.c
gcc -Os -shared -fPIC -Wall -Wextra -Werror -o "$A/usr/lib/libapcy-relocate.so" /spike/relocate.c
strip "$A/AppRun" "$A/usr/lib/libapcy-relocate.so"
printf 'AppRun\tbuilt\nusr/lib/libapcy-relocate.so\tbuilt\netc/ld-musl-x86_64.path\tbuilt\n' >> "$R/files.tsv"

say "stand-ins"
# libgstgl makes WebKit link libEGL and libGL, and Alpine's link Mesa's driver,
# which links LLVM: 236 MB that a page painted on the CPU never runs.
set -- /usr/lib/libgallium-*.so
[ $# = 1 ] || { echo "stand-in: more than one Mesa driver: $*" >&2; exit 1; }
stand_in "$1" -Wl,--default-symver
# Flite, WebKit's speech synthesis: 12 MB of voices, and 5 MB of memory in every
# run for an API the app does not call. Calling it ends the web process.
flite=$(scanelf -qF '%n#F' /usr/lib/libwebkit2gtk-4.1.so.0 | tr ',' '\n' | grep '^libflite')
for n in $flite; do stand_in "/usr/lib/$n"; done

say "program, WebKit helpers and modules"
root "$BIN" usr/bin/$PROGRAM
sed -i "s|\t$BIN\$|\tbuilt|" "$R/files.tsv"
for h in WebKitWebProcess WebKitNetworkProcess WebKitGPUProcess; do
  root /usr/libexec/webkit2gtk-4.1/$h usr/libexec/webkit2gtk-4.1/$h
done
root /usr/lib/webkit2gtk-4.1/injected-bundle/libwebkit2gtkinjectedbundle.so \
  usr/lib/webkit2gtk-4.1/injected-bundle/libwebkit2gtkinjectedbundle.so
# gdk-pixbuf: the one module loader plus glycin's loader programs (PNG, JPEG, SVG).
for f in /usr/lib/gdk-pixbuf-2.0/2.10.0/loaders/*.so; do root "$f" "${f#/}"; done
ship /usr/lib/gdk-pixbuf-2.0/2.10.0/loaders.cache usr/lib/gdk-pixbuf-2.0/2.10.0/loaders.cache
for f in /usr/libexec/glycin-loaders/2+/*; do root "$f" "${f#/}"; done
shiptree /usr/share/glycin-loaders usr/share/glycin-loaders
# GTK input methods (compose tables, XIM, Wayland text-input); no print backends.
for f in /usr/lib/gtk-3.0/3.0.0/immodules/*.so; do
  case $f in */im-broadway.so) continue ;; esac
  root "$f" "${f#/}"
done
ship /usr/lib/gtk-3.0/3.0.0/immodules.cache usr/lib/gtk-3.0/3.0.0/immodules.cache
# Printing: GTK's dialog lists nothing without a backend. "Print to File" needs
# no further library; CUPS would add libcups, GnuTLS and Avahi (not shipped).
root /usr/lib/gtk-3.0/3.0.0/printbackends/libprintbackend-file.so usr/lib/gtk-3.0/3.0.0/printbackends/libprintbackend-file.so
# No GIO module is shipped: the app has no network, proxy or dconf use.
mkdir -p "$A/usr/lib/gio/modules" "$A/usr/lib/gstreamer-1.0"

# WebKit opens these by name; no Mesa driver is behind them (see "stand-ins").
for n in libEGL.so.1 libGLESv2.so.2 libgbm.so.1; do root "/usr/lib/$n" "usr/lib/$n"; done

say "data"
ship "/usr/share/icu/$ICU/$(ls /usr/share/icu/$ICU | grep '\.dat$' | head -1)" \
  "usr/share/icu/$ICU/$(ls /usr/share/icu/$ICU | grep '\.dat$' | head -1)"
# GSettings: only GTK's own schemas (the file chooser aborts without them).
mkdir -p "$WORK/schemas"
cp /usr/share/glib-2.0/schemas/org.gtk.Settings.*.gschema.xml "$WORK/schemas/"
glib-compile-schemas --strict --targetdir="$WORK/schemas" "$WORK/schemas"
ship "$WORK/schemas/gschemas.compiled" usr/share/glib-2.0/schemas/gschemas.compiled
sed -i "s|\t$WORK/schemas/gschemas.compiled\$|\tbuilt|" "$R/files.tsv"   # compiled here from gtk+3.0's XML
shiptree /usr/share/icons/Adwaita usr/share/icons/Adwaita
# MIME database: gdk-pixbuf asks it what an icon file is before it picks a
# loader, so GTK's dialogs abort without one. shared-mime-info's database is
# GPL data; ours is compiled from mime.xml and covers what the app needs.
mkdir -p "$A/usr/share/mime/packages"
cp /spike/mime.xml "$A/usr/share/mime/packages/practice-exam.xml"
update-mime-database "$A/usr/share/mime"
( cd "$A" && find usr/share/mime -type f | LC_ALL=C sort ) | while read -r f; do printf '%s\tbuilt\n' "$f" >> "$R/files.tsv"; done
shiptree /usr/share/X11/locale usr/share/X11/locale
for f in DejaVuSans.ttf DejaVuSans-Bold.ttf DejaVuSans-Oblique.ttf DejaVuSansMono.ttf DejaVuSerif.ttf; do
  ship "/usr/share/fonts/dejavu/$f" "usr/share/fonts/dejavu/$f"
done
cp /spike/fonts.conf "$A/etc/fonts/fonts.conf"
printf 'etc/fonts/fonts.conf\tbuilt\n' >> "$R/files.tsv"

say "desktop entry and icon"
cp /spike/practice-exam.desktop "$A/$PROGRAM.desktop"
mkdir -p "$A/usr/share/applications" "$A/usr/share/icons/hicolor/128x128/apps"
cp /spike/practice-exam.desktop "$A/usr/share/applications/$PROGRAM.desktop"
cp /src/app/src-tauri/icons/128x128.png "$A/$PROGRAM.png"
cp /src/app/src-tauri/icons/128x128.png "$A/usr/share/icons/hicolor/128x128/apps/$PROGRAM.png"
ln -s "$PROGRAM.png" "$A/.DirIcon"
for f in "$PROGRAM.desktop" "usr/share/applications/$PROGRAM.desktop" "$PROGRAM.png" \
         "usr/share/icons/hicolor/128x128/apps/$PROGRAM.png"; do printf '%s\tbuilt\n' "$f" >> "$R/files.tsv"; done

say "licences"
sh /spike/licenses.sh "$A" "$R"

say "self-checks"
# 1. Every ELF resolves all of its libraries inside the AppDir, through the
#    AppDir's loader, with the host search path disabled.
find "$A" -type f | while read -r f; do
  [ "$(head -c 4 "$f" | od -An -c | tr -d ' ')" = '177ELF' ] || continue
  printf '%s\n' "${f#"$A"/}"
done | sort > "$R/elf.txt"
bad=0
while read -r f; do
  case $f in AppRun|lib/ld-musl-x86_64.so.1) continue ;; esac
  out=$("$A/lib/ld-musl-x86_64.so.1" --library-path "$A/usr/lib" --list "$A/$f" 2>&1) || { echo "$f: $out"; bad=1; continue; }
  echo "$out" | awk -v a="$A/" -v f="$f" '$2 == "=>" && index($3, a) != 1 && $1 != "libc.musl-x86_64.so.1" { print f ": resolves outside the AppDir: " $0; e = 1 } END { exit e }' || bad=1
done < "$R/elf.txt"
[ "$bad" = 0 ]
echo "$(wc -l < "$R/elf.txt") ELF files, all resolved inside the AppDir"
while IFS= read -r f; do
  readelf -W -d -s "$A/$f" > "$WORK/elf.txt"
  if grep -Ei 'libpython|libpypy|PyInit_|Py_Initialize|PyExc_|PyImport_' "$WORK/elf.txt"; then
    echo "Python runtime evidence in $f" >&2
    exit 1
  fi
done < "$R/elf.txt"
# 2. Negative control: a library that exists only in the build image's /usr/lib
#    must not be found once the AppDir's path file is in force.
ctl=$(ls /usr/lib/libbfd-*.so | head -1); ctl=${ctl##*/}
[ ! -e "$A/usr/lib/$ctl" ]
printf 'int main(void){return 0;}\n' > "$WORK/ctl.c"
gcc -o "$WORK/ctl" "$WORK/ctl.c" -Wl,--no-as-needed "-l:$ctl"
"$WORK/ctl"   # the system loader finds it
if "$A/lib/ld-musl-x86_64.so.1" --library-path "$A/usr/lib" "$WORK/ctl" 2> "$R/negative-control.txt"; then
  echo "negative control failed: $ctl was loaded from the host" >&2; exit 1
fi
cat "$R/negative-control.txt"
# 3. RPATH/RUNPATH: Alpine's bytes are shipped unmodified, so the known
#    entry stays. It is searched only after --library-path, and check 1
#    proves nothing is left for them to find. Anything new fails the build.
scanelf -qRF '%r#F %F' "$A" | sed "s|$A/||" | awk '$1 != "-" && $1 != ""' | sort > "$R/runpath.txt"
cat "$R/runpath.txt"
printf '%s\n' '/usr/lib usr/lib/libsqlite3.so.0' | cmp - "$R/runpath.txt"
scanelf -qRF '%i#F' "$A" | sort | uniq -c
file "$A/AppRun"
# 4. Every file taken from a package is byte-identical to what apk installed
#    (the database keeps a SHA-1 per file).
awk '
  /^P:/ { pkg = substr($0, 3) } /^F:/ { dir = substr($0, 3) } /^R:/ { file = "/" dir "/" substr($0, 3) }
  /^Z:Q1/ { print file "\t" substr($0, 5) }
' /lib/apk/db/installed > "$WORK/apk-sums.tsv"
awk -F '\t' -v sums="$WORK/apk-sums.tsv" '
  BEGIN { while ((getline line < sums) > 0) { split(line, p, "\t"); sum[p[1]] = p[2] } }
  $2 != "built" { print $1 "\t" (($2 in sum) ? sum[$2] : "-") }
' "$R/files.tsv" > "$WORK/expected.tsv"
checked=0; skipped=0; : > "$R/unchecked.txt"
while IFS="$(printf '\t')" read -r dest want; do
  if [ "$want" = - ]; then
    case "$dest" in
      usr/lib/gdk-pixbuf-2.0/*/loaders.cache|usr/lib/gtk-3.0/*/immodules.cache|usr/share/icons/Adwaita/icon-theme.cache)
        skipped=$((skipped + 1)); echo "$dest" >> "$R/unchecked.txt"; continue ;;
      *) echo "no APK checksum for $dest" >&2; exit 1 ;;
    esac
  fi
  want=$(printf '%s' "$want" | base64 -d | od -An -tx1 | tr -d ' \n')
  have=$(sha1sum "$A/$dest" | cut -d' ' -f1)
  [ "$want" = "$have" ] || { echo "$dest differs from the apk copy" >&2; exit 1; }
  checked=$((checked + 1))
done < "$WORK/expected.tsv"
echo "$checked shipped files match their apk checksum; $skipped generated by package triggers"

say "test kit (never shipped)"
# WebKitWebDriver of the same WebKitGTK build and a WM_DELETE_WINDOW sender,
# with their own loader and libraries, for the launch matrix on other distros.
K=/out/kit; rm -rf "$K"; mkdir -p "$K/bin" "$K/lib" "$K/usr/lib" "$K/etc"
cp -L /lib/ld-musl-x86_64.so.1 "$K/lib/"
printf '/proc/self/fd/-1\n' > "$K/etc/ld-musl-x86_64.path"
gcc -Os -Wall -Wextra -Werror -o "$K/bin/xclose" /spike/matrix/xclose.c -lX11
cp -L /usr/bin/WebKitWebDriver-4.1 "$K/bin/WebKitWebDriver"
kitclosure() {
  for n in $(scanelf -qF '%n#F' "$1" | tr ',' ' '); do
    case $n in libc.musl-x86_64.so.1) continue ;; esac
    [ -e "$K/usr/lib/$n" ] && continue
    p=$(resolve "$n"); cp -L "$p" "$K/usr/lib/$n"; kitclosure "$p"
  done
}
kitclosure "$K/bin/xclose"; kitclosure "$K/bin/WebKitWebDriver"
gcc -std=c11 -Wall -Wextra -Werror -Wno-unused-parameter -o "$K/bin/drop-source" /src/app/desktop-smoke/drop-source.c \
  $(pkg-config --cflags --libs gtk+-3.0 x11 xtst)
kitclosure "$K/bin/drop-source"
cat > "$K/webdriver" <<'KIT'
#!/bin/sh
exec "$(dirname "$0")/run" WebKitWebDriver "$@"
KIT
cat > "$K/drop-source" <<'KIT'
#!/bin/sh
K=$(dirname "$0")
exec "$K/run" drop-source "$@"
KIT
chmod 755 "$K/webdriver" "$K/drop-source"
cat > "$K/run" <<'KIT'
#!/bin/sh
# usage: run <tool> [args]; starts a musl-built test tool on any distro.
K=$(cd "$(dirname "$0")" && pwd)
tool=$1; shift
exec "$K/lib/ld-musl-x86_64.so.1" --library-path "$K/usr/lib" --argv0 "$tool" -- "$K/bin/$tool" "$@"
KIT
chmod 755 "$K/run"
du -sh "$K" | cut -f1

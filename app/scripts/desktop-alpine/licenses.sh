#!/bin/sh
# Per-package licence inventory for the Alpine AppImage (#132), built from apk
# metadata only. Usage: licenses.sh <AppDir> <report dir>
#
# Reads <report>/files.tsv (AppDir path, source path in the build image) and
# the apk database, then writes
#   <report>/alpine-packages.tsv   one row per Alpine package with shipped files
#   <report>/file-owners.tsv       AppDir path, package (or "built"/"generated")
#   <report>/licence-ids.txt       every identifier used by a shipped package
#   <report>/licence-unknown.txt   identifiers that are not on the SPDX list
# and ships, under <AppDir>/usr/share/doc/practice-exam/:
#   ALPINE-PACKAGES.tsv, licenses/<package>/*, spdx/<identifier>.txt
# Policy (which expressions are acceptable) is not decided here; see
# licence-policy.mjs, which reads alpine-packages.tsv and fails closed.
set -eu
A=$1; R=$2
DOC=$A/usr/share/doc/practice-exam
DB=/lib/apk/db/installed
mkdir -p "$DOC/licenses" "$DOC/spdx"

# A feature root may already have been copied through the ELF closure.
# Count each shipped path once and fail if two sources claim the same path.
awk -F '\t' '
  $1 in sources {
    if (sources[$1] != $2) {
      print "conflicting APK sources for " $1 > "/dev/stderr"
      exit 1
    }
    next
  }
  { sources[$1] = $2; print }
' "$R/files.tsv" > "$R/.unique-files"
mv "$R/.unique-files" "$R/files.tsv"

# Files created by package triggers have no owner in the database.
generated_owner() {
  case $1 in
    /usr/lib/gdk-pixbuf-2.0/*/loaders.cache) echo gdk-pixbuf ;;
    /usr/lib/gtk-3.0/*/immodules.cache) echo gtk+3.0 ;;
    /usr/share/icons/Adwaita/icon-theme.cache) echo adwaita-icon-theme ;;
    *) return 1 ;;
  esac
}

# path -> package, from the F:/R: records of the database.
awk '
  /^$/ { pkg = dir = "" }
  /^P:/ { pkg = substr($0, 3) }
  /^F:/ { dir = substr($0, 3) }
  /^R:/ { print "/" dir "/" substr($0, 3) "\t" pkg }
' "$DB" > "$R/.owners"

awk -F '\t' -v owners="$R/.owners" '
  BEGIN { while ((getline line < owners) > 0) { split(line, o, "\t"); own[o[1]] = o[2] } }
  { print $1 "\t" $2 "\t" (($2 in own) ? own[$2] : "") }
' "$R/files.tsv" > "$R/.files"
: > "$R/file-owners.tsv"
while IFS="$(printf '\t')" read -r dest src pkg; do
  if [ "$src" = built ]; then pkg=built
  elif [ -z "$pkg" ]; then pkg=$(generated_owner "$src") && pkg="$pkg (generated)" || { echo "no owner for $src" >&2; exit 1; }
  fi
  printf '%s\t%s\n' "$dest" "$pkg" >> "$R/file-owners.tsv"
done < "$R/.files"
rm "$R/.owners" "$R/.files"

cut -f2 "$R/file-owners.tsv" | sed 's/ (generated)$//' | grep -vx built | sort | uniq -c | awk '{ print $2 "\t" $1 }' > "$R/.counts"

# One row per package: name, version, origin, licence, aports commit, URL,
# shipped files, apk checksum.
printf 'package\tversion\torigin\tlicense\taports_commit\turl\tfiles\tapk_checksum\n' > "$R/alpine-packages.tsv"
awk -v counts="$R/.counts" -f /spike/apk-inventory.awk "$DB" > "$R/.inventory"
LC_ALL=C sort "$R/.inventory" >> "$R/alpine-packages.tsv"
cut -f1 "$R/.counts" | LC_ALL=C sort > "$R/.expected-owners"
tail -n +2 "$R/alpine-packages.tsv" | cut -f1 | cmp - "$R/.expected-owners"
rm "$R/.counts" "$R/.inventory" "$R/.expected-owners"
cp "$R/alpine-packages.tsv" "$DOC/ALPINE-PACKAGES.tsv"

# Take expected notice paths from the locked APK file list, including docs
# packages. A missing installed source fails when it is copied.
awk -F '\t' -v table="$R/alpine-packages.tsv" '
  function add(prefix, pkg, kind) {
    packages[prefix,pkg] = 1
    prefixes[prefix] = 1
    kinds[prefix] = kind
  }
  BEGIN {
    getline row < table
    while ((getline row < table) > 0) {
      split(row, fields, "\t")
      pkg = fields[1]; version = fields[2]; origin = fields[3]
      sub(/-r[0-9]+$/, "", version)
      add("/usr/share/licenses/" pkg, pkg, "licenses")
      add("/usr/share/licenses/" origin, pkg, "licenses")
      add("/usr/share/doc/" pkg, pkg, "doc")
      add("/usr/share/doc/" origin, pkg, "doc")
      add("/usr/share/doc/" pkg "-" version, pkg, "doc")
      add("/usr/share/doc/" origin "-" version, pkg, "doc")
    }
  }
  /^F:/ { dir = "/" substr($0, 3) }
  /^$/ { dir = "" }
  /^R:/ {
    file = substr($0, 3)
    split(dir, parts, "/")
    prefix = "/" parts[2] "/" parts[3] "/" parts[4] "/" parts[5]
    if (!(prefix in prefixes)) next
    kind = kinds[prefix]
    if (kind == "doc" && toupper(file) !~ /^(LICENSE|LICENCE|COPYING|COPYRIGHT|NOTICE|AUTHORS|PATENTS)|-LICENSE[.]/) next
    source = dir "/" file
    for (key in packages) {
      split(key, pair, SUBSEP)
      if (pair[1] != prefix) continue
      dest = "licenses/" pair[2] "/" kind "/" substr(source, length("/usr/share/" kind "/") + 1)
      print dest "\t" source
    }
  }
' "$DB" > "$R/.notice-paths"
LC_ALL=C sort -u "$R/.notice-paths" > "$R/notice-paths.tsv"
rm "$R/.notice-paths"
: > "$R/notice-files.tsv"
while IFS="$(printf '\t')" read -r dest source; do
  mkdir -p "$(dirname "$DOC/$dest")"
  cp -L "$source" "$DOC/$dest"
  printf '%s\t%s\n' "${DOC#"$A"/}/$dest" "$(readlink -f "$source")" >> "$R/files.tsv"
  printf '%s\t%s\n' "$dest" "$(sha256sum < "$source" | cut -d' ' -f1)" >> "$R/notice-files.tsv"
done < "$R/notice-paths.tsv"

# Collect standard texts for both the declared terms and the reviewed
# overrides. The Node policy checks that every effective term has a text.
{
  tail -n +2 "$R/alpine-packages.tsv" | cut -f4
  jq -r '.components[].licence' /spike/runtime-policy.json
  jq -r '.packages[].applied' /src/app/scripts/desktop-alpine/licence-policy.json
} | tr ' ()' '\n\n\n' | grep -vxE '|AND|OR|WITH' | sort -u > "$R/licence-ids.txt"
: > "$R/licence-unknown.txt"
while read -r id; do
  case "$id" in *[!A-Za-z0-9.+-]*) echo "invalid licence token: $id" >&2; exit 1 ;; esac
  if [ -f "/usr/share/spdx/json/details/$id.json" ]; then
    jq -er '.licenseText | select(type == "string" and length > 0)' "/usr/share/spdx/json/details/$id.json" > "$DOC/spdx/$id.txt"
  elif [ -f "/usr/share/spdx/json/exceptions/$id.json" ]; then
    jq -er '.licenseExceptionText | select(type == "string" and length > 0)' "/usr/share/spdx/json/exceptions/$id.json" > "$DOC/spdx/$id.txt"
  else
    echo "$id" >> "$R/licence-unknown.txt"
  fi
done < "$R/licence-ids.txt"

if grep -q '^flite[[:space:]]' "$R/alpine-packages.tsv"; then
  mkdir -p "$DOC/licenses/flite"
  grep -Fx 'This product includes software developed by Carnegie Mellon University.' \
    /src/NOTICE.md > "$DOC/licenses/flite/ADVERTISING.txt"
fi
# Keep the pinned outer runtime's own attribution alongside the SPDX texts.
mkdir -p "$DOC/appimage-runtime"
cp /spike/runtime-policy.json "$DOC/appimage-runtime/components.json"
jq -er '.components[].notices[].file' /spike/runtime-policy.json > "$R/runtime-notices.txt"
while IFS= read -r notice; do
  cp "/spike/runtime-notices/$notice" "$DOC/appimage-runtime/$notice"
done < "$R/runtime-notices.txt"
/tools/runtime-x86_64 --appimage-help > "$R/.runtime-help" 2>&1
sed -n '/^License:/,$p' "$R/.runtime-help" > "$R/runtime-attribution.txt"
test -s "$R/runtime-attribution.txt"
rm "$R/.runtime-help"
cp "$R/runtime-attribution.txt" "$DOC/appimage-runtime/ATTRIBUTION.txt"
cp /src/NOTICE.md "$DOC/NOTICE.md"
# The web bundle's own notices travel with every build of dist/.
cp /src/app/dist/THIRD-PARTY-LICENSES.txt "$DOC/THIRD-PARTY-LICENSES.txt"
cat > "$DOC/README.txt" <<EOF
Practice Exam for Linux bundles unmodified Alpine Linux $(cat /etc/alpine-release) packages.

ALPINE-PACKAGES.tsv  every bundled package: version, licence (SPDX), the aports
                     commit it was built from and its upstream URL
spdx/                the standard text of each licence named there
licenses/            licence files shipped by the packages themselves
THIRD-PARTY-LICENSES.txt  notices for web dependencies and the locked Rust runtime graph
appimage-runtime/       components, notices and source links for the outer runtime

Source for a package: https://gitlab.alpinelinux.org/alpine/aports at the listed
commit holds its build recipe, which names and checksums the upstream source.
The libraries are used unmodified and loaded dynamically from usr/lib, so any
of them can be replaced by a compatible build.
EOF
echo "packages: $(($(wc -l < "$R/alpine-packages.tsv") - 1)), identifiers: $(wc -l < "$R/licence-ids.txt"), not on the SPDX list: $(wc -l < "$R/licence-unknown.txt")"
echo "package licence folders: $(ls "$DOC/licenses" | wc -l), SPDX texts: $(ls "$DOC/spdx" | wc -l)"

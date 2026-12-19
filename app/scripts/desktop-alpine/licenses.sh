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

# Files created by package triggers have no owner in the database.
generated_owner() {
  case $1 in
    /usr/lib/gdk-pixbuf-2.0/*/loaders.cache) echo gdk-pixbuf ;;
    /usr/lib/gtk-3.0/*/immodules.cache) echo gtk+3.0 ;;
    /usr/share/mime/*) echo shared-mime-info ;;
    /usr/share/icons/Adwaita/icon-theme.cache) echo adwaita-icon-theme ;;
    *) return 1 ;;
  esac
}

# path -> package, from the F:/R: records of the database.
awk '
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
awk -v counts="$R/.counts" '
  BEGIN { FS = "\t"; while ((getline line < counts) > 0) { split(line, c, "\t"); n[c[1]] = c[2] } FS = "\n" }
  function flush() { if (P in n) printf "%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n", P, V, o, L, c, U, n[P], C; P = "" }
  /^C:/ { C = substr($0, 3) } /^P:/ { P = substr($0, 3) } /^V:/ { V = substr($0, 3) }
  /^o:/ { o = substr($0, 3) } /^L:/ { L = substr($0, 3) } /^c:/ { c = substr($0, 3) } /^U:/ { U = substr($0, 3) }
  /^$/ { flush() } END { flush() }
' "$DB" | sort >> "$R/alpine-packages.tsv"
rm "$R/.counts"
cp "$R/alpine-packages.tsv" "$DOC/ALPINE-PACKAGES.tsv"

# Licence texts the packages themselves ship (-doc subpackages).
tail -n +2 "$R/alpine-packages.tsv" | cut -f1,3 | while IFS="$(printf '\t')" read -r pkg origin; do
  for d in "/usr/share/licenses/$pkg" "/usr/share/licenses/$origin"; do
    [ -d "$d" ] || continue
    mkdir -p "$DOC/licenses/$pkg"
    cp -RL "$d/." "$DOC/licenses/$pkg/"
    break
  done
done

# The standard text of every identifier named by a shipped package.
tail -n +2 "$R/alpine-packages.tsv" | cut -f4 | tr ' ()' '\n\n\n' | grep -vxE '|AND|OR|WITH' | sort -u > "$R/licence-ids.txt"
: > "$R/licence-unknown.txt"
while read -r id; do
  if [ -f "/usr/share/spdx/json/details/$id.json" ]; then
    jq -r .licenseText "/usr/share/spdx/json/details/$id.json" > "$DOC/spdx/$id.txt"
  elif [ -f "/usr/share/spdx/json/exceptions/$id.json" ]; then
    jq -r .licenseExceptionText "/usr/share/spdx/json/exceptions/$id.json" > "$DOC/spdx/$id.txt"
  else
    echo "$id" >> "$R/licence-unknown.txt"
  fi
done < "$R/licence-ids.txt"

# The web bundle's own notices travel with every build of dist/.
cp /src/app/dist/THIRD-PARTY-LICENSES.txt "$DOC/THIRD-PARTY-LICENSES.txt"
cat > "$DOC/README.txt" <<EOF
Practice Exam for Linux bundles unmodified Alpine Linux $(cat /etc/alpine-release) packages.

ALPINE-PACKAGES.tsv  every bundled package: version, licence (SPDX), the aports
                     commit it was built from and its upstream URL
spdx/                the standard text of each licence named there
licenses/            licence files shipped by the packages themselves
THIRD-PARTY-LICENSES.txt  notices for the application's own code

Source for a package: https://gitlab.alpinelinux.org/alpine/aports at the listed
commit holds its build recipe, which names and checksums the upstream source.
The libraries are used unmodified and loaded dynamically from usr/lib, so any
of them can be replaced by a compatible build.
EOF
echo "packages: $(($(wc -l < "$R/alpine-packages.tsv") - 1)), identifiers: $(wc -l < "$R/licence-ids.txt"), not on the SPDX list: $(wc -l < "$R/licence-unknown.txt")"
echo "package licence folders: $(ls "$DOC/licenses" | wc -l), SPDX texts: $(ls "$DOC/spdx" | wc -l)"

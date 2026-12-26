#!/usr/bin/env bash
# The release key, signing and delivery of the Trainer's APK (#544), run as
# tools/android.sh keygen|sign|publish. docs/android.md is the learner's side.
#
#   keygen     make a key and put it in the keyring
#   sign       sign the APKs `build` left, or those named, into
#              $APCY_ANDROID_CACHE/signed
#   publish    install on the connected device, or copy into a folder
#
# The key is one entry of the desktop keyring, reached through the Secret Service
# (ksecretd on KDE, or GNOME Keyring). Its value is text: an unencrypted PKCS#8
# private key and its certificate, both PEM. It is read into this script and
# handed to openssl and apksigner through pipes. It is written to no file, and is
# never an argument, an environment variable or output.
set +ax
set -euo pipefail
umask 077
# A core dump would hold the key.
ulimit -c 0

ROOT=$(git -C "$(dirname "$0")" rev-parse --show-toplevel)
SIGNING=$ROOT/app/src-tauri/android-signing.json
CACHE=${APCY_ANDROID_CACHE:-${XDG_CACHE_HOME:-$HOME/.cache}/apcy-android}
SDK=${ANDROID_HOME:-$HOME/Android/Sdk}
BUILD_TOOLS=$SDK/build-tools/36.0.0
PACKAGE=dev.apcyprep.practice
# The learner's own file that names their entry, one NAME=VALUE a line.
ENTRY_FILE=${XDG_CONFIG_HOME:-$HOME/.config}/apcy-android/signing-entry

# What keygen stores a new key under.
LABEL='Trainer Android release key'
ATTRIBUTES=(application "$PACKAGE" use android-release-signing)

# The entry's text. Unset first, so that it cannot carry an export from outside.
unset KEY_TEXT
PARTIAL=()

fail() {
  echo "android: $*" >&2
  exit 1
}

# The APKs in out are signed only as a finished build of this commit left them.
check_built() {
  local head changed now
  [ -f "$CACHE/out/built-from" ] && read -r head changed < "$CACHE/out/built-from" ||
    fail "no finished build is recorded in $CACHE/out: run tools/android.sh build"
  now=$(git -C "$ROOT" rev-parse HEAD)
  [ "$head" = "$now" ] ||
    fail "the APKs in $CACHE/out were built from commit ${head:0:9}, not the checked-out ${now:0:9}: run tools/android.sh build"
  [ -z "$changed" ] ||
    fail "the APKs in $CACHE/out were built with uncommitted changes: commit or undo them, then run tools/android.sh build"
}

usage() {
  cat >&2 << 'TEXT'
usage: tools/android.sh keygen
       tools/android.sh sign [--test] [--entry NAME=VALUE]... [--fingerprint SHA256] [APK...]
       tools/android.sh publish [--folder DIR]
TEXT
  exit 2
}

clean_up() {
  [ ${#PARTIAL[@]} = 0 ] || rm -f -- "${PARTIAL[@]}"
  PARTIAL=()
}
trap clean_up EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM

# signing FIELD: from the committed file.
signing() {
  node -e '
    const [file, field] = process.argv.slice(1);
    let value = JSON.parse(require("node:fs").readFileSync(file, "utf8"))[field];
    if (field === "certificateSha256" && typeof value === "string") value = value.replaceAll(":", "").toLowerCase();
    const ok = field === "certificateSha256" ? /^([0-9a-f]{64})?$/.test(value) : Number.isInteger(value);
    if (!ok) throw new Error(`${file}: bad ${field}`);
    console.log(value);
  ' "$SIGNING" "$1"
}

adb() { "$SDK/platform-tools/adb" "$@"; }

# The keyring.

service() {
  busctl --user -- call org.freedesktop.secrets /org/freedesktop/secrets org.freedesktop.Secret.Service "$@"
}

no_keyring() {
  fail "no keyring answers. Run this in your desktop session, with its Secret Service (KDE Wallet or GNOME Keyring) running."
}

# How many entries, locked ones included, carry these attributes. No secret is read.
count_entries() {
  local found
  found=$(service SearchItems 'a{ss}' $(($# / 2)) "$@") || no_keyring
  printf '%s\n' "$found" | { grep -o '"/[^"]*"' || true; } | wc -l
}

key_text() { printf '%s\n' "$KEY_TEXT"; }

# open_key NAME VALUE...: the text of the one entry with these attributes, in
# KEY_TEXT, checked. Sets FINGERPRINT and says which certificate it is. The
# attributes are the learner's own business: no message repeats them.
open_key() {
  local found public about algorithm
  found=$(count_entries "$@")
  [ "$found" != 0 ] ||
    fail "no keyring entry has the signing key's attributes. Name yours with --entry NAME=VALUE or in $ENTRY_FILE, and unlock the keyring (docs/android.md). Nothing was changed."
  [ "$found" = 1 ] ||
    fail "$found keyring entries have these attributes. Name attributes that only your key has. Nothing was changed."
  # A locked keyring asks to be unlocked here.
  KEY_TEXT=$(secret-tool lookup "$@") && [ -n "$KEY_TEXT" ] ||
    fail "the keyring did not give the key: it is locked, the prompt was dismissed, or the entry is empty (a restore that failed leaves one: remove it and restore again, docs/android.md). Nothing was changed."
  if [ "$(key_text | grep -c -e '^-----BEGIN ')" != 2 ] ||
    [ "$(key_text | grep -c -e '^-----BEGIN PRIVATE KEY-----')" != 1 ] ||
    [ "$(key_text | grep -c -e '^-----BEGIN CERTIFICATE-----')" != 1 ]; then
    fail "the entry must hold one unencrypted private key (BEGIN PRIVATE KEY) and one certificate (BEGIN CERTIFICATE), and no other block"
  fi
  public=$(key_text | openssl pkey -pubout 2> /dev/null) || fail "the private key in the entry cannot be read"
  about=$(key_text | openssl x509 -noout -fingerprint -sha256 -enddate -dateopt iso_8601 -subject -text 2> /dev/null) ||
    fail "the certificate in the entry cannot be read"
  [ "$public" = "$(key_text | openssl x509 -noout -pubkey)" ] ||
    fail "the private key and the certificate in the entry do not belong together"
  ! grep -q '^subject=.*CN *= *Android Debug' <<< "$about" || fail "this is a debug key (CN=Android Debug): it signs no release"
  FINGERPRINT=$(sed -n 's/^.*Fingerprint=//p' <<< "$about" | tr -d ':' | tr 'A-F' 'a-f')
  algorithm=$(sed -n 's/^ *Public Key Algorithm: //p' <<< "$about")
  case $algorithm in
    rsaEncryption) algorithm=RSA ;;
    id-ecPublicKey) algorithm=EC ;;
  esac
  cat << TEXT
The signing certificate:
  SHA-256:     $FINGERPRINT
  key:         $algorithm, $(sed -n 's/^ *Public-Key: (\([0-9]*\) bit).*/\1 bit/p' <<< "$about")
  valid until: $(sed -n 's/^notAfter=//p' <<< "$about")
TEXT
}

keygen() {
  [ $# = 0 ] || usage
  local committed collection locked found certificate
  committed=$(signing certificateSha256)
  [ -z "$committed" ] ||
    fail "this app already has its release key (certificate $committed). A new key could not update the installed app: restore the old one from your backup (docs/android.md)."
  [ ! -s "$ENTRY_FILE" ] || fail "$ENTRY_FILE names a key you already have: sign uses that one. Nothing was changed."
  # A locked keyring is refused before anything is looked for: an entry that a
  # search missed would be overwritten by the new one.
  collection=$(service ReadAlias s default) || no_keyring
  collection=${collection#o \"}
  collection=${collection%\"}
  [ "$collection" != / ] || fail "there is no default keyring yet: make one in your keyring manager, then run keygen again"
  locked=$(busctl --user get-property org.freedesktop.secrets "$collection" org.freedesktop.Secret.Collection Locked) ||
    no_keyring
  [ "$locked" = "b false" ] || fail "the keyring is locked. Unlock it and run keygen again. Nothing was changed."
  found=$(count_entries "${ATTRIBUTES[@]}")
  [ "$found" = 0 ] || fail "a signing key is already in the keyring, as \"$LABEL\". Nothing was changed."

  KEY_TEXT=$(openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:4096 2> /dev/null) || fail "openssl could not make a key"
  certificate=$(key_text | openssl req -x509 -new -key /dev/stdin -sha256 -days 10950 -subj /CN=Trainer) ||
    fail "openssl could not make the certificate"
  KEY_TEXT=$KEY_TEXT$'\n'$certificate
  key_text | secret-tool store --label="$LABEL" "${ATTRIBUTES[@]}" ||
    fail "the keyring did not take the key: it is locked, or the prompt was dismissed. No key was kept."
  [ "$(secret-tool lookup "${ATTRIBUTES[@]}")" = "$KEY_TEXT" ] ||
    fail "the key does not read back from the keyring. Remove \"$LABEL\" there and run keygen again."
  unset KEY_TEXT

  cat << TEXT
The release key is in your keyring, as "$LABEL".
Certificate SHA-256: $(printf '%s\n' "$certificate" | openssl x509 -noout -fingerprint -sha256 | sed 's/^.*=//' | tr -d ':' | tr 'A-F' 'a-f')

1. Write that fingerprint into app/src-tauri/android-signing.json as
   certificateSha256, and commit the file.
2. Back the key up now. Without it the app on your phone cannot be updated,
   only uninstalled, and that deletes the progress on the phone.

     secret-tool lookup ${ATTRIBUTES[*]} \\
       | gpg --symmetric --cipher-algo AES256 -o ~/trainer-signing-key.gpg

   Then check that the file holds the key, as a backup of nothing looks the
   same. This must print the certificate SHA-256 above:

     gpg -d ~/trainer-signing-key.gpg | openssl x509 -noout -fingerprint -sha256 \\
       | sed 's/^.*=//' | tr -d ':' | tr 'A-F' 'a-f'

   Keep trainer-signing-key.gpg and its passphrase away from this computer: on a
   USB stick or in your password manager. Never put it in this repository or in
   the synced folder. docs/android.md says how to restore it.
TEXT
}

# read_apk FILE: sets APK_PACKAGE, APK_CODE, APK_NAME, APK_ABI and APK_DEBUGGABLE.
read_apk() {
  local dump
  dump=$("$BUILD_TOOLS/aapt2" dump badging "$1") || fail "not an APK: $1"
  APK_PACKAGE=$(sed -n "s/^package: name='\([^']*\)'.*/\1/p" <<< "$dump")
  APK_CODE=$(sed -n "s/^package: .* versionCode='\([0-9]*\)'.*/\1/p" <<< "$dump")
  APK_NAME=$(sed -n "s/^package: .* versionName='\([^']*\)'.*/\1/p" <<< "$dump")
  APK_DEBUGGABLE=no
  ! grep -q '^application-debuggable' <<< "$dump" || APK_DEBUGGABLE=yes
  case $(sed -n 's/^native-code: //p' <<< "$dump") in
    "'arm64-v8a'") APK_ABI=arm64 ;;
    "'x86_64'") APK_ABI=x86_64 ;;
    *) fail "$1 is not built for arm64 alone or x86_64 alone" ;;
  esac
}

# The certificate of an APK that verifies, with both of the schemes it is signed with.
certificate_of() {
  local printed
  printed=$("$BUILD_TOOLS/apksigner" verify --verbose --print-certs "$1") || fail "$1 does not pass apksigner verify"
  if ! grep -q '^Verified using v2 scheme.*: true' <<< "$printed" ||
    ! grep -q '^Verified using v3 scheme.*: true' <<< "$printed"; then
    fail "$1 is not signed with the v2 and v3 schemes"
  fi
  sed -n 's/^Signer #1 certificate SHA-256 digest: //p' <<< "$printed"
}

# add_attribute NAME=VALUE, to the caller's `entry`.
add_attribute() {
  [[ $1 == ?*=* ]] || fail "--entry, and each line of $ENTRY_FILE, takes NAME=VALUE"
  entry+=("${1%%=*}" "${1#*=}")
}

sign() {
  local trial='' given='' entry=() apks=() committed published signed apk name i names=() certificate line
  while [ $# -gt 0 ]; do
    case $1 in
      --test) trial=yes ;;
      --entry)
        add_attribute "${2:-}"
        shift
        ;;
      --fingerprint)
        given=${2:-}
        given=${given//:/}
        given=${given,,}
        [[ $given =~ ^[0-9a-f]{64}$ ]] || fail "--fingerprint takes a certificate's SHA-256, 64 hex digits"
        shift
        ;;
      -*) usage ;;
      *) apks+=("$1") ;;
    esac
    shift
  done
  if [ ${#entry[@]} = 0 ] && [ -e "$ENTRY_FILE" ]; then
    while IFS= read -r line || [ -n "$line" ]; do
      line=${line%$'\r'}
      [[ -z $line || $line == '#'* ]] || add_attribute "$line"
    done < "$ENTRY_FILE"
  fi
  [ ${#entry[@]} != 0 ] || entry=("${ATTRIBUTES[@]}")
  if [ ${#apks[@]} = 0 ]; then
    check_built
    apks=("$CACHE"/out/app-{arm64,x86_64}-release-unsigned.apk)
  fi
  committed=$(signing certificateSha256)
  published=$(signing lastPublishedVersionCode)
  [ -z "$trial" ] || [ -z "$committed" ] ||
    fail "--test is for the time before the release key is committed, and a fingerprint is committed now"
  signed=$CACHE/signed

  # What can be refused without the key is refused before the keyring is asked.
  for apk in "${apks[@]}"; do
    [ -f "$apk" ] || fail "no APK at $apk: run tools/android.sh build first"
    read_apk "$apk"
    [ "$APK_PACKAGE" = "$PACKAGE" ] || fail "$apk is $APK_PACKAGE, not $PACKAGE"
    [ -n "$trial" ] || [ "$APK_DEBUGGABLE" = no ] || fail "$apk is debuggable: a release is not"
    [ "$APK_CODE" -gt "$published" ] ||
      fail "$apk has version code $APK_CODE, not above $published, the last published one: build from a newer commit"
    names+=("trainer-$APK_NAME-$APK_CODE-$APK_ABI${trial:+-TEST-KEY}.apk")
  done

  open_key "${entry[@]}"
  [ -z "$given" ] || [ "$FINGERPRINT" = "$given" ] ||
    fail "that is not the certificate given with --fingerprint, $given: the entry is the wrong one. Nothing was signed."
  if [ -z "$trial" ]; then
    [ -n "$committed" ] ||
      fail "no fingerprint is committed. If $FINGERPRINT is the key to release with, write it into app/src-tauri/android-signing.json as certificateSha256 and commit. For a trial run, add --test."
    [ "$FINGERPRINT" = "$committed" ] ||
      fail "this certificate is $FINGERPRINT, not the committed $committed: an app signed with it would not update the installed one"
  fi

  mkdir -p "$signed"
  # `publish` takes what this list names. Emptied first: after a failure there is
  # nothing to publish, rather than what an earlier run signed.
  : > "$signed/latest"
  for i in "${!apks[@]}"; do
    name=${names[$i]}
    PARTIAL=("$signed/.partial.apk")
    # openssl turns the entry's text into what apksigner reads, on two pipes.
    # No v1 (JAR) signature: it serves Android below 7, which minSdk 26 excludes, and adds 53 KB.
    "$BUILD_TOOLS/apksigner" sign --key /dev/fd/8 --cert /dev/fd/9 \
      --v1-signing-enabled false --v2-signing-enabled true --v3-signing-enabled true --v4-signing-enabled false \
      --out "${PARTIAL[0]}" "${apks[$i]}" \
      8< <(key_text | openssl pkcs8 -topk8 -nocrypt -outform DER) 9< <(key_text | openssl x509)
    certificate=$(certificate_of "${PARTIAL[0]}")
    [ "$certificate" = "$FINGERPRINT" ] || fail "${apks[$i]} was not signed with the key from the keyring"
    mv -f -- "${PARTIAL[0]}" "$signed/$name"
    (cd "$signed" && sha256sum -- "$name" > "$name.sha256")
    echo "signed and verified (v2, v3): $signed/$name"
    echo "  certificate SHA-256: $certificate"
  done
  printf '%s\n' "${names[@]}" > "$signed/latest"
  unset KEY_TEXT
}

# signed_apk ABI: the APK for it that the last `sign` made.
signed_apk() {
  local name
  if [ -f "$CACHE/signed/latest" ]; then
    [[ ! $CACHE/out/app-$1-release-unsigned.apk -nt $CACHE/signed/latest ]] ||
      fail "$CACHE/out has a $1 APK built after the last sign: run tools/android.sh sign, then publish"
    while IFS= read -r name; do
      if [[ $name == *-"$1".apk || $name == *-"$1"-TEST-KEY.apk ]] && [ -f "$CACHE/signed/$name" ]; then
        printf '%s\n' "$CACHE/signed/$name"
        return
      fi
    done < "$CACHE/signed/latest"
  fi
  fail "the last sign left no $1 APK in $CACHE/signed: run tools/android.sh sign first"
}

# check_delivery APK: it verifies, and a release is still one.
check_delivery() {
  local certificate committed published
  certificate=$(certificate_of "$1")
  read_apk "$1"
  [[ $1 != *-TEST-KEY.apk ]] || return 0
  committed=$(signing certificateSha256)
  published=$(signing lastPublishedVersionCode)
  [ "$certificate" = "$committed" ] || fail "$1 is not signed with the committed certificate"
  [ "$APK_DEBUGGABLE" = no ] || fail "$1 is debuggable"
  [ "$APK_CODE" -ge "$published" ] || fail "$1 is older than the last published version code, $published"
}

# The last published version code, which `sign` will not go back to or repeat.
record() {
  [ "$APK_CODE" -gt "$(signing lastPublishedVersionCode)" ] || return 0
  node -e '
    const fs = require("node:fs");
    const [file, code] = process.argv.slice(1);
    const value = JSON.parse(fs.readFileSync(file, "utf8"));
    value.lastPublishedVersionCode = Number(code);
    fs.writeFileSync(file, `${JSON.stringify(value, null, 2)}\n`);
  ' "$SIGNING" "$APK_CODE"
  echo "Version code $APK_CODE is recorded as published in app/src-tauri/android-signing.json: commit that file."
}

publish_folder() {
  local folder=$1 apk name
  [ -d "$folder" ] || fail "no such folder: $folder"
  apk=$(signed_apk arm64)
  [[ $apk != *-TEST-KEY.apk ]] || fail "$apk is signed with a test key: it is not copied into a folder"
  check_delivery "$apk"
  name=trainer-$APK_NAME-$APK_CODE.apk
  mkdir -p "$folder/app"
  # Syncthing leaves files named like this alone, so a half copy is never sent.
  PARTIAL=("$folder/app/.syncthing.$name.tmp" "$folder/app/.syncthing.$name.sha256.tmp")
  cp -- "$apk" "${PARTIAL[0]}"
  cmp -s -- "$apk" "${PARTIAL[0]}" || fail "the copy in $folder/app differs from $apk"
  printf '%s  %s\n' "$(sha256sum < "$apk" | cut -d' ' -f1)" "$name" > "${PARTIAL[1]}"
  # For the other device to read, whatever this one's umask.
  chmod 644 -- "${PARTIAL[@]}"
  sync -- "${PARTIAL[@]}"
  # The checksum first: where the APK is, its checksum is too.
  mv -f -- "${PARTIAL[1]}" "$folder/app/$name.sha256"
  mv -f -- "${PARTIAL[0]}" "$folder/app/$name"
  sync -- "$folder/app"
  echo "copied: $folder/app/$name"
  record
}

publish_device() {
  local serial=${ANDROID_SERIAL:-} listed connected apk abi emulator about output
  adb start-server > /dev/null 2>&1 || true
  if [ -z "$serial" ]; then
    listed=$(adb devices)
    mapfile -t connected < <(awk 'NR > 1 && NF >= 2 { print $1 }' <<< "$listed")
    [ ${#connected[@]} != 0 ] || fail "no device is connected (adb devices)"
    [ ${#connected[@]} = 1 ] ||
      fail "several devices are connected: ${connected[*]}. Set ANDROID_SERIAL to the one meant."
    serial=${connected[0]}
  fi
  about=$(adb -s "$serial" shell 'echo "$(getprop ro.product.manufacturer) $(getprop ro.product.model), Android $(getprop ro.build.version.release)"' | tr -d '\r') ||
    fail "$serial does not answer: is it connected, and USB debugging allowed on it?"
  case $(adb -s "$serial" shell getprop ro.product.cpu.abi | tr -d '\r') in
    arm64-v8a) abi=arm64 ;;
    x86_64) abi=x86_64 ;;
    *) fail "no APK is built for $serial ($about)" ;;
  esac
  emulator=$(adb -s "$serial" shell getprop ro.kernel.qemu | tr -d '\r')
  apk=$(signed_apk "$abi")
  if [[ $apk == *-TEST-KEY.apk ]] && [ "$emulator" != 1 ]; then
    fail "$apk is signed with a test key and goes on an emulator only: a phone would have to uninstall it, progress and all, before a release"
  fi
  check_delivery "$apk"
  echo "Installing ${apk##*/} on $serial: $about"
  if ! output=$(adb -s "$serial" install -r "$apk" 2>&1); then
    printf '%s\n' "$output" >&2
    [[ $output != *INSTALL_FAILED_UPDATE_INCOMPATIBLE* ]] ||
      fail "the app on $serial was signed with another key. Do not uninstall it before its progress is safe in the synced folder."
    fail "the install failed"
  fi
  printf '%s\n' "$output"
  # An emulator is a trial, not a publication.
  [ "$emulator" = 1 ] || record
}

publish() {
  case $# in
    0) publish_device ;;
    2)
      [ "$1" = --folder ] || usage
      publish_folder "$2"
      ;;
    *) usage ;;
  esac
}

case ${1:-} in
  keygen | sign | publish) "$@" ;;
  *) usage ;;
esac

# Maintaining the Android release

For a normal install or update, follow the [Trainer guide](trainer.md).
For GitHub Releases, use the [app release guide](app-releases.md) after signing.
The device and folder commands below are for direct delivery.

The maintainer signs updates with one local key. Android installs an update
over the app, and keeps your progress, only when it is signed with that same key.

**Never uninstall the app to get an update.** Uninstalling deletes the progress
on the phone. Only what has already reached your synced folder survives.

Run these on the computer, in a checkout of this repository, in your desktop
session. You need rootless Podman, the Android SDK with `build-tools` 36.0.0 and
`platform-tools` under `ANDROID_HOME` (default `~/Android/Sdk`), a JDK, Node,
`openssl`, `gpg`, `secret-tool`, `busctl` and a running keyring (KDE Wallet or
GNOME Keyring).

## Once: the key

**This app's key exists already. Do not make a second one.** It is in your
keyring as "Trainer Android release key", and the SHA-256 of its certificate is
committed in `app/src-tauri/android-signing.json`. No other key can sign a
release, and `tools/android.sh keygen` refuses while a fingerprint is committed.

The entry's value is text: an unencrypted private key (`BEGIN PRIVATE KEY`)
followed by its certificate (`BEGIN CERTIFICATE`). `sign` finds it by itself,
and shows the SHA-256 of what it found before it does anything with it.

If you ever keep the key in another entry, say which by two of its attributes,
in the file `~/.config/apcy-android/signing-entry`, one `NAME=VALUE` a line.
With invented names:

```
service=example-signing
account=example-phone
```

or give them each time: `--entry service=example-signing --entry account=example-phone`.
Names of your own stay on your computer: do not put them in the repository.

### Back it up, now

```sh
secret-tool lookup application dev.apcyprep.practice use android-release-signing \
  | gpg --symmetric --cipher-algo AES256 -o ~/trainer-signing-key.gpg
```

Then check the file. A backup of nothing, from a locked keyring or other
attributes, looks the same as a good one:

```sh
gpg -d ~/trainer-signing-key.gpg | openssl x509 -noout -fingerprint -sha256 \
  | sed 's/^.*=//' | tr -d ':' | tr 'A-F' 'a-f'
```

It must print the `certificateSha256` in `app/src-tauri/android-signing.json`.
If it does not, there is no backup yet.

Keep `trainer-signing-key.gpg` and its passphrase away from this computer, on a
USB stick or in your password manager. Never put it in the repository or in the
synced folder. Without the key there are no more updates.

To restore it on a new computer, into a keyring that has no such entry yet. It
stores nothing if the file does not decrypt:

```sh
key=$(gpg -d ~/trainer-signing-key.gpg) && [ -n "$key" ] &&
  printf '%s\n' "$key" | secret-tool store --label='Trainer Android release key' \
    application dev.apcyprep.practice use android-release-signing
unset key
```

## Build and sign

```sh
# The first time, and when the pinned tools or the dependencies change:
tools/android.sh image && tools/android.sh fetch
# For each release:
tools/android.sh build && tools/android.sh sign
```

`sign` takes what a finished `build` of the commit checked out now left, with no
uncommitted changes.

`sign` prints the certificate it is about to use, and checks each APK after
signing it. To have it refuse any other key than one you name, add
`--fingerprint SHA256`. The signed APKs are in `~/.cache/apcy-android/signed`,
each with its SHA-256.

The version code is the time of the commit you built, so a newer commit is a
newer app. `sign` refuses one that is not above the last published.

## First install

With a cable: turn on developer options and USB debugging on the phone, plug it
in, allow this computer, and run

```sh
tools/android.sh publish
```

It names the device before it installs. With more than one device connected it
asks you to say which: `ANDROID_SERIAL=... tools/android.sh publish`
(`adb devices` lists them).

Without a cable: copy it into the folder your phone syncs,

```sh
tools/android.sh publish --folder ~/Sync/trainer
```

then, on the phone, open `app/trainer-<version>.apk` in the files app and allow
it to install apps when Android asks.

After publishing, commit `app/src-tauri/android-signing.json`: it records the
version code that was published.

## Update

Get the newer commit, then:

```sh
tools/android.sh build && tools/android.sh sign && tools/android.sh publish
```

or end with `publish --folder` and open the new APK on the phone. Android
installs it over the old app: progress, the chosen folder and an unfinished set
stay.

If Android says the app is not installed, or `publish` says another key signed
the one on the phone, stop. Do not uninstall: check that you signed with your
key.

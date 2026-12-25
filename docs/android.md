# The Trainer on your phone

The app is signed with one key that only you have. Android installs an update
over the app, and keeps your progress, only when it is signed with that same key.

**Never uninstall the app to get an update.** Uninstalling deletes the progress
on the phone. Only what has already reached your synced folder survives.

Run these on the computer, in a checkout of this repository, in your desktop
session. You need rootless Podman, the Android SDK, a JDK, Node, `openssl`,
`secret-tool`, `busctl` and a running keyring (KDE Wallet or GNOME Keyring).

## Once: the key

The key is one entry in your keyring. Its value is text: an unencrypted private
key (`BEGIN PRIVATE KEY`) followed by its certificate (`BEGIN CERTIFICATE`).

**If you have no key yet**, `tools/android.sh keygen` makes one, stores it as
"Trainer Android release key" and prints its certificate's SHA-256.

**If you already have one**, say which entry it is by two of its attributes, in
the file `~/.config/apcy-android/signing-entry`, one `NAME=VALUE` a line. With
invented names:

```
service=example-signing
account=example-phone
```

or give them each time: `--entry service=example-signing --entry account=example-phone`.
The names stay on your computer: do not put them in the repository.

Either way, write the certificate's SHA-256 into
`app/src-tauri/android-signing.json` as `certificateSha256` and commit it. From
then on no other key can sign a release. (`sign` shows the SHA-256 of the entry
it was given before it does anything with it.)

### Back it up, now

With the two attributes of your entry (these are the ones `keygen` uses):

```sh
secret-tool lookup application dev.apcyprep.practice use android-release-signing \
  | gpg --symmetric --cipher-algo AES256 -o trainer-signing-key.gpg
```

Keep `trainer-signing-key.gpg` and its passphrase away from this computer, on a
USB stick or in your password manager. Never put it in the repository or in the
synced folder. Without the key there are no more updates.

To restore it on a new computer, into a keyring that has no such entry yet:

```sh
gpg -d trainer-signing-key.gpg | secret-tool store --label='Trainer Android release key' \
  application dev.apcyprep.practice use android-release-signing
```

## Build and sign

```sh
tools/android.sh image    # first time, and when the pinned tools change
tools/android.sh fetch    # first time, and when dependencies change
tools/android.sh build
tools/android.sh sign
```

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

Get the newer commit, then the same three steps: `build`, `sign`, and `publish`
(or `publish --folder`, and open the new APK on the phone). Android installs it
over the old app: progress, the chosen folder and an unfinished set stay.

If Android says the app is not installed, or `publish` says another key signed
the one on the phone, stop. Do not uninstall: check that you signed with your
key.

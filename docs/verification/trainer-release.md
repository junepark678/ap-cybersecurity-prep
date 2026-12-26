# Acceptance of the Trainer release (#559)

One candidate, on the AppImage and on the phone app. Synthetic learners only.

## Candidate

| Part | Value |
| --- | --- |
| Commit | to be filled |
| Content version | to be filled |

| Artifact | SHA-256 | Bytes |
| --- | --- | --- |
| Release AppImage | to be filled | |
| Signed release APK, x86_64 (tested on the emulator) | to be filled | |
| Signed release APK, arm64 (for the phone) | to be filled | |

The fortnight needs builds that a script can drive, so it ran on the development APK and AppImage of the same commit, with the same content version. The update and the network checks ran on the release artifacts.

## The boxes of #559

| Box | Result | What was done and seen |
| --- | --- | --- |
| Both artifacts from one commit; hashes, sizes, content version recorded | to be filled | |
| `coverage --require-targets`; every variant and item machine-checked or blind-solved | to be filled | |
| 1,400 answers over 14 days on two devices end equal, none lost or doubled | to be filled | |
| Mock exam suites pass; saved attempts from the previous release open unchanged | to be filled | |
| The bank against all 15 forms: closest 20 pairs, read | to be filled | |
| Neither artifact opens a network connection | to be filled | |
| Installed on the user's phone, a set done there appears on the desktop | to be filled | |
| Astra reads the log, merge and folder code | to be filled | |
| Remaining limits are listed | to be filled | |

## How it was run

`tools/trainer-sync-proof.sh` with the steps `two-weeks`, `update` and `no-network`, on the Android emulator (API 37) and on the desktop app in a container that has only loopback, each with a throwaway profile. The two sides share a folder through Syncthing.

The fortnight's answers were written by the apps' own screens: the script chose options, typed values and pressed the buttons. Most answers were right, some wrong, some "I don't know". Sets were left in the middle and taken up later, some days had one device only, Syncthing was off on each side for three days, one program was off for three days, and some sets were of chosen skills.

The update installs the previous release, makes progress and saved mock exam attempts with it, and then puts the new release over it: `adb install -r` on the emulator, the new AppImage on the same home on the desktop.

## How the day was moved

Fourteen days, the last of them today, so no record is dated in the future. The computer's own clock was not touched.

- Phone: the emulator's clock was set with `cmd alarm set-time`, with automatic time off, before each simulated day, and the app was stopped and started.
- Desktop: the script replaced `Date` in the page through WebDriver with one that runs a fixed time behind, before the Trainer opened and at each start of the app, and moved it each day. The app's code was not changed.

## Limits

- No physical phone was used by these runs: the emulator only.
- The fortnight ran on development builds, because a release build of the phone app cannot be driven by a script at this speed.
- On the desktop, times taken outside the page, such as a file's modification time, stayed real during the fortnight.
- The desktop app has a listening socket and a connection on 127.0.0.1 while the script drives it. They belong to the automation. Under `strace`, a start without it and a set of answers made no internet socket, connection or send.
- The sockets were sampled at intervals, which can miss a very short connection. The phone app has no permission to open one, and the desktop container has no network but loopback.
- An update may reword the question that was waiting. It comes back as the same item, in the same set, at the same number.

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

## How the day was moved

Fourteen days, the last of them today, so no record ends up in the future. The computer's own clock was not touched.

- Phone: the emulator's clock was set with `cmd alarm set-time`, with automatic time off, before each simulated day, and the app was stopped and started.
- Desktop: the script replaced `Date` in the page through WebDriver with one that is a fixed time behind, before the Trainer opened, at each start of the app, and moved it each day. The app's code was not changed. Times that the desktop takes outside the page, such as a file's modification time, stayed real.

## Limits

- No physical phone was used by these runs: the emulator only.

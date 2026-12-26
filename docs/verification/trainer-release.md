# Acceptance of the Trainer release (#559)

One candidate, on the AppImage and on the phone app, on 2026-12-27. Synthetic learners only.

## Candidate

| Part | Value |
| --- | --- |
| Commit of every artifact | `6f029caab3c93f67a7d58218e2ae83327e22b17d` (`te-train-14`, #695) |
| Content version | TBD-CONTENT |
| Version of the phone app | 0.1.0, version code 29971768 |

| Artifact | SHA-256 | Bytes |
| --- | --- | --- |
| Release AppImage | `daa9ed465b9511ec3a880ba771c1df9cc8a85b3bd5cd1c24829dfcffd38076bf` | 91,609,592 |
| Signed release APK, x86_64 (tested on the emulator) | `c386f6e0d7bfd679b88b04bc4d2e791a0090a112236dffd2235b46036f7bca26` | 11,787,582 |
| Signed release APK, arm64 (for the phone) | `711c786e7e00d6b07a3a0c165d9d9a87486e7f36aee5b50c48bee54575547123` | 11,173,185 |

The fortnight needs builds that a script can drive, so it ran on the development APK (`b55555e5…`) and AppImage (`c5f8b95e…`) of the same commit, with the same content version. The update and the network checks ran on the release artifacts.

## The boxes of #559

| Box | Result | What was done and seen |
| --- | --- | --- |
| Both artifacts from one commit; hashes, sizes, content version recorded | Passed | The tables above. |
| `coverage --require-targets`; every variant and item machine-checked or blind-solved | Targets passed; 73 questions without either record | The command has no `--require-targets`. `apcy trainer coverage --require-release` and `--require-full` both pass: 128 of 128 skills are at their targets. Of 24,127 questions, 21,469 are machine-checked and 2,585 blind-solved. The other 73 are topic-drill questions, for which the Trainer's content holds neither. |
| 1,400 answers over 14 days on two devices end equal, none lost or doubled | TBD | TBD-FORTNIGHT |
| Mock exam suites pass; saved attempts from the previous release open unchanged | TBD | Exam suites: 2,026 tests passed in Chromium and WebKit on `83eca87d9`; of the Trainer only `set.ts` and `next-up.ts` changed after it. The Trainer's 653 tests passed on the candidate commit, and the merge gate ran 10,124 tests. TBD-ATTEMPTS |
| The bank against all 15 forms: closest 20 pairs, read | Done before these runs (#626) | Recorded in `audits/trainer/README.md`, which these runs did not open. |
| Neither artifact opens a network connection | TBD | TBD-NETWORK |
| Installed on the user's phone, a set done there appears on the desktop | Open | Not tried on the user's own phone. |
| Astra reads the log, merge and folder code | Done | GPT-6.3 Astra read the code three times. Each finding was fixed and tested or is listed as a limit, and its own reproductions were run again on the candidate commit. |
| Remaining limits are listed | Done | Below. |

## The fortnight

TBD-DETAIL-FORTNIGHT

## The update

TBD-DETAIL-UPDATE

## How it was run

`tools/trainer-sync-proof.sh` with the steps `update`, `two-weeks` and `no-network`, on the Android emulator (API 37) and on the desktop app in a container that has only loopback, each with a throwaway profile. The two sides share a folder through Syncthing.

The fortnight's answers were written by the apps' own screens: the script chose options, typed values and pressed the buttons through each app's debugging protocol. Most answers were right, some wrong, some "I don't know". Sets were left in the middle and taken up later, some days had one device only, Syncthing was off on each side for three days, one program was off for three days, Next up was on for some days, and some sets were of chosen skills.

The update installs the previous release (26 December, version code 29971511), makes progress, an open set and saved mock exam attempts with it, and then puts the new release over it: `adb install -r` on the emulator, the new AppImage on the same home on the desktop.

## How the day was moved

Fourteen days, the last of them today, so no record is dated in the future. The computer's own clock was not touched.

- Phone: the emulator's clock was set with `cmd alarm set-time`, with automatic time off, before each simulated day, and the app was stopped and started.
- Desktop: the script replaced `Date` in the page through WebDriver with one that runs a fixed time behind, before the Trainer opened and at each start of the app, and moved it each day. The app's code was not changed.

## Limits

Of the runs:

- No physical phone was used: the emulator only. The app was not tried on the user's own phone.
- The fortnight ran on development builds, because a release build of the phone app cannot be driven by a script at this speed.
- On the desktop, times taken outside the page, such as a file's modification time, stayed real during the fortnight.
- The desktop app has a listening socket and a connection on 127.0.0.1 while the script drives it. They belong to the automation. Under `strace`, a start without it and a set of answers made no internet socket, connection or send.
- The sockets were sampled at intervals, which can miss a very short connection. The phone app has no permission to open one, and the desktop container has no network but loopback.

Of the release:

- Two cases are not covered: two desktop windows on one record, which the app prevents through the session bus, and an old version that was closed at the folder question right before its update.
- 24 exam browser tests fail in this machine's copy of WebKit, because it loads no web font.
- There is no predicted score.
- At 5 minutes a day, a change in the numbers shows after about 8 weeks.
- Reading and Writing alone, at 20 minutes a day, sees mostly known questions after 9 to 12 weeks.
- An update may reword the question that was waiting. It comes back as the same item, in the same set, at the same number.

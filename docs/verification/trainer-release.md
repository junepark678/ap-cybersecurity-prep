# Acceptance of the Trainer release (#559)

One candidate, on the AppImage and on the phone app, on 2026-12-27. Synthetic learners only.

## Candidate

| Part | Value |
| --- | --- |
| Commit of every artifact | `6f029caab3c93f67a7d58218e2ae83327e22b17d` (`te-train-14`, #695) |
| Content version | `65d0057d41a871e7`: 128 packs, 24,127 questions, read from the release AppImage |
| Version of the phone app | 0.1.0, version code 29971768 |

| Artifact | SHA-256 | Bytes |
| --- | --- | --- |
| Release AppImage | `daa9ed465b9511ec3a880ba771c1df9cc8a85b3bd5cd1c24829dfcffd38076bf` | 91,609,592 |
| Signed release APK, x86_64 (tested on the emulator) | `c386f6e0d7bfd679b88b04bc4d2e791a0090a112236dffd2235b46036f7bca26` | 11,787,582 |
| Signed release APK, arm64 (for the phone) | `711c786e7e00d6b07a3a0c165d9d9a87486e7f36aee5b50c48bee54575547123` | 11,173,185 |

The fortnight needs builds that a script can drive, so it ran on development builds of the same commit, made with the release's bank in place of the sample one (APK `c2aeb1ca8ac4877b857fc65b55b2202582d9891867331f938c7e81ad65ac6db5`, AppImage `3dd8e2a82c29ba00ac0e7fcd65bf013404eae491a6be6d91bbaf81025a67cc0d`). The update and the network checks ran on the release artifacts.

## The boxes of #559

| Box | Result | What was done and seen |
| --- | --- | --- |
| Both artifacts from one commit; hashes, sizes, content version recorded | Passed | The tables above. |
| `coverage --require-targets`; every variant and item machine-checked or blind-solved | Passed | The command has no `--require-targets`. `apcy trainer coverage --require-release` and `--require-full` both pass: 128 of 128 skills are at their targets. Of 24,127 questions, 21,469 are machine-checked and 2,585 blind-solved. The other 73 are topic-drill questions, whose reviews are kept under `reviews/study`. Some were reworded after they had been solved there, so on 2026-12-27 Claude Sonnet 5.6 solved every drill question without a script once more, from sheets without keys and with shuffled options: all answers matched the keys. |
| 1,400 answers over 14 days on two devices end equal, none lost or doubled | Passed | On the release's 24,127 questions: 1,510 lines in each log, the same byte for byte, strengths and due dates equal, and the same Skills and Progress pages and counts, in the middle and at the end. |
| Mock exam suites pass; saved attempts from the previous release open unchanged | Passed | Exam suites: 2,026 tests passed in Chromium and WebKit on `83eca87d9`; of the Trainer only `set.ts` and `next-up.ts` changed after it. The Trainer's 653 tests passed on the candidate commit, and the merge gate ran 10,124 tests. A finished and an unfinished attempt made with the previous AppImage open unchanged in the new one. |
| The bank against all 15 forms: closest 20 pairs, read | Done before these runs (#626) | Recorded in `audits/trainer/README.md`, which these runs did not open. |
| Neither artifact opens a network connection | Passed | The release APK has no INTERNET permission, and no socket line of the phone app's user was seen. The desktop container had only loopback; under `strace` the release app made no internet socket, connection or send. |
| Installed on the user's phone, a set done there appears on the desktop | Open | Not tried on the user's own phone. |
| Astra reads the log, merge and folder code | Done | GPT-6.3 Astra read the code three times. Each finding was fixed and tested or is listed as a limit, and its own reproductions were run again on the candidate commit. |
| Remaining limits are listed | Done | Below. |

## The fortnight

Two runs passed. The second one counts for the box. The first one used the development builds as they come, which hold the sample bank of 64 questions in 12 skills and not the release's.

| | On the release's bank (counts) | On the sample bank |
| --- | --- | --- |
| Builds | APK `c2aeb1ca…`, AppImage `3dd8e2a8…` | APK `b55555e5…`, AppImage `c5f8b95e…` |
| Content version | `65d0057d41a871e7`, as the release | `baf927eed6893ea6` |
| Answers, phone and desktop | 1,400: 700 and 700 | 1,400: 700 and 700 |
| Lines in each log, none lost or doubled | 1,510 | 1,520 |
| Right, wrong, "I don't know" | 886, 313, 201 | 881, 311, 208 |
| Sets begun, ended, of chosen skills | 54, 52, 8 | 59, 57, 9 |
| Skills with answers; strength and due date equal | 95 | 12 |
| Skills, Progress and "On this device", middle and end | equal | equal |
| Seconds until logs and folders agreed, middle and end | 58, 58 | 62, 63 |
| Answers a minute, desktop and phone | 55, 53 | 54, 56 |
| Time, load of the machine | 1,122 s, 3 | 1,114 s, 3 |

## The update

From version code 29971511 to 29971768, 283 s, passed.

| | Phone (`adb install -r`) | Desktop (new AppImage, same home) |
| --- | --- | --- |
| Before | 42 lines, 35 answers. A whole set of 23 answers, and a second one left open at Question 13 after 12. | A finished mock exam (18 of 60), another with 7 answers, at question 8. 11 Trainer lines, 9 answers, an open set. |
| Lines | All there byte for byte, none twice; same device id. New at first start: one `device` line. | All there byte for byte, none twice. New at first start: none. |
| Progress | Opened with Next up on at the question that was waiting, in the same words. With Next up switched off it was Question 13 of the same set; two more answers went into that set. | Both attempts unchanged in storage and on screen. Two more answers went into the open set. |

## Network

- Release APK (`aapt2`): the only permission is the app's own `DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION`.
- Phone: `/proc/net/{tcp,tcp6,udp,udp6}` held no line of the app's user, in 46 samples over the update and in the samples of both fortnights.
- Desktop: the container had one interface, `lo`. Under `strace`, 20 s from the start of the release app without automation, and a set of 12 answers in it, showed no internet socket, `connect` or `send`.

## Cold start

The signed release APKs for x86_64 on the emulator, old (version code 29971511) and new (29971768) in turn, two rounds. Each was freshly installed, one start was thrown away, then came 8 cold starts with a force-stop between: 16 starts of each build. The one-minute load of the machine was 5 to 8. The page is drawn when Android logs "Fully drawn", which the app reports itself. TotalTime is from `am start -W` and ends at the first window.

| Build | Page drawn, median (range) | TotalTime, median (range) |
| --- | --- | --- |
| Old | 823 ms (760 to 875) | 141 ms (119 to 210) |
| New | 803 ms (408 to 928) | 143 ms (118 to 288) |

The new app starts in the time the old one took. Its slowest start was 928 ms against 875 ms. Five of its 16 starts were drawn after 408 to 438 ms and the others after 769 to 928 ms, and why was not looked into. This is the first page of a new learner, so it does not show a start with a long log or one that opens at a question.

## How it was run

`tools/trainer-sync-proof.sh` with the steps `update`, `two-weeks` and `no-network` (`app/desktop-smoke/trainer-release.mjs`), on the Android emulator (API 37) and on the desktop app in a container that has only loopback, each with a throwaway profile. The two sides share a folder through Syncthing.

The fortnight's answers were written by the apps' own screens: the script chose options, typed values and pressed the buttons through each app's debugging protocol. Most answers were right, some wrong, some "I don't know". Sets were left in the middle and taken up later, some days had one device only, Syncthing was off on each side for three days, one program was off for three days, Next up was on for some days, and some sets were of chosen skills.

Two checks of the script were wrong at first and were corrected: it compared the table of skills before asking for all of its rows, of which a phone shows five and a wide window ten, and it took Next up for off after the update. Neither was a fault of the app.

The update installs the previous release (26 December, version code 29971511), makes progress, an open set and saved mock exam attempts with it, and then puts the new release over it: `adb install -r` on the emulator, the new AppImage on the same home on the desktop.

## How the day was moved

Fourteen days, the last of them today, so no record is dated in the future. The computer's own clock was not touched.

- Phone: the emulator's clock was set with `cmd alarm set-time`, with automatic time off, before each simulated day, and the app was stopped and started.
- Desktop: the script replaced `Date` in the page through WebDriver with one that runs a fixed time behind, before the Trainer opened and at each start of the app, and moved it each day. The app's code was not changed.

## Limits

Of the runs:

- No physical phone was used: the emulator only. The app was not tried on the user's own phone.
- The fortnight ran on development builds, because we thought that a release build of the phone app could not be driven by a script at this speed. On an emulator of the kind userdebug it can (#713). A development build normally holds a sample bank of 64 questions; the one that counts here was built with the release's bank.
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

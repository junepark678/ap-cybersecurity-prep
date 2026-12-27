# Trainer sync between a phone and a desktop (#540)

Both real apps, a real Syncthing on each side, synthetic answers only. Run on 2026-12-26 with builds of `main` at `90e68eed35ec69ff80b2360f263fd27e4dc17535`.

All twelve steps passed. Eleven passed in one run of all twelve. `reinstall` failed in that run through a fault in the script and passed when run again on its own, on the same builds (see [Runs](#runs)). The emulator died during the reboot, so that step tested a power-off and start, not a reboot.

## Environment

| Part | What |
| --- | --- |
| Host | Linux x86_64, shared with other work. One-minute load 4 to 16 at the end of the steps, 41 after `kill-syncthing` |
| Desktop app | Development AppImage in a Fedora 45 container with its own home, profile, X server and session bus |
| Desktop Syncthing | v2.2.0, throwaway nodes with their own home on loopback ports |
| Phone | Emulator `apcy_api37`: Android 17 (API 37), WebView 145.0.7632.218 |
| Phone app | Development APK (debuggable). The signed release APK for timing only |
| Phone Syncthing | Syncthing-Fork 2.2.0.2 (Syncthing v2.2.0) |

The builds:

```
d3a8a917d50db3c712ddee2eb0b6ffb87fbfce67a58e4936a829981979dd1147  app-x86_64-dev.apk
137df76406c06f13e0020a8acfdc8479f62823270db663e3036653e632d790d9  Practice_Exam-dev-x86_64.AppImage
3ff6e871416f0ecf035708b735265997f50f5b7292aa85f755ce7e35216ba738  trainer-0.1.0-29970592-x86_64.apk
```

### Syncthing-Fork

- Source: GitHub release `v2.2.0.2` of `researchxxl/syncthing-android`, file `com.github.catfriend1.syncthingfork_release_v2.2.0.2_x86_64.apk`.
- SHA-256 `5ee9ade8aff01e666a8629996804c428b647503792e670457929f16a8256fb6c`, the same as the release's published digest.
- Signer certificate SHA-256 `d374b8de5057013143c7d1515a015598c2df403be8160cae01a58c227e6e86aa`, the key F-Droid accepts for this app.

The script installs it, gives it its permissions and taps through its first start. It reads the API key once as root (the emulator allows that) and then uses the REST API over an adb port forward. The phone reaches the desktop node at `10.0.2.2`. Syncthing-Fork runs with its own defaults from its first start until the script's first settings change, so until then it may look for peers and relays on the network. After that change, and on the desktop nodes from the start, discovery, relays, NAT traversal, upgrades and reports are off. The APK is not in the repository.

## How the answers are made

The script presses the two apps' own buttons: it enters or picks an answer and presses Check, and every fourth time "I don't know". So the apps write every record.

Two steps also need files no app of the run wrote. The script copies app-written records, gives them new ids and a third device id, and puts them in the folder: a long month of 4000 answers in each direction (cut transfer), and two versions of one month (conflict).

Strengths and due dates are computed from the two private logs with the app's own engine code (`foldLearner`). The `offline` step also reads the answer count on both Sync pages and compares the Skills pages of the two apps.

## Results

"Records" are lines of a private log at the end of the step, the same on each device. "Load" is the one-minute load when the step ended.

| Acceptance line | Step | Result | Records / answers | Time | Load |
| --- | --- | --- | --- | --- | --- |
| 200 answers made offline on each side arrive on the other, with equal counts, strengths and due dates | `offline` | Pass | 412 / 400 | 355 s | 6 |
| Both sides answering at the same time: nothing lost or doubled | `concurrent` | Pass | 208 / 200 | 254 s | 6 |
| Killing either app during a set loses at most the question not yet checked | `kill-apps` | Pass | 25 / 21 | 213 s | 6 |
| Killing Syncthing during a transfer, the same | `kill-syncthing` | Pass | 8048 / 8042 | 490 s | 41 |
| Rebooting the emulator, the same | `reboot` | Pass, as a power-off and start | 9 / 6 | 361 s | 16 |
| Deleting the shared folder and choosing it again restores every record | `folder-deleted` | Pass | 34 / 30 | 264 s | 8 |
| Reinstalling the Android app brings all progress back under a new device id | `reinstall` | Pass, second run | 45 / 40 | 236 s | 7 |
| A copied desktop profile ends in the state the decision record describes | `copy` | Pass | 26 / 20 | 239 s | 4 |
| A clock set a year ahead, the same, with the right message | `clock` | Pass | 22 / 16 | 304 s | 12 |
| A revoked folder grant, the same | `revoke` | Pass | 14 / 10 | 432 s | 5 |
| A `.sync-conflict-` file, the same | `conflict` | Pass | 17 / 12 | 164 s | 5 |
| Listing and reading 24 months from 4 devices takes under 2 seconds | `saf-time` | Pass: median 1.37 s, worst 1.45 s at 600 kB a file | none | 382 s | 6 |
| The script cleans up and touches no other emulator and no Syncthing but its own | both runs | Pass | none | | |

The cleanup check found no app, folder, container or scratch directory left, and no new folder in the real profile. The script drives only the emulator named by `ANDROID_SERIAL`, whose name must start with `apcy_`, and only Syncthing nodes it started, with their own keys and ports.

### Notes per step

**offline.** 200 answers on each side while the two Syncthing were apart. After they met, the phone had the desktop's answers after 58 s and the desktop had the phone's after 60 s. Strengths and due dates were equal for the 12 skills with answers. Both Sync pages counted 400 answers on this device, and all 128 rows of the two Skills pages were the same.

**concurrent.** 100 answers on each side at once. The two agreed 73 s after the last one. No conflict copy. Syncthing kept old versions in `.stversions`, which the apps do not read.

**kill-apps.** Each app was killed at least 0, 10, 25, 50, 100 and 200 ms after Check (the kill itself takes time), and twice after the verdict. Three of the 16 answers were not yet saved (0 ms on the phone, 0 and 10 ms on the desktop), and each entry was still there. The other 13 kills kept the answer. After the next start and Continue each app had the same answers as right after the kill.

**kill-syncthing.** Phone to desktop, the desktop's Syncthing was killed with `.syncthing.2026-12.jsonl.tmp` on disk. Desktop to phone, Syncthing-Fork was force-stopped with the same. Neither app took a line from the temporary file. After the restart all 4000 lines arrived and no temporary file was left. The counts include the two long months.

**reboot.** 5 checked answers before and after, and the entry not yet checked was back. The emulator's process died during `adb reboot` and the script started it again on the same disk (see [below](#the-reboot-step-and-the-emulator)). Syncthing-Fork then had a process, but its Syncthing did not answer within 60 s until the app was opened.

**folder-deleted.** Both apps said "The sync folder is not there. Your progress is safe on this device." with "Choose folder". Both Syncthings said "folder path missing". The folder was added again in both, as a new folder. Both apps then said "Up to date." within a minute, before it was chosen again. After choosing it, all 34 records were in the folder.

**reinstall.** The review said the folder already holds progress and listed 20 answers for each device. All 40 came back under a new device id, and a new answer reached the desktop.

**copy.** Original and copy each took a new device id. Every answer counted once on all three. Syncthing made a conflict copy of one month and one report. All three said "Up to date.", and the phone listed the computer once.

**clock.** Answers made a year ahead counted once. The desktop kept its own time. With the phone's clock right again, Start and Sync said "This device's clock looks wrong. Review dates may be off." The desktop did not. A new answer had the right time, and 4 skills were due because a clock had been fast.

**revoke.**

| What was taken away | What the app said |
| --- | --- |
| Phone: the grant, by clearing Android's storage provider | "Android withdrew access to the folder, or the folder was deleted. Your progress is safe on this device." with "Allow again" |
| Desktop: all permissions on the folder | "This app may not open the sync folder. Your progress is safe on this device." with "Choose folder" |
| Desktop: write permission | "Could not write to the folder. Will try again." with "Details" |

Each went back to "Up to date." once the access returned.

**conflict.** Syncthing kept a conflict copy on both sides. Both apps held all 5 lines of the two versions, with 4 answers, and listed the third device.

## Timing of the shared folder on Android

The step puts 24 months from 4 devices (96 files) into the folder, then lists them and reads each one through the app's own folder commands, seven times. The release APK is the one to judge: the development APK holds unoptimised native code. 600 kB is the decision record's month at 100 answers a day.

| Build | Each file | All 96 | Total, median | Worst | Best | Listing | Reading | Load |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Release | 150 kB | 14 MB | **0.63 s** | 0.72 s | 0.56 s | 65 ms | 0.57 s | 6 |
| Release | 600 kB | 58 MB | **1.37 s** | 1.45 s | 1.21 s | 63 ms | 1.30 s | 6 |
| Development | 150 kB | 14 MB | 1.58 s | 1.78 s | 1.51 s | 66 ms | 1.51 s | 6 |
| Development | 600 kB | 58 MB | 4.93 s | 5.07 s | 4.81 s | 72 ms | 4.85 s | 7 |

Every release run was under 2 seconds. The script judges the median. Listing and reading are medians of their own.

The folder API showed a file changed by another program in 65 to 92 ms, including the time to ask. A normal pass reads only files that changed. All files are read at the first pass after a start.

### Before and after the faster read (#627)

Measured one after the other in one session on 2026-12-26. "Before" is the signed release APK of the fifth merge train (`trainer-0.1.0-29970177-x86_64.apk`), "after" a release build of `b9988bc21` with a debug key.

| Build | Each file | Total, median (range) | Load |
| --- | --- | --- | --- |
| Before | 150 kB | 2.03 s (1.72 to 2.91) | 8 |
| Before | 600 kB | 1.83 s (1.77 to 1.95) | 5 |
| After | 150 kB | 0.62 s (0.49 to 0.69) | 6 |
| After | 600 kB | 1.00 s (0.97 to 1.39) | 5 |

With the builds of `72ffa4a99` on a busier host the release APK took 2.30 s and 2.81 s, so the limit was not met then.

Each read used to look its path up again, with one folder query for each level, before it opened the file. Now the app opens the file by its path, which is what a document id is in Android's own storage provider. It asks the provider once. An id made from the path names whatever is at that path now, so a file that was replaced, moved or deleted after the listing is read as it is now or is missing. Another provider, or a file that does not open, goes the old way. Writes always do.

The 600 kB figure is higher on the builds of this run (1.37 s) than on the build of `b9988bc21` (1.00 s). Why was not looked into.

## What the app says, against the real Syncthing-Fork

These match what was seen on 2026-12-25:

- The folder type is named "Send & Receive".
- Taking an offered folder opens "Create Folder" with the label and id filled in and "Directory" empty, so `Documents/apcy-sync` can be picked.
- Android's picker refuses the top level of the storage and `Download` ("Can't use this folder").

The set-up steps of the Sync page then left out that the offer arrives as an Android notification, that each device has to be added in the other Syncthing, and what Syncthing-Fork asks for on its first start. #606 and #627 added all three.

Whether Android refuses `Android/data` and `Android/obb` was not checked. BasicSync was not tried. The offer and the picker were looked at once, outside the proof script.

### Messages against the decision record

The words on screen were compared with the table in section 3.7 of `docs/decisions/0010-trainer.md`. The table had one row for no permission on every device, no action beside the wrong clock and one wording for an unsaved answer. It now says what the app says.

No step produced the messages for a gap, a newer version, an unsaved answer or a folder that Syncthing does not sync.

## Other things seen

- While a Syncthing was dead, the Sync page said "Up to date." That is about the folder, and the page says it cannot see whether Syncthing runs.
- After the phone's clock was set right, the desktop shows the phone's last answers with a date a year ahead.
- On the builds of `72ffa4a99` the device list showed a copied computer's name three times, and the desktop accepted the hidden `.stfolder` directory as a sync folder. #627 changed both. The first was seen changed in `copy`. The second was not tried again.

## Folder states on the phone, by hand (#627)

With the build of `b9988bc21`, on the same emulator, through the screens of the app and of Android:

| What was done | What the app said |
| --- | --- |
| `Documents` chosen while only `Documents/apcy-sync/.stfolder` was there | "The sync folder is inside this one. Choose apcy-sync instead." Nothing was written into `Documents` |
| `apcy-sync` deleted in Android's files app, which also takes the grant back | "The sync folder is not there. Your progress is safe on this device." |
| A new, empty `apcy-sync` chosen | "Syncthing does not seem to sync this folder yet." |
| `.stfolder` put into it | "Up to date." within about a minute, with nothing pressed |
| The grant taken away with the folder still there | "Android withdrew access to the folder, or the folder was deleted. Your progress is safe on this device." |

The 14 shared folder cases (`app/scripts/android/folder-cases.mjs`) passed on the same build, with root in place of `run-as`.

Syncthing-Fork's **Autostart** (**Settings**, **Behaviour**) is off at first. With it on, its Syncthing was running about 70 seconds after a cold start of the emulator, with nobody opening the app.

## What was not run with real apps

- No physical phone. Only the emulator.
- The release AppImage was not run. The release APK was used for timing only.
- A plain reboot, with these builds. See below.
- Network discovery and relays. The nodes connect by a fixed local address.
- The desktop's clock was not moved.

## The reboot step and the emulator

The emulator's process can die during `adb reboot`, with a segmentation fault in its own graphics library (`libgfxstream_backend.so`). Every wait on the phone has a limit, and if the process dies during the reboot the script starts it again on the same disk, loading and saving no snapshot and wiping nothing. To the apps that is a power-off and a start, not a reboot, and the run says which of the two happened.

In the run reported here it died, so the `reboot` result is a power-off and start. With the builds of `72ffa4a99` the same step passed after a plain `adb reboot` (2026-12-26 night).

## Checks added after the first runs

A review of the first runs added checks to the script. This was their first run against the apps.

| Check | Result |
| --- | --- |
| `kill-apps` compares each app's own answers again after the next start and Continue | Passed, all 16 kills |
| "Nothing doubled" also counts the stored lines of each private log. Merged records cannot show a double | Passed in every step that compares the logs |
| `offline` reads "On this device" on both Sync pages, and needs rows on the Skills pages | Passed: 400 answers on both, 128 rows |
| On the desktop, the processes to kill are found before Check is pressed, not after the delay | Passed. At 0 and 10 ms the answer was not yet saved, from 25 ms it was |
| An emulator started again after dying does not use the run's scratch directory for its temporary files | It was started again in `reboot` and served the rest of the run. Which directory it used was not looked at |
| `tools/trainer-sync-proof.sh` passes INT, TERM and HUP on and waits for the cleanup | Not exercised by these runs. Tried once with a stand-in for the script |

## Runs

| When (2026-12-26) | Steps | Result |
| --- | --- | --- |
| Morning | All twelve | Eleven passed. `reinstall` failed: the script hashed a file in the desktop folder while Syncthing was replacing it, and the file was not there for that moment |
| Right after | `reinstall` | Passed, with the script waiting such a file out |

Earlier runs, with older builds and an older script, on 2026-12-25 and 2026-12-26: every step passed, the timing only after #627.

## How to repeat it

Needs `node`, `podman`, Syncthing 2.x, `sha256sum`, `flock`, `timeout`, the Android SDK, the desktop smoke kit and image that `tools/desktop-linux.sh` builds, `app/node_modules` (`pnpm install --frozen-lockfile`), and a running `apcy_` emulator on which `su 0` works (an image without Google Play).

```bash
ANDROID_SERIAL=emulator-5554 tools/trainer-sync-proof.sh --syncthing SYNCTHING_APK APK APPIMAGE BANK [STEP...]
```

`APK` and `APPIMAGE` are the two builds, development ones (`tools/android.sh dev`, `tools/desktop-linux.sh`) or, with `--release`, the signed release; `BANK` is the folder of the compiled questions they hold. Since #713 the script drives the native pages of the phone app by touch. The runs above were made before that, with the app that was all web pages.

Without `--syncthing` no Syncthing takes part: the script itself copies what changed between a plain folder on each side, and the steps that are about Syncthing (`kill-syncthing`, `reboot`, `copy`, `conflict`, `saf-time`) are left out. Without a step name all others run. Each step starts from new installations and an empty folder, so any one can run alone. `APCY_SYNC_WORK` sets where the logs, screenshots and `report.json` go. Before timing, the script waits until the one-minute load is 15 or less.

The run holds the emulator lock. Do not start the emulator from a shell that holds it: the emulator would keep it. At the end the run removes the app, Syncthing-Fork and the folder from the emulator, stops its nodes and containers, sets the clock back and deletes its scratch directory. It does not use the user's own Syncthing or profile.

Every wait on the phone has a limit, and a step that meets one fails and says what did not answer.

### Stopping a run

Send the script INT, TERM or HUP (Ctrl-C in a terminal). It passes the signal on, the step ends at its next wait, which can take some minutes, and the run cleans up.

A run that was killed outright cleans up nothing. Then:

1. Stop its `node` process, and the `syncthing` processes whose `--home` is inside the run's folder.
2. `podman rm -f` the containers named `apcy-sync-…`.
3. On the emulator, uninstall `dev.apcyprep.practice` and `com.github.catfriend1.syncthingfork`, delete `/sdcard/Documents/apcy-sync`, and run `settings put global auto_time 1` (the `clock` step moves the clock).
4. Delete the `scratch` directory in the run's folder.

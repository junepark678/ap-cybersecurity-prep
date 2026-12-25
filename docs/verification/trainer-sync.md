# Trainer sync between a phone and a desktop (#540)

Both real apps, a real Syncthing on each side, synthetic answers only. Run on 2026-12-25 and 2026-12-26.

All twelve steps passed. The timing step passed only after the folder was read in another way (#627, run D): 24 months from 4 devices take 0.6 to 1.0 seconds, where the build before took about 2.

## Environment

| Part | What |
| --- | --- |
| Host | Linux x86_64, shared with other work. One-minute load 6 to 13 during the steps |
| Desktop app | Development AppImage in a Fedora 45 container with its own home, profile, X server and session bus |
| Desktop Syncthing | v2.2.0, throwaway nodes with their own home on loopback ports |
| Phone | Emulator `apcy_api37`: Android 17 (API 37), WebView 145.0.7632.218 |
| Phone app | Development APK (debuggable). The signed release APK for timing only |
| Phone Syncthing | Syncthing-Fork 2.2.0.2 (Syncthing v2.2.0) |

The builds are those of the fourth Trainer merge train (`72ffa4a99` is the base of this branch):

```
a49f83061581421b9a0975a3e5428bcf83657e8f6a49e5fcbd2a05fec3329b81  app-x86_64-dev.apk
d91023a726205c1aa7f4177980a442afa96bad934ba5c75e7e5cb5a1658588c8  Practice_Exam-dev-x86_64.AppImage
342afadf51483c07b017a83f6b8871f01cd9301f406f474ce2fb39aadf056b1b  trainer-0.1.0-29969954-x86_64.apk
```

Run D has the builds of the fifth merge train and one of `b9988bc21` (#627). That one is a release build of the native code and the Kotlin, signed with a debug key, with the fixture questions of a development build:

```
b92fef4edc8f5963e2196896bd23f102a58ba2f4360d155ebc3a1dd3d13dc484  trainer-0.1.0-29970177-x86_64.apk, before
f86556652566e47455dddfba90ccf1737f6e245d8224766d768763fe19edbedf  release build of b9988bc21, after
62f167f491dd0b228e94a78185ab22692359a5181e0d3ae889707dd28c675988  Practice_Exam-dev-x86_64.AppImage
```

### Syncthing-Fork

- Source: GitHub release `v2.2.0.2` of `researchxxl/syncthing-android`, file `com.github.catfriend1.syncthingfork_release_v2.2.0.2_x86_64.apk`.
- SHA-256 `5ee9ade8aff01e666a8629996804c428b647503792e670457929f16a8256fb6c`, the same as the release's published digest.
- Signer certificate SHA-256 `d374b8de5057013143c7d1515a015598c2df403be8160cae01a58c227e6e86aa`, the key F-Droid accepts for this app.

The script installs it, gives it its permissions and taps through its first start. It reads the API key once as root (the emulator allows that) and then uses the REST API over an adb port forward. The phone reaches the desktop node at `10.0.2.2`. Syncthing-Fork runs with its own defaults from its first start until the script's first settings change, so until then it may look for peers and relays on the network. After that change, and on the desktop nodes from the start, discovery, relays, NAT traversal, upgrades and reports are off. The APK is not in the repository.

## How the answers are made

The script presses the two apps' own buttons: it enters or picks an answer and presses Check, and every fourth time "I don't know". So the apps write every record.

Two steps also need files no app of this run wrote. The script copies app-written records, gives them new ids and a third device id, and puts them in the folder: a long month of 4000 answers in each direction (cut transfer), and two versions of one month (conflict).

Strengths and due dates are computed from the two private logs with the app's own engine code (`foldLearner`). The `offline` step also compares the Skills pages of the two apps.

## Results

"Records" are lines of a private log at the end of the step, the same on both sides.

| Acceptance line | Step | Result | Records / answers | Time | Run |
| --- | --- | --- | --- | --- | --- |
| 200 answers made offline on each side arrive on the other, with equal counts, strengths and due dates | `offline` | Pass | 412 / 400 | 342 s | A |
| Both sides answering at the same time: nothing lost or doubled | `concurrent` | Pass | 208 / 200 | 244 s | A |
| Killing either app during a set loses at most the question not yet checked | `kill-apps` | Pass | 27 / 23 | 275 s | A |
| Killing Syncthing during a transfer, the same | `kill-syncthing` | Pass | 8048 / 8042 | 1098 s | A |
| Rebooting the emulator, the same | `reboot` | Pass | 9 / 6 | 263 s | B |
| Deleting the shared folder and choosing it again restores every record | `folder-deleted` | Pass | 34 / 30 | 254 s | B, and D the same |
| Reinstalling the Android app brings all progress back under a new device id | `reinstall` | Pass | 45 / 40 | 227 s | B |
| A copied desktop profile ends in the state the decision record describes | `copy` | Pass | 26 / 20 | 228 s | B |
| A clock set a year ahead, the same, with the right message | `clock` | Pass | 22 / 16 | 282 s | B |
| A revoked folder grant, the same | `revoke` | Pass | 14 / 10 | 351 s | B |
| A `.sync-conflict-` file, the same | `conflict` | Pass | 17 / 12 | 154 s | B, and D the same |
| Listing and reading 24 months from 4 devices takes under 2 seconds | `saf-time` | Pass | none | 358 s | D (not met in B) |
| The script cleans up and touches no other emulator and no Syncthing but its own | every run | Pass | none | | B and C |

### Notes per step

**offline.** Each app said "Up to date." while apart. After they met, the phone had the desktop's 200 answers after 47 s and the desktop had the phone's after 50 s. Strengths and due dates were equal for the 12 skills with answers. All 128 rows of the two Skills pages were the same.

**concurrent.** 100 answers on each side at once. The two agreed 52 s after the last one. No conflict copy. Syncthing kept old versions in `.stversions`, which the apps do not read.

**kill-apps.** Each app was killed at least 0, 10, 25, 50, 100 and 200 ms after Check (the kill itself takes time), and twice after the verdict. On the phone one answer (10 ms) was not yet saved, and the entry was still there. The other 15 kills kept the answer.

**kill-syncthing.** Phone to desktop, the desktop's Syncthing was killed with `.syncthing.2026-12.jsonl.tmp` on disk. Desktop to phone, Syncthing-Fork was force-stopped with the same. Neither app took a line from the temporary file. After the restart all 4000 lines arrived and no temporary file was left. The counts include the two long months.

**reboot.** 5 checked answers before and after. The entry not yet checked was back. Syncthing-Fork had a process after the reboot, but its Syncthing did not answer within 60 s until the app was opened.

**folder-deleted.** Both apps said "The sync folder is not there. Your progress is safe on this device." with "Choose folder". Both Syncthings said "folder path missing". The folder was added again in both, as a new folder. Both apps then said "Up to date." within a minute, before it was chosen again. After choosing it, all 34 records were in the folder.

**reinstall.** The review said the folder already holds progress and listed 20 answers for each device. All 40 came back under a new device id, and a new answer reached the desktop.

**copy.** Original and copy each took a new device id. Every answer counted once on all three. One conflict copy was made. All three said "Up to date."

**clock.** Answers made a year ahead counted once. The desktop kept its own time. With the phone's clock right again, Start and Sync said "This device's clock looks wrong. Review dates may be off." The desktop did not. A new answer had the right time, and 4 skills were due because a clock had been fast.

**revoke.**

| What was taken away | What the app said |
| --- | --- |
| Phone: the grant, by clearing Android's storage provider | "Android withdrew access to the folder. Your progress is safe on this device." with "Allow again" |
| Desktop: all permissions on the folder | "This app may not open the sync folder. Your progress is safe on this device." with "Choose folder" |
| Desktop: write permission | "Could not write to the folder. Will try again." with "Details" |

Each went back to "Up to date." once the access returned.

**conflict.** Syncthing kept a conflict copy on both sides. Both apps held all 5 lines of the two versions, with 4 answers, and listed the third device.

## Timing of the shared folder on Android

The step puts 24 months from 4 devices (96 files) into the folder, then lists them and reads each one through the app's own folder commands, seven times. Figures are medians.

Before and after #627, one after the other in the same session (run D):

| Build | Each file | All 96 | Total, median (range) | Listing | Reading | Load |
| --- | --- | --- | --- | --- | --- | --- |
| Release, before | 150 kB | 14 MB | 2.03 s (1.72 to 2.91) | 62 ms | 1.97 s | 8 |
| Release, before | 600 kB | 58 MB | 1.83 s (1.77 to 1.95) | 41 ms | 1.80 s | 5 |
| Release, after | 150 kB | 14 MB | **0.62 s** (0.49 to 0.69) | 54 ms | 0.57 s | 6 |
| Release, after | 600 kB | 58 MB | **1.00 s** (0.97 to 1.39) | 43 ms | 0.96 s | 5 |

The builds of run B, on a busier host:

| Build | Each file | All 96 | Total, median (range) | Listing | Reading | Load |
| --- | --- | --- | --- | --- | --- | --- |
| Release APK | 150 kB | 14 MB | 2.30 s (2.10 to 2.36) | 55 ms | 2.24 s | 10 |
| Release APK | 600 kB | 58 MB | 2.81 s (2.36 to 2.99) | 59 ms | 2.76 s | 11 |
| Development APK | 150 kB | 14 MB | 3.88 s (3.63 to 4.38) | 82 ms | 3.83 s | 13 |
| Development APK | 600 kB | 58 MB | 6.93 s (6.50 to 7.17) | 67 ms | 6.88 s | 12 |

The release figures are the ones to judge. 600 kB is the decision record's month at 100 answers a day.

The folder API showed a file changed by another program in 60 to 96 ms, including the time to ask.

Each read used to look its path up again, with one folder query for each level, before it opened the file. Now the app opens the file by its path, which is what a document id is in Android's own storage provider. It asks the provider once. An id made from the path names whatever is at that path now, so a file that was replaced, moved or deleted after the listing is read as it is now or is missing. Another provider, or a file that does not open, goes the old way. Writes always do.

What is left at 150 kB is about 6 ms a file, and 10 ms at 600 kB, with the call through the web view and the transfer of the text in it. The two were not measured apart, since the limit is met.

A normal pass reads only files that changed. All files are read at the first pass after a start.

## What the app says, against the real Syncthing-Fork

These match what was seen:

- The folder type is named "Send & Receive".
- Taking an offered folder opens "Create Folder" with the label and id filled in and "Directory" empty, so `Documents/apcy-sync` can be picked.
- Android's picker refuses the top level of the storage and `Download` ("Can't use this folder").

These were wrong or missing in the set-up steps of the Sync page. #606 and #627 settled them:

1. "On the phone, accept it in the Syncthing app." Syncthing-Fork announces the offer in an Android notification (`Device "computer" wants to share folder "apcy-sync (apcy)"`, ACCEPT or IGNORE). Its Folders tab says "No folders found" meanwhile. The phone's own list, "accept it on the other side", has the same gap.
2. Neither list says to add each device in the other Syncthing first. Without that no folder can be shared.
3. Neither list says what Syncthing-Fork asks for on its first start: access to all files ("Storage Permission") and, on Android 17, the local network.

Whether Android refuses `Android/data` and `Android/obb` was not checked. BasicSync was not tried. The offer and the picker were looked at once, outside the proof script.

### Messages that differ from the decision record

Compared with the table in section 3.7 of `docs/decisions/0010-trainer.md`:

- Access withdrawn on the phone: the app says "Your progress is safe on this device." where the table ends "Your progress is safe."
- No permission on the desktop: the app says "This app may not open the sync folder. Your progress is safe on this device." with "Choose folder". The table has one row for no permission, with the Android words and "Allow again".
- Wrong clock: the words are the table's. The line on Start also has a "Look at it" button, where the table gives no action.

No step produced the messages for a gap, a newer version or an unsaved answer. For the last, the app's words also differ from the table's.

## Other things seen

- A copied desktop profile: both installations took a new id. The device list then shows the computer's name three times, two of them "No answers yet". The decision record allows this.
- While a Syncthing was dead, the Sync page said "Up to date." That is about the folder, and the page says it cannot see whether Syncthing runs.
- After the phone's clock was set right, the desktop shows the phone's last answers with a date a year ahead.
- The desktop accepted Syncthing's hidden `.stfolder` directory, typed into the chooser by accident, as a sync folder and said "Up to date".

#627 changed the first and the last: a device without answers is no longer listed beside one of the same name that has some, and Syncthing's own folders are refused.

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

Syncthing-Fork's **Autostart** (**Settings**, **Behaviour**) is off at first. With it on, its Syncthing was running about 70 seconds after a cold start of the emulator, with nobody opening the app. `adb reboot` had killed the emulator's process again, so it was a start and not a reboot.

## What was not run with real apps

- No physical phone. Only the emulator.
- The release AppImage was not run. The release APK was used for timing only: it does not let the test read its private log.
- Network discovery and relays. The nodes connect by a fixed local address.
- The desktop's clock was not moved.

## The reboot step and the emulator

In the first full run the emulator process died during `adb reboot`: a segmentation fault in its own graphics library (`libgfxstream_backend.so`) while it freed the guest's graphics contexts. It was not out of memory. The same step had passed once before on this emulator. The script then waited for a device that could not come back.

Now every wait on the phone has a limit. If the emulator process dies during the reboot, the script starts it again on the same disk, loading and saving no snapshot and wiping nothing. To the apps that is a power-off and a start, not a reboot, and the run says which of the two happened.

The `reboot` result above is from a plain `adb reboot`. The start-again path was tried once, by changing `adb reboot` to `adb emu kill` in a copy of the step (run C, load 27). It passed with the same checks.

## Checks added after these runs

The committed script checks more than runs A to C did. No result above rests on it yet.

- `kill-apps` compares each app's own answers again after the next start and Continue.
- "Nothing doubled" counts the stored lines. The old check compared merged records, which cannot show a double. In runs A to C each step's log had as many lines as records.
- `offline` reads "On this device" on both Sync pages, and needs rows on the Skills pages.
- On the desktop, the processes to kill are found before Check is pressed, not after the delay.

## Which run each result is from

| Run | When | Steps | Script |
| --- | --- | --- | --- |
| A | 2026-12-25 evening | `offline`, `concurrent`, `kill-apps`, `kill-syncthing` | Hung at `reboot` after the emulator crash and was stopped by hand. Its last container was removed by hand |
| B | 2026-12-26 night | `reboot` to `saf-time` | With the time limits and the start-again path, which run A did not have |
| C | 2026-12-26 night | `reboot` | As B, with the emulator killed instead of rebooted |
| D | 2026-12-26 morning | `saf-time`, `folder-deleted`, `conflict` | The private files are read as root, so that a release build can be tested too |

## How to repeat it

Needs `node`, `podman`, Syncthing 2.x, `sha256sum`, `flock`, `timeout`, the Android SDK, the desktop smoke kit and image that `tools/desktop-linux.sh` builds, `app/node_modules` (`pnpm install --frozen-lockfile`), and a running `apcy_` emulator that allows `adb root` (an image without Google Play).

```bash
ANDROID_SERIAL=emulator-5554 tools/trainer-sync-proof.sh BUILDS SYNCTHING_APK [STEP...]
```

`BUILDS` holds `app-x86_64-dev.apk` (`tools/android.sh dev`; a release build under that name works too), `Practice_Exam-dev-x86_64.AppImage` (`tools/desktop-linux.sh`) and, for the release timing, one signed `trainer-*-x86_64.apk` (the release build of `tools/android.sh`). Without a step name all steps run, in about 75 minutes. Each step starts from new installations and an empty folder, so any one can run alone. `APCY_SYNC_WORK` sets where the logs, screenshots and `report.json` go.

The run holds the emulator lock. At the end it removes the app, Syncthing-Fork and the folder from the emulator, stops its nodes and containers, sets the clock back and deletes its scratch directory. It does not use the user's own Syncthing or profile.

Every wait on the phone has a limit, and a step that meets one fails and says what did not answer.

### Stopping a run

Send the script INT, TERM or HUP (Ctrl-C in a terminal). It passes the signal on, the step ends at its next wait, which can take some minutes, and the run cleans up.

A run that was killed outright cleans up nothing. Then:

1. Stop its `node` process, and the `syncthing` processes whose `--home` is inside the run's folder.
2. `podman rm -f` the containers named `apcy-sync-…`.
3. On the emulator, uninstall `dev.apcyprep.practice` and `com.github.catfriend1.syncthingfork`, delete `/sdcard/Documents/apcy-sync`, and run `settings put global auto_time 1` (the `clock` step moves the clock).
4. Delete the `scratch` directory in the run's folder.

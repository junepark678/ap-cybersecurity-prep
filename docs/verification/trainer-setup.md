# The Trainer guide, walked from two files to two synced devices

On 2026-12-26 a test agent followed [`docs/trainer.md`](../trainer.md), as it stood at `ab31af918`, on
an Android emulator and in a clean Linux home, without reading the app's code first (#557, and parts of
#606 and #539). All answers were synthetic. The guide in this branch has the corrections listed below.

**Result:** the guide leads to two synced devices, and progress crossed in both directions. Its words
failed in two places: when the sync folder had been deleted on the phone, and when Syncthing-Fork
refused a folder without a label. A person who follows the guide with BasicSync also gets stuck.

## Environment

| Part | What was used |
| --- | --- |
| Phone | Android emulator, Android 17 without Google services, x86_64, 1080x2412, WebView 145.0.7632.218 |
| Computer | A podman container with Fedora 45, its own user, home, X server, window manager (Openbox) and session bus |
| Syncthing, computer | v2.2.0 from Fedora's packages, with Firefox 162.0.2 for its page |
| Syncthing, phone | Syncthing-Fork 2.2.0.2 (`5ee9ade8aff01e666a8629996804c428b647503792e670457929f16a8256fb6c`); then BasicSync 3.35 (`de69c7f89e1875a657cd0c3a9b368f90b053c04df5267b3802709f502597fce7`) |

| Build | SHA-256 |
| --- | --- |
| `Practice_Exam-release-x86_64.AppImage` | `352e5588517be8142b1376a643e34d007ccd12e49d3b6b5d425af071717910a7` |
| `trainer-0.1.0-29970177-x86_64.apk`, the current release | `b92fef4edc8f5963e2196896bd23f102a58ba2f4360d155ebc3a1dd3d13dc484` |
| `trainer-0.1.0-29969954-x86_64.apk`, the earlier release | `342afadf51483c07b017a83f6b8871f01cd9301f406f474ce2fb39aadf056b1b` |

### Where the walk left the guide's words

- **Addresses.** Global and local discovery, relays and port mapping were turned off on every test
  Syncthing, through its own API. Each ran with its defaults for up to a few minutes before that. The
  phone therefore got the computer's ID as text and a fixed address, not the QR code. The computer's
  page was at `http://127.0.0.1:8384`, as the guide says, inside the container.
- **Copying the APK.** `adb push` put the files into `Download`, not a USB copy.
- **BasicSync.** The computer's half of that connection was set through Syncthing's API.
- **Time zone.** The container's zone was changed from UTC during the first set, so some pictures show
  another hour, and the computer's log has a second `device` record from that.

## Steps

Pictures are in the working folder of the walk and are not in the repository. `d` is the computer, `p`
the phone, `b` the phone with BasicSync.

| Step | What the guide says | What happened | Result | Pictures |
| --- | --- | --- | --- | --- |
| 1. AppImage | Allow it to run, open it, **Open the Trainer**. For a FUSE message, install `fuse3` or use `--appimage-extract-and-run`. | As written. Without `fuse3` the file says so in the terminal; both remedies work. | Pass | d01, d02 |
| 1. APK | Files app, follow a button to settings, allow, **Install**. | This files app never led to the settings. It warned about unknown apps with **Continue**, then **Install**. | Differs, guide corrected | p01, p02, p03, p04, p91 |
| 1. First page and set, computer | Programs, exam date, **Start 5 minutes**, **Check**, **I don’t know**, **Next**, **Finish**, **Leave**, **Continue**. | All names match. | Pass | d02 to d08 |
| 1. First page and set, phone | Do not answer yet if the other device is in use; share first. | Followed. After sharing, a set of 30 questions to its end; all names match. | Pass | p05, p35 to p38 |
| 2. Two Syncthings | Install, allow what it asks for, **Actions**, **Show ID**, add the device, accept on the computer. | Works. It also asks for location, which can be refused. | Pass, guide made clearer | d09 to d13, p06 to p13 |
| 2. Share the folder | Path, **Sharing**, **Advanced**, accept on the phone, `Documents/apcy-sync`. | The guide gave no label, and Syncthing-Fork then refuses with “The folder label must not be empty”, a message that is gone after a moment. | Fail, guide corrected | d14 to d18, p14 to p23 |
| 2. Battery | Set **Unrestricted**. | It already was, from the app's own question at first start. | Pass | p24, p25 |
| 2. Folder, computer | **Choose folder**, **Choose the sync folder**, **Choose**, **Up to date.** | As written. | Pass | d20 to d22 |
| 2. Folder, new phone | **I already use Trainer on another device**, choose, **Use this folder**, back on **Start** with a line. | As written: “This device now has your progress from living-room-pc.” | Pass | p26 to p33 |
| 2. Folder, new phone, nothing there | **Nothing has arrived yet**, then it shows up by itself. | As written, 55 seconds after files were put into the folder by hand. | Pass | p85, p86, p88 |
| 2. Folder, used phone | **Settings**, **Sync**, then **Up to date.** | As written, on the earlier release. Both sets of answers were kept. | Pass | p75, p76 |
| 3. Phone to computer | Within a few minutes. | Not there after 36 seconds, there within 2 minutes. | Pass | d23, d24 |
| 3. Computer to phone | The same. | 26 seconds. | Pass | p39 |
| 4. Pack | Copy the example, `packs`, **Loaded**, **Still arriving**, **Extra question**. | A file that lacked a comma was under **Still arriving**; the corrected one loaded, on the phone after 83 seconds. Questions came up marked on both. | Pass | d25 to d27, p40, p41 |
| 5. Update | Open the new APK, **Update**. | **Continue** comes first. 155 answers, both exam dates, the star, the open set, folder access and the device's name stayed. | Pass, guide made clearer | p73 to p82 |
| 5. Version and log | The end of **Settings** shows the version. | `0.1.0-29970177 (ab31af9)`. One new `device` record after the update, none after the next start. | Pass | p83 |
| 6. Airplane mode, phone | Works without a network. | A set was finished and a sheet read with no network interface up. Licences opened: `serde`, `kotlin-stdlib`, Roboto, the Rust standard library and `jackson-core`, which ends with the MIT text of FastDoubleParser. | Pass | p42 to p51 |
| 6. Licences, computer | | The page opens the Rust standard library and points to `usr/share/doc`. `THIRD-PARTY-LICENSES.txt` starts with “Third-party software in this program.” and names the Rust standard library. | Pass | d29, d30 |
| 7. Troubles | See the next table. | | | |
| 8. Remove everything | Six steps. | Nothing the guide names was left on either device. The extracted folder in `/tmp` does stay behind after closing, as the guide says. | Pass | d36 to d38, p89, p90 |

### Troubles that were provoked

| What was done | What the Trainer said | Does the guide's remedy work? | Pictures |
| --- | --- | --- | --- |
| No folder chosen | Progress stays on this device. | Yes. | d20, p26 |
| Syncthing stopped on the phone | Up to date, with the old time of the last answer. | Yes. The guide warns of this. Opening Syncthing-Fork brought the answer. | p62, p63 |
| Access withdrawn in Android's settings | Android withdrew access to the folder. Your progress is safe on this device. | Yes. | p53, p54, p56, p57, p60 |
| One folder too high, with progress in the right one | The sync folder is inside this one. Choose `apcy-sync` instead. | Yes. | p58 |
| One folder too high, before any progress has arrived | Up to date. Below: No other device has written here yet… | Yes, if the person reads the second line. `v1` and `reports` stay behind in `Documents`. | p92, p95 |
| `v1` chosen | This folder is inside the sync folder… | Yes. | p59 |
| Folder deleted on the computer | The sync folder is not there. It took between 35 seconds and about a minute to appear. | Only after Syncthing was restarted. Corrected. | d31, d32, d33, d34 |
| Folder deleted on the phone | Android withdrew access to the folder. | **No.** Corrected. | p64 to p71 |

## What differs, by what it costs a person

1. **A folder deleted on the phone is reported as withdrawn access** (p65). The remedy for that row led
   to a new `apcy-sync`, and the Trainer then said **Up to date** (p68). Syncthing-Fork had stopped with
   “folder marker missing”, so nothing moved in either direction and only Syncthing showed it (p66).
   The guide's row now sends the reader to the row for a deleted folder. The app could tell the two
   apart, or name both causes.
2. **Syncthing does not offer a removed folder again by itself.** After “remove the folder and accept it
   again when the other device offers it”, no offer came in 90 seconds, on the phone (p70) or the
   computer (d33). After a restart of Syncthing on that device it came within 20 seconds (p71, d34). The
   guide now says so.
3. **BasicSync does not ask for access to files at first.** The request appears on its first page only
   once a folder has been added (b13). Until then it is paused, while its web page shows a green tick
   beside the folder (b12). Its own screens for devices and folders are behind **Open web UI** (b01).
   With access allowed, files went both ways, including the Trainer's own. The guide now says both.
4. **Syncthing-Fork refuses a folder without a label** (p22), and the guide gave none. It does now.
5. **Installing.** The step through Android's settings does not always appear, and the warning with
   **Continue** was not in the guide (p02, p78). Corrected.
6. **Two APK files look the same** in the files app, which cuts their names to `trainer-0.1.0-299…`
   (p72). The guide now says to delete the old one after an update.
7. **File versioning is on by default in Syncthing-Fork** (p17), while the guide spoke of a person who
   turned it on. Corrected.
8. **A message stays too long.** Once “Choose an answer first.” has appeared, **I don’t know** leaves
   it standing beside the marked question (d08-stale-choose-first).
9. **A question of a deleted pack stays in an open set.** **Continue** still showed it after the pack
   had gone from the list (d28).
10. **The desktop's own list of recent files** (`~/.local/share/recently-used.xbel`) keeps the path of
    the sync folder after everything is removed. It holds no answers, and the guide does not name it.

### Would need a change in the app

Items 1, 8 and 9. Nothing in the app was changed here.

## Not tried

- A real phone, the arm64 APK, a USB copy, and scanning the QR code with a camera.
- Files apps that Android sends to the “install unknown apps” setting. The one on the emulator is
  already allowed.
- Opening an APK from the **Downloads** entry after `adb push`. Some of these taps did nothing (p93),
  because Android took the shell for the source of the file. The same file opened through `Download` on
  the phone's storage. Whether a USB copy can meet this is not known.
- Updating the AppImage: there is only one release of it here.
- `systemctl --user enable --now syncthing`, the file properties of a desktop's files app, and
  discovery over a network.
- The ten minutes of **Still arriving**, the 12 hours of **Continue**, **Placement**, a focus session
  from start to end, **Reset progress**, and the rows about a full disk or failed saving.

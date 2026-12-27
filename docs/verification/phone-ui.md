# Acceptance of the native phone app (#713)

The phone app with native pages (#706 to #712), on the signed release for x86_64, on the emulator (API 37). Synthetic learners only. **Open: the runs on the signed builds.**

## Builds

| Build | Commit, version code | SHA-256 | Bytes |
| --- | --- | --- | --- |
| New release APK, x86_64 | open | open | open |
| Release before, x86_64 (what the phone has today) | `6f029caab`, 29971768 | `c386f6e0d7bfd679b88b04bc4d2e791a0090a112236dffd2235b46036f7bca26` | 11,787,582 |
| New release AppImage | open | open | open |
| Content of both | `65d0057d41a871e7`: 128 packs | | |

## Results

| What | Result | Seen |
| --- | --- | --- |
| Update over 29971768, Next up on | open | |
| The same, with sets of 10 minutes | open | |
| Two days on phone and desktop through a plain folder | open | |
| No network | open | |
| Permissions and receivers | open | |
| Closed at a question and at Practice, and opened again | open | |
| Cold start, 5 of each | open | |
| Size of the APK | open | |
| Every page looked at, in light and dark | open | |

### Before the release

On development builds of `te-train-15` (`5d7abc877`, and `3cba60cc6` for the second row) with the same bank, not repeated on the release:

| What | Result |
| --- | --- |
| Killed 20 times as the verdict appears, 20 times 0 to 95 ms after the finger is up from Check | No answer or entry lost |
| Closed at each kind of page, 24 of them, and opened again | The same page with the same words, nothing lost |
| Keyboard upright and on its side, Back by the gesture through every kind of page, turning, half a screen, text at 200%, reading order, the folder picker | As it should be |
| Two weeks by the calendar, 60 answers a device, three days apart on each side | 175 equal lines, 128 equal skills |
| 400 answers apart and then together, both answering at once, both killed at the moment of an answer | Equal records, no conflict copy |
| The bars and the camera; the screen staying on; the first run once only | Open: the first run comes back when minutes are chosen before the first answer; the screen is not kept on at a question; on its side, the search field of Skills lies under the camera |
| Every page looked at in light and dark | Open: Flagged questions names some questions by their id |

## What was asked for, and what answers it

The words are the learner's own, about the app before this one. "Words" counts what stands on the screen at first sight, with the same record of a year in both apps.

| Asked for | What answers it | Picture |
| --- | --- | --- |
| "the start button shouldn't be fixed" | Start stands in the page under the name of the next skill and scrolls away with it. | [Practice](phone-ui/practice.webp) |
| "too many fixed buttons" | Only the bar at the top and the three tabs stay where they are. A question has no fixed button: Check appears inside the chosen answer, Next at the end of the explanation, and the rest is in the menu. | [A question](phone-ui/answer.webp), [its menu](phone-ui/menu.webp) |
| "everything is either too big or too small", "buttons are too big" | Text, buttons, lists and bars have the sizes of Material 3, and follow the system's font size up to 200%. | [Practice](phone-ui/practice.webp), [Settings](phone-ui/settings.webp) |
| "scrolling feels unnatural" | Native pages scroll as Android's own lists. A question scrolls as the page itself, so the fling, the stretch at the end and the scrollbar are the system's. | None: to be felt on the phone |
| "native integration is totally nonexistent" | Pages, menus and dialogs are Android's. The colors follow the wallpaper and the dark theme, Back shows the page before while the finger moves, answers can be felt, and there are a widget, shortcuts on the icon and a daily reminder. | [Back](phone-ui/back.webp), [dark](phone-ui/dark.webp) |
| "too much explanation text", "too much text all in all" | Words at first sight, old and new: Skills 64 and 43, Progress 102 and 63, Settings 45 and 39, counted from pictures. | [Progress](phone-ui/progress.webp) |
| "onboarding doesn't exist" | Three steps on a first start: what for, when, and where to begin, which can be a set that finds the level or the folder of the computer. The first question comes right after. An update does not show it. | [First run](phone-ui/first-run.webp) |
| Easy to sit down and solve | With Next up on, the app opens at the question. A tap chooses, a second tap checks, a swipe goes on. | [A question](phone-ui/question.webp), [right](phone-ui/right.webp) |
| Next up on the go, "I think it could be a toggle" | Next up is the first of the lengths on Practice, beside 5, 10 and 20 minutes. It stays as it was left, also over the update. | [Practice](phone-ui/practice.webp) |
| Selecting skills on a grid | A long press on a tile begins it, further taps add, and Practice in the bar starts with them. | [Selecting](phone-ui/selecting.webp) |
| Concrete analytics | Right on the first try by week, weakest skills, time for a question against the exam's pace, repeated mistakes, days practiced. | [Progress](phone-ui/progress.webp) |

## How it was run

All of them drive the app that is given to them by touch, and delete its progress on the emulator. The document of a question is looked at through the web view's debugging port, which an emulator of the kind userdebug opens for release builds too, so the signed release itself is tested. `BANK` is the compiled bank of the release; `year.mjs` makes the record of a year from it, 4,043 lines with 3,344 answers in 314 sets, 1.1 MB.

```sh
cd app; export ANDROID_SERIAL=emulator-5556
node e2e-android/update.mjs OLD.apk NEW.apk BANK OUT               # Next up on, then sets of minutes; 6 minutes
node e2e-android/kills.mjs NEW.apk BANK OUT Practice 'a question'  # 1 minute
node e2e-android/no-network.mjs NEW.apk BANK OUT                   # 2 minutes
node e2e-android/cold-start.mjs OLD.apk NEW.apk BANK OUT 1 5       # 1 minute
node e2e-android/walk.mjs BANK OUT                                 # every page of the installed app, light and dark; 15 minutes
cd ..; tools/trainer-sync-proof.sh --release --kit KIT NEW.apk NEW.AppImage BANK two-days   # 7 minutes
```

- **The update** makes the record with the old release: a year of answers, a question left open with an answer chosen, and a folder in use. It then installs the new release over it, compares every line byte for byte, records the first start as a film to see whether a first run flashes by, and looks whether files of another device are read without the folder being asked for again.
- **Two days**: 40 answers on each device, Next up and timed sets, right, wrong and "I don't know", with the clocks of both moved on by a day. No file goes between them on the first day. On the second the desktop is started again, both practice three chosen skills, and the files cross. Then every line, every strength and the numbers on both screens are held against each other. No Syncthing carries the files: a plain folder on each side, and the script copies whole files that changed, as Syncthing would. `two-weeks` is the long form, that of [trainer-release.md](trainer-release.md).
- **Closed and opened**: first as the system does, out of sight; the app must come back at the same page with the same words. Then killed in front; it must open without losing a line.
- **Cold start**: a force-stop before each start, "Fully drawn" from Android's log, with the record of a year in both.

## Limits

- An emulator, not a phone. Scrolling, haptics and the widget on the home screen are for the learner's own phone.
- Syncthing itself was not run again; how both apps read and write the folder is what the two days test. The steps that need Syncthing are in [trainer-sync.md](trainer-sync.md).

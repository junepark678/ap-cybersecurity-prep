# Acceptance of the phone app

## Page changes and icon, 29974741 (#724, #725)

Phone build **29974741** came from `b6fba8b7e`. The desktop app came from `eb565015e`. I used synthetic learners on an Android 17 emulator with gesture navigation. Both new APKs matched their checksums and kept the signing certificate and permissions of 29974210. I ran the signed x86_64 build. I did not run the arm64 build.

The extra question at the end of quick checks is gone. One limit is known and accepted for delivery: when Android closes the app less than about a second after it was left, it can forget that a sheet was open. No answer is lost.

With Next up on, I practised one Math skill, selected an answer, opened Read about it and went Home. I revoked the notification permission to make Android close the app, then reopened it from Recents. With a short pause on Home, three of six attempts opened the question directly. In the recording, the Recents preview still showed the sheet. The selected answer survived. Back took me to Practice, so I would have to reopen the sheet to go on reading. In all four attempts with a longer pause, the sheet came back and Back showed the question with its choice. I saw both outcomes on the same question. The short test waited 0.6 seconds after the Home command before revoking permission. Host load was 6.57 in the recorded failure. The longer tests waited 4 to 10 seconds at loads of 4.54 to 8.31. I did not establish whether Android had saved the page before it closed the app.

I installed the update over 29974210 twice. I left a number entered on the first run and an option selected on the second. Both updates kept the learner’s record, the open question, the answer, two scratch lines and two calculator rows. I added a line and a calculator row after the second update. The widget and the pinned Next up shortcut placed before each update still opened the question.

With Next up on, I recorded the end of the quick checks on three Calculus sheets. I went through each recording frame by frame. The last question kept its text and title as Result slid in. No third question or unrelated menu appeared. I saw the same behavior at the end of practice on one skill, after Again and when I tapped Finish after the last question of a focus session. I also pressed Back immediately after Done in quick checks and in practice on one skill. Both kept the outgoing title. I went Home as Result opened. Start on the widget opened a question.

After twelve questions in Find my level, Done opened Your level. With Next up off, I finished one five-minute set with time left after all 40 questions on the selected skill. In another set the clock reached zero. The question stayed open until I checked my answer and tapped Done. All three recordings kept the outgoing question and title until the next page covered them. I also left each kind of set after one answer by the Back gesture and by the arrow. Both worked on quick checks, practice on one skill, a focus session, a set opened by Again, Find my level and a five-minute set.

I moved the emulator date forward one day at a time while the app was in the background. I tried leaving a question untouched, choosing an option and checking an answer. Each time Next up let me answer and move on. The chosen answer kept its text but moved to a different letter. In practice on one skill the first two returns took me back to the skill page. The third showed the result of the one answer. Start worked from Practice in all three cases. With Next up off, I left a sheet open over a question for a day. Back from the sheet went straight to the skill page. I restored automatic date and time.

I went through ten Next up questions with short readings in between. A double tap on Next advanced once. A pull across the page advanced to the next question. The chosen answer survived a turn, a change to dark theme and a quick return from Home. I revoked the notification permission in the background to have Android close the app. Recents restored the choice. When I repeated this on a sheet over a Next up question, Recents restored the sheet and Back showed my selection.

I recorded nine openings from Reading and Math shortcuts, including two consecutive openings of each. The title and question belonged to the requested program each time. In three dark cold starts I saw no white frame. The time from the first Back arrow on plain ground to the question was 350 to 552 ms at host load 6.72 to 7.31.

I changed between Practice, Skills and Progress in all six directions. The bottom bar stayed in place and no question showed through. Five times I swiped Back and immediately tapped where Check had been. The answer count stayed at 200.

### Earlier checks

On **29974608** (`480f9a892`), two sets of quick checks briefly showed another question as Result opened. That build had the full set of 40 recorded openings from shortcuts and the widget, five cancelled Back gestures followed by the arrow, ten dark and three light cold starts and five fresh installs each of that build and 29974210. At host load 5.8 to 7.9, median first display was 182 ms on 29974210 and 197 ms on 29974608. Median time to fully drawn on first run was 783 ms and 803 ms respectively. The longest wait with only the Back arrow in the 40 openings was 410 ms at host load 7.35. Cold starts showed the arrow alone for 648 to 978 ms in dark and 799 to 976 ms in light at host loads of 5.8 to 8.8.

On **29974515** (`eb565015e`), the Reading shortcut briefly showed the previous answer and one of two dark starts flashed white. Only that build had the full review of Settings, rapid tab taps in both themes, a tab tap after a cancelled swipe, the daily reminder and the icon under round and square masks, in the app list, in Recents and on the splash screen. That launcher offered no wallpaper-themed icons.

## Calculator and scratch paper, 29974210 (#718, #721)

Phone build 29974210 came from `7cea8cfea`. It keeps the entire result, including the power of ten and angle unit, in view at 100%, 115%, 130% and 200% text. The desktop at the time was `1b40e4145`. The [calculator acceptance](calculator.md) lists the signed files, the checks on the results and the cold starts.

On the Android 17 emulator I installed the signed x86_64 build over 29973372 and then tested a separate update from 29974114. Both kept all 4,046 lines of the learner's record, the open question and the typed answer. The update from 29974114 also kept two lines on the paper and two calculator rows. I worked a SAT Math question and a Calculus BC question with both tools on 29974210. Both final answers were judged right.

The following checks were on 29974114. The number field stayed clear on rotation, all 20 slow dot-first division signs were read correctly, and the flick hints stayed clear of the keys at 200%. An update from 29973372 kept the selected choice but lost a strike that the old app held only in memory. The folder worked in both directions, the pinned widget updated and opened a question, and all four shortcuts remained registered. That build exchanged records with both desktop releases.

## Native pages, 29973372 (#713)

The rest of this page records the earlier acceptance of the native pages (#706 to #712). It used synthetic learners on the API 37 emulator. The update and the widget were tested on 29973372. The other results are from 29973296, the build before the two fixes below. References to the current and previous releases in that account are relative to 29973372.

## Builds

| Build | Commit, version code | SHA-256 | Bytes |
| --- | --- | --- | --- |
| Delivered 29973372 APK, arm64 (for the phone) | `1f576958f`, 29973372 | `71dd6cbcaba6d9e8c80a473427d1083cd79da963a42770a39341c1211fc30cd1` | 12,870,550 |
| Delivered 29973372 APK, x86_64 (tested) | the same | `0553957efbdf4fb55c4541a5905fc1fb9cdcec638ba2bfe144dcdf3b49b714df` | 13,484,944 |
| The build before it, x86_64 (tested, not handed out) | `90252c12c`, 29973296 | `66b46c51943adc2dca4ccfa80eee37f28baa8f6d6c8b44d2076c4075623774b1` | 13,484,944 |
| Release before, x86_64 | `6f029caab`, 29971768 | `c386f6e0d7bfd679b88b04bc4d2e791a0090a112236dffd2235b46036f7bca26` | 11,787,582 |
| Release before 29973372, arm64 | the same | `711c786e7e00d6b07a3a0c165d9d9a87486e7f36aee5b50c48bee54575547123` | 11,173,185 |
| Desktop AppImage used with 29973372 | `6f029caab` | `daa9ed465b9511ec3a880ba771c1df9cc8a85b3bd5cd1c24829dfcffd38076bf` | 91,609,592 |
| Content of all | `65d0057d41a871e7`: 128 packs | | |

All these APKs are signed with the same certificate, which the update needs.

## Results

On 29973372:

| What | Result | Seen |
| --- | --- | --- |
| Update over 29971768, Next up on | Pass | 4,047 lines with 3,346 answers in 17 files, all there byte for byte. The open question came back with its chosen answer, Next up was still on, the folder was read without being asked for, and Sync said "Up to date". It opens at Practice, with no first run, and at the question from the second start on. |
| The same, with sets of 10 minutes | Pass | The same numbers; 10 minutes still chosen, and Continue goes on with the open set. |
| The film of the first start, both ways | Pass, but see below | "No questions for your programs" is not in it any more. |
| Shortcuts on the icon, over the update | Pass | None before the app is opened once. After the first start Next up, Reading, Math and Skills, and the same after the first answer. |
| The widget after Start of the reminder, the app left at an answered question | Pass | Twice in each of its forms, the card, the wide row and the narrow row: Start is there. |
| The widget with every program off, and one on again | Pass | In each form: "Nothing to ask" with no Start, and Start again with the first program that is on. |

On 29973296, not repeated:

| What | Result | Seen |
| --- | --- | --- |
| The widget over the update | Pass | Before the app is opened once it says "Trainer" with Start. After the first start it names the next skill and what is due, and it changes with the first answer. |
| Two days on the phone build under test and the 6f029caab desktop release, through a plain folder | Pass | 95 equal lines, 80 answers (40 on each), 128 equal skills, "80 answers" and "Up to date" on both Sync pages. The older desktop refused nothing. |
| No network | Pass | No socket in 42 looks while it was used, none among 8,467 traced calls, and no permission for the network. |
| Permissions and receivers | Pass | Asked for: notifications, and to hear that the phone has started, both for the reminder. Receivers: the widget, the reminder, and one of AndroidX that only the system's shell may call. |
| Closed at a question with one choice struck and one chosen, and at Practice, and opened again | Pass | The same page and the chosen answer. The strike is not kept, as decided in #714. |
| Cold start, 5 of each, the year's record, load 11 to 12 | | First frame: 191 ms before (178 to 203), 382 ms now (318 to 426). The page is there: 1,130 ms before (1,091 to 1,192), 1,019 ms now (967 to 1,089). |
| Size of the APK for the phone | | 1.7 MB more: 12.9 MB, from 11.2 MB. |
| The reminder | Pass | Off until it is asked for. It came at 7:00 PM with the next skill, what is due and Start, and Start opened the question. |
| Every page looked at, in light and dark | Pass | Icons, fonts, the folder picker, the widget and the haptics work in the minified build. No crash and no error of the app in the log. |

### Mended after 29973296

- **The widget could lose its Start button** when the app was left at an answered question and opened with Start of the reminder. The engine says for about a tenth of a second that there is no next skill, and nothing showed the button again.
- **"No questions for your programs" flashed by** for half a second at the first start after the update.

### Left in this release

- With Next up on, the open question shows faintly behind the status bar for about a third of a second at the first start after the update, before Practice appears. Once only; it was so in 29973296 too. Nothing is lost by it.

### Before the release

On development builds of `te-train-15` (`5d7abc877`, and `3cba60cc6` for the second row) with the same bank, not repeated on the releases:

| What | Result |
| --- | --- |
| Killed 20 times as the verdict appears, 20 times 0 to 95 ms after the finger is up from Check | No answer or entry lost |
| Closed at each kind of page, 24 of them, and opened again | The same page with the same words, nothing lost |
| Keyboard upright and on its side, Back by the gesture through every kind of page, turning, half a screen, text at 200%, reading order, the folder picker | As it should be |
| Two weeks by the calendar, 60 answers a device, three days apart on each side | 175 equal lines, 128 equal skills |
| 400 answers apart and then together, both answering at once, both killed at the moment of an answer | Equal records, no conflict copy |

The faults found there are mended, and were looked at again on 29973296: the first run does not come back, the screen stays on at a question and not at Practice, the search field of Skills keeps clear of the camera, and Flagged questions names the skills.

## What was asked for, and what answers it

The words are the learner's own, about the app before this one. "Words" counts what stands on the screen at first sight, with the same record of a year in both apps.

| Asked for | What answers it |
| --- | --- |
| "the start button shouldn't be fixed" | Start stands in the page under the name of the next skill and scrolls away with it. |
| "too many fixed buttons" | Only the bar at the top and the three tabs stay where they are. A question has no fixed button: Check appears inside the chosen answer, Next at the end of the explanation, and the rest is in the menu. |
| "everything is either too big or too small", "buttons are too big" | Text, buttons, lists and bars have the sizes of Material 3, and follow the system's font size up to 200%. |
| "scrolling feels unnatural" | Native pages scroll as Android's own lists. A question scrolls as the page itself, so the fling, the stretch at the end and the scrollbar are the system's. |
| "native integration is totally nonexistent" | Pages, menus and dialogs are Android's. The colors follow the wallpaper and the dark theme, Back shows the page before while the finger moves, answers can be felt, and there are a widget, shortcuts on the icon and a daily reminder. |
| "too much explanation text", "too much text all in all" | Words at first sight, old and new: Skills 64 and 43, Progress 102 and 63, Settings 45 and 39, counted from pictures. |
| "onboarding doesn't exist" | Three steps on a first start: what for, when, and where to begin, which can be a set that finds the level or the folder of the computer. The first question comes right after. An update does not show it. |
| Easy to sit down and solve | With Next up on, the app opens at the question. A tap chooses, a second tap checks, a swipe goes on. |
| Next up on the go, "I think it could be a toggle" | Next up is the first of the lengths on Practice, beside 5, 10 and 20 minutes. It stays as it was left, also over the update. |
| Selecting skills on a grid | A long press on a tile begins it, further taps add, and Practice in the bar starts with them. |
| Concrete analytics | Right on the first try by week, weakest skills, time for a question against the exam's pace, repeated mistakes, days practiced. |

## How it was run

All of them drive the app that is given to them by touch, and delete its progress on the emulator. The document of a question is looked at through the web view's debugging port, which an emulator of the kind userdebug opens for release builds too, so the signed release itself is tested. `BANK` is the compiled bank of the release; `year.mjs` makes the record of a year from it, about 4,040 lines with 3,340 answers in 314 sets, 1.1 MB.

```sh
cd app; export ANDROID_SERIAL=emulator-5556
node e2e-android/update.mjs OLD.apk NEW.apk BANK OUT               # Next up on, then sets of minutes; 6 minutes
node e2e-android/kills.mjs NEW.apk BANK OUT Practice 'a question, one choice struck and one chosen'   # 1 minute
node e2e-android/no-network.mjs NEW.apk BANK OUT                   # 2 minutes
node e2e-android/cold-start.mjs OLD.apk NEW.apk BANK OUT 1 5       # 1 minute
node e2e-android/walk.mjs BANK OUT                                 # every page of the installed app, light and dark; 15 minutes
cd ..; tools/trainer-sync-proof.sh --release --kit KIT NEW.apk TODAY.AppImage BANK two-days   # 7 minutes
```

- **The update** makes the record with the old release: a year of answers, a question left open with an answer chosen, and a folder in use. It then installs the new release over it, compares every line byte for byte, records the first start as a film to see whether a first run flashes by, and looks whether files of another device are read without the folder being asked for again.
- **Two days**: 40 answers on each device, Next up and timed sets, right, wrong and "I don't know", with the clocks of both moved on by a day. No file goes between them on the first day. On the second the desktop is started again, both practice three chosen skills, and the files cross. Then every line, every strength and the numbers on both screens are held against each other. No Syncthing carries the files: a plain folder on each side, and the script copies whole files that changed, as Syncthing would. `two-weeks` is the long form, that of [trainer-release.md](trainer-release.md).
- **Closed and opened**: first as the system does, out of sight; the app must come back at the same page with the same words. Then killed in front; it must open without losing a line.
- **Cold start**: a force-stop before each start, "Fully drawn" from Android's log, with the record of a year in both.

## Limits

- An emulator, not a phone: how scrolling and haptics feel, and how another launcher shows the widget, is for the learner's own phone. The reminder was made to come by moving the clock of the emulator on, and the two rows of the widget were had by enlarging the display (480 dpi with text at 130%, and 540 dpi), since one cell of this launcher has room for the card.
- The tests ran on the APK for x86_64. The one for the phone is built from the same commit and was not run.
- Syncthing itself was not run again; how both apps read and write the folder is what the two days test. The steps that need Syncthing are in [trainer-sync.md](trainer-sync.md).

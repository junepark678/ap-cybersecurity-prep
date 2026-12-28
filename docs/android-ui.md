# The phone's native screens

The phone app has native screens, in Jetpack Compose and Material 3 (#706). The
Trainer itself still runs in Tauri's web view, where it has no screens of its
own any more: it tells the native side what to show, does what it is asked, and
draws one thing, the **document** of a page, which is the text of a question or
of a sheet. Desktop and browser are as they were.

State of the seams: **the bridge, the window and the file layout stand and are
pushed.** Practice, Question, the Result of a set, the first run, the page of
the level, Progress, and Settings with the pages under it are real, and so are
Skills, a skill's page, its sheet and the focus session (#708, below).

## Where things are

| What | Where |
| --- | --- |
| The contract, engine side | `app/src/shell/phone/contract.ts` |
| The contract, phone side | `shell/Contract.kt` |
| What each page is told (pure functions) | `app/src/shell/phone/parts.ts`, `summary.ts` |
| What Progress is told: the desktop page's numbers, and the search for repeated mistakes | `app/src/shell/phone/progress.ts` |
| The little TeX in the name of a mistake, as plain text | `app/src/shell/phone/plain.ts` |
| The engine under the screens | `app/src/shell/phone/host.tsx` |
| What the first run and the level are told | `app/src/shell/phone/first-run.ts` |
| The document of a question, and its stylesheet | `app/src/shell/phone/Question.tsx`, `phone.css` |
| The document of a sheet and of a focus session | `app/src/shell/phone/Sheet.tsx` |
| What the pages of skills ask of the engine | `app/src/shell/phone/skills.ts` |
| Fixtures both sides read | `app/src/shell/phone/fixtures/` |
| The window, the web view, navigation | `shell/Shell.kt`, `shell/Nav.kt`, `shell/Bridge.kt` |
| The last `practice` part, kept for a start with no engine | `shell/Last.kt` |
| What is compiled at install: our own package (the libraries bring their own rules) | `app/src/main/baseline-prof.txt`, beside the manifest |
| Theme, icons, list row, section title, strength mark, page frames | `ui/` |
| The widget, the launcher shortcuts, the reminder | `outside/`, and `app/src/shell/phone/outside.ts` |
| One page each | `practice/`, `question/`, `summary/`, `skills/`, `skill/`, `progress/`, `settings/`, `onboarding/` |

Kotlin paths are under
`app/src-tauri/gen/android/app/src/main/java/dev/apcyprep/practice/`. A new
Kotlin file in a package folder there needs no listing anywhere. A new resource
file must be added to `PROJECT_FILES` in `app/scripts/check-android-config.mjs`.

## How a page gets its data

The engine sends a **snapshot**, cut in parts: `practice`, `question`, `summary`,
`skills`, `skill`, `progress`, `settings`, `onboarding`, `level`, `document`. A message holds only
the parts that changed. A part that is left out stays, and `null` takes it away.

A page reads its part from `shell.parts`, which is Compose state:

```kotlin
@Composable
fun SkillsPage(shell: Shell) {
  val part = shell.parts.skills
  TabPage(shell, Place.Skills, stringResource(R.string.skills)) { padding ->
    if (part == null) return@TabPage   // not told yet: draw the frame alone
    // ... draw `part`
  }
}
```

Rules that follow from how the parts are sent:

- `practice`, `question` and `onboarding` are always current. `onboarding` is
  there exactly while the learner has not begun.
- `skills`, `skill`, `progress` and `settings` are made only while their page
  is where the learner is (`skills` also under a `skill` page), and `level` at the end of finding the level. On the way back
  to such a page you see the last one for a moment, then the new one.
- `skill` is the part of the skill that was open last. Compare `part.id` with
  the `Place.Skill(id)` you draw before you show it.
- `summary` is there from the end of a set with a length in minutes, of a set
  on one skill or of a focus session, until the next set begins. Next up has no end, and so has none. The set that finds the
  level has `level` and its own page (#707). Each of its skills has the number
  of `answers` and how many were `right`; a tap on the row opens the skill.
  The row of a set's one skill has no count: it is the count of the set, which
  stands above it.
- `practice.choice` says what is practised while that is not everything: one
  program, or a number of skills. `practise` with nothing chosen ends it.
- Names of programs and skills come in the parts. The phone holds no list of
  them and decides nothing about strength, due dates or numbers.
- Programs come in one order in every part: Reading and Writing, Math,
  Calculus BC, Cybersecurity (`programsHere` in `parts.ts`). Draw them as they
  come.

To change what a page is told: edit its interface in `contract.ts`, its
function in `parts.ts`, its class in `Contract.kt`, then run the vitest with
`UPDATE_FIXTURES=1` (below). The two tests fail until both sides agree. A new
optional field needs no new `CONTRACT_VERSION`; a field that changes its meaning
or goes away does.

## How a page sends an intent

```kotlin
shell.send(Intent.Practise(program = null, skills = listOf(id)))
```

`Intent` in `Contract.kt` lists them: `at`, `look`, `length`, `start`, `start-in`,
`retry`, `practise`, `drill`, `focus`, `clock`, `pass`, `strikeout`, `flag`, `program`,
`exam`, `placement`, `begin`, and those of Settings (below), of which `star` is also a
skill's page's. The shell sends `at`
and `look` itself. With `at` it says whether the question page lies under the
place (`over`, from the stack in `Navigator`): a sheet that is read over a
question belongs to that question, also after the system had closed the app
there. The engine reads an intent in `readIntent` (`contract.ts`),
which turns away anything it does not know, and acts on it in `act`
(`host.tsx`). An intent sent before the engine is up waits for it.

The engine answers with a new part, never with a return value. What happens
once and is no state comes as a **signal**: `haptic`, `drawn`, `leave` (the
document's page is over: the shell goes back), `ended` (the set is over: the
shell shows `summary` in the question's place), `open` (the document leads on to
the question page: the shell opens it) and `fault` (something could not be
opened, started or saved: the shell shows a snackbar with "Try again", which
sends `retry`). A page does not handle signals.

`start` opens the question that Practice names (`practice.next`), and the
widget, the shortcuts and the reminder name the same: Start does what the page
shows. Where Next up is the length that is Next up's question, also while a
set of a skill's page or a focus session is open. Where the length is in
minutes it is the set that is open (`practice.open`: the button says
Continue), unless something else was chosen since: skills, a program, or
another length. Whatever was chosen, a question that holds what was entered,
or an answer that is not saved, keeps its set, and Practice names its skill;
once that entry has its answer, the Start after begins what was chosen. A
set of a skill's page or a focus session gives way to what was chosen since
it began, whatever it has recorded since.
With every program off Practice names nothing, and `start` opens no question.
A length in minutes that is chosen over a question of Next up with nothing
entered begins a set of its own, and `summary` counts that set alone. A
length, goals and the Start after them happen in the order of the taps
(`inTurn` in `host.tsx`): each reads what holds when its turn has come, so a
Start that is pressed while the length is still being written begins a set
of that length. Where the end of what Next up asked cannot be kept, as on a
phone that is full, the fault `save` says so and the length stays Next up:
"Try again" keeps the end and then makes the switch.
`start-in` does the same after it has made one program the choice: a
program's row on Practice sends it, and so does a program's shortcut (#711).

## The first run, and finding the level

`onboarding` is there until something was answered, here or on another device,
or what is practised has been said (the `prefs` that `begin` writes, or goals
that have come from another device), or a question of Next up waits. Once the
first run is done it does not come again, whatever is chosen before the first
answer, a length in minutes too, and also after the app was closed. The
shell opens the first run while it is there and goes to Practice when it goes
away (`Shell.direct`), so progress that arrives ends it by itself. What is
chosen in it is kept on the phone (`onboarding/FirstRun.kt`) and written to the
record only by `begin`, which saves it, puts the first question on its page and
then sends the signal `begun`. Until then the page stays, with
`onboarding.beginning`; a `fault` leaves the learner where they were.

`placement` finds the level, from Settings or anywhere else:

```kotlin
shell.send(Intent.Placement(program = "sat-math"))  // null: all that are on share the 12 questions
shell.nav.go(Place.Question)
```

The set goes on after a restart and from Start on Practice, whatever the length
there is, until its last question or until something else is chosen with
`practise`. `question.count` says how far it is. At its end the signal `placed`
puts `Place.Level` in the place of the question, which draws `level`: the last
such set of the record, by unit.

The first run drives the synced folder with the intent of the Sync page, `sync`
(`choose`, `accept`, `stop`), and reads how it stands from `onboarding.join`.

## Navigation

Native owns it: one back stack, in `shell.nav`.

```kotlin
shell.nav.go(Place.Skill(id))   // a page over this one, or another tab
shell.nav.back()
shell.nav.replace(Place.Question)   // this page gives way: Back will not return to it
```

A new page is a new `Place` in `Nav.kt` with its `page` name (also in `PAGES`
in `contract.ts`), and one line in `Page` in `MainActivity.kt`. Back, the
predictive Back gesture and the moves between pages are the shell's. The stack
survives the system closing the app. `shell.nav.replace(place)` opens a page in
the place of this one.

At rest and when changing tabs, the shell draws one navigation bar. Each
`TabPage` leaves room for its measured height. Above it the old tab fades out
in the first 35% of the move and the new one fades in over the page colour.
When another page comes over a tab, or during predictive Back, the bar moves
with its page. With animations off the shell goes straight to the destination.

Under a Back gesture the pages stand as the system's own do (`pulled` in
`Shell.kt`, measured on films of Settings): the page follows the finger at
once, shrinks toward the other side with the corners of the display, and the
page behind shows beside it, darker, and comes when the finger lets go. A
page needs nothing for it. A document under another document's page is a
picture of itself meanwhile (`Shell.picture`).

What a page remembers with `rememberSaveable` (where a list was scrolled to)
lasts while the page is on the stack, and for a tab. A page that Back has left
begins anew.

Use the frames in `ui/Pages.kt`: `TabPage` (the three tabs with the navigation
bar), `SubPage` (a page with Back), `DocumentPage` (a bar and the document).
A page that must ask before it is left gives `DocumentPage` its own `onBack`
for the arrow and a `BackHandler` for the button and the gesture, as
`QuestionPage` does for an answer that is not saved.

## Where the app opens

- A learner who has not begun: the first run (#707).
- Next up is the length: the question, with Practice under it for Back. The
  shell keeps that in a preference (`Shell.remember`), since the engine is not
  up when the window is made. It does so on a cold start, and on a return after
  more than 30 minutes out of sight (`Shell.away`, `Shell.returned`), unless
  something led elsewhere meanwhile or an answer is not saved. A set of its
  own on the question page (`question.own`: a focus session, a set of a
  skill's page, the set that finds the level) is not led away from.
- A length in minutes: Practice.
- From a shortcut, the widget or the reminder: where that says (#711).
- After the system has closed the app: the stack as it was (`Shell.save`),
  and the shell says `restored`. The
  engine starts anew, and puts the set back that was on the question page, or
  under a sheet read over it, with what was entered: `host.tsx` keeps the id
  of the set that the question page shows in the web view's storage
  (`apcy:phone-question`) where that is not Next up's. Next up keeps its own
  question. A page whose set is over meanwhile is left with `leave`. Without
  `restored` the app was opened anew, which is a Start: the page is Next
  up's, and that set keeps it only while it holds what was entered or an
  answer that is not saved.
- What Start opens is said in one place, `opens` in `host.tsx`, from what is
  kept: the set that is open on the phone, what was entered in it, and what
  was chosen since. The card of Practice names it and Start opens it. So
  that it can be said on whatever page the app starts, a set of a skill's
  page is put back in the engine at the start (`putBack`): one that holds
  what was entered is what Start goes on with, also after the app was closed
  on Practice. Which set the question page shows is one note (`onPage`),
  set by whatever puts a set there: Start, a skill's page, a sheet's quick
  checks, and the app that comes back.
- Seen again on Practice, the engine looks once more at what Start begins
  (`prepare`): a set that was left for half a day is over by then, and the
  card names the set that Start begins and not the one that was open. That
  holds for the set that finds the level too. A set of a skill's page that
  waits under the question of Next up ends after half a day with the answer
  that Next up gets: the page stays with that answer, and no page of what
  the old set came to takes its place (`ended`). After the last answer of
  the set that finds the level the card names what Next up asks next, and a
  Start that finds nothing to ask (every program off) leaves the question
  page also while that set is open.
- The question of Next up that another choice had put in the place of the
  running set's comes back after a restart (`next-up.ts`, `noted`): the one
  that was on screen, with its time, and not another of that choice.
- After the renderer of the web view is gone, crashed or taken by the system
  for its memory: Wry's client does not answer that, which would end the app,
  so `EngineClient` stands in front of it (`MainActivity.setContentView`).
  A web view can do nothing after it, and Tauri makes its one only once, so
  the app starts again (`MainActivity.engineGone`). On screen it does so at
  once with the stack it had, handed over in the intent, and says `restored`
  as above: the same page, with the same question and what was entered. Out
  of sight the process only ends, and the system brings the app back from its
  saved state when it is opened. To try it on an emulator:
  `adb shell su 0 kill -9 <pid of the sandboxed_process>`.

The first frame has content. `Last.keep` writes the `practice` part to the
app's own storage whenever a snapshot arrives, and the shell reads it before
the first composition: Practice shows what it showed last, and the bar of the
question the name of the skill, while the engine starts. Today's count and the
week are those of the day it is read on (`Last.on`). A tap in that time waits
for the engine, as every intent does. Nothing is kept before the first run is
over.

**One file for both.** The shared preferences file `outside`, key `last`, holds
JSON `{"practice": <the practice part>, "day": <days since 1970>}`, written
with `wire` by `Last.keep` and by nothing else. The first frame, the widget, the
shortcuts and the reminder read it with `Last.read`. `Outside.told` is what the
shell calls with every snapshot: it keeps the part, and draws the widget and
the shortcuts again where that changed something.

To try the return without the wait, a debug build takes the time in
milliseconds: `adb shell am start -n dev.apcyprep.practice/.MainActivity --el
away 3000`, then Home, wait, and open the app again.

## How a page shows a document

There is one web view. `DocumentPage(shell, title, actions)` draws the bar and
leaves the room under it, and the shell puts the web view there. A page never
touches the web view.

`Navigator.documentOwner` gives the web view to a page on screen only when
that page has a document and the engine has acknowledged its current `at`
serial in `parts.document` and the web view's visual state callback says the
next draw includes that frame. The web view starts with the page colour,
also before the script loads. A shortcut or a long absence starts the set
before asking for a fresh serial, even on the question page itself. The
name waits with the document. Until then the engine keeps drawing below an
opaque surface, out of reach of a screen reader. The surface darkens with
the page behind a Back gesture. A page that arrives after the 250 ms wait
shows its bar and its own blank surface until the document is ready.
Once a question is acknowledged, its document and the bar above it follow
the same controller until that has nothing more to ask: another question
comes with a step in the document, or when the app is seen again after a
night. What Next up prepares for Practice meanwhile does not touch them.
An end, a departure or a placement result holds the last frame while
Practice and the result can already show what comes next. The next `at` or
start releases the visit even if the phone ignored the signal. The title
of a question that is left stays for the same 450 ms. An end that could
not be saved is tried again by a tap on the page or a return to the app.
When the destination has no document, the outgoing page keeps its live web
view. The engine holds its drawing and serial for 450 ms while Practice can
already prepare the next question. A new document request ends that hold.
Only a move between two documents needs a picture of the one going away,
which the shell takes before telling the engine to draw the next one.

The bar of a document is its own: the name in one size (`titleMedium`) on up
to two lines. A page of Settings that is read, as "How to set it up" and the
text of a licence, has the size of the pages beside it (`ofPage`), and opens
at its top wherever the document before it was scrolled to (`Read` in
`settings.tsx`). What stands with the name, as the number of a question or the
time that is left, is the `note`: beside the name, or under it where the
window is narrow for the size of type (`under` says which). The card of
Practice has the name on two lines, and an ellipsis for what is longer.

Pages go edge to edge. Under the three buttons of the system the system draws
its own ground (`isNavigationBarContrastEnforced`), so that a list or a
document that scrolls there does not shine through them; with gestures there
is none, and the page goes on under the line. On its side the phone has the
camera at one side and, with three buttons, their bar at the other: every bar,
list and page keeps clear of both (`pageEdges` and `topEdges` in
`ui/Pages.kt`: the system's bars and the display cutout). A bar or a list that
a page lays out itself takes `topEdges`, or the padding of its scaffold on all
four sides. The document has the same from `look` (`insets`).

The screen stays on at a question and at a sheet, which a focus session is
made of, while the app is in view and in use (#543): the engine asks for it
(`awake` in `host.tsx`, `holdScreen`), and lets it go on every other page.
The wish is kept with the app and not with a window (`MainActivity.keepAwake`):
Android makes the activity again after some changes of the system, as from
three buttons to gestures, and the plugin still holds the first one.

Check on an entry that is no number says so under the field, and the field
keeps the focus and with it the keyboard: a tap on Check does not take the
focus from it (`Question.tsx`). Once an answer is taken the field lets go, so
that the keyboard does not cover what is said of it.

A snackbar never lies over the document, where Next and Check are: while one
is there, the shell lifts the document by as much as what it holds reaches
into the snackbar's strip (`Shell.makeRoom`). Confirm what the learner did
with `shell.snackbars` and an action that takes it back, as the flag does.

- The place must say `document = true` (`Place.Question`, `Place.Sheet`, `Place.Read`).
- The engine draws the document for the place it was told with `at`: in
  `draw` in `host.tsx`. `Question.tsx` is the question's and `Sheet.tsx` the
  sheet's.
- A page with a document arrives when the engine has said that it is drawn
  (`document.serial`), or after 250 ms.
- The document scrolls as the page itself (the root of the web page), so the
  fling, the stretch and the scrollbar are the system's, and the bar changes
  colour when something is under it. Do not put a scrolling box inside it.
- Nothing may reach past the sides of the page, not even for the length of an
  animation: the web view then lets the whole page be pulled about, and leaves
  it away from its top. `body` clips its sides for that. Something wide (a
  table, a long formula) scrolls sideways in its own box.
- A native header above a document, inside the same scroll, is not built.
- Each document travels with its own page. Only one is live during a move.

Styles of a document go in `phone.css`, under `.Phone`. Use the phone's colours
there, `var(--md-primary)` and the other roles that `Look.colors()` in
`ui/Theme.kt` lists, among them `--md-right`, `--md-right-container` and
`--md-on-right-container` for a right answer. They follow light and dark and
the wallpaper as they change. Write sizes in px: the web view's text zoom is
the system's font size. `--phone-inset-bottom` is the height of the system's
bar that lies over the end of the document.

## Outside the window

The widget, the launcher shortcuts and the daily reminder (#711) show the last
`practice` part, which `Last` keeps in the app's own storage whenever a
snapshot arrives (above), so none of them needs the engine or a web view. What is due
later comes from `practice.dates`, the times at which the skills become due.
Under the next skill stands how many are due (`Last.support`). That counts
every program, so no program is named beside it. With nothing due the program
of the skill stands there.

- A tap comes in as an `Entry` (`Outside.kt`), and `Shell.enter` goes to its
  page with a cold and with a warm app. Start sends `start`, a program's
  shortcut `start-in`. The engine goes on from an answered question to the next
  one, and never replaces one that holds something unsaved.
- The widget (`NextUpWidget.kt`) is drawn after each change of the part, and by
  one alarm that wakes nothing, when the next skill becomes due.
- A program's shortcut has the short name of the program under its icon
  (`practice.programs[].short`, from `programShortNames`: ten letters at most,
  or the launcher cuts it). It has no long label: the launcher's list takes a
  long one where there is one, and cuts that too.
- The reminder (`Reminder.kt`) is one inexact alarm. Its receiver, which also
  hears the restart of the phone, is switched off until the reminder is on.
  `ReminderRow(shell)` is its row in Settings.
- The two permissions are the reminder's. `check-android-config.mjs` and
  `dev.sh` name them, and refuse any other.

## Skills, a skill, its sheet and the focus session

The grid (`skills/SkillsPage.kt`) keeps two things apart. What is practised is
the **choice**: the engine's, sent with `practise` the moment it changes, and
told back in `skills.chosen`. **Selecting** is a state of the page: a long press
on a tile or on a unit's name begins it, the bar then counts and holds Practice
(`practise` with `now`), and Back ends it and keeps the choice. Outside it a tap
opens a skill, and a chip names the choice and clears it. The tiles of a row
are one item of the list, laid out as high as the highest of them: a name of
three lines makes its own row higher, and no other.

A skill's page (`skill/SkillPage.kt`) is native and has no document. It sends
`star`, `drill` (a set on this one skill, which changes no choice) and `focus`
with the minutes, or with `null` to go on with the session that `skill.open`
says was left. Read opens `Place.Sheet(id)`.

`Place.Sheet(id, trap)` is the sheet as a page (`skill/SheetPage.kt`): the
title comes in `document.title`, and `trap` is the trap to open at, which the
question's menu takes from `question.trap`. Over a question the sheet belongs
to that set: its time runs on, nothing is written, and no quick checks are
offered. From a skill's page the reading is written once all steps are shown
and the end was on screen, and its quick checks begin a set and ask the phone
for the question page with the signal `open`.

A focus session is a set, and the question page shows it: its sheet first, then
its questions, with `question.clock` in the bar (`skill/FocusClock.kt`; a tap
sends `clock`). A set of 5, 10 or 20 minutes has the same clock, since its
time ends it. Next up has no end and no clock. A focus session, and a set
begun on a skill's page, has the question page also where Next up is on, until
it is over or the app is closed. Back
leaves it open, and the skill's page then offers to go on with a session. Its
end is the page of `summary`, where Again begins one more of the same.

## Shared pieces

`ui/Pieces.kt`: `StrengthMark(band)` (the strength as a shape: a ring of
dashes, burst, four-leaf, circle; it morphs when the band changes, and says its
name to TalkBack; the widget has the same shapes in `res/drawable/mark_*.xml`), `SectionTitle`, `ListRow` (with `edge` it reaches the sides of the
screen and its ripple with it; `lines` is how many its title may take).
`ui/Icons.kt` holds the icons as paths:
Material's icon library is not in the build. `ui/Theme.kt` is the theme:
dynamic colour from Android 12, ours below, with the expressive shapes and
motion. Right and wrong are `LocalVerdicts.current` and `colorScheme.error`,
and always come with a tick or a cross.

Words: `res/values/strings.xml`. Few of them.

Type follows the system's font size, up to 200%. Look at a page at 1.5
(`adb shell settings put system font_scale 1.5`): a label in a narrow control
is cut unless it may shrink (`TextAutoSize`, as the bar title and the length
buttons do) or wrap.

## How it is tested

Build and run on an emulator (never a phone: the build is debuggable):

```sh
ANDROID_SERIAL=emulator-5556 tools/android.sh dev
```

Each `dev` build is signed with a new debug key, so the one before it must be
uninstalled first (`adb uninstall dev.apcyprep.practice`). The build image must
be the one of this branch's `Containerfile` (it holds platform 37.2, which
Compose compiles against): `tools/android.sh image`, then `fetch` once for the
new libraries.

The screens without the engine, on the snapshot of the fixtures:

```sh
adb shell am start -n dev.apcyprep.practice/.MainActivity --ez fixture true
```

With `--es page onboarding` or `--es page level` it opens at that page.

The pages then show the parts of `fixtures/snapshot.json` and stay as they are:
what the engine sends is not taken. Intents still reach the engine, so Start
opens a real question under the fixture's bar. Only debug builds read the
extra.

The contract, both sides:

```sh
cd app && npx vitest run src/shell/phone/contract.test.ts     # TypeScript against the fixtures
tools/android.sh unit                                          # Kotlin against the same fixtures (after one `dev`)
cd app && UPDATE_FIXTURES=1 npx vitest run src/shell/phone/contract.test.ts   # after a change to a part
```

The engine under the screens, in a browser, with the test in the place of the
phone (it gives the page `window.PhoneShell`, keeps the parts and sends
intents):

```sh
cd app && pnpm build && npx playwright test e2e/trainer-phone.spec.ts --project=chromium-http --project=webkit-http
```

Add a test there for each intent a page sends. It is the quick way to see what
the engine does with one, and it needs no emulator.

`snapshot.json` is what the part builders make of a made-up learner, so a
change to a part shows as a change to that file. `ContractTest.kt` reads every
part strictly: a field that the phone does not know fails it.

The app as a learner has it is driven by `app/e2e-android/` on an emulator, a release build too: `app.mjs` finds native
pages by their words and looks at the document through the web view's debugging port, which an emulator of the kind
userdebug opens for every app; every touch is the system's. The words are looked up by their names in `res/values/`
(`words.mjs`), so a changed word needs nothing, and a name that is gone fails with that name. Drive a build of the same
checkout. The document's buttons and choices are found by their classes.

| Driver | What it proves |
| --- | --- |
| `walk.mjs BANK OUT` | A picture of each page in light and in dark, the words on it, and what stays fixed while it scrolls |
| `phone.mjs OUT [CHECK...]` | A kill at the moment of an answer, the keyboard, Back, the bars and the camera, turning, half a screen, large text, the screen staying on, the reading order, the folder picker |
| `kills.mjs APK BANK OUT [PAGE...]` | Each kind of page after the system closed the app, and after a kill in front |
| `update.mjs OLD NEW BANK OUT` | The update over the release before, with the record of a year |
| `cold-start.mjs OLD NEW BANK OUT` | The times of a cold start of two builds in turns |
| `no-network.mjs APK BANK OUT` | Permissions, receivers, and no socket |

`BANK` is the folder of the compiled bank that the build holds. Phone and desktop together: `tools/trainer-sync-proof.sh`.
Results: [verification/phone-ui.md](verification/phone-ui.md).

What a page shows to TalkBack: `adb shell uiautomator dump`. While a native
page covers the document, the document is not in it.

After adding a Gradle dependency, follow the header of `tools/android.sh`: the
checksums and the lists of what ships are committed, and the build stops when
they do not match.

## Settings and sync (#710)

Settings is one list (`settings/SettingsPage.kt`) with pages under it: `Place.Sync`, `Place.Packs`, `Place.Stars`,
`Place.Flags`, `Place.Reset`, `Place.Licences`, and `Place.Read(what, title)`, a document for reading matter. The
engine's side is `app/src/shell/phone/settings.tsx`.

- **One part for all of them.** `settings` is sent while the learner is on any of these pages (`SETTINGS_PAGES`). The
  lists of one page come only on that page: `starred` (Stars), `flagged` (Flags), `reset` (Reset), `licences`
  (Licenses). A flagged question goes by the name of its skill, one that is made from a template too (its id is the
  template's with its own number after it), and by its id only when it is gone from the bank.
- **Sync.** `settings.sync` is what `messages()` of `screens/trainer/sync/` decided, as keys: `lines` holds one
  `SyncLine` per thing it says, in its order, and `SyncPage.kt` words each. The phone decides nothing: which lines
  there are, which need attention and which button goes with a fault are the engine's. `sync` sends an act (`choose`,
  `accept`, `stop`, `write`, `retry`), `rename` the device's name.
- **Reading matter.** `shell.nav.go(Place.Read("sync", title))` shows the steps of the set-up; `Place.Read(id, name)`
  with a licence's id shows its text. The page sends `read` and the engine draws `.PhoneRead` in `draw`.
- **Placement.** The row "Find my level" sends `Intent.Placement(program)` and goes to `Place.Question`: it is the
  first run's way (above), and ends on `Place.Level` as there.
- **Theme.** `ui/Appearance.kt` keeps the mode (system, light, dark) and whether the wallpaper's colours are used, on
  the device, and is read before the first frame. `shell.dark` and the document follow it.
- **The reminder.** Its row is `outside/ReminderRow.kt` (#711), drawn with `SettingRow` as the rows around it.

Other intents of these pages: `star`, `unflag`, `reset`; `program` and `exam` are the ones from before.

Every state of these pages is in `fixtures/settings.json`, which `settings.test.ts` makes from the made-up sync views
in `app/src/testing/phone-settings.ts` (`UPDATE_FIXTURES=1` writes it again) and `SettingsTest.kt` reads strictly. A
debug build shows one of them by name:

```sh
adb shell am start -n dev.apcyprep.practice/.MainActivity --ez fixture true --es settings sync-review-holds
```

`sync-…` opens Sync, `packs…`, `stars…`, `flags…`, `reset…` and `licences…` their page, any other name Settings.

Their intents against the real engine, in a browser: `app/e2e/trainer-phone-settings.spec.ts` (run as
`trainer-phone.spec.ts` above). It has copies of that spec's few helpers, since one spec may not import another.

## Scratch paper and calculator (#721, #718)

A math question (SAT Math, Calculus BC) is worked out on the phone with one thumb. Two things, never mixed: **the
paper** is the page's own surface with the learner's own lines, and **the calculator** has its own tint, keys and rows
and lies over the paper or over the question. The paper never computes, checks, completes or corrects, no line of it
reaches the engine, and nothing passes from the calculator to the paper by itself. Both are in the document, not in
the native bar: `app/src/shell/phone/paper/` and `Question.tsx`.

- **The row.** Under the answers, in the page's flow: a pencil and "Scratch paper", or the last line where there is
  work, and at its end the calculator's icon where `calculatorFor(program, item)` gives one. A tap opens the paper;
  the icon opens the calculator over the question.
- **The paper, from the bottom up.** The keys (`paper/keys.ts`: four rows of six, a flick for the signs around a key);
  the question as one line (`given.ts`: its lone letters that have no key, then its numbers of two digits and more,
  then its formulas, or those numbers and its words with their numbers; a tap writes one, a hold shows the whole
  question for as long as the finger rests, the arrow opens the whole question low on the screen to be answered and
  stays in its place while the line is moved); the lines, the one being written large. While the lines leave room,
  the question's words stand at the top as its page draws them, whole; then the words with a smaller drawing, 248,
  168, 124 or 88 px high; then the drawing alone; then nothing. In a question with a drawing
  the numbers come before the letters of its points.
- **Mending a line** (`paper/mend.ts`, `paper/sheet.ts`, `paper/places.ts`). A tap in the line being written puts the
  caret there: between two signs, between two digits, in a fraction, a root, an exponent, a bound. The keys and delete
  work from there. A tap behind the line leads back to its end; Enter begins the new line from anywhere in the last
  one. A hold of 450 ms on an older line takes it
  up again where the finger is, and Enter puts it back in its place; a tap on one of its pieces still writes that piece
  at the caret. The slot that the caret is put into is given its ends (`⟮ ⟯`, drawn only where the slot is gone), so
  that `+ 1` written over a line stays there. The caret has no model in the MathML: it is placed by the boxes of the
  drawn signs.
- **Undo.** A flick up on delete brings back what the last change took, step by step (100 of them, until the paper is
  closed); all that a held delete took is one step. Delete right after a flick, or after a sign from a held key, takes
  away all that it wrote.
- **A long line** can be drawn sideways and fades at the side where it goes on. An older one is read from its beginning.
- **Keys by program** (`paperKeys(program)`). The digits, the operators and the right-hand column stand in the same
  places in both. The three keys above the pencil are the program's: `x`, `e`, `∫` in Calculus (`y`, `u`, `dx`, `ln`,
  `π`, `d` by a flick), and `x`, `y`, `<` in SAT Math (`x²`, `y²`, `π`, `|`, `≤`, `>`, `≥` by a
  flick). `=` has `<` and `>` by a flick in both. `□²` and `□³` are dim where nothing can be raised; they
  raise inside an exponent too. In Calculus the point has `′` by a flick to the right.
- **Bounds.** A flick up on `∫` writes it with both bounds, the caret in the lower one; Enter or a tap leads to the
  upper one and then behind the sign. The bar with bounds is the flick to the left. `^` right after a plain `∫` gives
  it bounds as well.
- **d and e.** `d` with the letter after it is one piece over a slash and under it: `d y / d x`, `2 π r d r / d t`,
  `d ² y / d x ²`. `e` comes with its exponent; a sign, `=`, `)`, `^` or a second `e` right after it leaves the letter
  plain. A root takes a product, as a slash does, up to the next sign.
- **Any letter, any relation.** Holding `x` or `y` puts the letters in the place of the question's line (`letters()`:
  the usual ones first, without those that have a key; "ABC" turns them into capitals), holding `=` puts
  `≤ ≥ ≠ ≈ < >` there (in Calculus a bar and an index too), and holding `( )` the functions: `sin cos tan`, in Calculus
  also `lim` with its arrow under it, `sec csc cot arcsin arctan log`. The signs around a key show after 350 ms, what it
  holds after 450 ms. A tap writes one and the question's line is back; any key, or the same hold again, puts them
  away. A screen reader has a button for each on the key.
- **Lines** are the paper's own model (`paper/line.ts`): the keys that were typed and the strokes that were drawn,
  in order, read into the question's formula renderer. It is not the calculator's field: a line holds ink between
  typed pieces, any sign, unfinished and wrong things. The one key for parentheses closes one that is open and holds something and opens one otherwise, and opens one after
  the name of a function (`f(g(x))`) and after what waits for something (a sign, a root, a fraction's line, `^`); a
  flick from it writes the one or the other outright. A line with a fraction is taller; parentheses around what is a
  letter high are drawn a letter high, as the question's are. A minus after ink is set as a sign, close to what
  follows it: what the finger wrote cannot be told. Ink always stands on the line itself: behind an open parenthesis
  or in a bound it ends what was open there.
- **Ink** (`paper/Ink.tsx`): ✎ turns the paper into a place to write large with a finger. A drawing stays large for
  2,120 ms after its last stroke. In the first 620 ms any stroke joins it; after that only one over it or close beside
  it, and a stroke anywhere else sends it to the line and begins the next. Back ends ✎ before it closes the paper. A stroke from the side of the screen is the system's.
- **The calculator** (`paper/Calculator.tsx`) mounts `MathField`, `useLines`/`LineValue`, `CalculatorStore` and
  `GraphSurface` of `app/src/calculator`. It keeps the last three rows that hold something, over an empty one. A row that gives a letter its
  value and has to make room becomes a chip, `a = 3`, in the line over the keys (a row of the store that is not
  `visible`); a tap writes the letter, and the chip goes when the letter gets a new value or the question changes. What
  is typed stays on the device, with the unit of its
  angles, for each program (`apcy:calculator:<program>`, `shell/practice-store.ts`). `rad` or `deg` stands at the end of
  the row that is written in, and a tap changes it for all rows. It opens with the caret in an empty row at the end,
  a new one where the last holds something. The graph is there while the caret is in a row that draws, with all
  rows that draw in it: a graph that was kept does not come up over the paper by itself. Its keys (`paper/calc-keys.ts`)
  stand where the paper has them; the integral, the derivative, ∞ and `|x|` are a flick away, any letter behind `x`, the
  inverse functions behind `sin`. `ans` writes the number of the row above with every digit it has: the engine reads
  `ans(<number>)` (`src/calculator/kept.ts`) as one number, shown as its first six digits and `…`. A chip of the
  question writes into the calculator while it is there, and is dim where the calculator cannot read it.
- **Keys** (`Keys.tsx`) are one component for the paper, the calculator and the keys of a number answer. A key with
  no flick is taken when the finger touches it, one with flicks when it leaves or when the next finger comes down.
  A finger that comes down in a gap or a margin of the board is on the nearest key, up to 14 px away; a place without
  a key stays empty, and so does the system's strip under the board.
  Each key sends the signal `haptic` with `key`, which the phone plays as the keyboard's tick
  (`HapticFeedbackConstants.KEYBOARD_TAP`: silent where the system's touch feedback is off). The click that a
  finger's touch ends in is stopped: a key is taken before it, and what the key put away (the number keys at Check)
  would let it fall on the page that comes to stand there.
- **A number answer** is typed on the app's keys (`.PhonePad`): the field has `inputmode="none"` and is still a real
  field for a keyboard that is plugged in, a paste and a screen reader. A short text answer keeps the system's keyboard.
  While the number keys are open, Check is on them and the field has none.
- **Back.** The part `question` has `layers`: how many things lie over the question's page (number keys, calculator,
  whole question, paper). While it is above 0, `QuestionPage.kt` takes the system's Back with a
  `PredictiveBackHandler` and sends the intent `back` (`pull` with how far, `done`, `stop`); the document takes one
  layer away, and the top layer follows the gesture. The arrow in the bar does the same.
- **Edge Back and keys.** `Keys.tsx` sends the visible key-row bounds through `PhoneShell.gestureExclusion(top, bottom)`
  in `contract.ts`. `Bridge.kt` maps them to WebView pixels and sets two rectangles at the left and right edges,
  limited to the bottom 200 dp; `clearGestureExclusion()` removes them when the key rows close. Bounds are observed
  again when the board resizes and settles into place.
- **What is kept.** `screens/trainer/set/notes.ts` keeps the strikes and the paper of the last eight questions in
  `localStorage` (`apcy:trainer-notes`), with a limit on its size. It is in no record, is not synced, and goes with
  its set. The paper is there after a sheet, after Back, after the app was closed and after the check.
- **Weight.** Paper and calculator are a script and a stylesheet of their own (`paper.js`, `paper.css`,
  `scripts/paper-chunk.mjs`), fetched when a math question is drawn and the page is idle (`paper/slot.ts`): after the
  question's own fetch, never beside it. What they share with the app comes from the app (`paper/shared.ts`). The
  build fails if their code is in `app.js`.
- **The room of the page.** In the app's web view `100vh` is 0 and a media query sees a view of no height. So
  `room.ts` tells the root: `--phone-height`, `Phone--short` (half a screen, or a phone on its side: lower keys) and
  `Phone--beside` (a phone on its side: question left, paper right). No style of the phone asks for a height or an
  orientation in a media query. On a short screen with the calculator on the paper, the calculator's rows give way
  first, down to one, and then the paper's line; the keys are never cut. The keys and the paper learn the
  phone's text size as the page does, from a letter that nobody sees, and again when it changes while they stand
  (`useTextZoom`): the window hears nothing of such a change.

In a browser: `app/e2e/trainer-phone-paper.spec.ts`. Units: `paper/line.test.ts`, `set/notes.test.ts`,
`paper/shared.test.ts`, `room.test.ts`.

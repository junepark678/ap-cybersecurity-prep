# The phone's native screens

The phone app has native screens, in Jetpack Compose and Material 3 (#706). The
Trainer itself still runs in Tauri's web view, where it has no screens of its
own any more: it tells the native side what to show, does what it is asked, and
draws one thing, the **document** of a page, which is the text of a question or
of a sheet. Desktop and browser are as they were.

State of the seams: **the bridge, the window and the file layout stand and are
pushed.** Practice and Question are real, and so are Skills, a skill's page, its
sheet and the focus session (#708, below). Progress, Settings and the first run
are stubs with their data already arriving. Until the first run
is built, a new learner lands on Practice.

## Where things are

| What | Where |
| --- | --- |
| The contract, engine side | `app/src/shell/phone/contract.ts` |
| The contract, phone side | `shell/Contract.kt` |
| What each page is told (pure functions) | `app/src/shell/phone/parts.ts` |
| The engine under the screens | `app/src/shell/phone/host.tsx` |
| The document of a question, and its stylesheet | `app/src/shell/phone/Question.tsx`, `phone.css` |
| The document of a sheet and of a focus session | `app/src/shell/phone/Sheet.tsx` |
| What the pages of skills ask of the engine | `app/src/shell/phone/skills.ts` |
| Fixtures both sides read | `app/src/shell/phone/fixtures/` |
| The window, the web view, navigation | `shell/Shell.kt`, `shell/Nav.kt`, `shell/Bridge.kt` |
| Theme, icons, list row, section title, strength mark, page frames | `ui/` |
| One page each | `practice/`, `question/`, `skills/`, `skill/`, `progress/`, `settings/`, `onboarding/` |

Kotlin paths are under
`app/src-tauri/gen/android/app/src/main/java/dev/apcyprep/practice/`. A new
Kotlin file in a package folder there needs no listing anywhere. A new resource
file must be added to `PROJECT_FILES` in `app/scripts/check-android-config.mjs`.

## How a page gets its data

The engine sends a **snapshot**, cut in parts: `practice`, `question`, `skills`,
`skill`, `progress`, `settings`, `onboarding`, `document`. A message holds only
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
  is where the learner is (`skills` also under a `skill` page). On the way back
  to such a page you see the last one for a moment, then the new one.
- `skill` is the part of the skill that was open last. Compare `part.id` with
  the `Place.Skill(id)` you draw before you show it.
- Names of programs and skills come in the parts. The phone holds no list of
  them and decides nothing about strength, due dates or numbers.

To change what a page is told: edit its interface in `contract.ts`, its
function in `parts.ts`, its class in `Contract.kt`, then run the vitest with
`UPDATE_FIXTURES=1` (below). The two tests fail until both sides agree. A new
optional field needs no new `CONTRACT_VERSION`; a field that changes its meaning
or goes away does.

## How a page sends an intent

```kotlin
shell.send(Intent.Practise(program = null, skills = listOf(id)))
```

`Intent` in `Contract.kt` lists them: `at`, `look`, `length`, `start`,
`start-in`, `retry`, `practise`, `star`, `drill`, `focus`, `clock`, `pass`,
`flag`, `program`, `exam`, `begin`. The shell sends `at`
and `look` itself. The engine reads an intent in `readIntent` (`contract.ts`),
which turns away anything it does not know, and acts on it in `act`
(`host.tsx`). An intent sent before the engine is up waits for it.

The engine answers with a new part, never with a return value. What happens
once and is no state comes as a **signal**: `haptic`, `drawn`, `leave` (the
document's page is over: the shell goes back), `ended` (the set is over: the
shell shows `summary` in the question's place), `open` (the document leads on to
the question page: the shell opens it) and `fault` (something could not be
opened, started or saved: the shell shows a snackbar with "Try again", which
sends `retry`). A page does not handle signals.

`begin` saves the programs and dates of the first run. Its `placement` is read
and starts nothing yet: that is for the first run's author
(`openPlacement` in `app/src/shell/trainer-host.tsx` is how the desktop does it).

## Navigation

Native owns it: one back stack, in `shell.nav`.

```kotlin
shell.nav.go(Place.Skill(id))   // a page over this one, or another tab
shell.nav.back()
```

A new page is a new `Place` in `Nav.kt` with its `page` name (also in `PAGES`
in `contract.ts`), and one line in `Page` in `MainActivity.kt`. Back, the
predictive Back gesture and the moves between pages are the shell's. The stack
survives the system closing the app.

Use the frames in `ui/Pages.kt`: `TabPage` (the three tabs with the navigation
bar), `SubPage` (a page with Back), `DocumentPage` (a bar and the document).

## How a page shows a document

There is one web view. `DocumentPage(shell, title, actions)` draws the bar and
leaves the room under it, and the shell puts the web view there. A page never
touches the web view.

- The place must say `document = true` (`Place.Question`, `Place.Sheet`).
- The engine draws the document for the place it was told with `at`: in
  `draw` in `host.tsx`. `Question.tsx` is the question's and `Sheet.tsx` the
  sheet's.
- A page with a document arrives when the engine has said that it is drawn
  (`document.serial`), or after 250 ms.
- The document scrolls as the page itself (the root of the web page), so the
  fling, the stretch and the scrollbar are the system's, and the bar changes
  colour when something is under it. Do not put a scrolling box inside it.
- A native header above a document, inside the same scroll, is not built.
- Only one document shows at a time. Going from one document page to another,
  the document travels with the page on top.

Styles of a document go in `phone.css`, under `.Phone`. Use the phone's colours
there, `var(--md-primary)` and the other roles that `Look.colors()` in
`ui/Theme.kt` lists, among them `--md-right`, `--md-right-container` and
`--md-on-right-container` for a right answer. They follow light and dark and
the wallpaper as they change. Write sizes in px: the web view's text zoom is
the system's font size. `--phone-inset-bottom` is the height of the system's
bar that lies over the end of the document.

## Skills, a skill, its sheet and the focus session

The grid (`skills/SkillsPage.kt`) keeps two things apart. What is practised is
the **choice**: the engine's, sent with `practise` the moment it changes, and
told back in `skills.chosen`. **Selecting** is a state of the page: a long press
on a tile or on a unit's name begins it, the bar then counts and holds Practise
(`practise` with `now`), and Back ends it and keeps the choice. Outside it a tap
opens a skill, and a chip names the choice and clears it.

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
sends `clock`). Such a set, and one begun on a skill's page, has the question
page also where Next up is on, until it is over or the app is closed. Back
leaves it open, and the skill's page then offers to go on with a session. Its
end is the page of `summary`, where Again begins one more of the same.

## Shared pieces

`ui/Pieces.kt`: `StrengthMark(band)` (the strength as a shape: ring, burst,
four-leaf, circle; it morphs when the band changes, and says its name to
TalkBack), `SectionTitle`, `ListRow`. `ui/Icons.kt` holds the icons as paths:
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

What a page shows to TalkBack: `adb shell uiautomator dump`. While a native
page covers the document, the document is not in it.

After adding a Gradle dependency, follow the header of `tools/android.sh`: the
checksums and the lists of what ships are committed, and the build stops when
they do not match.

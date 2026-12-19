# Browser recheck at 66061ed · 2026-12-19

**Fixture checks passed. [The #99 gate remains open](README.md#outstanding-checks).**
Run `cda2780f-8c33-4830-92a9-8e983ba90569` used the archived second parent
`92d277946a2df7aac79822cb957bc6caece835fe` of merge `66061ed` (#243).
Both have app tree `017b426df3b1cf9da58fab6a114451a6692e19f9` and identical
`specs/ui` and `exams/fixtures` trees. The counts come from that one run.
Earlier independent probes are identified separately.

The offline app check passed 1,548 tests in 64 files and built the development
fixtures. Playwright 1.66.0 ran with networking disabled, two workers and zero
retries on Chromium 160.0.8195.19 and WebKit 27.2.

| Project | Passed | Failed | Skipped | PNGs |
|---|---:|---:|---:|---:|
| chromium-http | 597 | 0 | 5 | 539 |
| webkit-http | 597 | 0 | 5 | 539 |
| chromium-file | 8 | 0 | 0 | 3 |
| **Total** | **1,202** | **0** | **10** | **1,081** |

All 1,212 cases had one result each, with no flaky cases or runner errors.
Each HTTP project skipped four Tauri navigation guard cases and one opt-in
seeded failure. All 539 HTTP capture names paired across engines. Dimensions
matched for 510 pairs, differed by one pixel for 19, by two in height for
five Results pairs and by 16 in height for five gallery pairs. The earlier
twofold scale mismatch is gone. Dimensions alone cannot establish visual parity.

## Findings

The [original reviews](README.md#original-independent-reviews) define the IDs.
Each filename identifies a saved capture in both HTTP projects. Captures show
the interface state. The tests and probes supply interaction and timing evidence.

| Finding | Disposition and evidence | Representative captures |
|---|---|---|
| F1 | **Hosted checks outstanding.** Hosted jobs at `45f41e9` stopped before any steps ran. The local run supplies no hosted job status for the merge. | `sittings--01-results-summary.png` (browser context only) |
| F2 | **Desktop checks outstanding.** The [Home test](../../app/e2e/home.spec.ts) checked the browser title and sampled screens for owner marks. The tested tree lacks the desktop shell. | `sittings--01-home.png` (browser context only) |
| A1, F3 · #225 | **Passed.** The [block tests](../../app/e2e/blocks.spec.ts) verify that wide logs and code scroll inside the block without wrapping. The [workspace tests](../../app/e2e/workspace.spec.ts) verify that pinned numbers stay out of selection, copy and highlights, and that each tab keeps its offset through review. | `blocks--log-200-scrolled-column-1280x800.png`, `workspace--s8-log-highlight-scrolled.png` |
| F4 · #227, #228 | **Applicability pending.** UI-DLG-13, UI-MORE-10 and UI-FOCUS-02 each recorded 0 in Chromium and 0 in WebKit. See [replacement controls, omitted panel and unmeasured tint](README.md#applicability). | `break--early-end-dialog.png`, `more--menu.png`, `directions--panel-open-section-I-1909x951.png` |
| F5 · #226 | **Passed.** [Timer](../../app/e2e/timer.spec.ts) checks the single column and both split views at 1366×768, 1280×768 and 960×540. Mark and Source 3 accepted edge clicks. Dismissal restored the layout. Focus, editing position and deadlines held. | `timer--notice-single-960x540.png`, `timer--notice-split-960x540.png`, `timer--notice-workspace-960x540.png` |
| A2, F6 · #227 | **Direct checks passed.** Each engine recorded UI-FRQ-01 once for typing and saving A–E and UI-KEY-21 twice for [Cut/Copy/Paste and read-only Copy](../../app/e2e/editor.spec.ts). The answer-data exclusion test still runs separately. | `sittings--01-part-e.png`, `editor--caption-superseded.png` |
| A2, F6 · practice | **Direct checks passed.** Each engine recorded UI-DEV-01 once for [Skip Break](../../app/e2e/break.spec.ts) and UI-DEV-02 three times for confirmed early ends in both sections and the strict-mode restriction. R10 checked both acknowledgment gates. R17 checked direct entry to editable Part A with the full clock after Skip and Resume. | `break--section-ii-after-skip.png`, `break--early-end-dialog-checked.png`, `workspace--s9-early-end.png` |
| F7 · #228 | **[Expiry clarified](../../specs/ui/decisions.md#starts-deadlines-and-recovery).** Astra's `3b77008` probe found input locked and phase changed at zero. The inert holds of 600 ms after I and 1,500 ms after II grant no extra time. The break starts at the deadline. | `timer--time-up-section-i.png`, `timer--time-up-section-ii.png` |
| F8 · #228 | **[Saving clarified](../../specs/ui/decisions.md#saving-answers-and-marks).** Astra's `3b77008` probe saw immediate live edits, the old stored choice at 249 ms and a marked blank at 250 ms. Blur flushed the next edit. Disk durability remains unverified. | `question--marked.png`, `question--selected-after-reload.png` |
| F9 · #227, #235, #243 | **Fixture gaps addressed.** Setup shows Back and enabled Begin after scrolling. The S8 picker shows the glyph name and code. The Home test uses synthetic numbered cards. R14 still needs the released catalogue. | `sittings--01-setup-actions.png`, `workspace--s8-special-characters-all.png`, `workspace--s8-part-b-picker.png`, `picker-placement--960x540-split70-E-keyboard.png` |
| F10 · #228 | **Keyboard coverage remains partial.** The app supplies no reading caret. Without a range, [Annotate](../../app/e2e/annotate.spec.ts) gives a hint. After pointer or platform selection, [Ctrl+H](../../specs/ui/decisions.md#reading-and-annotation) opens the sheet. Keys operate colour, underline, notes and Save. Escape discards the draft. Enter or Space reopens a saved mark for editing or deletion. | `annotate--selection-active-tool.png`, `annotate--sheet-edit-keyboard.png` |

## Regressions after the first fixes

Fable's scoped review of `d9a07ad` (#235) confirmed log travel, reader movement
and notice clearance. The 960×540 response-dimming sample was inconclusive.
The [reader test](../../app/e2e/reader.spec.ts) now waits for settled horizontal
travel before reversing and checks a 22 px vertical step
(`reader--log-scrolled-960x540.png`). Each engine passed all eight
[reader focus cases](../../app/e2e/reader-focus.spec.ts).

On `e0b1507`, Fable repeated the 960×540 sample. The response retained
its full brightness while reading text outside the band fell to 0.698
of its original brightness. Both engines kept the picker visible and
the gutter clear across 2,123 measured focus arrivals. The review raised
two test objections. The Q5 measurement below addresses O1. For O2,
one WebKit run at 150% of 1280×768 reported no measurable mask after listing it
during a Tab step. The isolated run passed 12 times per engine.
The [split reader test](../../app/e2e/reader-split.spec.ts) now measures
the focused control and masks together during each Tab step. This test
change followed the run in the table above.

Fable also found hidden picker footers at 960×540 and in Part E, and four
focus problems beside pinned numbers. On the tree merged in #243, each HTTP engine passed
all eight [picker cases](../../app/e2e/picker-placement.spec.ts) and five
[saved-mark cases](../../app/e2e/mark-focus.spec.ts).

- **Picker.** Pointer and keyboard openings across A–E included 30%, 50%
  and 70% splits at 960×540. Hit tests checked labels, and resizing preserved
  access to the focused glyph and editor selection (`picker-placement--narrow-long-name.png`).
- **M1–M4.** Tests checked focus clearance and hit targets for a partially
  hidden log mark (M1), oversized Q5 and Q10 marks (M2), a first-column
  table mark (M3) and a mark with only the ring obscured (M4).
  A fully visible mark kept its offset. The Q5 WebKit gap of 4.08203125 CSS px
  at `e0b1507` exceeded the unchanged 3–4 px bound. The separate `92d2779`
  probe measured 3.08203125 px in WebKit and 3 px in Chromium on both Tab and
  Shift+Tab. Manual scrolling retained focus. The log and table captures
  `annotations--log-restored-200.png` and `annotations--table-restored-200.png`
  show related states. The gap measurements come from the probe.

## Linux focus probe

A separate WebKitGTK 2.50.6 development build combined desktop `dc217f8`
with `app/src` and `app/e2e` from `92d2779`. At 960×540 and 1280×768,
100% and 200% zoom, all 39 trusted clicks opened the intended saved mark.
The 94 matrix captures retained all expected visible ring pixels. Oversized
marks exposed their start. The oversized table case used a deliberately
narrowed scroll area. At 200% the outer frame could still move a row number offscreen.
One startup timed out before measurement and passed on a fresh profile.
This probe leaves [platform qualification](README.md#outstanding-checks) open.

## Assertions by ID

The [coverage writer](../../app/e2e/write-coverage.mjs) counts recorded calls.
Grouping the four shards by run, app scope, project and ID yielded identical
per-ID counts in both HTTP projects. Each asserted **311/314 UI IDs**,
**64/64 decisions** and **4/4 tracked rulings**. No undefined IDs or stale
entries appeared. The file subset recorded no calls. The 34 harness self-test
calls are excluded.

| Calls | Chromium HTTP | WebKit HTTP | Combined |
|---|---:|---:|---:|
| UI | 1,205 | 1,205 | 2,410 |
| DEC | 736 | 736 | 1,472 |
| R | 12 | 12 | 24 |
| **App** | **1,953** | **1,953** | **3,906** |

Each entry gives the suffix and calls **in each engine**. For example,
`UI-DLG` with `13=0` means zero calls for UI-DLG-13 in each. Ruling counts
per engine were R2=7, R10=2, R11=1 and R17=2.

| Prefix | Suffix = calls per HTTP engine |
|---|---|
| DEC | 01=2 · 02=35 · 03=1 · 04=3 · 05=7 · 06=9 · 07=4 · 08=1 · 09=2 · 10=59 · 11=5 · 12=15 · 13=2 · 14=2 · 15=2 · 16=5 |
| DEC | 17=14 · 18=2 · 19=2 · 20=9 · 21=4 · 22=4 · 23=2 · 24=18 · 25=6 · 26=7 · 27=3 · 28=2 · 29=6 · 30=10 · 31=11 · 32=23 |
| DEC | 33=3 · 34=2 · 35=2 · 36=4 · 37=2 · 38=10 · 39=15 · 40=5 · 41=187 · 42=3 · 43=9 · 44=2 · 45=3 · 46=4 · 47=7 · 48=5 |
| DEC | 49=3 · 50=8 · 51=13 · 52=1 · 53=38 · 54=7 · 55=10 · 56=8 · 57=6 · 58=14 · 59=6 · 60=5 · 61=3 · 62=1 · 63=8 · 64=65 |
| UI-ANN | 01=1 · 02=2 · 03=2 · 04=1 · 05=2 · 06=1 · 07=1 · 08=3 · 09=5 · 10=3 · 11=3 · 12=1 · 13=4 · 14=2 · 15=1 · 16=1 |
| UI-ANN | 17=3 · 18=6 · 19=1 · 20=3 · 21=1 · 22=1 · 23=3 · 24=1 · 25=3 · 26=1 |
| UI-BRK | 01=8 · 02=6 · 03=3 · 04=3 · 05=2 · 06=1 · 07=3 · 08=2 · 09=3 |
| UI-CHOICE | 01=6 · 02=8 · 03=8 · 04=1 · 05=9 · 06=4 · 07=1 · 08=1 · 09=12 · 10=1 · 11=1 · 12=2 |
| UI-DEV | 01=1 · 02=3 · 03=1 |
| UI-DIR | 01=8 · 02=6 · 03=7 · 04=10 · 05=16 · 06=1 · 07=2 |
| UI-DLG | 01=3 · 02=5 · 03=4 · 04=7 · 05=9 · 06=4 · 07=1 · 08=4 · 09=3 · 10=3 · 11=3 · 12=1 · 13=0 · 14=1 |
| UI-ELM | 01=2 · 02=1 · 03=2 · 04=1 · 05=2 · 06=2 · 07=1 |
| UI-END | 01=3 · 02=12 · 03=3 · 04=4 · 05=1 · 06=3 |
| UI-EXT | 01=1 · 02=1 · 03=1 · 04=3 · 05=1 |
| UI-FLOW | 01=1 · 02=2 · 03=1 · 04=4 · 05=2 · 06=1 · 07=2 · 08=2 · 09=2 · 10=1 · 11=1 · 12=1 · 13=1 · 14=1 · 15=1 · 16=1 |
| UI-FLOW | 17=3 · 18=4 · 19=1 · 20=1 · 21=2 · 30=1 · 31=1 · 32=2 · 33=2 · 34=1 · 35=1 · 36=1 · 37=1 |
| UI-FOCUS | 01=69 · 02=0 · 03=1 · 04=1 · 05=1 |
| UI-FOOT | 01=2 · 02=15 · 03=12 · 04=12 · 05=6 · 06=5 · 07=2 · 08=2 |
| UI-FRAME | 01=10 · 02=18 · 03=2 · 04=2 · 05=9 · 06=2 · 07=2 · 08=3 · 09=8 |
| UI-FRQ | 01=1 · 02=1 · 03=4 · 04=5 · 05=5 · 06=4 · 07=3 · 08=3 · 09=1 · 10=3 · 11=3 · 12=1 · 13=1 · 14=1 · 15=4 · 16=1 |
| UI-FRQ | 17=5 · 18=2 · 19=6 · 20=1 · 21=1 |
| UI-HEAD | 01=2 · 02=7 · 03=4 · 04=4 · 05=7 · 06=19 · 07=2 · 08=2 · 09=3 · 10=6 · 11=1 · 12=2 · 13=2 |
| UI-KEY | 01=5 · 02=6 · 03=3 · 04=3 · 05=5 · 06=2 · 07=2 · 08=2 · 09=8 · 10=8 · 11=7 · 12=1 · 13=4 · 14=13 · 15=8 · 16=9 |
| UI-KEY | 17=2 · 18=2 · 19=5 · 20=4 · 21=2 |
| UI-LNR | 01=6 · 02=1 · 03=54 · 04=8 |
| UI-MORE | 01=1 · 02=1 · 03=3 · 04=17 · 05=5 · 06=3 · 07=3 · 08=1 · 09=2 · 10=0 · 11=1 |
| UI-MRK | 01=1 · 02=1 · 03=1 · 04=1 · 05=2 |
| UI-NAV | 01=3 · 02=3 · 03=2 · 04=5 · 05=3 · 06=1 · 07=10 · 08=2 · 09=3 · 10=7 · 11=1 · 12=1 · 13=2 |
| UI-QBAR | 01=1 · 02=1 · 03=2 · 04=10 · 05=4 · 06=14 · 07=1 · 08=2 · 09=1 · 10=1 |
| UI-QCOL | 01=13 · 02=2 · 03=2 · 04=1 · 05=6 · 06=1 · 07=1 |
| UI-REVIEW | 01=1 · 02=2 · 03=1 · 04=1 · 05=2 · 06=1 · 07=1 |
| UI-SEP | 01=33 · 02=7 |
| UI-SPLIT | 01=2 · 02=1 · 03=1 · 04=2 · 05=1 · 06=1 · 07=3 · 08=30 · 09=14 |
| UI-TIMER | 01=5 · 02=1 · 03=6 · 04=2 · 05=3 · 06=2 · 07=1 · 08=1 · 09=1 · 10=1 · 11=2 · 12=2 · 13=1 · 14=1 · 15=2 · 16=2 |
| UI-TIMER | 17=1 · 18=1 · 19=1 · 20=3 · 21=1 · 22=2 |
| UI-TYPE | 01=2 · 02=5 · 03=8 · 04=4 · 05=27 · 06=2 · 07=4 · 08=2 · 09=8 · 10=2 |
| UI-UBK | 01=1 · 02=1 · 03=1 · 04=2 · 05=4 · 06=4 · 07=1 · 08=3 · 09=1 · 10=1 · 11=1 · 12=4 · 13=1 · 14=1 |
| UI-UNK | 01=4 · 02=2 |
| UI-ZM | 01=1 · 02=8 · 03=1 |

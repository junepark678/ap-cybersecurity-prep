# UI unknowns: decision record

- Issue: #21 (A1.9: rule on every item in the two Unknowns lists).
- Status: candidate. This is Claude Fable 5.2's independent answer. The second answer, the reconciliation and the tracker line are the orchestrator's and are not in this file yet (see "Answers and reconciliation").
- Room: clean. Written from the certified UI specs at `949fc38`, `specs/exam-format.md`, the #20 dispositions in `docs/clean-room/wall-log.md`, decision records 0001 and 0002 and the package schemas. No audit, capture, reference material or other proposal was read.
- Rulings: [`specs/ui/decisions.md`](../../specs/ui/decisions.md), 53 rulings, `DEC-01` to `DEC-53`. That file is the authority; the "In brief" column here is a pointer, not a second wording.

## What was ruled on

The certified specs carry their open items in four places: the Unknowns table of `shell-and-section-1.md`, the state-level table under it, section 11 of `flow-tools-section-2.md`, and the YAML records themselves. Disposition E-3 for #20 makes the YAML records and the requirement index the complete list, so a record with an `unknown` or `unverified` basis, or with a state of such a basis, is covered even where the prose lists skip it.

That gives 120 ids in all: 42 in the shell table, 15 more in the shell state table, 57 in the flow list and 6 that only the YAML records carry. Each id is resolved by exactly one ruling, and each ruling names the ids it resolves.

## Coverage: Unknowns table of the shell spec

| Id | Open in the spec | Ruling | In brief |
|---|---|---|---|
| UI-FRAME-06 | unknown | DEC-01 | Header band is 84 px above the separator; device scale 1. |
| UI-FRAME-09 | unknown | DEC-02 | Whole page scales, header and footer included; 80% to 200% supported; no limits or steps of the app's own. |
| UI-TYPE-01 | unverified | DEC-03 | Roboto 400, 500, 700. |
| UI-TYPE-02 | unverified | DEC-03 | Noto Serif 400 and 700, upright and italic. |
| UI-TYPE-03 | unknown | DEC-03 | Roboto Mono 400 and 700. |
| UI-HEAD-11 | unverified | DEC-04 | One panel open at a time, across directions, More, annotation sheet and navigator. |
| UI-HEAD-12 | unknown | DEC-05 | Label is Annotate. |
| UI-HEAD-13 | unknown | DEC-06 | Neither a Reference button nor a calculator is shown. |
| UI-TIMER-02 | unknown | DEC-09 | m:ss with unpadded minutes that never roll into hours: 80:00. |
| UI-TIMER-07 | unknown | DEC-11 | Non-modal message under the Hide pill; own text; closed by its control or the timer shortcut. |
| UI-TIMER-08 | unverified | DEC-10 | Hide is cosmetic only. |
| UI-QCOL-06 | unverified | DEC-12 | The bar scrolls with the question; not sticky. |
| UI-QCOL-07 | unknown | DEC-12 | Column is min(664 px, available width minus 64 px); no sideways page scroll. |
| UI-QBAR-07 | unverified | DEC-17 | Mode is one flag for Section I; eliminations are per question. |
| UI-QBAR-10 | unverified | DEC-19 | Marks are recorded at once and kept with the attempt. |
| UI-CHOICE-06 | unknown | DEC-13 | 2 px accent-blue border and a filled blue badge with a white letter. |
| UI-CHOICE-07 | unknown | DEC-14 | Hover fill #f5f5f5, pressed fill #eeeeee. |
| UI-CHOICE-08 | unknown | DEC-15 | A second press clears the answer. |
| UI-CHOICE-10 | unknown | DEC-18 | Selecting an eliminated choice restores and selects it; eliminating the selected choice clears the answer. |
| UI-CHOICE-11 | unknown | DEC-16 | Single-select only, four choices A to D. |
| UI-SPLIT-02 | unverified | DEC-20 | Stimulus left, question right, never stacked. |
| UI-SPLIT-03 | unknown | DEC-20 | Equal halves to start; each pane holds a centred column of at most 664 px. |
| UI-SPLIT-04 | unknown | DEC-21 | 1 px rule in a 12 px hit area with a grip; draggable between 30% and 70%; keyboard operable. |
| UI-SPLIT-05 | unverified | DEC-20 | Each pane scrolls on its own; the band does not. |
| UI-SPLIT-06 | unknown | DEC-20 | The bar is in the question pane only. |
| UI-SPLIT-07 | unverified | DEC-22 | Same stimulus and scroll position across a set; reset when the stimulus changes. |
| UI-SPLIT-08 | unknown | DEC-23 | Real bordered tables; logs in the code face with row numbers always visible. |
| UI-SPLIT-09 | unverified | DEC-24 | Annotation works in both panes. |
| UI-NAV-08 | unknown | DEC-25 | 9 by 11 px red marker centred on the cell's top-right corner. |
| UI-NAV-09 | unknown | DEC-25 | Solid #006abd fill, white number, solid border. |
| UI-NAV-11 | unverified | DEC-26 | Outside press, close control, pill, shortcut and Escape all close; the outside press is not passed on. |
| UI-NAV-12 | unknown | DEC-27 | Height grows 53 px per row (508 px for 60); no set grouping; grid scrolls only if the band is too short. |
| UI-REVIEW-02 | unverified | DEC-28 | 28 px regular, centred. |
| UI-REVIEW-03 | unknown | DEC-28 | Own paragraph of two sentences, at most 30 words. |
| UI-REVIEW-04 | unverified | DEC-28 | 664 px card reusing the navigator cells at the same size. |
| UI-REVIEW-05 | unverified; states: unanswered, answered, marked-for-review | DEC-28 | Cells are buttons that open the question; navigator states except current. |
| UI-REVIEW-06 | unknown; states: standard-time, practice-mode | DEC-29 | Practice mode: Next enabled, opens the early-end dialog. Otherwise Next is not rendered. |
| UI-REVIEW-07 | unverified | DEC-29 | Question pill not rendered on the review page; Back remains. |
| UI-DIR-06 | unknown | DEC-30 | Intro screen before Section I only; the panel never opens by itself. |
| UI-DIR-07 | unknown | DEC-31 | Close, toggle, shortcut, Escape and a scrim press close it; header stays operable. |
| UI-FOCUS-04 | unknown | DEC-32 | Ring for keyboard focus only; typing fields show it on any focus. |
| UI-FOCUS-05 | unknown | DEC-33 | One table of hover and pressed looks by kind of control. |

## Coverage: state-level table of the shell spec

Ids that appear only in the state-level table. UI-REVIEW-05 and UI-REVIEW-06 are in both tables and are listed above.

| Id | Open in the spec | Ruling | In brief |
|---|---|---|---|
| UI-HEAD-04 | states: keyboard-focus, hover | DEC-33 | Hover underlines the label; focus shows the ring. |
| UI-HEAD-06 | states: timer-hidden, after-five-minutes, keyboard-focus | DEC-11 | Hidden: icon and Show. From five minutes: disabled, still reads Hide. Focus: ring. |
| UI-HEAD-08 | states: keyboard-focus | DEC-06 | Not rendered, so its states never occur. |
| UI-HEAD-09 | states: needs-selection | DEC-40 | Always idle look and operable; without a valid selection it shows a hint and opens nothing. |
| UI-QBAR-04 | states: keyboard-focus, hover | DEC-33 | Hover underlines the label; focus shows the ring. |
| UI-QBAR-06 | states: keyboard-focus | DEC-33 | Focus shows the ring; hover fill #eeeeee when off. |
| UI-CHOICE-01 | states: selected, hover, keyboard-focus | DEC-13 | Selected per DEC-13, hover per DEC-14, focus ring around the box. |
| UI-CHOICE-09 | states: keyboard-focus | DEC-33 | Focus shows the ring; hover per the icon-button and text-control rows. |
| UI-FOOT-03 | states: keyboard-focus, on-review-page | DEC-29 | Focus shows the ring; not rendered on the review page. |
| UI-FOOT-04 | states: disabled, keyboard-focus | DEC-33 | No disabled state: rendered and enabled, or not rendered. Focus shows the ring. |
| UI-FOOT-06 | states: present | DEC-33 | Same blue pill as Next, 16 px to its left. |
| UI-NAV-04 | states: keyboard-focus | DEC-33 | Focus shows the ring; hover fill #eeeeee. |
| UI-NAV-07 | states: answered, marked-for-review, keyboard-focus | DEC-25 | Answered, marked and focus looks as the state table gives. |
| UI-NAV-10 | states: keyboard-focus, hover | DEC-33 | Focus shows the ring; hover fill #f5f5f5. |
| UI-DIR-04 | states: keyboard-focus, hover | DEC-33 | Focus shows the ring; hover fill #e0be2c. |

## Coverage: section 11 of the flow spec

| Id | Open in the spec | Ruling | In brief |
|---|---|---|---|
| UI-FRQ-12 | unknown | DEC-49 | Split view: sources left, prompt and responses right. |
| UI-FRQ-13 | unknown | DEC-49 | All Sources view first, then one tab per source. |
| UI-FRQ-16 | unknown | DEC-49 | Draggable divider, starts at 50%, range 30% to 70%, panes scroll independently. |
| UI-FRQ-17 | unknown | DEC-23 | Real tables; logs in the code face; row numbers always visible and never selected. |
| UI-FRQ-14 | unknown | DEC-49 | One response box per lettered part (five), labelled with the part letter. |
| UI-FRQ-15 | unknown | DEC-24 | Both work on sources and part prompts; annotate never in response boxes. |
| UI-LNR-03 | unknown | DEC-43 | 30% black mask with a clear slot 66 px tall across the content band. |
| UI-TIMER-18 | unknown | DEC-11 | Message under the timer, at most 320 px wide; Hide pill disabled, not removed. |
| UI-TIMER-19 | unknown | DEC-09 | Minutes only: 80:00. |
| UI-UNK-01 | unknown | DEC-07 | Section I and Section II. |
| UI-FLOW-18 | unknown | DEC-50 | Section II review page exists; Next is an ordinary move to it; early end only from there. |
| UI-FLOW-31 | unverified | DEC-50 | A review page with one cell plus a line naming parts with no response. |
| UI-FLOW-30 | unverified | DEC-30 | Intro screen (S2) before Section I only; none before Section II. |
| UI-FLOW-32 | unverified | DEC-29 | Forward control is absent outside practice mode. |
| UI-FLOW-33 | unverified | DEC-36 | Working assumption: the reference clock starts on resume; ours starts when the working view opens. |
| UI-FLOW-34 | unknown | DEC-34 | Home lists unfinished attempts, each with Resume. |
| UI-FLOW-35 | unknown | DEC-37 | No offline-submission screens; the status line reports the local save. |
| UI-FLOW-36 | unknown | DEC-34 | Separate home and setup screens: Open; Name, Back, Begin. |
| UI-FLOW-37 | unknown | DEC-35 | Practice mode is an option on setup, on by default. |
| UI-END-06 | unknown | DEC-37 | Both strip links kept: Help and Homepage. |
| UI-FRQ-21 | unknown | DEC-50 | Parts on one page; footer has name, Question 1 of 1 pill and Next; no early-end control in the working view. |
| UI-BRK-09 | unknown | DEC-36 | Countdown stays at 0:00 until resume. |
| UI-DLG-10 | unknown | DEC-33 | Dialog buttons use the shared hover, pressed and disabled looks. |
| UI-ANN-15 | unknown | DEC-42 | Three colours (yellow, blue, pink) and one underline style. |
| UI-ANN-16 | unverified | DEC-41 | Click, Enter or Space on a saved highlight reopens its sheet; hover does nothing. |
| UI-ANN-19 | unknown; states: available | DEC-41 | Text control Delete at the right of the Save and Cancel row, for saved highlights only. |
| UI-ANN-20 | unverified | DEC-19 | Belongs to its content; kept with the attempt. |
| UI-ANN-23 | unverified | DEC-42 | Resting fill is the swatch value #fae698 with a 1 px lower-edge line. |
| UI-ANN-24 | unverified | DEC-41 | CLOSE discards unsaved changes, as Cancel does. |
| UI-ANN-25 | measured; states: keyboard-focus | DEC-42 | Opens a three-colour popover; focus shows the ring. |
| UI-ANN-26 | measured; states: on | DEC-42 | Toggle; on is a near-black fill with a white glyph. |
| UI-ELM-04 | unverified | DEC-18 | Eliminating or restoring leaves the answer alone, except eliminating the selected choice. |
| UI-ELM-05 | unknown | DEC-18 | Choosing an eliminated option restores and selects it; eliminating the selected option clears the answer. |
| UI-ELM-06 | unknown | DEC-17 | The mode persists across questions. |
| UI-ELM-07 | unverified | DEC-19 | Kept per question with the attempt. |
| UI-MRK-04 | unknown | DEC-51 | One mark for the whole Section II question. |
| UI-MRK-05 | unverified | DEC-19 | Kept with the attempt; Section II starts unmarked. |
| UI-LNR-04 | unverified | DEC-43 | Slot follows the pointer; Up and Down move it by 22 px. |
| UI-ZM-02 | unknown | DEC-02 | Whole-window zoom; steps and limits are the webview's; 80% to 200% supported. |
| UI-ZM-03 | unknown | DEC-02 | The level is unchanged by questions, sections and overlays. |
| UI-MORE-08 | unknown; states: in-our-app | DEC-44 | Row kept; it opens our own panel with the line reader switch. |
| UI-MORE-09 | unknown | DEC-06 | Neither control is shown. |
| UI-FRQ-18 | unknown | DEC-06 | Neither is shown. |
| UI-MORE-10 | measured; conditional on UI-HEAD-13 | DEC-06 | The reference panel is not built. |
| UI-MORE-11 | unknown | DEC-45 | Modal panels closed by a close control, Escape or their own shortcut. |
| UI-UBK-11 | unknown | DEC-39 | Available in both sections with the same dialog and screen. |
| UI-EXT-02 | unknown | DEC-38 | Confirmation, then home; the attempt stays resumable and its clock runs. |
| UI-EXT-05 | unknown | DEC-38 | Checkbox, Cancel and Exit the Exam (disabled until checked). |
| UI-TIMER-12 | unverified | DEC-10 | Own timer icon in the digit position; the pill reads Show. |
| UI-FRQ-10 | unverified | DEC-52 | No count is shown. |
| UI-FRQ-11 | unverified | DEC-52 | Spell-check and autocorrect are off. |
| UI-FRQ-19 | unknown | DEC-53 | Every change is kept at once; storage writes are coalesced and forced on blur. |
| UI-FRQ-20 | unknown | DEC-52 | No code-style toggle; twelve functions. |
| UI-KEY-17 | unverified | DEC-47 | Mac: Cmd+Shift+Slash, and Ctrl+Shift+Slash as well. |
| UI-KEY-21 | unverified | DEC-48 | The platform clipboard keys through native editing; no app binding. |
| UI-KEY-19 | unknown | DEC-46 | Table chords kept; one fallback per at-risk action (Alt+Shift, or Ctrl+Shift on Mac). |
| UI-UNK-02 | unknown | DEC-08 | Live-exam labels throughout; Exit the Exam. |

## Coverage: open items only the YAML records carry

| Id | Open in the spec | Ruling | In brief |
|---|---|---|---|
| UI-TIMER-11 | states: digits-hidden | DEC-10 | Digits hidden: own icon, pill reads Show. |
| UI-TIMER-13 | unverified | DEC-10 | Hide is cosmetic only. |
| UI-BRK-05 | states: visible | DEC-36 | Yellow pill, 44 px tall, below the conduct list, in the Skip Break position. |
| UI-BRK-07 | states: visible | DEC-36 | Outlined white pill, 44 px tall, below the conduct list. |
| UI-ANN-01 | states: no-selection, selection | DEC-40 | No selection: hint and nothing opens. Selection: provisional highlight and the sheet. |
| UI-LNR-01 | states: on | DEC-43 | On: the mask and slot of this ruling; also switchable from the Assistive Technology panel. |

## The issue's proposed defaults

| Proposed default | Outcome | Ruling |
|---|---|---|
| Section II: split view, sources left with a tab per source and an all-sources view, row numbers always visible, one labelled response box per lettered part, divider 30% to 70% | Confirmed. Added: the all-sources view is first and opens selected; tab labels; box size, limit and Tab behaviour | DEC-49, DEC-23 |
| Annotate and line reader work on Section II sources and prompts | Confirmed | DEC-24 |
| Selected choice: border and badge in the primary blue with a white letter; a second click clears | Confirmed, with a 2 px border | DEC-13, DEC-15 |
| Hover light grey, pressed slightly darker | Confirmed: `#f5f5f5` and `#eeeeee` | DEC-14 |
| Choosing an eliminated option restores it; eliminating the selected option clears the answer | Confirmed | DEC-18 |
| Section I split: equal halves, draggable divider, independent scrolling | Confirmed, with the same 30% to 70% range as Section II | DEC-20, DEC-21 |
| A section intro screen precedes each section's first question; the directions panel stays available | Replaced in part. Section I has the intro. Section II has none, because R17 (UI-FLOW-17, UI-BRK-08) allows no screen between the break and Section II. The panel stays available in both | DEC-30 |
| Five-minute state: red digits, timer forced visible, hide control disabled, dismissible message under the timer | Confirmed | DEC-11 |
| Timer format: minutes and seconds from the full minute count | Confirmed | DEC-09 |
| Section titles "Section I" and "Section II" | Confirmed | DEC-07 |
| Separator under R2 | Recorded as a fixed input, with a token table for B0.4 to complete | Fixed inputs |
| Reference and calculator tools are not shown | Confirmed | DEC-06 |
| Shortcuts a browser reserves get a documented fallback binding | Confirmed, with the table of fallback chords | DEC-46 |
| R10 (early end behind a confirmation dialog) and R17 (skip control on the break screen) | Recorded as fixed inputs | Fixed inputs, DEC-29, DEC-36 |

## Section II alternatives

The ruling on the working view (DEC-49) records the alternatives and why each lost: one shared response box against one box per part, tabs against one scrolling list of sources, a single column, top-level tabs, an accordion and a fixed divider. DEC-50 does the same for the parts menu and for a working view with no review page.

## Deviations

`specs/ui/decisions.md` ends with the full table. Seven deviations are recorded: Skip Break (user constraint 8, R17), the early section end (R10), our own home and setup screens (R11), no Reference button or calculator, a completion screen that reports a local save, an Assistive Technology row that opens our own panel, and fallback chords.

## Dispositions from #20

| Disposition | How it was followed |
|---|---|
| F-20: write original alert copy | DEC-11 fixes the five-minute message's place, form, length and purpose and leaves its sentences to the text catalogue. No wording is taken from the spec's description |
| E-1: any inactive Annotate state is our own decision | DEC-40 rules it: the button never looks disabled, and without a valid selection it shows a hint and opens nothing |
| E-2: resume on the originating screen, which may be a review screen | DEC-39 returns from an unscheduled break to the screen it was opened from, a review page included |
| E-3: follow the requirement index and the YAML records | UI-END-06 and UI-EXT-05 are ruled (DEC-37, DEC-38), and so is every record the prose lists leave out |

## Findings for the orchestrator

These came up while ruling. None is settled here.

1. **Decision record 0001 section 6 conflicts with the certified spec.** It says Skip and Resume both enter a Section II intro. UI-FLOW-17 and UI-BRK-08 (R17) retire that screen, and DEC-30 follows the spec. The record needs an amendment, and its `sectionIntro` phase then applies to Section I only.
2. **Four values are lost when `requirements-shell.yaml` is parsed.** An unquoted ` #` starts a YAML comment, so these state descriptions stop at "(about": UI-QBAR-04 marked, UI-QBAR-06 on, UI-CHOICE-01 idle, UI-DIR-04 idle. The prose spec carries the colours, so no ruling depended on them, but a tool reading the YAML does not see them. Quoting the four strings changes a certified file and reopens its gate.
3. **Colour assertions.** The records give colours as hex strings and the overrides follow that. The assertion helper described in `app/README.md` compares a computed style to the record's string exactly, and a computed colour is never a hex string, so colour records need normalising in the helper before they can pass.
4. **UI-FRAME-04 is overridden.** DEC-01 moves the separator to 84 px, so the override block gives UI-FRAME-04 the page value. The 104 px stays in the record as a fact about the capture. If overrides should touch only unknowns, drop that one line.
5. **Exit and the clock.** DEC-38 keeps the clock running through an exit, as UI-TIMER-21 documents. The `clockOnExit: 'freezes'` option sketched in decision record 0001 would be a further deviation and belongs to B3.1.
6. **Gaps outside the Unknowns lists.** The editor's twelve functions include indent and no outdent, and no record says how an indent is removed. The zoom-in chord and the editor's superscript chord fall on the same physical keys on common layouts, and which wins inside the webview is unverified. Neither is ruled here beyond the fallback chords of DEC-46.
7. **Fallback chords are unverified for delivery.** DEC-46 fixes what the app binds. Whether each chord reaches the page on Windows and macOS belongs to the platform checks that decision record 0002 already plans.

## Answers and reconciliation

Left for the orchestrator: links to both agents' answers, the record of where they differed and how each difference was settled, any council result, and the tracker's decisions-log line. This candidate lives on the branch `cand/21-fable`.

## How coverage was checked

A script, not kept in the repository, read the two prose lists and both YAML files, built the set of open ids, parsed every `Resolves` line of `specs/ui/decisions.md` and confirmed that each id is resolved once and only once, that every ruling has a ruling, a one-line reason and a deviation line, that ruling numbers run without gaps, that every cross-reference and requirement id exists, and that the override block parses as one list whose ids exist, appear once and carry a usable value and tolerance. The same script generated the four coverage tables above.

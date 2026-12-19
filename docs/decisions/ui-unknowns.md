# UI unknowns for practice exams

[Issue #21](https://github.com/junepark678/ap-cybersecurity-prep/issues/21) · A1.9 · ROOM-CLEAN

The [64 rulings](../../specs/ui/decisions.md) settle 120 distinct requirement IDs.
The independent answers are [Astra at 2e9f7bd](https://github.com/junepark678/ap-cybersecurity-prep/commit/2e9f7bd1bc01505fefdd42afd2801372388402d2)
and [Fable at 1cffb00](https://github.com/junepark678/ap-cybersecurity-prep/commit/1cffb0091bffe4f899e6a11e9699f708aa0ad0c6).
Decision numbers below refer to the reconciled table. The proposals used different numbering.

The [certified inputs and dispositions](../clean-room/wall-log.md#ui-verification-for-20)
and the [exam format](../../specs/exam-format.md) set the constraints. Where several
choices fit, we preferred the one that preserves a student's place, makes a
missed response visible or gives a simpler way back to the work. The existing
[architecture](0001-exam-app-architecture.md) and [desktop shell](0002-tauri-desktop-shell.md)
settle storage and host behaviour. No product fork remains for council review.

## Section starts

The suggested second intro conflicts with [UI-FLOW-17 and UI-BRK-08](../../specs/ui/flow-tools-section-2.md#33-section-clocks).
Both proposals follow **R17**. It supersedes the Section II intro in ADR 0001,
including its phase sketch. Only Section I has an untimed intro. Section II
directions are available in the working view as soon as its clock starts.

| From | Student action or deadline | Destination and clock |
|---|---|---|
| S1 setup | Begin | S2, no time consumed |
| S2 Section I directions | Start | S3, question 1 at 80:00 on a full form |
| S4 or S9 review | Practice Next | S5, clock keeps running, confirmation disabled until checked |
| S5 | Return to section, Close or Escape | Same review page and deadline |
| Section I | Time expires anywhere or student confirms early end from S4 | S6, ten minutes from expiry or confirmation |
| S6 while time remains | Skip Break | S8, part A at 50:00 on a full form |
| S6 at zero | Wait, then Resume Testing Now | Stay at 0:00 until activation, then the same S8 start |
| S8 part E | Next | S9, Section II clock continues |
| Section II | Time expires anywhere or student confirms early end from S9 | S10, work locked and local save status reported |

## Section II alternatives

Both proposals keep the sources on the left and all five prompts and responses
on the right. The [working view](../../specs/ui/decisions.md#section-ii)
uses a draggable divider starting at 50% and limited to 30–70%. The following
choices determine what a student sees while comparing evidence.

| Chosen interaction | Alternative considered | Why the alternative lost |
|---|---|---|
| Independent panes | Single column or separate top-level source and response views | A long scroll or view change would hide the evidence while the student writes. |
| Adjustable width | Fixed equal split | A wide log and a long response need more room at different times. |
| All Sources plus a tab per source | One scrolling list alone | Repeated checks of two separated tables require finding the same rows again. Each tab remembers its own position. |
| All Sources selected on entry (Fable) | First source selected (Astra), source tabs alone or an accordion | The combined view shows the full set in reading order and allows adjacent sources to be compared without switching. |
| Five labelled boxes, one per part | One shared response box | Students would need to maintain headings themselves. Review could miss a blank part or misread a student's labels. |
| Subpart labels typed inside each response | One box per subpart or an extra scratch box | Subparts vary by form, and a sixth editor would obscure which text belongs to the answer. |
| Part menu, adjacent-part controls and five review buttons (Astra) | A “Question 1 of 1” menu, one review cell and a line listing blank parts (Fable) | UI-FLOW-31 offers review by part. A letter opens the exact gap. A single cell requires another search in the prompt pane. |
| No Section II mark (Astra) | Mark the whole question (Fable) | The single mark cannot identify a particular part. UI-MRK-04 permits omission. |
| Review before confirmation | Early-end control in the working view | With S9 present, R10 confines early end to review. Moving forward from E remains reversible. |

## Other differences and resolutions

| Topic | Astra | Fable | Resolution and reason |
|---|---|---|---|
| Measurements, DEC-01 | Replace two measured vertical values and two axes for page assertions | Replace only the measured separator coordinate and supply missing targets | Keep all measured records intact. The 84 px header belongs to the open UI-FRAME-06. UI-HEAD-05 already specifies page centring. Use computed RGB strings for new colour assertions because the harness compares strings exactly. |
| Zoom, DEC-02–03 | App steps of 10 points from 50% to 200%, saved per attempt | Native steps and limits, retained by the window | Follow Fable and ADR 0002. A single zoom operation scales every region together. |
| Code face, DEC-06 | Noto Sans Mono | Roboto Mono | Both are listed candidates. Roboto Mono matches the interface family. B0.4 verifies the distributed fonts and fills the R2 tokens. |
| Focus and pointer feedback, DEC-10–13, DEC-34 | Keyboard-only ring, dark overlays, 12 px Back gap, darker press even when struck | Ring on typing fields too, explicit fills, 16 px gap, no hover on struck choices | Use Fable's field rule, gap and pill colours. Retain feedback on struck choices because selecting one restores it. Use grey fill and underline on text controls. |
| Setup, DEC-18–19 | Choose and a fixed practice mode | Open, name field and a default-on switch | Use Choose with a name field for the footer and the UI-FLOW-37 switch. It makes both review states reachable without changing break eligibility. Other options and results remain with B3.1. |
| Intro and alert, DEC-20, DEC-24 | Short lead above A and red-edged notice with explicit copy | Full-time display on S2, narrow notice with a dark edge and copy brief | Use both the static S2 clock and the lead above A. Keep the narrow notice with a red edge and original wording under #20 F-20. No focus change is needed. |
| Break, DEC-26 | Yellow pill for both actions | Outlined Skip, yellow Resume | Use Fable's two looks in the same position. The change at zero distinguishes voluntary skip from ordinary resume. |
| Recovery and completion, DEC-28–31 | Explicit exit copy, Home and a successful save line | Checkbox warning, Homepage and status for failed writes too | Warn about elapsed time on exit, use Home in the strip and report either storage outcome. A failed save must be visible. |
| Divider and exhibits, DEC-39–41 | 16 px target and 5-point steps, reset per set, horizontal logs | 12 px target and 2-point steps, reset per section, wrap logs | Take the larger target and coarser step with Fable's section lifetime and reset gesture. Horizontal scrolling with pinned numbers preserves log columns. |
| Navigator and review, DEC-42–46 | Lower-left triangle inside each marked cell, explicit guidance | Marker straddling top right, specified card padding and text brief | Use the in-cell triangle per UI-NAV-08, Fable's card dimensions and original two-sentence guidance. The marker stays clear of the current indicator. |
| Annotate, DEC-47–52 | Inactive without selection, four colours, blue underline toggle, red Delete | Selection hint, three colours with edit variants, dark toggle, plain Delete | Use Fable's hint and three named colours. Keep the measured active highlight, distinct pressed button and red Delete. The lower-edge line remains distinguishable from an intentional underline. |
| Reading aids, DEC-16, DEC-53 | Help topic, one-line window in a 40% mask on the reading pane | Visible switch, three lines in a 30% mask across the band | The switch gives a pointer path. Keep three lines of context in the reading pane only. UI-FRQ-15 excludes response fields. |
| Editors, DEC-56–58 | Save on change and finish pending writes on navigation | Growing fields, explicit caps, coalesced writes, failure message | Commit edits immediately, coalesce storage writes and flush on blur or transition. Follow ADR 0001 section 5 for size and failure handling. |
| Shortcuts, DEC-62–64 | Control-comma sequences for all commands | Platform-specific modifier combinations for selected commands and an extra Mac symbols chord | Use one prefix across platforms for app actions. The symbols sequence provides a second path on Mac. Host zoom and native clipboard handling already perform their intended actions. Keep Fable's explicit clipboard refusal path. |

## Deviations and their limits

| Decision | Departure from a known behaviour or appearance | Reason |
|---|---|---|
| DEC-01 | Omit the device status display seen in the shell. | UI-FRAME-07 permits the host to supply it. |
| DEC-16 | Assistive Technology opens the practice view aids panel. | Students can reach Line Reader without a shortcut. Accommodation settings are unavailable. |
| DEC-18 | Replace check-in with home and setup. | Independent practice has no proctor or room codes (R11). |
| DEC-25 | Offer early end on review after acknowledgment. | Practice mode permits finishing before the standard deadline (R10). |
| DEC-26 | Offer Skip Break for the entire running countdown. | User constraint 8 permits skipping the mandatory break and starting Section II immediately (R17). |
| DEC-29 | Resume an interrupted attempt from home. | Local recovery works without proctor assistance. |
| DEC-30 | Report a local save and omit submission and offline submission recovery. | The practice app has no submission service. |
| DEC-64 | Add keyboard alternatives. | A host may consume a documented primary binding. |

The [flow spec](../../specs/ui/flow-tools-section-2.md#10-deviations) treats
no pause, no accommodations and omission of subject-dependent Reference and
Calculator as expected for this exam. DEC-15 differs from the general header
example only. The reference Section II layout and clock start are unverified.

## Coverage and verification

| Input | Distinct IDs added |
|---|---:|
| [Shell Unknowns](../../specs/ui/shell-and-section-1.md#unknowns), first table | 42 |
| Shell state table, 17 rows including two repeated review IDs | 15 |
| [Flow Unknowns](../../specs/ui/flow-tools-section-2.md#11-unknowns), including conditional UI-MORE-10 | 57 |
| Additional open requirements or states from the [shell YAML](../../specs/ui/requirements-shell.yaml) and [flow YAML](../../specs/ui/requirements-flow.yaml) | 6 |
| **Total** | **120** |

Under [#20 E-3](../clean-room/wall-log.md#ui-verification-for-20) the full records
supply UI-TIMER-11 and UI-TIMER-13 (DEC-23), UI-BRK-05 and UI-BRK-07 (DEC-26),
UI-ANN-01 (DEC-47) and UI-LNR-01 (DEC-53).
The complete flow list also includes UI-END-06 and UI-EXT-05. UI-FOCUS-01 is a
measured ring cited between the shell tables and applied in DEC-10.
The [coverage test](../../tests/test_ui_decisions.py) derives the union from
the inputs, checks unique ownership, and validates the decision behind each
supplemental value. Run it with `uv run pytest tests/test_ui_decisions.py`.

The [TypeScript reader](../../app/e2e/support/requirements.ts) loaded 314 records
and applied ten additions from the decisions fence. All 100 measured records
retained their YAML sources. This verifies parsing. Desktop delivery of each
shortcut still needs the platform checks in ADR 0002.

Fable flagged four existing state descriptions in the shell YAML. Both YAML
parsers treat the unquoted colour following a space as a comment, so the
description stops at “(about” for UI-QBAR-04 marked, UI-QBAR-06 on,
UI-CHOICE-01 idle and UI-DIR-04 idle. The [question controls](../../specs/ui/shell-and-section-1.md#5-single-column-question-ui-qcol-ui-qbar-ui-choice)
and [Directions panel](../../specs/ui/shell-and-section-1.md#10-directions-panel-ui-dir)
give the missing detail. The certified files and their measured values remain unchanged.

### Behaviour checks for implementation

The [browser review](../../reviews/app/README.md#dispositions) prompted the
first three checks (F7, F8 and F10). They clarify the practice rulings
without changing the certified measurements.

| Action | Expected outcome |
|---|---|
| Let time expire in a working view and try to edit during the [notice](../../specs/ui/decisions.md#starts-deadlines-and-recovery) | The section is already locked. Timely work survives and late input is rejected. The notice clears automatically after 600 ms in I or 1500 ms in II. The break clock starts at I's deadline. |
| Clear an answer and mark the question within one [save interval](../../specs/ui/decisions.md#saving-answers-and-marks) | Both changes apply immediately. Check the blank and mark in storage after the 250 ms write window. Repeat with immediate navigation to check the forced flush. |
| Invoke [Annotate](../../specs/ui/decisions.md#reading-and-annotation) with no selection, then with a pointer or platform selection | First expect the hint. With text selected, use the keyboard to open the sheet, style, add a note, save, reopen, cancel an edit and delete. Record partial keyboard coverage for initiating a new annotation. |
| Hide at 5:01, cross 5:00 while typing, press the timer shortcut twice | The first press closes the original alert. The second leaves red digits visible and Hide disabled. Focus stays in the response. |
| Exit Section I and return four minutes after its deadline, then repeat with a twelve-minute delay | S6 reads 6:00 in the first case and waits at 0:00 in the second. Section II has its full time on activation. |
| Start an unscheduled break on either review page, then resume | Return to that same review page per #20 E-2. If time expired, advance to S6 or S10 instead. |
| Scroll a log sideways, annotate a row, type in B and switch between two source tabs and All Sources | The row number stays visible. Each tab restores its position, both views share the annotation and part B retains its text and caret. |
| Leave C blank, move from E to review, return to C, then cancel a subsequent early end | Only C was flagged blank. The letter reopens its editor. Cancelling returns to review with the original deadline. |

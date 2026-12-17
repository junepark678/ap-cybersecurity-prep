# Wall gate A1.8 (#20): UI specs, certifier F, round 2

- **Commit reviewed:** `13f9f7600433fd957073a27fe8f6ee31ab0c46da` (head of PR #128, one commit on base `5da9fde44f554ec10f9afd812cc38f289291fa31`). Read with `git show` and `git diff`; no branch was switched.
- **Room:** ROOM-DIRTY-AUDIT, read-only. Nothing in the repository was changed.
- **Dirty inputs read:** `discovery-bluebook-ui.md`, `discovery-bluebook-flow.md`, the images in `bluebook-refs/`, and my round-1 report (`ui-F.md`). Nothing else. I did not read the other certifier's reports or the rulings file.
- **Verdict:** CERTIFY. No blocking finding. All of F-01 to F-19 and G-01 to G-08 are closed at this commit. One new note (F-20) and three editorial observations are open for the judge to close; none fails a wall check.

This report stands alone. It replaces my round-1 report as the certification record for #20.

## Files under certification

The certification covers these blobs. It carries over to a commit on `main` only if the blobs there are identical.

| File | Git blob at the reviewed commit | Lines | Changed by PR #128 |
|---|---|---|---|
| `specs/ui/shell-and-section-1.md` | `92d201837b98b4ab4df2855dff57f120efd73abc` | 326 | yes |
| `specs/ui/requirements-shell.yaml` | `ef5cedc3838740f212020779f486145d93004de2` | 1808 | yes |
| `specs/ui/flow-tools-section-2.md` | `54a769bb58713a43a7b48fcfa4d370a736d8290d` | 381 | yes |
| `specs/ui/requirements-flow.yaml` | `bbf320207ed80a93a5abce81d0ad3626242d1b04` | 2365 | yes |
| `specs/ui/requirements-shell.schema.json` | `45cd44601beb09d3964c91920a18762b74acc5d4` | 117 | no |

The spec files at base `5da9fde` are identical to the files I reviewed in round 1 at `d487547` (`git diff d487547 5da9fde -- specs/ui` is empty), so round-1 evidence for unchanged requirements applies to this commit.

Size of the change: 49 requirements changed and 14 added, none removed. `requirements-shell.yaml` has 121 requirements (28 changed, 2 added); `requirements-flow.yaml` has 193 (21 changed, 12 added).

## Limits of this review

- Documented requirements were checked against the official statements as transcribed in the two discovery files. I did not fetch the official pages.
- The typed-response editor capture (CAP-EDITOR) is not among the reference images. UI-FRQ-05 and UI-FRQ-09 rest on the discovery transcription (`discovery-bluebook-flow.md` line 61).
- I did not run the repository's test suite. I validated both YAML files against `requirements-shell.schema.json` with my own script (0 errors each), and checked that ids are unique, that every source key is defined, and that every id cited in the two markdown files exists in the YAML.
- Pixel measurements use Pillow on the PNG captures at one capture pixel per px. Glyph sizes depend on the darkness threshold by about 1 px.
- Requirements whose basis is `unknown` or `unverified` cannot be checked for accuracy. I checked them for expression and third-party values only.
- Section II arrangement is not publicly documented. Its open design belongs to A1.9 (#21) and is not judged here.

## How I classified findings

As in round 1. BLOCKING means the spec fails a wall check that the issue's Scope names as a condition of certifying: expression (check 1), a retained label that is not an operating label (check 4), or a recorded separator colour sequence or dash rhythm. Accuracy, consistency and wording defects are NOTE. Editorial observations are stale cross-references or leftover phrases that state nothing new about the reference.

## 1. Disposition of round-1 findings

Line numbers are those of the reviewed commit.

### Blocking in round 1

| Id | Requirement | What changed | Check at this commit | State |
|---|---|---|---|---|
| F-01 | UI-CHOICE-06 (`requirements-shell.yaml` 952 to 966; `shell-and-section-1.md` 276) | The numeric border width is gone from statement, options and table. The treatment is marked own design with the width left to A1.9. | No width or colour from third-party code remains. The only colour named is the accent blue of UI-FOOT-05, measured on an official capture; the clone's blue (`discovery-bluebook-ui.md` line 368) does not occur. | Closed |
| F-02 | UI-SPLIT-03 (`requirements-shell.yaml` 1078 to 1089; `shell-and-section-1.md` 282) | The ratio is gone. The second option is now a stimulus pane wider than the question pane, ratio left to A1.9. | No ratio remains in any spec file. The new option runs the opposite way to the third-party token (`discovery-bluebook-flow.md` lines 65 and 111), so it is not derived from it. | Closed |
| F-03 | UI-NAV-08 (`requirements-shell.yaml` 1419 to 1434; `shell-and-section-1.md` 289) | Size and corner placement are gone. Basis is `unknown`, own design, three own placements. The legend icon's measured size moved to the new UI-NAV-13 and is said to belong to the legend. | None of the three options is the third-party placement (`discovery-bluebook-ui.md` line 181), and the third-party size does not occur. UI-NAV-13 (13 by 15 px, #bf2b3f) is confirmed on `ap-csp-question-navigator.png`: solid block x 1013 to 1024 plus one anti-aliased column, y 654 to 668. | Closed |

### Notes in round 1

| Id | Requirement | Check at this commit | State |
|---|---|---|---|
| F-04 | UI-FOCUS-05 (`requirements-shell.yaml` 1807) | The option now gives #eeeeee and cites UI-MORE-05. The hovered row on `ap-csp-more-menu.png` is #eeeeee. | Closed |
| F-05 | UI-FOCUS-01, UI-FOCUS-02 (1718 to 1745) | Values swapped as requested: #9095d1 is the ring colour, #6a6fab its reading over the scrim. Confirmed on `ap-csp-directions-open.png` (#9095d1 on rows y 124 to 126 and 631 to 633; #6a6fab on columns x 35 to 37 and 900 to 902) and on the More ring of `ap-csp-question-view.png` (#9095d1). Remark: the darker reading is not an exact dim of the lighter one in the blue channel, so "dimmed appearance" is the likeliest reading, not a proven one. Both measured values are recorded, so nothing is lost. | Closed |
| F-06 | UI-ANN-01, UI-ANN-18 (`requirements-flow.yaml` 887 to 916, 1083 to 1096); UI-HEAD-09 (`requirements-shell.yaml` 431 to 463) | UI-ANN-18 is now measured on the annotation capture: label mid-grey, no underline. On `ap-csp-annotate-panel.png` the label's modal value is #777777 and rows y 113 to 131 under it hold no bar. The no-selection and selection states are `unverified`. The idle label is near-black (#1c1c1c; #1b1b1b on the reference capture) on the question, More-menu, navigator, directions and reference captures. One leftover phrase remains in the markdown: see E-1. | Closed |
| F-07 | UI-FRAME-01 (`requirements-shell.yaml` 40 to 56) | The clause now lists each overlay. Confirmed: header undimmed and footer dimmed with directions open; annotation sheet reaches the window bottom (y 983 on the 1080 px capture, which includes desktop surround); reference panel covers the footer from x 892. | Closed |
| F-08 | UI-DIR-03 (1640 to 1652) | Now a bold two-line lead plus five blocks of one, one, one, three and three lines. Confirmed on `ap-csp-directions-open.png`: line tops y 160, 184; 244; 274; 304; 334, 358, 382; 412, 436, 460. | Closed |
| F-09 | UI-HEAD-09, UI-NAV-01 | Both statements now name the quantity. UI-HEAD-09: label width 48 px (x 1784 to 1831 on the annotation capture; 1773 to 1820 on the question capture). UI-NAV-01: 4 px gap between the popup's lower edge and the footer separator (last white row y 873, separator top y 878 on `ap-csp-question-navigator.png`). | Closed |
| F-10 | UI-BRK-05 (`requirements-flow.yaml` 561 to 585) | Source is now the proctor guide. Label and start action are documented (`discovery-bluebook-ui.md` line 254; `discovery-bluebook-flow.md` line 47). Placement, size and colour are marked not observed and own design. `official-ap-proctor-guide-break-screen.png` shows only the running countdown, as the statement says. | Closed |
| F-11 | UI-END-01, UI-END-03, UI-END-04 (638 to 694) | Structure corrected: white strip with two links, navy below, heading and one line above the card, illustration and three groups inside it, pill below it. Matches `official-ap-proctor-guide-congratulations.png`. | Closed |
| F-12 | UI-QBAR-08, new UI-QBAR-10 (`requirements-shell.yaml` 829 to 867) | The mark clause is split out as `unverified`, same basis as UI-MRK-05. The answer-saving clause cites a new source key for the official statement transcribed at `discovery-bluebook-flow.md` line 53. Writing on every change is marked as our own rule. | Closed |
| F-13 | UI-HEAD-04, UI-HEAD-06, UI-HEAD-08, UI-QBAR-04 | The four keyboard-focus states are now `unverified` and say that no capture shows a ring there. The state table in `shell-and-section-1.md` (310 to 314) agrees. | Closed |
| F-14 | UI-TIMER-06 (`requirements-shell.yaml` 581 to 590), UI-LNR-02 (`requirements-flow.yaml` 1425 to 1430) | Both are reworded. Neither now shares a run of four or more words with the official sentences. Remark on UI-LNR-02: the new wording adds that the aid holds attention on "a small part of the displayed text", which the cited line does not state; it follows from the tool's name. The same fact as UI-TIMER-06 is still worded close to the source in the flow file: see F-20. | Closed for the two requirements listed |
| F-15 | UI-MORE-03 (`requirements-flow.yaml` 1527 to 1540), UI-HEAD-10 (`requirements-shell.yaml` 464 to 492) | Now measured: right edge 30 px inside the window, level with the underline bar. On `ap-csp-more-menu.png` the panel's last white column is x 1871 of 1902 and the bar ends at x 1869. | Closed |
| F-16 | UI-FOOT-04, UI-HEAD-07, UI-QBAR-06 | Next pill 76 by 38 px, right edge 43 px from the window edge: fill x 1790 to 1865, y 897 to 934 on the 1909 px capture. Tool icons about 11 px: rows y 54 to 65. Eliminator off-state interior white: confirmed. | Closed |
| F-17 | Pairs across the two files | Timer red: UI-TIMER-05 and UI-TIMER-16 are both measured, #c0213e, tolerance 20, same capture. Marked red: UI-QBAR-05 and UI-MRK-02 are both #ab2335, tolerance 16. Elimination and the selected answer: UI-CHOICE-09 now defers to UI-ELM-04, `unverified` in both files. UI-CHOICE-09 no longer takes a length from the 691 px capture; its value is the grey #bfbcbc. UI-TIMER-10's example is now 9:32, which is what `official-ap-proctor-guide-timer-pause-hide.png` shows. | Closed |
| F-18 | UI-ANN-19 (`requirements-flow.yaml` 1097 to 1117) | Basis `unknown`, own design, label and placement left to A1.9, third-party attribution removed. The label kept is a generic working name for the documented delete function. | Closed |
| F-19 | UI-NAV-06 (`requirements-shell.yaml` 1370 to 1386) | The three captions are removed from the `label` field and from every statement, and are described as static explanatory text to be written by us. UI-REVIEW-04, UI-END-05 and both markdown files follow. A search of all four files finds none of the three captions. | Closed |

## 2. Disposition of round-1 walk-through gaps

| Gap | Now covered by | State |
|---|---|---|
| G-01 home and setup screens | UI-FLOW-36, `unknown` with options (`requirements-flow.yaml` 338) | Closed as a recorded unknown |
| G-02 how practice mode is set | UI-FLOW-37 (351) | Closed as a recorded unknown |
| G-03 reference panel | UI-MORE-10 (1609), conditional on UI-HEAD-13; UI-HEAD-08 now points to it. The left edge at 47 percent is confirmed on `ap-csp-reference-sheet-panel.png` (x 892 of 1908). Title, labels and contents are left to us. | Closed |
| G-04 colour and underline controls on the annotation sheet | UI-ANN-25 (1185), UI-ANN-26 (1212), each with states and activation. Sizes confirmed on `ap-csp-annotate-panel.png`: swatch ring x 284 to 307, y 746 to 769; button border x 471 to 494, y 746 to 769. | Closed |
| G-05 help view and shortcut list | UI-MORE-11 (1631) | Closed as a recorded unknown |
| G-06 exit confirmation controls | UI-EXT-05 (1865) | Closed as a recorded unknown |
| G-07 completion-screen header links | UI-END-06 (705) | Closed as a recorded unknown |
| G-08 Section II working view | UI-FRQ-21 (2295); UI-FLOW-18 now separates forward movement from early ending. The decision belongs to A1.9 (#21). | Closed as a recorded unknown |

The PR also adds UI-FLOW-34 (re-entering an unfinished attempt), UI-FLOW-35 (offline submission screens) and UI-KEY-21 (clipboard chords). I did not raise these; each is a recorded unknown or unverified item with options and no reference content.

## 3. Expression check

### 3.1 Separator statement (ruling R2)

**Neither spec file records the separator's colour sequence or dash rhythm.** This holds for all four spec files and the schema at the reviewed commit.

- The separator appears only in UI-SEP-01 and UI-SEP-02 (`requirements-shell.yaml` 1770 to 1796) and section 12 of `shell-and-section-1.md` (243 to 251). PR #128 does not touch them. They give its thickness (2 px), its three places and its function, and say the app draws its own.
- No dash length, gap length, dash count, repeat period or colour order is recorded anywhere.
- Of the four separator colours noted in `discovery-bluebook-ui.md` lines 57 to 58, two do not occur in the specs at all. The other two occur only as the measured colour of a different element (choice border; yellow pills), never tied to the separator.
- Measured on `ap-csp-question-view.png` in round 1 and unchanged: separator rows 104 to 105, 876 to 877 and 193 to 194, 2 px in each place.

### 3.2 On-screen prose and wording overlap

No reference on-screen prose is reproduced. Directions text, review guidance, break rules, completion lines, dialog bodies, break-screen bullets, captions and legend captions are each given by purpose and length with an instruction to write our own. The requirements added by this PR follow the same rule: the two annotation-sheet captions (UI-ANN-25, UI-ANN-26) and the reference panel's title and labels (UI-MORE-10) are not recorded.

Similarity measurements, each spec file against the quoted reference passages in the two discovery files (word tokens, longest shared contiguous run), and against every whole line of the discovery files to catch unquoted passages:

| Spec text | Longest run shared with reference prose | Finding |
|---|---|---|
| UI-FRQ-04 and section 9.1 of `flow-tools-section-2.md` | 9 tokens: the list of editor function names | None. A list of command names. |
| `shell-and-section-1.md` line 159 | 6 tokens: the set sizes | None. Numbers. |
| UI-TIMER-17 (`requirements-flow.yaml` 455); `flow-tools-section-2.md` line 108 | 5 words, with a further 3-word run in the same sentence, against the two official sentences transcribed at `discovery-bluebook-ui.md` line 83 | F-20 |
| UI-TIMER-04 (`requirements-shell.yaml` 561) | 4 words: a time clause containing the number 5 | None. The fact has no other plain form, and the clause order differs from the source. |
| Scattered | 4 words: ordinary phrases that name a position on the page or a screen | None |

Every other run of four or more words is a control label, a shortcut key sequence, a number, or wording shared with the discovery agent's own notes rather than with the reference. The longest runs against whole discovery lines (up to 12 tokens) are shortcut key sequences and the discovery agent's own summary sentences.

No reference product, publisher or exam marks, and no sample name from a capture, occur in any spec file.

### 3.3 Icons, illustrations, decoration

No spec text would let someone redraw a specific icon or illustration. Every icon is given by function, size, colour and state and marked own design. I searched all four files for the shape words that the discovery files use for the reference icons and illustrations; none describes an icon. Text added by this PR was read line by line: the hidden-timer state now says "own-design timer indicator" where it said "clock glyph"; the reference panel's move control is "a handle"; the underline button carries "our own underline glyph"; UI-NAV-13 records a size and a colour only; the completion card's illustration and inner rule are given by role and left to us.

### 3.4 Third-party code and style values

No value that the discovery files attribute to third-party code or to a third-party repository remains in the specs.

- The three round-1 values (F-01, F-02, F-03) are gone, and so is the hover fill of F-04.
- UI-CHOICE-07 and UI-NAV-09 each dropped a hex value that had no official measurement behind it; both are now own design with the value left to A1.9.
- Searched and absent: the clone's blue, black, highlight, eliminator and break-screen colours, its popup width, pane width, padding, divider and shadow values, the second repository's colour and geometry tokens, and any pane ratio.
- Every number the PR adds is confirmed on an official capture (sections 1, 2 and 4).
- The 31 requirements that cite third-party or remembered sources are behaviours or typeface identifications marked `unverified` with options, or own-design unknowns; none carries a code or style value. UI-CHOICE-06, UI-CHOICE-07, UI-SPLIT-03 and UI-NAV-08 carry notes saying that no value comes from a capture or from third-party code, which matches what I found.
- Font family names in UI-TYPE-01 and UI-TYPE-02 are names of standard technologies, marked `unverified`; no finding.

## 4. Accuracy: 25 sampled requirements

**Sampling.** The sample is the one drawn in round 1 with Python `random.Random("gate20:d487547:F")`: 15 from the sorted measured ids, then 10 from the sorted documented ids, from the frame of `measured` and `documented` requirements less those sourced to a project ruling. All 25 ids still exist at the reviewed commit and each still has basis `measured` or `documented` (UI-MORE-03 moved from documented to measured). Eight of the 25 were changed by PR #128 and were checked again on the captures. For the other 17 the requirement is identical in the two commits and the round-1 evidence is carried forward.

| # | Id | Spec value | Measured or checked | Reference pointer | Changed | Result |
|---|---|---|---|---|---|---|
| 1 | UI-DIR-03 | line pitch 24 px, tol 1; bold two-line lead plus five blocks of 1, 1, 1, 3, 3 lines | 24 px within paragraphs; 30 px between single-line paragraphs; structure as stated | `ap-csp-directions-open.png`, text rows y 160 to 473 | yes | PASS |
| 2 | UI-DLG-03 | 251 px, tol 3 | 251 px (rows 363 to 613) | `ap-csp-unscheduled-break-modal.png` | no | PASS |
| 3 | UI-END-02 | #1b2264, tol 4 | #1b2264, modal value of a grid sample | `official-ap-proctor-guide-congratulations.png` | no | PASS |
| 4 | UI-FRAME-01 | 3 bands; overlay clauses | 3 bands; each overlay clause confirmed (F-07 above) | `ap-csp-question-view.png`, `ap-csp-directions-open.png`, `ap-csp-question-navigator.png`, `ap-csp-annotate-panel.png`, `ap-csp-reference-sheet-panel.png` | yes | PASS |
| 5 | UI-FRAME-03 | 75 px, tol 2 | 75 px (separator top y 876, height 951) | `ap-csp-question-view.png` | no | PASS |
| 6 | UI-HEAD-06 | 50 by 20 px, tol 2; centre 22 px above separator | 50 by 20 px (x 924 to 973, y 72 to 91); centre 22.5 px above. Only state wording and one state basis changed. | `ap-csp-question-view.png` | yes | PASS |
| 7 | UI-HEAD-09 | label width 48 px, tol 3; mid-grey and no underline with the sheet open | 48 px; #777777; no bar | `ap-csp-annotate-panel.png` | yes | PASS |
| 8 | UI-NAV-07 | 29 by 29 px, tol 1; pitch 45 and 53 to 54 | 29 by 29 px (x 737 to 765, y 711 to 739); pitch 45 horizontal; 53 vertical (cell tops y 711 and 764; round 1 read 54 at another threshold) | `ap-csp-question-navigator.png` | yes | PASS |
| 9 | UI-NAV-10 | 156 by 32 px, tol 2 | 156 by 32 px (x 876 to 1031, y 819 to 850) | `ap-csp-question-navigator.png` | no | PASS |
| 10 | UI-QCOL-02 | 56 px, tol 2 | 56 px (rows 106 to 161) | `ap-csp-question-view.png` | no | PASS |
| 11 | UI-QCOL-03 | 19 px, tol 3 | separator bottom y 194, first glyph row y 213: 19 px | `ap-csp-question-view.png` | no | PASS |
| 12 | UI-TYPE-06 | cap height 13 px, tol 1 | 13 px on the flat-topped capital; 14 px on the round one | `ap-csp-question-view.png` | no | PASS |
| 13 | UI-TYPE-09 | 22 px, tol 1 | 22 px (line tops y 213, 235, 257, 279) | `ap-csp-question-view.png` | no | PASS |
| 14 | UI-TYPE-10 | cap height 14 px, tol 1 | 13 to 14 px by threshold (y 909 to 922) | `ap-csp-question-view.png` | no | PASS |
| 15 | UI-UBK-03 | #1c1c1c, tol 3 | #1c1c1c | `ap-csp-unscheduled-break.png` | no | PASS |
| 16 | UI-DLG-01 | dialog structure; checkbox and body order by variant | Structure as stated. Checkbox before the single body line on the break dialog; two body paragraphs before the checkbox on the move-on dialog. | `ap-csp-unscheduled-break-modal.png`; `official-ap-proctor-guide-check-your-work-move-on-modal.png` | yes | PASS |
| 17 | UI-ELM-02 | per-choice control outside the right edge | Present on the choice not eliminated; function per the official tools line | `official-quickstart-mc-question-timer-tools.png`; `discovery-bluebook-flow.md` line 83 | no | PASS |
| 18 | UI-FLOW-02 | 4800 s and 3000 s | 80 and 50 minutes | `discovery-bluebook-ui.md` line 33; `discovery-bluebook-flow.md` line 40 | no | PASS |
| 19 | UI-FLOW-20 | unscheduled break from the More menu in the Section I question and review states; clock never stops; Section II open | Clock rule documented. Menu availability is shown by captures, not by the cited document: the open menu on a question, and the More control in the header of the review page. | `discovery-bluebook-flow.md` line 49; `ap-csp-more-menu.png`; `official-ap-proctor-guide-check-your-work-move-on-modal.png` | yes | PASS |
| 20 | UI-FRAME-08 | keyboard zoom in, out, reset | Documented | `discovery-bluebook-ui.md` line 321 | no | PASS |
| 21 | UI-FRQ-05 | order of the twelve functions | Matches the transcribed order | `discovery-bluebook-flow.md` line 61 (capture not available to me) | no | PASS |
| 22 | UI-FRQ-09 | control highlighted while popover open | Matches the transcription | `discovery-bluebook-flow.md` line 61 (capture not available to me) | no | PASS |
| 23 | UI-KEY-06 | mark-for-review keys, both platforms | Match | `discovery-bluebook-ui.md` line 308 | no | PASS |
| 24 | UI-KEY-20 | pause keys, both platforms | Match | `discovery-bluebook-ui.md` line 307 | no | PASS |
| 25 | UI-MORE-03 | right edge 30 px inside the window, tol 2; level with the underline bar within 2 px; shadow, no border | 30 px (last white column x 1871 of 1902); bar ends x 1869; shadow x 1872 to 1878; no border | `ap-csp-more-menu.png` | yes | PASS |

Totals: 25 PASS, 0 values outside tolerance. The three partial passes and the one unverifiable row of round 1 (UI-DIR-03, UI-FRAME-01, UI-MORE-03, UI-HEAD-09) pass now.

### 4.1 Every other changed or added measured or documented requirement

Checked in full, not sampled: 36 requirements outside the sample.

| Id | Claim checked | Evidence | Result |
|---|---|---|---|
| UI-HEAD-04 | keyboard-focus state now `unverified` | No capture shows a ring on this control | PASS |
| UI-HEAD-07 | icon about 11 px (10 to 12) | Icon rows y 54 to 65 on `ap-csp-question-view.png` | PASS |
| UI-HEAD-08 | open-state underline 54 px; focus state `unverified`; pointer to UI-MORE-10 | Bar x 1708 to 1761, rows y 95 to 96 on `ap-csp-reference-sheet-panel.png` | PASS |
| UI-HEAD-10 | dropdown right edge 30 px inside the window | As sample row 25 | PASS |
| UI-TIMER-05 | #c0213e, tol 20, darkest digit pixel | Digit block x 185 to 205, y 8 to 15 on `official-quickstart-mc-question-timer-tools.png`; the darkest pixel by channel sum is #c0213e | PASS |
| UI-TIMER-06 | reworded behaviour | Facts match the transcribed official lines (`discovery-bluebook-ui.md` line 83; `discovery-bluebook-flow.md` line 80) | PASS |
| UI-QBAR-04 | keyboard-focus state now `unverified` | No capture shows a ring on this control | PASS |
| UI-QBAR-06 | off: white interior; on: #4356a6 | Interior #ffffff on `ap-csp-question-view.png`; modal fill #4356a6 on the quick-start capture | PASS |
| UI-QBAR-08 | answers saved on the device, documented | `discovery-bluebook-flow.md` line 53 | PASS |
| UI-CHOICE-09 | eliminated grey #bfbcbc, tol 16; no lengths | Modal light grey #bfbcbc on the quick-start capture | PASS |
| UI-FOOT-02 | `label` field removed; 33 px unchanged | Carried from round 1 | PASS |
| UI-FOOT-04 | 76 by 38 px; right edge 43 px | Fill x 1790 to 1865, y 897 to 934 on the 1909 px capture | PASS |
| UI-NAV-01 | gap 4 px, tol 2 | Last white row y 873, separator top y 878 | PASS |
| UI-NAV-06 | three legend entries; captions not recorded | Count confirmed on `ap-csp-question-navigator.png` | PASS |
| UI-NAV-13 | 13 by 15 px, #bf2b3f | Block x 1013 to 1024 plus one anti-aliased column, y 654 to 668 | PASS |
| UI-FOCUS-01 | #9095d1, tol 8 | Rows y 124 to 126 and 631 to 633 on `ap-csp-directions-open.png`; More ring on `ap-csp-question-view.png` | PASS |
| UI-FOCUS-02 | #6a6fab, tol 8 | Columns x 35 to 37 and 900 to 902 on `ap-csp-directions-open.png` | PASS |
| UI-TIMER-10 | example value 9:32 | `official-ap-proctor-guide-timer-pause-hide.png` | PASS |
| UI-BRK-05 | label and start action documented; control not in the capture | See F-10 | PASS |
| UI-END-01 | screen structure | `official-ap-proctor-guide-congratulations.png` | PASS |
| UI-END-03 | heading and line above the card; three groups | Same capture | PASS |
| UI-END-04 | pill below the card | Same capture | PASS |
| UI-END-05 | legend captions and guidance not recorded | Text only; nothing recorded | PASS |
| UI-DLG-08 | own dialogs follow the move-on order | Own requirement sourced to a ruling; consistent with UI-DLG-01 | PASS (own) |
| UI-ANN-01 | states re-based; sheet-open measured | See UI-ANN-18 | PASS |
| UI-ANN-17 | sheet covers the footer | Sheet bottom at the window bottom on `ap-csp-annotate-panel.png` | PASS |
| UI-ANN-18 | #777777, tol 16; no underline | Label modal #777777, icon darkest #7d7d7d; rows y 113 to 131 empty | PASS |
| UI-ANN-25 | swatch about 24 px, tol 3 | Ring x 284 to 307, y 746 to 769 | PASS |
| UI-ANN-26 | button 24 by 24 px, tol 3 | Border x 471 to 494, y 746 to 769 | PASS |
| UI-MRK-02 | #ab2335, tolerance now 16 | Modal fill of the marked icon on the quick-start capture | PASS |
| UI-LNR-02 | reworded purpose | Matches the documented purpose (`discovery-bluebook-ui.md` line 322); see the remark under F-14 | PASS |
| UI-MORE-10 | left edge 47 percent, tol 1; panel structure | x 892 of 1908 is 46.8 percent; structure as stated; keyboard move route documented (`discovery-bluebook-ui.md` line 217) | PASS |
| UI-UBK-02 | checkbox before the body line | `ap-csp-unscheduled-break-modal.png` | PASS |
| UI-UBK-08 | 146 by 44 px unchanged; activation now names the screen the break was opened from | Size carried from round 1. The return target is our rule; no capture shows it. | PASS |
| UI-UBK-13 | activation now names the screen the dialog was opened from | Our rule; no capture shows it. Label confirmed. | PASS |
| UI-KEY-13 | the key opens or closes the list | `discovery-bluebook-ui.md` line 299 | PASS |

Totals: 36 PASS, 0 outside tolerance.

The other 19 changed or added requirements have basis `unknown` or `unverified` and were checked for expression only: UI-CHOICE-06, UI-CHOICE-07, UI-SPLIT-03, UI-NAV-08, UI-NAV-09, UI-REVIEW-04, UI-FOCUS-05, UI-QBAR-10, UI-FLOW-18, UI-FLOW-34 to UI-FLOW-37, UI-END-06, UI-ANN-19, UI-MORE-11, UI-EXT-05, UI-KEY-21, UI-FRQ-21. None carries reference prose, an icon description or a third-party value.

### 4.2 Values checked outside the sample in round 1 and unchanged

Carried forward; each requirement is identical in the two commits. Confirmed within tolerance on the capture each cites: UI-FRAME-04, UI-FRAME-05, UI-TYPE-04, UI-TYPE-07, UI-TYPE-08, UI-HEAD-02, UI-HEAD-05, UI-QCOL-01, UI-QCOL-04, UI-QBAR-01 to UI-QBAR-03, UI-QBAR-05, UI-QBAR-09, UI-CHOICE-01 to UI-CHOICE-05, UI-FOOT-03, UI-FOOT-05, UI-FOOT-07, UI-NAV-02, UI-NAV-05, UI-DIR-01, UI-DIR-02, UI-DIR-04, UI-ANN-02 to UI-ANN-05, UI-ANN-08 to UI-ANN-13, UI-ANN-23, UI-DLG-02, UI-DLG-04, UI-DLG-05, UI-DLG-11, UI-MORE-04, UI-MORE-05, UI-UBK-05, UI-UBK-06, UI-UBK-12, UI-BRK-02 and UI-TIMER-16.

## 5. Completeness: walk-through of one sitting

Walked at the reviewed commit: home, setup, optional intro, Section I question (plain, marked, eliminator on, annotated with the colour and underline controls, navigator open, directions open, More menu open, help view, shortcut list, reference panel if enabled), five-minute state, unscheduled break and return from a question and from the review page, exit, re-entry and resume, review page, early-end dialog, time-out, break with skip and resume, Section II working view, completion with its header links, offline end, return home.

Items recorded as `unknown` or `unverified` with options are not gaps.

**Gap list: empty.** Every screen, control and state met on the walk has a requirement or a recorded unknown with options. The eight round-1 gaps are closed (section 2).

Smaller observations, not gaps, carried from round 1: where the student's name shown in the footer is entered is not stated, and falls under the open controls of the setup screen (UI-FLOW-36); what the home screen shows for a finished attempt may belong to another spec.

## 6. Retained labels

Every label retained in the four files at the reviewed commit, with its classification. "Operating" means a control name, command name or screen name by which the user operates the program. Requirement ids give where the label is recorded.

**From the reference**

| Label | Requirement ids | Seen on | Class |
|---|---|---|---|
| Section I | UI-HEAD-03, UI-UNK-01 | `ap-csp-question-view.png` | Operating (screen name) |
| Directions | UI-HEAD-04 | `ap-csp-question-view.png` | Operating (control) |
| Hide | UI-HEAD-06, UI-TIMER-11 | `ap-csp-question-view.png` | Operating (control) |
| Show | UI-HEAD-06, UI-TIMER-11, UI-TIMER-12 | official shortcut table (function name); the state itself is unverified | Operating (control) |
| Pause | UI-TIMER-14 | `official-ap-proctor-guide-timer-pause-hide.png` | Operating (control; not built) |
| Reference | UI-HEAD-08, UI-MORE-09 | `ap-csp-question-view.png` | Operating (control) |
| Calculator | UI-HEAD-13, UI-MORE-09 | `official-quickstart-mc-question-timer-tools.png` | Operating (control; not shown) |
| Annotate | UI-HEAD-09, UI-ANN-01 | `ap-csp-question-view.png` | Operating (control) |
| Highlights and Notes | UI-HEAD-12 option | `official-ap-proctor-guide-check-your-work-move-on-modal.png` | Operating (control; variant, option only) |
| More | UI-HEAD-10, UI-MORE-01 | `ap-csp-question-view.png` | Operating (control) |
| Mark for Review | UI-QBAR-04, UI-MRK-01 | `ap-csp-question-view.png` | Operating (control) |
| Option Eliminator | UI-QBAR-06, UI-ELM-01 (lower-case second word in the flow file) | official tool list | Operating (command name of an icon-only toggle) |
| Line Reader | UI-LNR-01 | official tool list | Operating (command name) |
| Undo | UI-CHOICE-09, UI-ELM-03 | `official-quickstart-mc-question-timer-tools.png` | Operating (control) |
| Question N of M | UI-FOOT-03 | `ap-csp-question-view.png` | Operating (control) |
| Next | UI-FOOT-04, UI-REVIEW-06, UI-DLG-13 | `ap-csp-question-view.png` | Operating (control) |
| Back | UI-FOOT-06 | `official-ap-proctor-guide-check-your-work-move-on-modal.png` | Operating (control) |
| Section I Questions | UI-NAV-03 | `ap-csp-question-navigator.png` | Operating (screen name of the popup) |
| Close | UI-NAV-04, UI-DIR-04 | `ap-csp-directions-open.png` | Operating (control) |
| CLOSE | UI-ANN-21 | `ap-csp-annotate-panel.png` | Operating (control) |
| Go to Review Page | UI-NAV-10 | `ap-csp-question-navigator.png` | Operating (control) |
| Check Your Work | UI-REVIEW-02 | `official-ap-proctor-guide-check-your-work-move-on-modal.png` | Operating (screen name) |
| Return to section | UI-DLG-12 | same | Operating (control) |
| Save | UI-ANN-09 | `ap-csp-annotate-panel.png` | Operating (control) |
| Cancel | UI-ANN-22, UI-UBK-13 | `ap-csp-annotate-panel.png`, `ap-csp-unscheduled-break-modal.png` | Operating (control) |
| Help | UI-MORE-02, UI-MORE-06 | `ap-csp-more-menu.png` | Operating (menu command) |
| Shortcuts | UI-MORE-02, UI-MORE-07 | `ap-csp-more-menu.png` | Operating (menu command) |
| Assistive Technology | UI-MORE-02, UI-MORE-08 | `ap-csp-more-menu.png` | Operating (menu command; keeping it is undecided) |
| Unscheduled Break | UI-MORE-02, UI-UBK-01 | `ap-csp-more-menu.png` | Operating (menu command) |
| Exit the Exam | UI-MORE-02, UI-EXT-01, UI-UNK-02 | `ap-csp-more-menu.png` | Operating (menu command) |
| Take Unscheduled Break | UI-UBK-14 | `ap-csp-unscheduled-break-modal.png` | Operating (control) |
| Resume Testing | UI-UBK-08 | `ap-csp-unscheduled-break.png` | Operating (control) |
| Resume Testing Now | UI-BRK-05 | named in the proctor guide and in the running text of `official-ap-proctor-guide-break-screen.png`; the control itself is not in the capture | Operating (control) |
| Return to Homepage | UI-FLOW-19, UI-END-04 | `official-ap-proctor-guide-congratulations.png` | Operating (control) |
| bold, italic, underline, special characters, cut, copy, paste, undo, redo, superscript, subscript, indent | UI-FRQ-04, UI-FRQ-05 | discovery transcription | Operating (command names of toolbar buttons) |
| all, common, currency, Greek, Latin, mathematical, text | UI-FRQ-08 | discovery transcription | Operating (entries of a dropdown the user picks from; reworded) |

**Our own, or not from the reference**

| Label | Requirement ids | Class |
|---|---|---|
| Begin | UI-FLOW-12 | Operating (own control) |
| Skip Break | UI-BRK-07, UI-DEV-01 | Operating (own control) |
| End Section | UI-DLG-14 | Operating (own control) |
| Delete | UI-ANN-19 | Operating (own working name for the documented delete function; final label left to A1.9) |
| Colour | UI-ANN-25 | Operating (own working name for a control; the reference's caption beside the control is not recorded) |
| Underline | UI-ANN-26 | Operating (own working name for a control; the reference's caption beside the control is not recorded) |
| Section II; Section I, Multiple Choice; Section II, Free Response | UI-UNK-01 options | Operating (own candidate screen names) |
| Answer choice; Question number cell | UI-CHOICE-01; UI-NAV-07, UI-REVIEW-05 | Operating (our descriptive names for controls in the `label` field; not on-screen text) |

**Removed since round 1**

| Label | Requirement | Reason |
|---|---|---|
| The three navigator legend captions | UI-NAV-06, UI-REVIEW-04, UI-END-05 | Static explanatory text, not operating labels (F-19). Not recorded anywhere now. |
| Student name | UI-FOOT-02 | Was a descriptive placeholder for run-time text that is not a control. The `label` field is gone. |

**No label is classified "not".** Nothing is left to remove under check 4. The round-1 borderline case no longer exists.

## 7. Open items

### New note

| Id | File and line | Requirement | Claim | Problem | Fix requested |
|---|---|---|---|---|---|
| F-20 | `requirements-flow.yaml` 455 to 456; `flow-tools-section-2.md` 108 | UI-TIMER-17 | The first sentence of the statement: from 5:00 the timer cannot be hidden and an alert is shown. | In that sentence the five words after "the timer" are identical to a run in one official published sentence, and its last three words to a run in another (both transcribed at `discovery-bluebook-ui.md` line 83). This is the same fact and the same defect as UI-TIMER-06 under F-14. The text is unchanged by PR #128 and was in the round-1 commit; I listed only UI-TIMER-06 and UI-LNR-02 then, so the omission is mine. | Reword in our own words, or the judge rules the sentence acceptable as it stands. |

F-20 is a NOTE. It is not on-screen prose, an icon description, a third-party value, a non-operating label or a separator detail, so it fails no wall check and does not block certification under the classification above. A fix would change a certified file and reopen the gate for that file under the protocol's per-file rule.

### Editorial observations

These state nothing new about the reference and need no change for certification.

| Id | File and line | Observation |
|---|---|---|
| E-1 | `flow-tools-section-2.md` 162 | The States row of the Annotate table still reads "No selection (button inactive)". The YAML (UI-ANN-01) and line 159 of the same table now say that this is unverified. |
| E-2 | `flow-tools-section-2.md` 235 | The Persists row of the unscheduled-break table says the student returns to the same question; line 238 and UI-UBK-08 now say the screen the break was opened from. |
| E-3 | `flow-tools-section-2.md` 84, 91, 242 | Three id ranges stop one short of the ids added by this PR (UI-END-06, UI-EXT-05). The requirement index at lines 365 to 381 is correct. |

## 8. Acceptance criteria as seen by this certifier

| Criterion | State |
|---|---|
| Report names the commit reviewed | Yes, at the top, with the blob id of each file |
| 25 sampled ids with a result | Section 4: 25 PASS |
| Walk-through gap list | Section 5: empty |
| Every retained label listed and classified | Section 6: none "not" |
| Pointers to reference screens by name, no embedded images | Yes |
| States that neither spec file records the separator's colour sequence or dash rhythm | Section 3.1 |
| `docs/clean-room/protocol.md` carries the re-certification rule | Present at lines 17 and 19 of that file at the reviewed commit; the file is identical at the base commit (rule landed in #124) |
| Every finding closed or blocking through a linked issue | F-01 to F-19 and G-01 to G-08 closed at this commit. F-20 is open as a non-blocking note for the judge to close or link. |
| Second report; wall-log entries; binding to a `main` commit | Not this certifier's to complete |

VERDICT: CERTIFY
BLOCKING: none
OPEN NOTES: F-20 (non-blocking); editorial E-1 to E-3

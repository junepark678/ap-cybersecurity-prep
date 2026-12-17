# UI certification, round 2 · Astra (X) · [A1.8 / #20](https://github.com/junepark678/ap-cybersecurity-prep/issues/20)

**CERTIFY** for the four spec files reviewed at `13f9f7600433fd957073a27fe8f6ee31ab0c46da`. **APPROVE** [PR #128](https://github.com/junepark678/ap-cybersecurity-prep/pull/128) at that SHA. No blocking findings remain. The 25 sampled requirements pass. All 50 label fields qualify. The judgment applies to these contents only. Certification on `main` still requires the independent second result, file identity checks and wall-log entries.

## Scope and evidence

I compared Git objects at the reviewed SHA with base `5da9fde44f554ec10f9afd812cc38f289291fa31` under ROOM-DIRTY-AUDIT. The base UI tree is unchanged from the first X review at `d487547ce94933217d25603b8fb844795a824a94`. The reviewed `specs/ui` tree is `309a31db30d66dba69da5967013fcc1f53291b25`. All line numbers below refer to the reviewed revision unless marked as discovery evidence.

| Key | Reviewed file | Git blob | Result |
|---|---|---|---|
| S | `specs/ui/requirements-shell.yaml` | `ef5cedc3838740f212020779f486145d93004de2` | CERTIFY |
| SM | `specs/ui/shell-and-section-1.md` | `92d201837b98b4ab4df2855dff57f120efd73abc` | CERTIFY |
| F | `specs/ui/requirements-flow.yaml` | `bbf320207ed80a93a5abce81d0ad3626242d1b04` | CERTIFY |
| FM | `specs/ui/flow-tools-section-2.md` | `54a769bb58713a43a7b48fcfa4d370a736d8290d` | CERTIFY |

The files `specs/ui/README.md` and `specs/ui/requirements-shell.schema.json` were unchanged and included in the expression check. Both YAML files pass `specs/ui/requirements-shell.schema.json`. Across 314 distinct IDs, 251 records are unchanged, 49 revised, 14 new and none removed. S has 121 records including 68 measured and 11 documented. F has 193 including 32 measured and 106 documented. All explicit requirement references resolve. The diff passes the whitespace check.

**Screen key.** Q, N, D, A, M, R, U and B are the AP CSP question view, question navigator, directions open, annotation panel, More menu, reference sheet, unscheduled-break dialog and unscheduled-break screen respectively. Red is the Quick Start multiple-choice timer and tools screen. Break, Move, End, Home, Recovery and Pause are the AP Proctor Guide scheduled break, review with move-on dialog, congratulations, submit-answers home, proctor-permission dialog and pause/hide timer crop. UI and Flow followed by line numbers refer to the supplied UI and flow discovery records. I checked published descriptions through those records. The shared response editor evidence comes from the Statistics response guide, page 1, as recorded at Flow 60–62. No Cybersecurity-specific Section II screen was available.

Coordinates are inclusive and zero-based. I excluded guide callouts and the desktop surround from component bounds. Small guide images support colour and relative placement only. Pixel coordinates in those images locate evidence without establishing target sizes. No reference software was executed and no other reviewer's report was used.

## Expression and provenance

**R2 passes. Neither spec file records the separator's colour sequence or dash rhythm.** The same holds for both Markdown companions and the other UI files. S 1770–1796 and SM 243–251 retain the boundary function, three locations, thickness and independent design instruction. I checked these against Q and UI 55–60.

No copied screen prose, questions, code, CSS, brand artwork, embedded assets or instructions sufficient to redraw a particular reference icon or illustration were found. Directions, review guidance, acknowledgments, break instructions, annotation captions, completion content and editor status are described by role, with new wording or artwork assigned to the project. See S 1370–1386, 1532–1559 and 1640–1657, F 547–560, 638–718, 794–816, 963–981, 1185–1236, 1663–1674, 1718–1730 and 2145–2155.

Repeating the first review's text check on both discovery records gave 129 spans delimited by straight double quotes with at least 10 characters and six alphanumeric tokens. Of 1,016 distinct lowercase six-token sequences, 8 matched the base and 5 matched the revision. Four overlaps form a list of editor operations (F 2121–2123, FM 290), and one gives set sizes (SM 159). The longest match is nine tokens of editor commands. No ten-token match occurred. A second pass over all discovery text found no match longer than 12 tokens. Both 12-token matches were keyboard combinations or their action names. I also compared the screens visually.

The third-party check used the allowed descriptions at UI 51–54, 111, 123–124, 153–154, 165, 174–181, 203–208, 354 and 364–376 and Flow 65 and 111. I did not access clone source trees. All 26 records citing `THIRD-PARTY` are unverified, 13 in each YAML file. None supplies a `value` field. I found no retained code-derived styling values in the descriptions or options.

- **Selection, hover and tools.** S 952–977, 1435–1449 and 1797–1808 remove the unsupported selection width and colour candidates. The reusable blue comes from Q and the hover grey from M (F 1551–1560). S 786–816 has a white idle interior on Q and the active fill sampled on Red. F 1097–1117 keeps a delete function with a working name. Its placement and styling are open.
- **Markers.** S 1419–1434 and SM 197–202 drop the third-party in-cell size and corner placement. N shows the current-question indicator, a separate legend symbol and no marked cell. The red legend symbol alone supports S 1494–1508, with a 13 × 15 px core at x1013–1025, y654–668 and dominant RGB 191/43/63. The in-cell geometry remains a design choice.
- **Panes.** S 1078–1099 and SM 157–165, 282–283 omit the source-specific split ratio and divider dimensions. The 664 px column is independently visible on Q. F 2245–2255 and FM 296–306 retain a possible Section II adjustment range under unknowns. It is a candidate for [#21](https://github.com/junepark678/ap-cybersecurity-prep/issues/21), with no claim that the reference uses it.

## Accuracy sample

I retained all 25 IDs from round one, including all eight previous failures. Fifteen sampled records are unchanged and ten revised. In the basis column, M means measured and D means documented. Two former D records now have measurements. **17 M and 8 D passed.**

| # | ID | Line | Basis | Evidence and result |
|---|---|---|---|---|
| 1 | UI-FRAME-01 | S 40 | M | PASS. Q has three bands. N and D leave the footer visible, A covers it entirely and R covers the right portion. |
| 2 | UI-FRAME-03 | S 67 | M | PASS. Q height 951 minus footer start 876 gives 75 px, target 75 ±2. |
| 3 | UI-HEAD-06 | S 353 | M | PASS. Q x924–973, y72–91 gives 50 × 20 px, target 50 × 20 ±2. Focus here is unverified. |
| 4 | UI-QBAR-01 | S 703 | M | PASS. Q x617–1280, y162–191 gives 664 × 30 px, target 664 × 30 ±1. |
| 5 | UI-CHOICE-01 | S 870 | M | PASS. Q shows four boxes. The first spans x617–1280, y313–361, matching 664 × 49 ±1 px. |
| 6 | UI-CHOICE-04 | S 926 | M | PASS. Q row tops 313, 377, 441 and 505 yield three clear gaps of 15 px, target 15 ±1. |
| 7 | UI-FOOT-03 | S 1178 | M | PASS. Q x872–1025, y898–934 gives 154 × 37 px, target 154 × 37 ±2. |
| 8 | UI-NAV-07 | S 1387 | M | PASS. N cell 2 spans x782–810, y711–739, matching 29 × 29 ±1 px. Pitches 45 and 53 px. Rows hold 10 and 7 cells. |
| 9 | UI-DIR-02 | S 1627 | M | PASS. D at x1510 reads white at y60 and 179/179/179 at y557 and y910. Zero channel error, tolerance 4. |
| 10 | UI-DIR-03 | S 1640 | M | PASS. D has a two-line lead and five body groups of 1, 1, 1, 3 and 3 lines. Multiline pitch is 24 px, target 24 ±1. |
| 11 | UI-QBAR-08 | S 829 | D | PASS. Flow 41, 53 supports answer storage and navigation. Per-change writes are a project rule. S 855 separates mark timing and duration. |
| 12 | UI-FLOW-02 | F 63 | D | PASS. Exam overview, UI 266–270 and Flow 40 give 80 and 50 minutes, or 4,800 and 3,000 seconds. |
| 13 | UI-FLOW-06 | F 101 | D | PASS. Proctor Guide p. 18, Flow 45–47 gives 600 seconds and excludes early start or finish at standard timing. |
| 14 | UI-ANN-08 | F 982 | M | PASS. A notes box x168–914, y780–917 gives 747 × 138 px, target 747 × 138 ±3. |
| 15 | UI-ANN-18 | F 1083 | M | PASS. A darkest label pixel 119/119/119, zero error against tolerance 16. All 1,080 pixels at x1780–1839, y114–131 are white. M and R show underlines. |
| 16 | UI-MORE-03 | F 1527 | M | PASS. M row ends at x1871 in a 1902 px window. Inset 30 ±2 px met. The underline ends at x1869. |
| 17 | UI-MORE-04 | F 1541 | M | PASS. M hovered row y172–227 gives 56 px, target 56 ±2. |
| 18 | UI-DLG-01 | F 721 | D | PASS. U checkbox y442–465 precedes body y498–513. Move has both body groups before its checkbox. |
| 19 | UI-DLG-02 | F 732 | M | PASS. U x506–1405 gives 900 px, target 900 ±3. |
| 20 | UI-UBK-05 | F 1698 | M | PASS. B countdown box x347–620, y421–563 gives 274 × 143 px, target 274 × 143 ±3. |
| 21 | UI-BRK-05 | F 561 | D | PASS. Break shows a running countdown. Flow 46–47 and UI 254 support the subsequent manual start. The style and placement are project choices. |
| 22 | UI-END-03 | F 664 | D | PASS. End has heading y38–50 and status y63–70 above the card at y85–207. The card contains an illustration and three guidance groups. The action sits below at y222–240. |
| 23 | UI-KEY-06 | F 1928 | D | PASS. Published shortcuts, UI 308. Both Windows bindings and the Mac binding match, 3/3. |
| 24 | UI-FRQ-04 | F 2117 | D | PASS. Shared editor, Flow 60–61. All 12 operations and the row above the response area agree. |
| 25 | UI-TIMER-16 | F 436 | M | PASS. Red minimum RGB sum at x180–209, y5–19 gives 192/33/62. Zero error, per-channel tolerance 20. |

### Other revised measurements

- Q tool icons have dark cores 11, 12 and 10 px high. Label centres are about 181, 112 and 56 px from the right. The Annotate label on A is 48 px wide using channels below 192 (S 384–400, 431–463). A's two new sheet controls each span 24 × 24 px at y746–769 (F 1185–1236).
- Q forward button fill spans x1790–1865, y897–934 including edge pixels within 18 channel levels of the solid fill. That gives 76 × 38 px and a 43 px inset. Including the outer edge gives 78 × 40 px, still within tolerance (S 1209–1236). N has four intervening rows at x1142 between popup and footer boundary (S 1297–1312).
- Q and the horizontal ring on D read 144/149/209. The vertical edge against D's dimmed field reads 106/111/171 (S 1718–1744). The other four controls without captured rings are marked unverified at S 324, 372, 418 and 757.
- Red independently supports the timer, mark and eliminator samples at S 566–580, 775–816 and F 1362–1374. Mark red is 171/35/53. Active eliminator fill is 67/86/166. An eliminated border at y134 reads 187/183/183, at most 5 levels from the approximate grey at S 988–1022, tolerance 16. The small image supplies no length requirement for the strike or the individual control. F 1290–1312 keeps selection effects open.
- R starts at x891 of 1908, or 46.7%, within the 47 ±1 percentage point target (F 1609–1630). Pause supports the single-digit minute example at F 366–373.

## Label inventory

All 21 S fields and 29 F fields are listed here, grouped by exact string, including repeated uses. The 38 distinct case-sensitive names are operating labels. A screen name identifies a navigation destination or the active exam section. Working names identify actual controls without asserting that their wording was captured. Numbers after the file key are requirement start lines.

| Retained label | Classification | Occurrences |
|---|---|---|
| Section I | Operating screen name | S 295 |
| Directions | Operating toggle | S 309 |
| Hide | Operating toggle | S 353, F 374 |
| Reference | Operating panel control, conditional | S 401 |
| Annotate | Operating tool | S 431, F 887 |
| More | Operating menu | S 464, F 1491 |
| Mark for Review | Operating toggle | S 739, F 1338 |
| Option Eliminator | Operating toggle | S 786 |
| Option eliminator | Operating toggle | F 1239 |
| Answer choice | Operating target, dynamic letter | S 870 |
| Undo | Operating action | S 988, F 1273 |
| Question N of M | Operating menu control, dynamic counts | S 1178 |
| Next | Operating action | S 1209, 1580, F 852 |
| Back | Operating action | S 1248 |
| Section I Questions | Operating navigator screen name | S 1325 |
| Close | Operating dismissal | S 1340, 1658 |
| Question number cell | Operating target, dynamic number | S 1387, 1560 |
| Go to Review Page | Operating action | S 1450 |
| Check Your Work | Operating review screen name | S 1522 |
| Begin | Operating action, project | F 157 |
| Return to Homepage | Operating action | F 233, 679 |
| Pause | Operating action, accommodation only | F 416 |
| Resume Testing Now | Operating action | F 561 |
| Skip Break | Operating action, project | F 594, 2310 |
| Return to section | Operating action | F 838 |
| End Section | Operating action, project | F 868 |
| Save | Operating action | F 992 |
| Delete | Operating action, working name | F 1097 |
| CLOSE | Operating dismissal | F 1130 |
| Cancel | Operating action | F 1156, 1782 |
| Colour | Operating swatch, working name | F 1185 |
| Underline | Operating toggle, working name | F 1212 |
| Line Reader | Operating tool | F 1404 |
| Assistive Technology | Operating menu entry, conditional | F 1577 |
| Unscheduled Break | Operating entry and screen name | F 1647 |
| Resume Testing | Operating action | F 1731 |
| Take Unscheduled Break | Operating action | F 1794 |
| Exit the Exam | Operating action | F 1811, repeated in the option at F 2364 |

The following inventory also covers variants, selectable values, screen names and action names outside the label fields. It includes generic descriptions of control functions so they cannot be mistaken for prescribed screen copy.

| Names and variants | Classification | Pointers |
|---|---|---|
| Show, Highlights and Notes, Calculator, Reference Sheet | Operating toggles, tools or panel names, including unverified variants | S 366, 504–525, F 374–406, FM 226, 280 |
| Section / Section II / Section I part / Section I, Multiple Choice / Section II, Free Response | Operating screen-name patterns and candidates | S 295–308, F 2345–2355 |
| Home, setup, Section I intro, question view, question menu, question navigator, review page, scheduled break, Section II working view, completion, early-end confirmation | Operating screens, menu and dialog names | SM 169–220, FM 74–91 |
| Choose, Start, Forward, Confirm, Return, Skip, Resume, Exit, submit, return-home, early end, acknowledgment checkbox | Operating actions and targets | F 120–128, 184–232, 311–362, 705–718, FM 74–91, 141–145, 233 |
| Help, Shortcuts, shortcut list, move, expand all, collapse all, section toggle | Operating entries or panel commands | F 1512–1526, 1561–1576, 1609–1644, 1992–2000 |
| A, B, C, D, E, question numbers, part letters, select, deselect, eliminate, restore, eliminator mode | Operating targets and commands | S 870–899, 1387–1418, FM 256–270, 304 |
| Highlight colour, underline style, notes, Zoom in, Zoom out, reset, move focus, dismiss alert | Operating settings, field or commands | F 973–981, 1457–1475, 1890–1927, FM 159–164, 209 |
| Bold, italic, underline, superscript, subscript, indent, undo, redo, cut, copy, paste, special characters, insert symbols, focus toolbar | Operating editor commands | F 2001–2055, 2076–2087, 2117–2144 |
| Category, all, common, currency, Greek, Latin, mathematical, text, glyph choices | Operating selector and selectable values | F 2163–2175 |
| All sources, source tabs, parts menu, code-style toggle, scratch area | Operating candidates for source or response controls | F 2213–2233, 2284–2307, FM 302–313 |

**No static labels were retained.** S 1165–1177 and SM 173 describe runtime identity without a fixed label. S 1370–1386, 1546–1559, SM 192–196, 212–216 and F 695–704 describe three navigator key entries and two review key entries by purpose. Internal state identifiers, runtime values, typeface names, keyboard chords and timestamps are data. The static captions beside the two sheet controls are absent.

## Disposition of the first review

All nine blockers are closed by [#128](https://github.com/junepark678/ap-cybersecurity-prep/pull/128) at the reviewed SHA.

| ID | Evidence of closure |
|---|---|
| X01 | The identity label and literal legend captions have been removed. See the label inventory, Q, N and Move. |
| X02 | S 40–51, SM 44–50, F 1074–1082 and 1609–1620 distinguish dimming from partial and full coverage. See sample 1. |
| X03 | S 1640–1657 and SM 224–230 now count the lead and five body groups independently. See sample 10. |
| X04 | S 829–842, 855–867, SM 136–137 and F 1390–1401 separate documented answer saving, practice writes and unverified mark lifetime. See Flow 53 and UI 143. |
| X05 | S 431–463, SM 87–92, F 887–913, 1083–1096 and FM 159 distinguish A from the underlines in M and R. Selection gating is unverified. |
| X06 | S 464–472, F 1527–1540 and FM 226 agree on the menu inset and button anchor. See sample 16. |
| X07 | F 721–731, 783–806, 1663–1674 and FM 141, 238 distinguish both dialog orders and the project's own pattern. See sample 18. |
| X08 | F 561–585 and FM 125–127 separate post-countdown activation from unseen styling. The independent practice skip remains. See sample 21. |
| X09 | F 638–694 and FM 131 distinguish the top strip, heading and status, card contents and external action. See sample 22. |

- **N1 closed.** F 1143–1155 and 1185–1236, FM 155–161, 346 and 370 cover the unsaved-close case and both new controls through UI-ANN-26.
- **N2 closed.** F 219–231 and FM 79–90 separate ordinary S8 to S9 movement from early ending through S5. F 242–250 and 1761–1771 leave the Section II unscheduled break open. No Section II arrangement is decided here.
- **N3 closed** by merged [#124](https://github.com/junepark678/ap-cybersecurity-prep/pull/124). `docs/clean-room/protocol.md` lines 17–19 require dirty-only intake of new captures, sanitizer revision, independent re-certification of changed files at their main commit before clean use and fresh per-file log rows retaining earlier history.

## Sitting walkthrough and gap list

I traced a timed sitting, then the optional and interrupted paths. The following table records all six prior gaps, including the choices still assigned to #21. No additional unrepresented stage or control was found in the in-scope walk.

| Stage and path | Requirements and gap disposition |
|---|---|
| Entry to S0, S1, optional S2 and S3 | F 137–175, 260–273, 338–362, 2333–2342. Reference check-in is explicitly excluded. Choose an exam and options, begin, optionally pass the intro and start the first clock. Home, setup and mode choices are registered. |
| S3 individual and set questions | SM 42–182 and 224–251. Inspect directions, move focus, select or change answers, eliminate, restore, mark and revisit. **G2 covered.** S 401–409, 515–525 and F 1599–1630 cover the optional R panel, movement, dismissal, global expansion and collapse, and per-section toggles. Availability stays open. |
| S3 tools, menu, clock and navigator | FM 104–114, 151–226, 254–280 and SM 184–207. Hide and show time, encounter and dismiss the five-minute alert, annotate, save, cancel or close, zoom, use the reading aid and jump by number. **G3 covered.** F 1631–1644 and 1992–2000 include dismissal, return and the F1 toggle (UI 299). The other dismissal choices remain open. |
| S3 to S4 and S5 | F 168–194, 783–816, 838–884, 2321–2332 and FM 77–80. Enter review from the navigator or last question. Return by number or Back, cancel the early-end dialog, confirm after acknowledgment in practice, or let the clock expire. |
| O1 from a question or review | F 242–259, 1647–1808 and FM 88–90, 232–240. **G4 covered.** Cancel and resume explicitly return to the originating screen and position as applicable. Expiry still advances. M shows the expanded menu on a question. Review availability relies on the shared menu and retained header in Move and UI 190, 224–237. No capture demonstrates a review-origin round trip. |
| O2 exit and interrupted attempt | F 311–323, 491–501, 1811–1878 and FM 74, 91–102, 252. **G1 covered.** The S0 re-entry choice is distinct from starting a new sitting and conditional on retention. Recompute from stored deadlines, including elapsed break time and final expiry. The reference Recovery permission step is excluded at F 586–593. |
| S6 directly to S8 | F 195–218, 516–637, 2310–2320 and FM 80–82, 95. The walk covers immediate practice skip and manual resume after 600 seconds. Both start the second clock on entry. S7 is retired. |
| S8, possible S9, confirmation or timeout | F 219–231, 274–285, 2076–2307 and FM 282–313. Type, format, use the character picker, autosave and revisit parts where available. **G5 covered.** F 2076–2087 and FM 280 register all three clipboard commands and the platform-key or native alternatives. Flow 62 supplies no specific chords for them. Layout, part movement, review and conditional tools remain for #21. |
| S10 to S0 | F 120–128, 233–241, 324–337, 638–718 and FM 131. **G6 covered.** End distinguishes the saved-attempt return action from optional header links. Flow 51 and Home distinguish the incomplete-submission state from subsequent submission. The local app has an explicit offline scope without a network service. |

**Reading limits.** FM 162 abbreviates the no-selection state. FM 159 and F 895–904 expressly qualify it. FM 235 describes only the question-origin return. FM 238 and F 1740–1742, 1791 explicitly cover review. FM 91 traces the resumable exit branch, with the alternative recorded at F 311–323 and 1828–1836. These summaries do not remove the more specific requirements or settle open choices.

## Gate handoff

This is one independent content judgment for [#20](https://github.com/junepark678/ap-cybersecurity-prep/issues/20). There is no open X finding requiring a new blocking issue. The gate owner must verify the independent reports and compare each resulting file on `main` with its reviewed blob before recording certification. Changed contents reopen the affected file's gate. The owner records each certified file, main commit, sanitizer, both certifiers and result in `docs/clean-room/wall-log.md`. This report makes no claim of a completed main binding or log update. I made no product, repository or GitHub changes.

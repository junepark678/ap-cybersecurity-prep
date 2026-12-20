# Screens and assets audit of rc-1 (Fable, dirty room) (#101)

Read-only comparison of the release candidate's screens, own artwork and catalogue text with the reference
materials. Nothing in the product was changed. Whether any similarity below is lawful is the owner's decision; this
report gives facts, measurements and classes only.

## 1. Header

| Item | Value |
|---|---|
| Audited commit | `b06755f29361850a8ab27b9c5cc7943c43bd2cab` |
| Tag | `rc-1` |
| Candidate record | `release/CANDIDATE.md` in commit `64e7c1ab99906dbb6c0046d5991a81e9e1df28b4` (branch `release/rc-1`) |
| Private artifacts | `/home/june/.cache/apcy-rc1` (read in place or through scratch copies; never written) |
| Audit date | 2026-12-20 |
| Auditor | Fable (Claude), dirty-room comparison auditor |

### 1.1 Checksums before and after

| Check | Before (2026-12-20T06:45:02Z) | After (2026-12-20T07:07:46Z) |
|---|---|---|
| `git rev-parse rc-1^{commit}` | `b06755f29361850a8ab27b9c5cc7943c43bd2cab` | `b06755f29361850a8ab27b9c5cc7943c43bd2cab` |
| SHA-256 of `release.zip` | `f0569ace313b5e506076a1fc798953e723f79ca904cca6b1ed24740fc035adcf` | `f0569ace313b5e506076a1fc798953e723f79ca904cca6b1ed24740fc035adcf` |
| SHA-256 of the AppImage | `8317d72b28071d624b8ff9ac6ff52064fafc00d087bdc92cb2ffa692df6dd74f` | `8317d72b28071d624b8ff9ac6ff52064fafc00d087bdc92cb2ffa692df6dd74f` |

**The three values are identical before and after.** Both artifact values equal the ones in the candidate record. The
AppImage inside the ZIP is byte-identical (`cmp`) to the standalone AppImage. All unpacking was done on copies in my
scratch folder; the AppImage was unpacked with `unsquashfs` and never executed.

### 1.2 References used

All references are outside the repository and were read in place. No reference image was copied into the repository
or this report, and no reference code was built, installed or run.

| Reference | Path | Notes |
|---|---|---|
| Reference screenshots (31 PNG files) | `/tmp/claude-1000/-home-june-ap-cy/d4bdb68c-0949-4167-9f7b-754db5d2e322/scratchpad/bluebook-refs/` | 20 captures of the real exam app and its guides, and 11 `clone-ggsno-*.png` icon files |
| Discovery note, screens | `/tmp/claude-1000/-home-june-ap-cy/d4bdb68c-0949-4167-9f7b-754db5d2e322/scratchpad/discovery-bluebook-ui.md` | read in full |
| Discovery note, flow | `/tmp/claude-1000/-home-june-ap-cy/d4bdb68c-0949-4167-9f7b-754db5d2e322/scratchpad/discovery-bluebook-flow.md` | read in full |
| Third-party clone | `ggsno/Digital-SAT-simulator-client`, commit `5d8e07c5` (as recorded in the screens discovery note, source S12) | only its 11 icon PNGs in the screenshots folder were looked at; no clone source was at a named path and none was read |

### 1.3 Our side

| Material | Where |
|---|---|
| Clean spec | `specs/ui/shell-and-section-1.md`, `specs/ui/flow-tools-section-2.md`, `specs/ui/decisions.md` at rc-1 |
| Screens | kept e2e screenshots, `/home/june/.cache/apcy-rc1/app-e2e/chromium-http/screenshots/` (555 files); no new run was made |
| Own artwork | `app/src/assets/own/` (37 icons and 2 artwork drawings) |
| Text catalogue | `app/src/text/catalogue.ts`, `gallery.ts`, `block-gallery.ts`, `editor-lab.ts`, `symbols.ts` |
| Built web files | `/home/june/.cache/apcy-rc1/app/release-dist` (71 files) and `app/dist` |
| Release bundle | scratch copy of `release.zip` (191 members, 172 PDFs) |
| Desktop package | scratch copy of the AppImage, unpacked (1,308 files) |
| Desktop evidence | `/home/june/.cache/apcy-rc1/desktop/matrix/*/result.json` |

### 1.4 Method and parameters

- **Tools.** Python 3.14 with Pillow 13, run with `python3 -I`; `unsquashfs`, `rsvg-convert`, `pdfinfo`,
  `pdftotext`, `sha256sum`, `git grep`, `grep`. All scripts and intermediate files stayed in my scratch folder.
- **Screen pairs.** Where a reference capture and our screenshot have the same viewport (1909 x 951 for the question
  view), positions were compared directly. Otherwise positions were compared relative to the header and footer rules
  or as a fraction of the viewport.
- **Sizes.** Run lengths of exact colours along probe rows and columns, and bounding boxes of exact colours with a
  tolerance of 8 to 12 per channel. Values are in CSS px at scale 1.
- **Colours.** The most frequent exact colour inside each element, as six-digit hex.
- **Ratings.** *match*: the same element set and order, sizes within 3 px, colours identical. *close*: the same
  structure with small differences in size, wording or one element. *different*: another arrangement or element
  set. *not rated*: no reference capture exists for the screen.
- **Icons.** Each of our SVG files was rendered with `rsvg-convert` and compared with a crop of the nearest reference
  icon. Both were reduced to 48 x 48 ink masks, scaled to the same bounding box. The table gives the
  intersection over union (IoU) of the masks, plain and after a 5 px dilation. The class rests on looking at the
  pair, with the IoU as a guide: stock pictograms score high whoever draws them.
- **Text.** Every string in the four catalogue files was parsed (768 strings). A string is *prose* when it has five
  or more words, or three or more words and ends with a sentence mark; 310 strings are prose. Each was compared with
  a corpus of 120 reference strings taken from the captures and the two discovery notes. The corpus stayed in
  scratch. Per string, against its nearest reference string:
  - *run*: the longest run of consecutive words shared with a reference string;
  - *content*: Jaccard overlap of stemmed content words (stop words removed, numbers normalised), against reference
    strings of five or more words;
  - *ratio*: `difflib.SequenceMatcher` ratio on the normalised word strings.
- **Text classes.** *too close*: identical to a reference sentence of five or more words; or a shared run of six or
  more words holding at least two content words; or content overlap of 0.80 or more with a reference sentence of five
  or more words. *generic*: a shared run of four or more words, content overlap of 0.50 or more, ratio of 0.60 or
  more, or identity with a short reference label, where the overlap is stock functional phrasing. *original*:
  anything else.
- **Mark search.** Case-insensitive search for `College Board`, `CollegeBoard`, `Bluebook`, `BigFuture`,
  `Advanced Placement`, `apcentral`, `apstudents`, and word-bounded, case-sensitive `AP`, `APCSP`, `SAT`, `PSAT`,
  `CEEB`, in tracked source, tracked file names, built web files, the unpacked AppImage, the unpacked ZIP, PDF
  metadata and PDF text. Logos were checked by viewing our icon and artwork files.

## 2. Result in brief

| Severity | Count | Ids |
|---|---|---|
| blocking | 1 | F-01 |
| should-review | 6 | F-02 to F-07 |
| note | 7 | F-08 to F-14 |

- The separator passes ruling R2: same placement and function, our own colours and our own dash rhythm.
- No owner mark and no logo is in the built app, the AppImage, the ZIP or its PDFs.
- No icon or illustration is classed too close.
- One catalogue string is classed too close: the autosave caption (F-01).

## 3. Fidelity table

One row per state in the clean spec's flow list (`specs/ui/flow-tools-section-2.md`, section 3.2), then the overlays
and the tools. Our evidence names are files in the kept `chromium-http/screenshots` folder. Reference evidence
names are files in the reference screenshots folder.

| Screen | Our evidence | Reference evidence | Layout | Control set | Labels | Order | Sizes | Colours |
|---|---|---|---|---|---|---|---|---|
| S0 Home | `visual--home-1920x1080` | `ap-qrg-dashboard`, `official-quickstart-choose-practice`, `ap-test-preview-chooser` | different | different | different | different | different | different |
| S1 Setup | `home--setup` | none | not rated | not rated | not rated | not rated | not rated | not rated |
| S2 Section I intro | `directions--intro-section-I-1920x1080` | none | not rated | not rated | not rated | not rated | not rated | not rated |
| S3 Section I question view | `question--geometry-question-1`, `frame--shell-geometry-question-2-1909x951` | `ap-csp-question-view` | match | close | match | match | match | match |
| S4 Section I review page | `sittings--01-review-page` | `official-ap-proctor-guide-check-your-work-move-on-modal`, `ap-csp-question-navigator` | match | match | close | match | close | match |
| S5 Early-end confirmation | `break--early-end-dialog` | `official-ap-proctor-guide-check-your-work-move-on-modal` | close | match | close | match | close | close |
| S6 Scheduled break | `break--break-1920x1080` | `official-ap-proctor-guide-break-screen` | close | close | close | match | close | match |
| S7 (retired) | none | none | not rated | not rated | not rated | not rated | not rated | not rated |
| S8 Section II working view | `workspace--s8-viewport-1920x1080` | none among the named references | not rated | not rated | not rated | not rated | not rated | not rated |
| S9 Section II review | `workspace--s9-review` | none | not rated | not rated | not rated | not rated | not rated | not rated |
| S10 Completion | `completion--completion-1920x1080` | `official-ap-proctor-guide-congratulations`, `official-quickstart-all-finished` | close | match | close | match | close | match |
| O1 Unscheduled break, dialog | `more--unscheduled-break-dialog` | `ap-csp-unscheduled-break-modal` | match | match | close | match | match | close |
| O1 Unscheduled break, screen | `more--unscheduled-break-view` | `ap-csp-unscheduled-break` | different | close | close | match | match | match |
| O2 Exit confirmation | `more--exit-dialog` | none | not rated | not rated | not rated | not rated | not rated | not rated |
| Directions panel | `directions--panel-open-section-I-1909x951` | `ap-csp-directions-open` | match | match | match | match | close | match |
| Question navigator | `navigator--navigator-open-1909x951` | `ap-csp-question-navigator` | match | match | close | match | match | close |
| Mark for Review | `question--marked` | `ap-csp-question-view`, `official-quickstart-mc-question-timer-tools` | match | match | match | match | close | match |
| Option eliminator | `eliminator--one-eliminated` | `official-quickstart-mc-question-timer-tools`, screens discovery note | match | close | match | match | close | match |
| Annotation sheet | `annotate--sheet-new` | `ap-csp-annotate-panel` | match | match | close | close | match | match |
| More menu | `more--menu` | `ap-csp-more-menu` | match | match | match | match | match | match |
| Timer, shown | `question--geometry-question-1` | `ap-csp-question-view`, `official-ap-proctor-guide-timer-pause-hide` | match | match | match | match | match | close |
| Timer, hidden | `timer--timer-hidden` | none (the notes name the action only) | not rated | not rated | match | not rated | not rated | not rated |
| Timer, five-minute notice | `timer--timer-warning-message` | none | not rated | not rated | not rated | not rated | not rated | not rated |
| Shortcuts view | `more--shortcuts-view` | screens discovery note, section 15 (text only) | not rated | match | close | not rated | not rated | not rated |
| Help view | `more--help-view` | none | not rated | not rated | not rated | not rated | not rated | not rated |
| Assistive Technology view | `more--assistive-view` | none | not rated | not rated | not rated | not rated | not rated | not rated |
| Split layout | `split--set-question-1-1920x1080` | none | not rated | not rated | not rated | not rated | not rated | not rated |
| Line reader | `reader--stem-on` | none | not rated | not rated | not rated | not rated | not rated | not rated |
| Response editor and special characters | `workspace--s8-viewport-1920x1080`, `editor--special-characters-popover` | flow discovery note, section 3 (text only) | not rated | match | match | not rated | not rated | not rated |

### 3.1 Measurements behind the ratings

**S3 question view** (both 1909 x 951).

| Element | Ours | Reference |
|---|---|---|
| Header rule to footer rule | y 84 to 876 | y 104 to 876; the extra 20 px is the host title strip, which we leave to the host (DEC-01) |
| Footer height | 75 px | 75 px |
| Question bar | 58 px below the header rule, 30 px tall, `#eeeeee` | the same |
| Rule under the bar | 2 px, directly under the bar | the same |
| Number box | 26 px wide, `#1c1c1c` | the same |
| Answer column | 664 px wide, centred on the page axis (x 623 to 1286) | 664 px wide (x 617 to 1280) |
| Choice boxes | 49 px tall, 64 px pitch, border `#464646` | the same |
| Question pill | 154 x 37, `#1c1c1c` | the same |
| Next pill | 76 x 38, `#006abd` | about 78 x 38 to 40, `#006abd` |
| Hide pill | 50 x 20 | 50 x 20 |
| Section title | starts at x 34, 56 to 57 px above the rule | the same |
| Tool labels | 27 px above the rule | 24 px above the rule |
| Tool set | Annotate, More | one more tool at the left of these two (omitted by DEC-15) |
| Device readout | none (DEC-01) | present |
| Focus ring | `#9095d1` | `#9095d1` |

**S4 review page.** The title, the card with a heading, a legend and a number grid, and the footer with the name,
Back and Next are all present on both. The reference capture is small (582 x 436) and from the other exam family, so
sizes are rated close. Our instruction sentence, legend captions and the corner mark on marked cells are our own.

**S5 early-end confirmation.** Our dialog is 900 x 251 with a warning triangle outline in `#c0213e`, a title, two
body paragraphs, a checkbox, the link "Return to section" and the pill "End Section". The reference's move-on dialog
has the same parts in the same order, with a different status icon and a different pill label. Scrim: ours
`#323232`; the small reference capture reads about `#555555`. This screen exists in practice mode only (section 4).

**S6 scheduled break.** Background `#111111` on both. Both have an outlined countdown box at the left; a heading, a
sentence, a lead-in and a five-item numbered list at the right; and the name at the bottom left. Ours adds the Skip
Break pill (section 4) and has no device readout (DEC-01). The reference capture is 477 x 358, so sizes are rated
close. All text is our own.

**S10 completion.** Background `#1b2264` on both. Both have a white top strip with a help link at the left and a
home link at the right, a white card with an illustration, and a yellow pill labelled "Return to Homepage". Our card
is 880 x 415 and arranges three titled guidance groups under horizontal rules; the reference card arranges its text
differently. Pill: ours 169 x 44, `#ffd832`; the reference capture reads `#fedb00`. Heading, guidance text,
illustration and background motif are our own.

**O1 unscheduled break, dialog.** Panel 900 x 251 on both; top edge at 0.380 of the viewport height (ours) and 0.383
(reference); scrim `#323232` on both. Disabled pill: ours `#e6e6e6`, reference `#eeeeee`. Title: ours bold, about
18 px; reference regular, about 24 px (F-12). Title and body text are our own; "Cancel" and "Take Unscheduled Break"
are the same.

**O1 unscheduled break, screen.** Background `#1c1c1c`, left box 274 x 143 at x 346 (ours) and 347 (reference), and
"Resume Testing" pill 146 x 44 in `#ffd832` on both. The right-hand group differs in placement: our pill starts at
x 735 of 1920 (38.3 percent of the width); the reference's starts at x 996 of 1904 (52.3 percent). The reference
shows the student's name at the bottom left; ours shows nothing there (0 bright pixels in the bottom-left region,
against 567). See F-02.

**Directions panel.** White panel 862 px wide on both; 600 px tall (ours) and 590 px (reference). Scrim `#b3b3b3`
on both, with the header left undimmed on both. Close pill: ours 84 x 39, reference 82 x 38, `#ffd832`. The
directions text is our own package text (section 7.4).

**Question navigator.** Panel 492 px wide on both. Cells 29 x 29 at 45 px pitch with a dashed outline on both;
hairlines `#a9a9a9` on both. The review pill is 124 x 32 (ours) and 156 x 32 (reference) with the same label. Our
legend captions are "Open now", "No answer" and "Marked"; the reference uses other words. Answered cells are solid
`#006abd` in ours (DEC-42), and a marked cell carries our own 8 x 8 corner triangle.

**Mark for Review and option eliminator.** The size of the mark icon itself was not measured, so sizes are rated
close. Marked red `#ab2335`, eliminator-on blue `#4356a6` and eliminated grey
`#bfbcbc` are the same on both. Our per-choice elimination control is drawn as a prohibition sign; the reference
uses a different drawing. "Undo" is the same label.

**Annotation sheet.** Sheet 300 px tall, title bar 44 px in `#201b20`, body `#f5f5f5`, notes box about 746 x 137,
Save pill about 79 x 39 in `#006abd`, swatch `#fae698` and active highlight `#fbcb38` on both. Our three field
labels are "New highlight:", "Highlight colour" and "Underline"; the reference words them differently. In ours the
colour swatch comes before its label; in the reference the label comes first (F-14).

**More menu.** Five rows of 56 px with a `#eeeeee` hover fill and an underlined label on both. The five labels and
their order are the same. All five row icons are our own drawings (section 6).

**Timer.** Digits centred in the header with a 50 x 20 "Hide" pill under them on both. Our warning red is
`#c0213e`; the reference's antialiased red reads between `#c33b46` and `#c53247`. When hidden, ours swaps the digits
for our stopwatch icon and relabels the pill "Show". No capture shows the reference's hidden state; the notes only
name the action, so that state is not rated beyond its label.

**Shortcuts view.** For every function both apps have, our key combinations equal the reference's Windows column
(screens discovery note, section 15): region movement, Back and Next, question menu, help, directions, line reader,
timer, mark for review, annotation, select and eliminate choices, eliminator mode, and the editor keys. Ours adds
the Control-and-comma lead key, zoom, cut, copy, paste and symbol insertion, and omits the three functions we do not
have. The action wording in our table is our own (section 7).

## 4. Intended deviations and own decisions

These are recorded in the clean spec. They are not fidelity gaps and are not findings.

| Item | Record | What I observed at rc-1 |
|---|---|---|
| Skip the break | UI-DEV-01, DEC-26 (ruling R17 under constraint 8) | S6 shows a white-outlined Skip Break pill under the list; at zero it becomes Resume Testing Now. **Intended deviation.** |
| End a section early | UI-DEV-02, DEC-25 (ruling R10) | In practice mode, Next on S4 and S9 opens S5, whose acknowledgment enables End Section. **Intended deviation.** |
| No check-in | UI-DEV-03, DEC-18 (ruling R11) | S0 and S1 are our own screens; there is no sign-in, room code or start code. Intended deviation. |
| Section II arrangement | DEC-54 to DEC-61; flow spec section 9.2 | S8 and S9 are **our own decision**, not a copy and not a fidelity gap. No capture of the reference's Section II is among the named references, so I could not compare pixels. |
| No device readout | DEC-01 | No battery or device readout on any screen. |
| No Reference or Calculator tool | DEC-15 | The header carries Annotate and More only. |
| Assistive Technology panel | DEC-16 | The menu row is kept and opens our own panel with a Line Reader switch. |
| Unscheduled break from Section II | DEC-27 | Offered from S3, S4, S8 and S9. |

## 5. Separator (ruling R2)

| Aspect | Ours | Reference | Result |
|---|---|---|---|
| Placement | under the header, above the footer, under the question bar | the same three places | same placement, permitted |
| Function | divides the frame regions and closes the question bar | the same | same function, permitted |
| Thickness | 2 px | 2 px | same |
| Number of colours | 5 | 4 | own |
| Colour sequence | `#0e7c86`, `#e2a21b`, `#d4523d`, `#4a4fb0`, `#3e9a4b`, repeating every 5 dashes | a different set of colours in a much longer cycle | own; no colour is shared |
| Nearest colour pair | our amber to the reference's yellow: RGB distance about 65; our teal to the reference's blue: about 83 | | clearly apart |
| Dash rhythm | five different lengths, 28, 10, 18, 6 and 14 px, with 4 px gaps; 96 px period | dashes of one length | own |
| Dashes per full-width band | 100 at 1920 px (20 periods) | a little over half as many | own |
| Dashes on the question bar | 35 (7 periods) | fewer, and of one length | own |

**Result: pass.** Placement and function match the reference, and the colour sequence and dash rhythm are our own.
There is no blocking finding for the separator. The values equal the tokens in `specs/ui/decisions.md` lines 20 to
24. We also use the rule under the home header and as small dash motifs in the completion artwork; both are our own
placements. The reference's other exam family uses the same colour family as its main one; ours matches neither.

## 6. Expression table: icons and illustrations

All 39 drawings in `app/src/assets/own/`. "Nearest reference item" names a place in the reference captures, not a
description. IoU is plain / dilated. "None" means no counterpart exists in the named references.

| Our file | What ours draws | Nearest reference item | IoU | Class |
|---|---|---|---|---|
| `accessibility.svg` | access symbol, figure in a ring | More menu, third row icon | 0.28 / 0.57 | generic |
| `battery.svg` | battery outline with a charge bar (not shown on any rc-1 screen) | header device readout | 0.49 / 0.91 | generic |
| `bold.svg` | letter B | editor toolbar; capture not among the named references | not computed | generic |
| `bookmark.svg` | ribbon bookmark, outline and filled | question bar mark icon; navigator marked icon; clone mark icons | 0.27 / 0.56; 0.31 / 0.56; 0.26 / 0.49; clone 0.36 / 0.61 and 0.30 / 0.56 | generic |
| `break.svg` | steaming cup on a saucer | More menu, fourth row icon | 0.24 / 0.56 | original |
| `check.svg` | tick | checkbox tick in the dialogs | not computed | generic |
| `chevron-down.svg` | chevron | Directions control chevron | 0.62 / 0.75 | generic |
| `chevron-left.svg` | chevron | none | not computed | generic |
| `chevron-right.svg` | chevron | none | not computed | generic |
| `chevron-up.svg` | chevron | question pill chevron | 0.70 / 0.80 | generic |
| `clock.svg` | stopwatch | clone clock icon; no capture shows the reference's hidden-timer state | clone 0.73 / 0.85 | generic |
| `close.svg` | diagonal cross | dialog and panel close control | 0.83 / 0.92 | generic |
| `copy.svg` | two overlapping rounded squares | editor toolbar; capture not among the named references | not computed | generic |
| `corner-mark.svg` | small corner triangle | none; the reference marks cells another way | not computed | original |
| `cut.svg` | scissors | editor toolbar; capture not among the named references | not computed | generic |
| `eliminator.svg` | struck-through rounded bar with a dot | question bar eliminator toggle; clone eliminator icon | 0.37 / 0.72; clone 0.14 / 0.36 | original |
| `exit.svg` | open frame with an arrow pointing out | More menu, fifth row icon | 0.17 / 0.40 | original |
| `flag.svg` | flag on a pole | navigator marked icon | 0.35 / 0.55 | generic |
| `grip.svg` | vertical row of dots between two short strokes | none | not computed | original |
| `help.svg` | question mark in a ring | More menu, first row icon | 0.69 / 0.86 | generic |
| `indent.svg` | text lines with a chevron | editor toolbar; capture not among the named references | not computed | generic |
| `italic.svg` | slanted letter I | editor toolbar; capture not among the named references | not computed | generic |
| `keyboard.svg` | keyboard outline with keys | More menu, second row icon | 0.38 / 0.77 | generic |
| `location.svg` | map pin | navigator current-question icon; clone current icon | 0.62 / 0.82; clone 0.72 / 0.87 | generic |
| `more.svg` | three vertical dots | header More icon | 0.83 / 0.86 | generic |
| `paste.svg` | clipboard | editor toolbar; capture not among the named references | not computed | generic |
| `pencil.svg` | pencil over a baseline | header Annotate icon; clone annotate icon | 0.23 / 0.56; clone 0.19 / 0.51 | generic |
| `redo.svg` | curved arrow | editor toolbar; capture not among the named references | not computed | generic |
| `special-characters.svg` | capital omega | editor toolbar; capture not among the named references | not computed | generic |
| `strike.svg` | prohibition sign | per-choice elimination control | 0.26 / 0.55 | generic |
| `subscript.svg` | letter X with a lowered 2 | editor toolbar; capture not among the named references | not computed | generic |
| `superscript.svg` | letter X with a raised 2 | editor toolbar; capture not among the named references | not computed | generic |
| `unanswered.svg` | dashed square | navigator unanswered icon; clone unanswered icon | 0.28 / 0.59; clone 0.16 / 0.41 | generic |
| `underline.svg` | underlined letter U | annotation sheet underline control | 0.30 / 0.53 | generic |
| `undo.svg` | curved arrow | editor toolbar; capture not among the named references | not computed | generic |
| `warning.svg` | triangle with an exclamation mark | More menu exit-row status icon; move-on dialog status icon | 0.58 / 0.83; 0.32 / 0.63 | generic |
| `artwork/completion-illustration.svg` | answer sheet, emptied timer and tick badge | completion card illustrations (two captures) | 0.16 / 0.60; 0.16 / 0.63 | original |
| `artwork/completion-motif.svg` | faint linked nodes and rings in two corners | completion background decoration | viewed; no shared shapes | original |
| `app-icon.svg` | listed separately in section 6.1 | | | original |

Count: 39 rows; 8 original, 31 generic, 0 too close. No drawing needs to be redrawn on this evidence. Two concept
overlaps are recorded for review: the navigator legend set (F-06) and the stock pictograms with high overlap (F-11).

### 6.1 Items listed separately (ADR 0002 scope)

| Item | Ours | Reference counterpart | Measurement | Class |
|---|---|---|---|---|
| App icon | `app/src/assets/own/app-icon.svg`: a document with a tick on a rounded square, in `#153652`, `#8accc0`, `#54dbc1` and `#fcf9ef`. Installed in the AppImage as `practice-exam.png`, 128 x 128, with `.DirIcon` pointing to it. | the reference's app mark as seen in the title bar and home captures | viewed side by side: no shared shape, lettering or colour; none of our four colours is a measured reference colour | original |
| Window title | `Practice Exam` (`app/src-tauri/tauri.conf.json` `productName` and window title; `<title>` in the built `index.html`; `WM_NAME` and `_NET_WM_NAME` in the desktop matrix evidence) | the reference's product name in its title bar | no shared word | original |
| Native macOS menu strings | none: rc-1 is a Linux-only build and `app/src-tauri/src/` defines no native menu | the reference's menu bar in the macOS captures | not applicable | not applicable |
| Desktop entry | `practice-exam.desktop`: Name `Practice Exam`, Comment `Offline practice exams`, Exec, Icon and StartupWMClass `practice-exam`, Categories `Education` | none | no mark | original |

## 7. Expression table: catalogue text

### 7.1 Summary

| File | Shipped in the release build | Strings | Prose strings | original | generic | too close |
|---|---|---|---|---|---|---|
| `app/src/text/catalogue.ts` | yes | 587 | 271 | 242 | 28 | 1 |
| `app/src/text/gallery.ts` | no, development only | 134 | 30 | 27 | 3 | 0 |
| `app/src/text/block-gallery.ts` | no, development only | 34 | 6 | 6 | 0 | 0 |
| `app/src/text/editor-lab.ts` | no, development only | 13 | 3 | 3 | 0 | 0 |
| **Total** | | **768** | **310** | **278** | **31** | **1** |

- `gallery.ts`, `block-gallery.ts` and `editor-lab.ts` state that they serve development builds only. I confirmed
  that a sample gallery string is absent from the built `release-dist/app.js`, where the autosave caption is present.
- `symbols.ts` holds the accessible names of the special characters. They are Unicode character names, which are
  standard identifiers, and the eight category names. They were not scored row by row; as a group they are generic.
- `helpNoticesText` in `catalogue.ts` is the third-party licence text and is not our prose.
- The remaining 458 strings are control labels or shorter than the prose rule; those that equal a reference label are
  in section 8.

### 7.2 Rows classed too close (blocking)

| Our location | Our text | Reference location | Measurement | Class |
|---|---|---|---|---|
| `app/src/text/catalogue.ts:26` `saveCaption` | "Your response saves automatically." | caption above the typed-response toolbar (flow discovery note, section 3) | content overlap 1.00 against a six-word sentence; ratio 0.86; longest run 2 words; same position and same function | too close |

See F-01 for what to change.

### 7.3 Every prose string

Columns: *run*, *content* and *ratio* as defined in section 1.4, each against the nearest reference string; *nearest*
names where that reference string appears. Our text is cut at 120 characters.

| # | Our location | Our text | Run | Content | Ratio | Nearest reference location | Class |
|---|---|---|---|---|---|---|---|
| 1 | `catalogue.ts:6` `loading` | Loading exam catalogue… | 1 | 0.14 | 0.43 | scheduled break screen | original |
| 2 | `catalogue.ts:7` `loadError` | The exam catalogue could not be loaded. | 2 | 0.12 | 0.49 | check-in | original |
| 3 | `catalogue.ts:26` `saveCaption` | Your response saves automatically. | 2 | 1.00 | 0.86 | typed-response editor caption (flow discovery note section 3) | **too close** |
| 4 | `catalogue.ts:27` `saveFailed` | Your latest changes could not be saved yet. Keep working; saving is tried again with your next change. | 2 | 0.08 | 0.43 | exam page | original |
| 5 | `catalogue.ts:28` `saveUnavailable` | Saving is not available in this window. Your response is kept only while the window stays open. | 2 | 0.20 | 0.39 | exam page | original |
| 6 | `catalogue.ts:29` `saveSuperseded` | This attempt is open in another window, so this response is read-only here. | 1 | 0.10 | 0.39 | scheduled break screen | original |
| 7 | `catalogue.ts:30` `editorLimit` | This response has reached its limit of {limit} characters, so that input was not added. | 1 | 0.12 | 0.37 | tools page | original |
| 8 | `catalogue.ts:31` `clipboardBlocked` | The {name} button cannot reach the clipboard here. Press {chord} instead. | 1 | 0.10 | 0.47 | check-in | original |
| 9 | `catalogue.ts:32` `editorReadOnly` | Time is up. This response can no longer be changed. | 4 | 0.14 | 0.59 | student guide | generic |
| 10 | `catalogue.ts:36` `symbolsHint` | Point to a character to see its name. | 2 | 0.14 | 0.52 | editor special characters popover | original |
| 11 | `catalogue.ts:46` `attemptInvalid` | This file does not contain a readable practice attempt. | 1 | 0.12 | 0.48 | home dashboard | original |
| 12 | `catalogue.ts:47` `attemptVersion` | This version of the attempt file is unsupported. | 2 | 0.06 | 0.41 | shortcut table (screens discovery note section 15) | original |
| 13 | `catalogue.ts:48` `attemptUnknownExam` | Load the exam for this attempt before importing it. | 2 | 0.18 | 0.42 | check-in | original |
| 14 | `catalogue.ts:49` `attemptExamChanged` | This attempt belongs to a different version of the exam. | 2 | 0.12 | 0.44 | scheduled break screen | original |
| 15 | `catalogue.ts:50` `attemptRevision` | This file does not have a newer revision than the saved attempt. | 2 | 0.12 | 0.46 | scheduled break screen | original |
| 16 | `catalogue.ts:51` `attemptLocked` | Import would undo a section lock or other progress. | 2 | 0.10 | 0.44 | home (proctor guide) | original |
| 17 | `catalogue.ts:52` `attemptConflict` | The saved attempt changed or could not be read. Check it before importing. | 2 | 0.10 | 0.38 | directions panel | original |
| 18 | `catalogue.ts:53` `attemptInUse` | Return home before importing an attempt. | 1 | 0.11 | 0.44 | unscheduled-break screen | original |
| 19 | `catalogue.ts:54` `attemptConfirm` | Replace the saved attempt with this file? | 1 | 0.17 | 0.44 | typed-response editor caption (flow discovery note section 3) | original |
| 20 | `catalogue.ts:55` `attemptBudget` | Storage is filling up. Export completed attempts for safekeeping. | 1 | 0.06 | 0.41 | check-in | original |
| 21 | `catalogue.ts:59` `smallWindow` | Enlarge the window or zoom out to see the full exam. | 2 | 0.11 | 0.42 | scheduled break screen | original |
| 22 | `catalogue.ts:75` `fiveMinuteNotice` | Five minutes or less remain. The timer will stay visible. | 2 | 0.33 | 0.47 | directions panel | original |
| 23 | `catalogue.ts:76` `timeUp` | Time is up. {section} has ended. | 1 | 0.14 | 0.41 | completion screen | original |
| 24 | `catalogue.ts:77` `screenPending` | This screen of the sitting is not part of this build yet. | 2 | 0.11 | 0.45 | unscheduled-break dialog | original |
| 25 | `catalogue.ts:87` `paneShares` | Left pane {left} percent, right pane {right} percent | 0 | 0.00 | 0.38 | check-in | original |
| 26 | `catalogue.ts:88` `setLabel` | Questions {first}–{last} refer to this material. | 2 | 0.14 | 0.49 | typed-response editor caption (flow discovery note section 3) | original |
| 27 | `catalogue.ts:102` `legendLabel` | Key to the question cells | 2 | 0.14 | 0.61 | shortcut table | generic |
| 28 | `catalogue.ts:108` `reviewGuidance` | Use your remaining time to check the questions you marked or left blank. Choose a number to return to that question. | 3 | 0.14 | 0.50 | tools page (flow discovery note section 4) | original |
| 29 | `catalogue.ts:116` `partsLegendLabel` | Key to the part buttons | 2 | 0.14 | 0.45 | shortcut table | original |
| 30 | `catalogue.ts:117` `reviewGuidanceParts` | Check for any parts you left blank. Choose a letter to return to that part. | 3 | 0.17 | 0.45 | check-in | original |
| 31 | `catalogue.ts:132` `introTime` | Time for this section: {time} | 2 | 0.20 | 0.63 | move-on dialog | generic |
| 32 | `catalogue.ts:133` `introUntimed` | Time for this section: untimed | 2 | 0.18 | 0.52 | move-on dialog | original |
| 33 | `catalogue.ts:134` `introClockNote` | The clock for this section starts when you select Start. | 2 | 0.17 | 0.44 | completion screen | original |
| 34 | `catalogue.ts:136` `leadHint` | The full directions stay under Directions at the top left while you work. | 1 | 0.09 | 0.41 | directions panel | original |
| 35 | `catalogue.ts:140` `earlyEndTitle` | End {section} now? | 1 | 0.17 | 0.55 | eliminated choice | original |
| 36 | `catalogue.ts:141` `earlyEndBodyTimed` | If you end {section} now, any time still on its clock is given up. The break starts right away. | 2 | 0.17 | 0.45 | move-on dialog | original |
| 37 | `catalogue.ts:142` `earlyEndBodyUntimed` | If you end {section} now, the break starts right away. | 2 | 0.23 | 0.42 | unscheduled-break dialog | original |
| 38 | `catalogue.ts:143` `earlyEndLock` | Once it ends you cannot go back to its questions or change any answer in it. | 3 | 0.23 | 0.50 | directions panel | original |
| 39 | `catalogue.ts:145` `earlyEndBodyTimedII` | If you end {section} now, any time still on its clock is given up and the exam is over. | 4 | 0.17 | 0.46 | completion screen | generic |
| 40 | `catalogue.ts:146` `earlyEndBodyUntimedII` | If you end {section} now, the exam is over. | 4 | 0.29 | 0.45 | completion screen | generic |
| 41 | `catalogue.ts:147` `earlyEndLockII` | Once it ends you cannot go back to its parts or change any response in it. | 3 | 0.15 | 0.48 | move-on dialog | original |
| 42 | `catalogue.ts:148` `earlyEndCheckbox` | I understand that I cannot return to {section} after it ends. | 4 | 0.20 | 0.52 | move-on dialog | generic |
| 43 | `catalogue.ts:155` `breakHeadingFirst` | Section I is over. | 2 | 0.17 | 0.67 | navigator | generic |
| 44 | `catalogue.ts:156` `breakHeadingSecond` | Take a short break. | 2 | 0.40 | 0.65 | unscheduled-break dialog | generic |
| 45 | `catalogue.ts:157` `breakResumeNote` | At 0:00, select Resume Testing Now to start Section II. | 3 | 0.36 | 0.58 | scheduled break screen | original |
| 46 | `catalogue.ts:158` `breakLeadIn` | Some ways to use the break: | 2 | 0.14 | 0.52 | scheduled break screen | original |
| 47 | `catalogue.ts:159` `breakTip1` | Stand up, stretch and look away from the screen for a while. | 1 | 0.08 | 0.40 | directions panel | original |
| 48 | `catalogue.ts:160` `breakTip2` | Drink some water or have a small snack if you need one. | 2 | 0.10 | 0.42 | tools page | original |
| 49 | `catalogue.ts:161` `breakTip3` | Section I is closed. You can no longer change your answers. | 3 | 0.14 | 0.51 | student guide | original |
| 50 | `catalogue.ts:162` `breakTip4` | Section II starts with its full time, whether you wait or skip. | 1 | 0.14 | 0.42 | check-in | original |
| 51 | `catalogue.ts:163` `breakTip5` | Settle back at your screen before starting Section II. | 1 | 0.13 | 0.44 | tools page | original |
| 52 | `catalogue.ts:166` `breakEnded` | The break is over. Select Resume Testing Now to start Section II. | 3 | 0.46 | 0.61 | scheduled break screen | generic |
| 53 | `catalogue.ts:171` `completionHeading` | This practice exam is over | 3 | 0.33 | 0.52 | home dashboard | original |
| 54 | `catalogue.ts:172` `completionSaving` | Saving your answers on this device… | 2 | 0.50 | 0.51 | exam page | generic |
| 55 | `catalogue.ts:173` `completionSaved` | Your answers are saved on this device. | 2 | 0.50 | 0.62 | exam page | generic |
| 56 | `catalogue.ts:174` `completionFailed` | Your answers could not be saved. They are kept in this window only until it closes. | 2 | 0.15 | 0.50 | exam page | original |
| 57 | `catalogue.ts:175` `completionUnavailable` | Storage is unavailable. Your answers are kept in this window only until it closes. | 2 | 0.08 | 0.48 | completion screen | original |
| 58 | `catalogue.ts:176` `completionSuperseded` | This attempt is now open in another window. | 1 | 0.12 | 0.42 | exam page | original |
| 59 | `catalogue.ts:179` `guideDevice` | This app keeps attempts on this computer and sends nothing anywhere. | 2 | 0.11 | 0.38 | scheduled break screen | original |
| 60 | `catalogue.ts:181` `guideResults` | On the home page, choose Results beside this attempt to see your Section I score and to score your Section II answers. | 2 | 0.12 | 0.39 | directions panel | original |
| 61 | `catalogue.ts:183` `guideAgain` | You can sit this exam again or try another one. A new attempt never replaces this one. | 2 | 0.09 | 0.46 | student guide (screens discovery note section 9) | original |
| 62 | `catalogue.ts:188` `defaultLeadI` | Section I has {count} multiple-choice questions and {minutes} minutes. Answer as many as you can before the clock reach… | 4 | 0.27 | 0.62 | directions panel | generic |
| 63 | `catalogue.ts:189` `defaultAnswerI` | Select one choice for each question. Your selection is saved as soon as you make it, and selecting it again clears it. | 4 | 0.33 | 0.40 | directions panel | generic |
| 64 | `catalogue.ts:190` `defaultMoveI` | Move freely among the questions of this section with Back, Next and the question menu in the footer. | 2 | 0.25 | 0.46 | tools page | original |
| 65 | `catalogue.ts:191` `defaultMarkI` | Mark any question for review to find it again on the review page before the section ends. | 2 | 0.31 | 0.46 | move-on dialog | original |
| 66 | `catalogue.ts:192` `defaultScratch` | Work on scratch paper if it helps. Only what you enter on screen is scored. | 2 | 0.24 | 0.47 | directions panel | original |
| 67 | `catalogue.ts:193` `defaultTimer` | When five minutes or less remain, the timer turns red and stays visible until the section ends. | 2 | 0.28 | 0.40 | tools page | original |
| 68 | `catalogue.ts:194` `defaultLeadII` | Section II has one free-response question in {count} parts and {minutes} minutes. Respond to every part before the cloc… | 2 | 0.14 | 0.44 | directions panel | original |
| 69 | `catalogue.ts:195` `defaultAnswerII` | Type each response in the box under its part. Your typing is saved as you go. | 2 | 0.20 | 0.45 | completion screen | original |
| 70 | `catalogue.ts:196` `defaultMoveII` | Move freely among the parts and the sources of this section, and return to any part to revise it. | 2 | 0.25 | 0.47 | exam page (discovery notes) | original |
| 71 | `catalogue.ts:197` `defaultSourcesII` | Read the sources on the left and keep them open while you write on the right. | 1 | 0.08 | 0.48 | tools page | original |
| 72 | `catalogue.ts:200` `homePrivacy` | Everything you do here stays on this device. There is no account, and the app sends nothing anywhere. | 2 | 0.08 | 0.43 | scheduled break screen | original |
| 73 | `catalogue.ts:201` `homeStorage` | Attempts are saved in this app’s own storage on this device. Export an attempt to keep a copy somewhere else. | 2 | 0.13 | 0.40 | move-on dialog | original |
| 74 | `catalogue.ts:202` `storageUnavailable` | Saving is unavailable in this window. Your work is kept in memory only and is lost when the window closes. Export each… | 2 | 0.07 | 0.34 | practice note (flow discovery note section 1) | original |
| 75 | `catalogue.ts:203` `homeSaveFailed` | Some work could not be saved. It is kept in memory in this window. Try saving again, or export the attempt. | 2 | 0.08 | 0.41 | move-on dialog | original |
| 76 | `catalogue.ts:204` `homeSaveRetried` | Your changes are saved on this device. | 2 | 0.29 | 0.56 | exam page | original |
| 77 | `catalogue.ts:205` `homeSaveConflicts` | Some work is still unsaved. Export each unsaved copy you want to keep before closing this window. | 3 | 0.07 | 0.41 | tools page | original |
| 78 | `catalogue.ts:208` `unfinishedLead` | Resume an attempt where you left it. A running section clock does not stop while you are away. | 2 | 0.11 | 0.40 | completion screen | original |
| 79 | `catalogue.ts:209` `examsLead` | Choose an exam to set up a new attempt. Earlier attempts are kept. | 1 | 0.10 | 0.38 | third-party clone practice text (screens discovery note section 8) | original |
| 80 | `catalogue.ts:211` `problemsHeading` | Attempts that cannot be opened | 1 | 0.11 | 0.45 | scheduled break screen | original |
| 81 | `catalogue.ts:212` `problemsLead` | These saved attempts are kept as they are. Export one that can still be read, or delete it. | 2 | 0.09 | 0.42 | check-in | original |
| 82 | `catalogue.ts:214` `filesLead` | Bring back an attempt that was exported from this app. The whole file is checked before anything is saved. | 2 | 0.14 | 0.41 | practice note (flow discovery note section 1) | original |
| 83 | `catalogue.ts:221` `loadingExam` | Loading the exam… | 2 | 0.17 | 0.69 | More menu | generic |
| 84 | `catalogue.ts:222` `examQuestions` | {count} multiple-choice questions and a written section | 4 | 0.44 | 0.64 | directions panel | generic |
| 85 | `catalogue.ts:230` `attemptBreakOver` | Break over, Section II ready to start | 2 | 0.23 | 0.51 | directions panel | original |
| 86 | `catalogue.ts:231` `attemptTimeUp` | Time is up; resume to see the end of the sitting | 2 | 0.11 | 0.43 | unscheduled-break screen | original |
| 87 | `catalogue.ts:238` `attemptClockRunning` | Its clock keeps running while you are away. | 2 | 0.14 | 0.47 | scheduled break screen | original |
| 88 | `catalogue.ts:239` `attemptMemoryOnly` | The latest changes are only in this window. Try saving again or export this attempt. | 2 | 0.09 | 0.41 | exam page | original |
| 89 | `catalogue.ts:240` `attemptConflicts` | This window holds unsaved work under this attempt ID. Export each copy you want to keep before deleting it or closing t… | 3 | 0.06 | 0.38 | practice note (flow discovery note section 1) | original |
| 90 | `catalogue.ts:241` `exportCopy` | Export unsaved copy {number}, {name}, {form} | 0 | 0.00 | 0.42 | check-in | original |
| 91 | `catalogue.ts:243` `unsavedCopy` | Unsaved copy {number} from this window. | 1 | 0.00 | 0.46 | home (proctor guide) | original |
| 92 | `catalogue.ts:247` `recordUnreadable` | This saved attempt cannot be read. | 1 | 0.17 | 0.43 | scheduled break screen | original |
| 93 | `catalogue.ts:248` `recordExamChanged` | This attempt was made with a different version of {exam}. | 2 | 0.06 | 0.40 | unscheduled-break dialog | original |
| 94 | `catalogue.ts:249` `recordUnknownExam` | The exam for this attempt is not installed. | 2 | 0.14 | 0.49 | check-in | original |
| 95 | `catalogue.ts:250` `recordExamFailed` | The exam for this attempt could not be loaded. | 2 | 0.12 | 0.45 | check-in | original |
| 96 | `catalogue.ts:252` `examLoadFailed` | This exam could not be loaded. {detail} | 2 | 0.14 | 0.48 | student guide | original |
| 97 | `catalogue.ts:253` `openFailed` | This attempt could not be opened. {reason} | 2 | 0.06 | 0.47 | check-in | original |
| 98 | `catalogue.ts:254` `openReadOnly` | Another window has it open. | 1 | 0.00 | 0.44 | annotation sheet | original |
| 99 | `catalogue.ts:255` `openInvalid` | Its saved record is not valid for this exam. | 2 | 0.17 | 0.48 | home (proctor guide) | original |
| 100 | `catalogue.ts:256` `openChanged` | It changed after this page listed it. Check the list and try again. | 1 | 0.08 | 0.40 | move-on dialog | original |
| 101 | `catalogue.ts:257` `openLocked` | Its saved record would undo progress made in this window. | 2 | 0.11 | 0.41 | unscheduled-break dialog | original |
| 102 | `catalogue.ts:258` `resultsFailed` | Results could not be opened. Your locked work is kept. {detail} | 2 | 0.11 | 0.47 | completion screen | original |
| 103 | `catalogue.ts:261` `exportTitle` | Export this attempt? | 1 | 0.07 | 0.56 | More menu | original |
| 104 | `catalogue.ts:262` `exportPrivacy` | The file holds the name, answers, notes and other work of this attempt in plain text. Anyone who has the file can read… | 2 | 0.08 | 0.36 | check-in | original |
| 105 | `catalogue.ts:263` `exportWhere` | The file goes to your Downloads folder. Check there once the download finishes; this page cannot confirm it. | 2 | 0.06 | 0.36 | scheduled break screen | original |
| 106 | `catalogue.ts:264` `deleteTitle` | Delete this attempt? | 1 | 0.11 | 0.50 | More menu | original |
| 107 | `catalogue.ts:265` `attemptWhich` | {form}, {name}, attempt ID {id}. | 1 | 0.07 | 0.45 | home dashboard | original |
| 108 | `catalogue.ts:266` `recordWhich` | {form}, attempt ID {id}. | 1 | 0.07 | 0.45 | home dashboard | original |
| 109 | `catalogue.ts:268` `attemptAction` | {action}, {form}, {name}, attempt ID {id} | 1 | 0.07 | 0.45 | home dashboard | original |
| 110 | `catalogue.ts:269` `recordAction` | {action}, {form}, attempt ID {id} | 1 | 0.07 | 0.45 | home dashboard | original |
| 111 | `catalogue.ts:271` `deleteConflicts` | Deleting also removes all unsaved copies listed under this attempt ID in this window. Export each copy you want to keep… | 3 | 0.05 | 0.39 | move-on dialog | original |
| 112 | `catalogue.ts:272` `deleteEffect` | Deleting removes this attempt from this device. Other attempts and exported files are not affected. | 1 | 0.10 | 0.41 | check-in | original |
| 113 | `catalogue.ts:273` `deleteAcknowledge` | I understand that this attempt will be deleted permanently. | 3 | 0.10 | 0.45 | unscheduled-break dialog | original |
| 114 | `catalogue.ts:275` `deleteFailed` | The attempt changed or could not be deleted. Check the list and try again. | 2 | 0.10 | 0.44 | student guide (screens discovery note section 9) | original |
| 115 | `catalogue.ts:276` `deleted` | The attempt was deleted. | 1 | 0.07 | 0.43 | unscheduled-break screen | original |
| 116 | `catalogue.ts:277` `importTitle` | Replace the saved attempt? | 1 | 0.20 | 0.48 | typed-response editor caption (flow discovery note section 3) | original |
| 117 | `catalogue.ts:279` `importDone` | The attempt file was imported. | 1 | 0.06 | 0.43 | check-in | original |
| 118 | `catalogue.ts:280` `importDoneMemory` | The attempt file was imported into memory only. It is not saved on this device. | 2 | 0.17 | 0.43 | move-on dialog | original |
| 119 | `catalogue.ts:281` `importUnreadableFile` | The chosen file could not be read. | 2 | 0.12 | 0.48 | student guide | original |
| 120 | `catalogue.ts:284` `setupLead` | Check what this sitting holds, enter a name and choose how to practise. | 1 | 0.14 | 0.41 | directions panel | original |
| 121 | `catalogue.ts:286` `setupSectionI` | Section I: {count} multiple-choice questions, {duration} | 3 | 0.50 | 0.74 | directions panel | generic |
| 122 | `catalogue.ts:287` `setupBreak` | Break: {minutes} minutes, which you can skip | 2 | 0.14 | 0.43 | chooser | original |
| 123 | `catalogue.ts:288` `setupSectionII` | Section II: {count} written parts, {duration} | 1 | 0.17 | 0.56 | navigator | original |
| 124 | `catalogue.ts:293` `setupNameHint` | Shown on your exam screens and in this device’s history. Any name or alias will do. | 2 | 0.10 | 0.38 | check-in | original |
| 125 | `catalogue.ts:295` `setupStandardHint` | The sitting’s own section times. | 1 | 0.11 | 0.50 | move-on dialog | original |
| 126 | `catalogue.ts:296` `setupExtendedHint` | One and a half times each section’s time, rounded up to a whole minute. | 1 | 0.18 | 0.42 | check-in | original |
| 127 | `catalogue.ts:297` `setupUntimedHint` | No countdown, warnings or automatic ends. | 1 | 0.11 | 0.47 | preparing screen | original |
| 128 | `catalogue.ts:299` `setupPracticeOn` | You can end a section early from its review page after confirming. | 2 | 0.15 | 0.44 | home (proctor guide) | original |
| 129 | `catalogue.ts:300` `setupPracticeOff` | Each timed section runs until its time is up. | 1 | 0.21 | 0.51 | directions panel | original |
| 130 | `catalogue.ts:301` `setupPracticeUntimed` | An untimed sitting can always end a section early after confirming. | 2 | 0.12 | 0.40 | exam page (discovery notes) | original |
| 131 | `catalogue.ts:302` `setupFixed` | Timing and practice mode are fixed once you begin. Once a section starts, its clock keeps running even if you leave the… | 2 | 0.14 | 0.45 | practice note (flow discovery note section 1) | original |
| 132 | `catalogue.ts:303` `setupSmallWindow` | This window is smaller than 1280 × 768. The exam still works, but enlarge the window or zoom out for the intended layou… | 2 | 0.08 | 0.39 | home dashboard | original |
| 133 | `catalogue.ts:304` `setupEarlierRunning` | An unfinished attempt of this exam has a clock that is still running. Beginning a new attempt keeps it. | 1 | 0.10 | 0.37 | check-in | original |
| 134 | `catalogue.ts:313` `readOnlyNotice` | This attempt is open in another window, so this window is read-only and saves nothing. | 1 | 0.10 | 0.41 | move-on dialog | original |
| 135 | `catalogue.ts:315` `continueFailed` | This window could not take the attempt back. It stays read-only. | 1 | 0.09 | 0.45 | home dashboard | original |
| 136 | `catalogue.ts:328` `resultsNoScale` | No official score scale exists for this practice exam. | 2 | 0.11 | 0.44 | home dashboard | original |
| 137 | `catalogue.ts:329` `resultsSaved` | Your results and judgments are saved on this device. | 2 | 0.25 | 0.48 | typed-response editor caption (flow discovery note section 3) | original |
| 138 | `catalogue.ts:330` `resultsSaving` | Saving your latest judgment… | 1 | 0.20 | 0.51 | home dashboard | original |
| 139 | `catalogue.ts:331` `resultsSaveFailed` | Your latest judgment could not be saved. It is kept in memory in this window. Try saving again, or export the attempt. | 2 | 0.08 | 0.41 | move-on dialog | original |
| 140 | `catalogue.ts:332` `resultsSaveUnavailable` | Saving is unavailable in this window. Your judgments are kept in memory only and are lost when the window closes. Expor… | 2 | 0.07 | 0.34 | practice note (flow discovery note section 1) | original |
| 141 | `catalogue.ts:333` `resultsReadOnly` | Scoring is read-only in this window. | 2 | 0.12 | 0.40 | scheduled break screen | original |
| 142 | `catalogue.ts:334` `resultsLocked` | This sitting is finished. Its answers, notes and responses are shown as they were saved and cannot be changed. | 2 | 0.15 | 0.39 | tools page | original |
| 143 | `catalogue.ts:343` `summaryFinishScoring` | Judge every criterion in Section II scoring to see your points and the composite. A criterion you have not judged count… | 2 | 0.12 | 0.37 | directions panel | original |
| 144 | `catalogue.ts:344` `summaryOpenScoring` | Go to Section II scoring | 2 | 0.11 | 0.54 | move-on dialog | original |
| 145 | `catalogue.ts:348` `summaryFormula` | 70 × {correct}/{mcq} + 30 × {points}/{criteria}: Section I weighs 70% and Section II 30%. | 2 | 0.18 | 0.52 | navigator | original |
| 146 | `catalogue.ts:352` `summaryTimeUntimed` | Untimed, so time is not measured | 1 | 0.14 | 0.53 | shortcut table (screens discovery note section 15) | original |
| 147 | `catalogue.ts:385` `reviewCount` | {count} of {total} questions match | 1 | 0.17 | 0.59 | navigator | original |
| 148 | `catalogue.ts:386` `reviewCountOne` | 1 of {total} questions matches | 2 | 0.20 | 0.61 | shortcut table | generic |
| 149 | `catalogue.ts:387` `reviewNone` | No questions match these filters. | 1 | 0.14 | 0.50 | shortcut table | original |
| 150 | `catalogue.ts:389` `reviewListKeys` | Use arrow keys to move, Enter to open a question and Tab to skip the list. | 2 | 0.15 | 0.48 | move-on dialog | original |
| 151 | `catalogue.ts:391` `reviewJumpMarked` | Question {number}, {outcome}, marked for review | 3 | 0.38 | 0.73 | review page | generic |
| 152 | `catalogue.ts:406` `reviewChecklist` | Look up LO-{lo} in the study checklist for its guide section and drills. | 2 | 0.07 | 0.40 | directions panel | original |
| 153 | `catalogue.ts:421` `reviewQuestionLabel` | Question {number} and its answer | 1 | 0.33 | 0.56 | footer | original |
| 154 | `catalogue.ts:426` `scoringPartName` | Part {part}, {scored} of {total} criteria judged | 2 | 0.14 | 0.42 | question bar | original |
| 155 | `catalogue.ts:428` `scoringWork` | Part {part} prompt, response and sources | 1 | 0.17 | 0.44 | typed-response editor caption (flow discovery note section 3) | original |
| 156 | `catalogue.ts:431` `scoringResponseName` | Your response to part {part} | 2 | 0.25 | 0.58 | typed-response editor caption (flow discovery note section 3) | original |
| 157 | `catalogue.ts:432` `scoringEmpty` | No response was written for this part. | 2 | 0.20 | 0.51 | scheduled break screen | original |
| 158 | `catalogue.ts:443` `scoringNoEarn` | Does not earn a point | 1 | 0.05 | 0.49 | scheduled break screen | original |
| 159 | `catalogue.ts:445` `scoringNoEarnExamples` | Responses that do not earn | 2 | 0.08 | 0.49 | unscheduled-break dialog | original |
| 160 | `catalogue.ts:455` `scoringSkill` | Skill {skill} · LO {lo} | 0 | 0.00 | 0.43 | annotation sheet | original |
| 161 | `catalogue.ts:460` `annotateNeedsSelection` | Select some text to annotate. | 1 | 0.11 | 0.44 | header | original |
| 162 | `catalogue.ts:461` `annotateLimit` | This attempt already has {limit} highlights. Delete one to add another. | 1 | 0.25 | 0.40 | move-on dialog | original |
| 163 | `catalogue.ts:487` `helpIntro` | A short guide to the tools on these screens. Your work and the section clock carry on as normal while this guide is ope… | 2 | 0.08 | 0.39 | scheduled break screen | original |
| 164 | `catalogue.ts:488` `helpFinished` | Your exam has ended. Return to Home and choose Results for this attempt to review your answers and score Section II. Th… | 2 | 0.10 | 0.36 | practice note (flow discovery note section 1) | original |
| 165 | `catalogue.ts:490` `helpMovingBody` | Back and Next, at the bottom right, change the question. The button in the middle of the footer opens a map of every qu… | 2 | 0.14 | 0.35 | directions panel (question capture family) | original |
| 166 | `catalogue.ts:492` `helpClockBody` | The time left in the section is at the top of the screen. Hide swaps the digits for a small clock until you choose Show… | 3 | 0.18 | 0.35 | tools page (flow discovery note section 4) | original |
| 167 | `catalogue.ts:494` `helpToolsBody` | Mark for Review flags a question so that it stands out on the review page. The option eliminator lets you cross out cho… | 3 | 0.18 | 0.35 | practice note (flow discovery note section 1) | original |
| 168 | `catalogue.ts:496` `helpLeavingBody` | During an exam, Unscheduled Break in the More menu covers the screen while you step away. Exit the Exam saves the attem… | 3 | 0.11 | 0.28 | unscheduled-break screen | original |
| 169 | `catalogue.ts:498` `helpLicencesBody` | This app uses the software and fonts listed below. The full notices are also in THIRD-PARTY-LICENSES.txt. | 2 | 0.08 | 0.40 | exam page (discovery notes) | original |
| 170 | `catalogue.ts:499` `helpNoticesSummary` | Read the full licence notices | 1 | 0.14 | 0.55 | chooser | original |
| 171 | `catalogue.ts:517` `licenceRoboto` | Roboto typeface, SIL Open Font License 1.1 | 1 | 0.07 | 0.42 | check-in | original |
| 172 | `catalogue.ts:518` `licenceNotoSerif` | Noto Serif typeface, SIL Open Font License 1.1 | 1 | 0.06 | 0.44 | unscheduled-break screen | original |
| 173 | `catalogue.ts:519` `licenceRobotoMono` | Roboto Mono typeface, SIL Open Font License 1.1 | 1 | 0.06 | 0.39 | check-in | original |
| 174 | `catalogue.ts:520` `licenceNotoSansMath` | Noto Sans Math typeface, SIL Open Font License 1.1 | 1 | 0.06 | 0.39 | student guide | original |
| 175 | `catalogue.ts:525` `shortcutsTakenHeading` | Keys your computer may keep | 1 | 0.10 | 0.48 | review page | original |
| 176 | `catalogue.ts:527` `shortcutsTakenIntro` | Some systems use these keys themselves, so this window never receives them. Every action also has a control on screen. | 1 | 0.05 | 0.36 | check-in | original |
| 177 | `catalogue.ts:528` `osTakenLinuxTerminal` | On many Linux desktops {chord} opens a terminal. Use the Hide or Show button under the timer, or press Control + comma,… | 2 | 0.17 | 0.41 | exam page (discovery notes) | original |
| 178 | `catalogue.ts:529` `osTakenLinuxClipboard` | Some Linux desktops keep {chord} for their clipboard tool. Use the Next button, or press Control + comma, then {fallbac… | 2 | 0.12 | 0.39 | directions panel | original |
| 179 | `catalogue.ts:530` `osTakenWindowsAltGr` | On many Windows keyboard layouts {chord} works as AltGr and may type a character instead. Use the control on screen, or… | 2 | 0.07 | 0.43 | directions panel | original |
| 180 | `catalogue.ts:531` `osTakenMacF6` | On some Mac keyboards {chord} works only with Fn held down. Press Tab or Shift+Tab to move between controls, or press C… | 2 | 0.08 | 0.35 | directions panel | original |
| 181 | `catalogue.ts:532` `shortcutsIntro` | Press the keys together. If a combination does nothing on your keyboard, press Control and comma together, let go, then… | 2 | 0.04 | 0.30 | scheduled break screen | original |
| 182 | `catalogue.ts:538` `shortcutRegions` | Move to the next or previous region | 3 | 0.17 | 0.45 | scheduled break screen | original |
| 183 | `catalogue.ts:539` `shortcutQuestionMenu` | Open or close the question menu | 2 | 0.17 | 0.87 | shortcut table | generic |
| 184 | `catalogue.ts:540` `shortcutDirections` | Open or close the directions | 2 | 0.20 | 0.86 | shortcut table | generic |
| 185 | `catalogue.ts:541` `shortcutTimer` | Hide or show the timer, or close the five-minute notice | 3 | 0.75 | 0.72 | shortcut table (screens discovery note section 15) | generic |
| 186 | `catalogue.ts:542` `shortcutMark` | Mark or unmark for review | 2 | 0.22 | 0.75 | question bar | generic |
| 187 | `catalogue.ts:544` `shortcutEliminator` | Turn the option eliminator on or off | 2 | 0.07 | 0.66 | shortcut table | generic |
| 188 | `catalogue.ts:545` `shortcutEliminate` | Cross out or restore choice A, B, C or D | 2 | 0.17 | 0.52 | tools page | original |
| 189 | `catalogue.ts:546` `shortcutSelect` | Select or clear choice A, B, C or D | 1 | 0.15 | 0.47 | directions panel | original |
| 190 | `catalogue.ts:547` `shortcutLineReader` | Turn the line reader on or off | 2 | 0.07 | 0.54 | shortcut table | original |
| 191 | `catalogue.ts:548` `shortcutZoom` | Zoom in, zoom out or reset the size | 1 | 0.10 | 0.45 | move-on dialog | original |
| 192 | `catalogue.ts:549` `shortcutListHelp` | Open this list, or open help | 1 | 0.00 | 0.49 | shortcut table | original |
| 193 | `catalogue.ts:550` `shortcutFormat` | Response box: bold, italic or underline | 1 | 0.14 | 0.44 | typed-response editor caption (flow discovery note section 3) | original |
| 194 | `catalogue.ts:551` `shortcutScript` | Response box: superscript or subscript | 1 | 0.17 | 0.38 | directions panel | original |
| 195 | `catalogue.ts:552` `shortcutUndo` | Response box: undo or redo | 1 | 0.17 | 0.43 | check-in | original |
| 196 | `catalogue.ts:553` `shortcutSymbols` | Response box: insert a symbol | 1 | 0.17 | 0.46 | typed-response editor caption (flow discovery note section 3) | original |
| 197 | `catalogue.ts:554` `shortcutToolbar` | Response box: move to the formatting toolbar | 2 | 0.14 | 0.50 | typed-response editor caption (flow discovery note section 3) | original |
| 198 | `catalogue.ts:555` `shortcutClipboard` | Response box: cut, copy or paste | 1 | 0.14 | 0.47 | home dashboard | original |
| 199 | `catalogue.ts:559` `assistiveUnavailable` | Accommodations, such as extra breaks or a paused clock, are not available in this practice app. The view aids below are… | 2 | 0.09 | 0.41 | practice completion screen | original |
| 200 | `catalogue.ts:561` `assistiveLineReaderHint` | Dims the reading text except for a band about three lines tall that follows your pointer. | 1 | 0.07 | 0.44 | unscheduled-break dialog | original |
| 201 | `catalogue.ts:562` `assistiveZoom` | To make everything larger or smaller, press Ctrl and Plus or Ctrl and Minus (Cmd on a Mac). Ctrl and 0 returns to the n… | 2 | 0.06 | 0.37 | move-on dialog | original |
| 202 | `catalogue.ts:565` `ubkTitle` | Your section time keeps running during this break | 3 | 0.38 | 0.70 | unscheduled-break dialog | generic |
| 203 | `catalogue.ts:566` `ubkTitleUntimed` | Take an unscheduled break? | 2 | 0.40 | 0.94 | unscheduled-break dialog | generic |
| 204 | `catalogue.ts:567` `ubkAcknowledge` | I understand that the section clock will not stop while I am away. | 3 | 0.12 | 0.44 | unscheduled-break dialog | original |
| 205 | `catalogue.ts:568` `ubkAcknowledgeUntimed` | I am ready to step away and come back to this same screen. | 4 | 0.15 | 0.57 | move-on dialog | generic |
| 206 | `catalogue.ts:569` `ubkDevice` | Leave this window open and keep your computer awake until you return. | 1 | 0.08 | 0.41 | directions panel | original |
| 207 | `catalogue.ts:573` `breakCaptionUntimed` | {section} has no time limit | 1 | 0.17 | 0.46 | shortcut table | original |
| 208 | `catalogue.ts:575` `breakHeading` | You are on an unscheduled break | 2 | 0.20 | 0.75 | unscheduled-break dialog | generic |
| 209 | `catalogue.ts:576` `breakBulletDevice` | Keep this window open and your computer awake while you are away. | 2 | 0.08 | 0.41 | directions panel | original |
| 210 | `catalogue.ts:577` `breakBulletTime` | If the section time runs out before you come back, the exam moves on to the next stage without you. | 4 | 0.17 | 0.51 | third-party clone practice text (screens discovery note section 8) | generic |
| 211 | `catalogue.ts:578` `breakBulletUntimed` | This section is untimed, so the break uses none of your working time. | 2 | 0.20 | 0.43 | unscheduled-break dialog | original |
| 212 | `catalogue.ts:582` `exitTitle` | Leave this attempt? | 1 | 0.14 | 0.45 | More menu | original |
| 213 | `catalogue.ts:583` `exitResume` | To carry on later, choose Resume beside this attempt on the home screen. | 1 | 0.09 | 0.46 | move-on dialog | original |
| 214 | `catalogue.ts:584` `exitClock` | The section clock keeps running while you are away, so the time you spend away comes off this section. | 2 | 0.11 | 0.45 | directions panel | original |
| 215 | `catalogue.ts:585` `exitClockUntimed` | This section is untimed, so no working time is lost while you are away. | 2 | 0.13 | 0.40 | shortcut table (screens discovery note section 15) | original |
| 216 | `catalogue.ts:586` `exitAcknowledge` | I understand that the clock keeps running after I leave. | 3 | 0.12 | 0.46 | unscheduled-break dialog | original |
| 217 | `catalogue.ts:587` `exitAcknowledgeUntimed` | I understand that I am leaving this attempt for now. | 3 | 0.12 | 0.49 | unscheduled-break dialog | original |
| 218 | `catalogue.ts:590` `catalogueInvalid` | The exam catalogue is invalid at {path}: {reason}. | 2 | 0.14 | 0.43 | student guide | original |
| 219 | `catalogue.ts:591` `catalogueDuplicateId` | the exam id {id} is listed more than once | 2 | 0.11 | 0.45 | check-in | original |
| 220 | `catalogue.ts:592` `catalogueVersion` | the catalogue version {version} is not supported; expected {expected} | 1 | 0.00 | 0.45 | student guide | original |
| 221 | `catalogue.ts:593` `cataloguePathsSame` | the questions file and the answers file must be different files | 2 | 0.20 | 0.53 | completion screen | original |
| 222 | `catalogue.ts:597` `schemaVersion` | Unsupported schema version {version}; expected {expected}. | 0 | 0.00 | 0.40 | home (proctor guide) | original |
| 223 | `catalogue.ts:598` `dataScriptFailed` | The exam data file {path} could not be loaded. | 2 | 0.11 | 0.48 | scheduled break screen | original |
| 224 | `catalogue.ts:599` `dataNotRegistered` | The exam data file {path} loaded but did not register {key}. | 2 | 0.09 | 0.44 | move-on dialog | original |
| 225 | `catalogue.ts:600` `dataDuplicate` | Exam data {key} was registered more than once. | 1 | 0.11 | 0.46 | check-in (flow discovery note section 2a) | original |
| 226 | `catalogue.ts:601` `dataSuperseded` | The request for exam data {key} was replaced or released before it finished. | 1 | 0.15 | 0.48 | completion screen | original |
| 227 | `catalogue.ts:602` `envelopeShape` | Exam data {key} is not a valid data envelope. | 1 | 0.12 | 0.42 | completion screen | original |
| 228 | `catalogue.ts:603` `envelopeFormat` | Exam data {key} uses data format {found}; expected {expected}. | 1 | 0.12 | 0.41 | home dashboard | original |
| 229 | `catalogue.ts:604` `envelopeKind` | Exam data {key} is a {found} file; expected {expected}. | 1 | 0.12 | 0.42 | chooser | original |
| 230 | `catalogue.ts:605` `envelopeExam` | Exam data {key} belongs to exam {found}; expected {expected}. | 1 | 0.12 | 0.44 | home dashboard | original |
| 231 | `catalogue.ts:606` `envelopeHash` | Exam data {key} carries hash {found}; expected {expected}. | 1 | 0.11 | 0.40 | home dashboard | original |
| 232 | `catalogue.ts:607` `envelopeDisagrees` | Exam data {key} disagrees with its own envelope about the {field}. | 1 | 0.11 | 0.40 | scheduled break screen | original |
| 233 | `catalogue.ts:611` `answersBeforeQuestions` | The answers for {exam} cannot be checked until its questions are loaded. | 1 | 0.20 | 0.44 | directions panel | original |
| 234 | `catalogue.ts:612` `answersFromOtherBuild` | The answers for {exam} come from a different build of the exam than its questions. | 2 | 0.20 | 0.40 | exam page | original |
| 235 | `catalogue.ts:613` `catalogueCount` | The catalogue lists {expected} questions for {exam}, but the exam holds {found}. | 2 | 0.11 | 0.46 | directions panel | original |
| 236 | `catalogue.ts:614` `payloadInvalid` | Exam data {key} is invalid at {path}: {reason}. | 1 | 0.14 | 0.42 | reference panel | original |
| 237 | `catalogue.ts:615` `duplicateKey` | The file repeats the key {key} at {path}. | 1 | 0.00 | 0.45 | scheduled break screen | original |
| 238 | `catalogue.ts:619` `reasonRequired` | the field {field} is missing | 1 | 0.00 | 0.43 | shortcut table (screens discovery note section 15) | original |
| 239 | `catalogue.ts:620` `reasonUnexpected` | the field {field} is not allowed here | 1 | 0.17 | 0.52 | student guide | original |
| 240 | `catalogue.ts:621` `reasonType` | the value must have type {type} | 1 | 0.14 | 0.46 | home dashboard | original |
| 241 | `catalogue.ts:622` `reasonValue` | the value is not one of the allowed values | 2 | 0.12 | 0.46 | scheduled break screen | original |
| 242 | `catalogue.ts:623` `reasonFormat` | the value is not in the expected format | 2 | 0.00 | 0.45 | exam page | original |
| 243 | `catalogue.ts:624` `reasonSize` | the value is outside the allowed size or range | 2 | 0.11 | 0.44 | scheduled break screen | original |
| 244 | `catalogue.ts:625` `reasonUnique` | the list repeats a value | 1 | 0.00 | 0.44 | home dashboard | original |
| 245 | `catalogue.ts:626` `reasonOther` | the value does not match the schema | 1 | 0.00 | 0.50 | scheduled break screen | original |
| 246 | `catalogue.ts:629` `rowWidth` | The row has {found} cells but the header has {expected}. | 1 | 0.07 | 0.43 | student guide | original |
| 247 | `catalogue.ts:630` `firstRowNeedsNumbers` | A first row number needs row numbering to be switched on. | 1 | 0.11 | 0.45 | scheduled break screen | original |
| 248 | `catalogue.ts:631` `rowsIncrease` | Row numbers must increase within a log. | 2 | 0.10 | 0.45 | chooser | original |
| 249 | `catalogue.ts:632` `rowRepeat` | Row number {number} appears more than once in this source. | 2 | 0.09 | 0.44 | unscheduled-break dialog | original |
| 250 | `catalogue.ts:633` `questionNumber` | Expected question number {expected}, found {found}. | 1 | 0.12 | 0.59 | shortcut table | original |
| 251 | `catalogue.ts:634` `questionId` | The question id should be {expected}. | 1 | 0.14 | 0.59 | footer | original |
| 252 | `catalogue.ts:635` `stimulusDangling` | There is no stimulus {id} in section 1. | 1 | 0.11 | 0.48 | exam page | original |
| 253 | `catalogue.ts:636` `stimulusDuplicate` | The stimulus id {id} is used more than once. | 1 | 0.10 | 0.45 | directions panel | original |
| 254 | `catalogue.ts:637` `stimulusUnused` | The stimulus {id} is not used by any question. | 2 | 0.14 | 0.47 | navigator | original |
| 255 | `catalogue.ts:638` `layoutSplit` | The layout should be split, found {found}. | 1 | 0.00 | 0.48 | check-in | original |
| 256 | `catalogue.ts:639` `layoutSingle` | The layout should be single, found {found}. | 1 | 0.08 | 0.50 | check-in | original |
| 257 | `catalogue.ts:640` `layoutEither` | The layout should be single or split, found {found}. | 1 | 0.08 | 0.44 | check-in | original |
| 258 | `catalogue.ts:641` `sourceDuplicate` | The source id {id} is used more than once. | 1 | 0.10 | 0.47 | move-on dialog | original |
| 259 | `catalogue.ts:642` `partDuplicate` | The part {part} appears more than once. | 1 | 0.11 | 0.45 | home (proctor guide) | original |
| 260 | `catalogue.ts:643` `numbersMismatch` | The question numbers {found} do not match {expected}. | 2 | 0.14 | 0.55 | check-in | original |
| 261 | `catalogue.ts:644` `alignTopic` | The topic {topic} is not in unit {unit}. | 1 | 0.00 | 0.46 | unscheduled-break screen | original |
| 262 | `catalogue.ts:645` `alignLo` | The learning objective {lo} does not belong to topic {topic}. | 1 | 0.12 | 0.48 | scheduled break screen | original |
| 263 | `catalogue.ts:646` `alignEk` | The knowledge statement {ek} does not belong to objective {lo}. | 1 | 0.00 | 0.46 | check-in | original |
| 264 | `catalogue.ts:647` `alignSkill` | The skill {skill} is not in skill category {category}. | 1 | 0.00 | 0.45 | chooser | original |
| 265 | `catalogue.ts:648` `scoringParts` | The scored parts and points must match the parts shown in section 2. | 1 | 0.14 | 0.45 | scheduled break screen | original |
| 266 | `catalogue.ts:649` `pointsTotal` | The part is worth {points} points but its earn rules total {earned}. | 1 | 0.10 | 0.40 | scheduled break screen | original |
| 267 | `catalogue.ts:650` `ruleIdsRepeat` | Rule ids must be unique within a part. | 2 | 0.13 | 0.43 | unscheduled-break dialog | original |
| 268 | `catalogue.ts:651` `evidenceSource` | The source {source} does not exist. | 1 | 0.00 | 0.50 | check-in | original |
| 269 | `catalogue.ts:652` `evidenceRow` | The row {row} does not exist in source {source}. | 1 | 0.00 | 0.55 | scheduled break screen | original |
| 270 | `catalogue.ts:653` `assessedLo` | The assessed learning objectives must equal the union of the parts’ objectives. | 2 | 0.09 | 0.38 | move-on dialog | original |
| 271 | `catalogue.ts:654` `assessedSkills` | The assessed skills must equal the set of the parts’ skills. | 2 | 0.10 | 0.43 | exam page | original |
| 272 | `gallery.ts:8` `intro` | Every shared token, icon and primitive control, drawn by the app's own style sheets in each state it has. Hover, presse… | 2 | 0.06 | 0.34 | directions panel (question capture family) | original |
| 273 | `gallery.ts:27` `tokensNote` | Each swatch is a custom property of tokens.css with the requirement, decision or ruling it comes from. | 1 | 0.08 | 0.37 | exam page (discovery notes) | original |
| 274 | `gallery.ts:29` `typeNote` | Three vendored WOFF2 families, loaded by relative URL from fonts/. Interface: Roboto 400, 500, 700. Reading: Noto Serif… | 2 | 0.03 | 0.24 | scheduled break screen | original |
| 275 | `gallery.ts:33` `typeSampleUi` | Section I · Question 12 of 60 · 79:58 | 2 | 0.17 | 0.69 | navigator | generic |
| 276 | `gallery.ts:34` `typeSampleReading` | A clerk opens an attachment that claims to be an invoice, and the workstation begins encrypting shared files. | 1 | 0.12 | 0.39 | directions panel | original |
| 277 | `gallery.ts:35` `typeSampleCode` | deny tcp any -> 10.0.4.20:22  # rule 7 | 1 | 0.07 | 0.34 | student guide | original |
| 278 | `gallery.ts:36` `typeSampleGreek` | αβγδ ΔΩ ± × ÷ – — “quotes” … | 0 | 0.00 | 0.50 | home dashboard | original |
| 279 | `gallery.ts:37` `typeSampleMath` | Symbols: → ⇒ ≤ ≥ ≠ ≈ ∑ √ ∞ ∀ ∃ ¬ ∧ ∨ ⊕ ∈ ∪ ∩ | 0 | 0.00 | 0.38 | More menu | original |
| 280 | `gallery.ts:43` `sizesNote` | Measured values in CSS px at 100% zoom, with their requirement or decision. | 1 | 0.00 | 0.40 | directions panel | original |
| 281 | `gallery.ts:50` `iconsNote` | Our own drawings, one per function, each an SVG under src/assets/own with a one-line function note. They take the text… | 2 | 0.09 | 0.35 | directions panel (question capture family) | original |
| 282 | `gallery.ts:53` `pillsNote` | Primary, secondary, outlined, dark, attention and on-dark pills. Pressed takes precedence over hover; disabled pills ha… | 2 | 0.06 | 0.32 | directions panel | original |
| 283 | `gallery.ts:63` `textButtonsNote` | Text controls take a light fill and an underline on hover. Mark for Review fills its bookmark red and sets its label bo… | 3 | 0.10 | 0.43 | student guide (screens discovery note section 9) | original |
| 284 | `gallery.ts:71` `toolNote` | An icon over a label. The open tool shows a 2 px underline under its label; Annotate reads grey while its sheet is open… | 1 | 0.13 | 0.38 | student guide (screens discovery note section 9) | original |
| 285 | `gallery.ts:74` `iconButtonsNote` | Icon-only controls. The eliminator toggle is framed in white when off and solid blue-violet when on. | 1 | 0.07 | 0.37 | directions panel | original |
| 286 | `gallery.ts:81` `checkboxNote` | The acknowledgment box of a confirmation dialog. | 1 | 0.00 | 0.41 | check-in | original |
| 287 | `gallery.ts:85` `separatorNote` | Our own multicolour dashed rule: 2 px thick, full container width, a whole number of periods of our rhythm so every das… | 2 | 0.06 | 0.29 | practice completion screen | original |
| 288 | `gallery.ts:87` `separatorBar` | Question bar rule (7 periods, 664 px) | 1 | 0.09 | 0.48 | footer | original |
| 289 | `gallery.ts:88` `separatorRhythm` | One period at the 1920 px reference band, in px | 1 | 0.07 | 0.40 | student guide | original |
| 290 | `gallery.ts:96` `focusNote` | A 3 px #9095d1 ring on keyboard focus, on every control and scroll region. Pointer presses leave no ring; typing fields… | 1 | 0.05 | 0.31 | student guide (screens discovery note section 9) | original |
| 291 | `gallery.ts:97` `focusRegion` | A focusable reading region keeps its ring inside the frame. | 1 | 0.09 | 0.43 | scheduled break screen | original |
| 292 | `gallery.ts:100` `popoverNote` | A white popup with a soft shadow and a caret toward its opener. It opens above or below. | 2 | 0.04 | 0.43 | check-in | original |
| 293 | `gallery.ts:103` `popoverBody` | A popup holds a title, a short body and its own controls. | 1 | 0.00 | 0.45 | directions panel | original |
| 294 | `gallery.ts:107` `menuNote` | Rows 56 px tall, each an icon and a label, shown at rest, hovered, focused, pressed and (last row) disabled. Up, Down,… | 2 | 0.07 | 0.36 | tools page (flow discovery note section 4) | original |
| 295 | `gallery.ts:111` `dialogNote` | A white panel over a scrim. Focus moves in on open, stays inside while open, Escape and Close cancel, and focus returns… | 2 | 0.06 | 0.42 | move-on dialog | original |
| 296 | `gallery.ts:119` `readerNote` | Two reading panes side by side, as the split layout and the Section II sources will have them. The pane last pointed at… | 2 | 0.07 | 0.27 | check-in | original |
| 297 | `gallery.ts:122` `readerSample` | A reading aid keeps one line in view and quiets the rest. Move the pointer down this pane and the clear band moves with… | 2 | 0.07 | 0.25 | exam page (discovery notes) | original |
| 298 | `gallery.ts:125` `liveNote` | These respond to pointer and keyboard. Tab to them to see the real focus ring. | 2 | 0.08 | 0.46 | move-on dialog | original |
| 299 | `gallery.ts:129` `sampleDialogTitle` | End this section now? | 1 | 0.18 | 0.65 | move-on dialog | generic |
| 300 | `gallery.ts:130` `sampleDialogBody` | Any time left on the clock will be lost, and you will not be able to come back to these questions. | 6 | 0.23 | 0.66 | move-on dialog | generic |
| 301 | `gallery.ts:131` `sampleDialogCheckbox` | I understand that ending the section now gives up the remaining time. | 3 | 0.20 | 0.47 | unscheduled-break dialog | original |
| 302 | `block-gallery.ts:9` `intro` | Every block list of a fixture exam drawn by the one content renderer: stems, options, stimuli, directions, Section II s… | 2 | 0.10 | 0.30 | directions panel (question capture family) | original |
| 303 | `block-gallery.ts:10` `loading` | Loading the fixture exams… | 1 | 0.14 | 0.53 | More menu | original |
| 304 | `block-gallery.ts:11` `failed` | The fixture exams could not be loaded: {reason} | 2 | 0.12 | 0.46 | scheduled break screen | original |
| 305 | `block-gallery.ts:21` `selectionNote` | Select text in any scope to read its offsets, or type offsets to select them. | 1 | 0.09 | 0.43 | home dashboard | original |
| 306 | `block-gallery.ts:22` `selectionNone` | No text of a scope is selected. | 2 | 0.12 | 0.41 | check-in | original |
| 307 | `block-gallery.ts:42` `blockCount` | {count} blocks in {scopes} scopes | 1 | 0.00 | 0.44 | shortcut table | original |
| 308 | `editor-lab.ts:9` `intro` | A Section II sitting of a development fixture, started directly in the working view, with the real engine, local storag… | 2 | 0.07 | 0.30 | review page | original |
| 309 | `editor-lab.ts:10` `loading` | Starting the lab sitting… | 1 | 0.14 | 0.43 | unscheduled-break screen | original |
| 310 | `editor-lab.ts:11` `failed` | The lab could not start: {reason} | 1 | 0.14 | 0.47 | scheduled break screen | original |

### 7.4 Exam package directions (shown in the directions panel and the intro)

These are exam content, not catalogue strings, but they appear on screen. I scored the directions of the five
release exams sentence by sentence with the same metric: 50 sentences in all, 15 distinct; 14 original, 1 generic, 0 too close. The longest shared run is 3 words, the highest content overlap 0.40 and the highest ratio 0.64. The generic row is "Choose the best answer to each question." (run 2, content 0.40, ratio 0.64; Section I directions of all five exams, `release-dist/exams/exam-N.questions.js`), a stock instruction for a multiple-choice section.

## 8. Labels retained

Labels of ours that equal a reference label. Under constraint 7 a label that is a means of operating the program may
be kept. The last column records whether each is one.

| Label | Where ours appears | Reference location | Means of operating the program |
|---|---|---|---|
| Directions | header control | header | yes, opens the directions panel |
| Hide, Show | timer pill | header; shortcut list | yes, toggles the timer display |
| Annotate | header tool | header | yes, tool name |
| More | header tool | header | yes, opens the menu |
| Back, Next | footer pills; setup and results navigation | footer | yes, navigation commands |
| Question {n} of {m} | footer pill | footer | yes, opens the navigator |
| Mark for Review | question bar toggle | question bar | yes, toggle |
| Option Eliminator (accessible name) | question bar toggle | question bar and tools page | yes, toggle |
| Undo | eliminated choice; editor toolbar | eliminated choice; editor | yes, command |
| Go to Review Page | navigator pill | navigator | yes, navigation command |
| Close, CLOSE | directions panel; annotation sheet; dialogs | the same places | yes, command |
| Save, Cancel | annotation sheet; dialogs | the same places | yes, commands |
| Help | More menu row; panel title | More menu | yes, menu command |
| Shortcuts | More menu row | More menu | yes, menu command |
| Assistive Technology | More menu row; panel title | More menu | yes, menu command |
| Unscheduled Break | More menu row | More menu | yes, menu command |
| Exit the Exam | More menu row; exit dialog pill | More menu | yes, menu command |
| Take Unscheduled Break | dialog pill | dialog | yes, command |
| Resume Testing | break screen pill | break screen | yes, command |
| Resume Testing Now | scheduled break pill at zero | scheduled break screen | yes, command |
| Return to section | early-end dialog link | move-on dialog | yes, command |
| Return to Homepage | completion pill | completion screen | yes, command |
| Line Reader | Assistive Technology switch | tools page and shortcut list | yes, toggle |
| Special characters, Category | editor tool and its picker field | editor | yes, tool name and field label |
| Bold, Italic, Underline, Cut, Copy, Paste, Redo, Superscript, Subscript, Indent | editor toolbar names | editor (text description) | yes, tool names |
| Section I, Section II | header title | header; exam structure | no; the names of the exam's two sections, used as identifiers |
| {section} Questions | navigator and review card heading | navigator heading | no; a heading built from the section name |
| Check Your Work | review page title | review page title | **no**; a screen title, not a control (F-04) |
| Unanswered | results and review summaries (our in-exam legend says "No answer") | navigator legend | no; a status word |
| Unscheduled break | accessible name of the break screen region | menu label | no; it names the region the menu command opens |

Labels that are ours alone: Skip Break, End Section, Start, Begin, Choose, Resume, Results, Export, Delete, Home,
All Sources, "Part {x} of {y}", and the legend captions "Open now", "No answer" and "Marked".

## 9. Mark search

**Result: no owner mark and no logo is in the built app, the AppImage, the release ZIP or the PDFs. The only uses
of the marks are in repository documents and tooling text, listed below (F-08), and a project abbreviation derived
from the course name appears in one shipped file name and one identifier (F-07).**

| Where searched | What was searched | Result |
|---|---|---|
| Tracked source at rc-1, `app/` | all terms | 2 hits, both regular expressions in tests that guard against the marks: `app/e2e/home.spec.ts:25`, `app/src/text/marks.test.ts:7`. No hit in product code or catalogue text. |
| Tracked source, `exams/` | all terms | none |
| Tracked source, study material | all terms | `AP` only as the abbreviation of "access point": `study/glossary.md`, `study/guides/unit-1.md`, `study/guides/unit-3.md`, `specs/framework/unit-1.yaml` |
| Tracked source, repository documents and tooling | all terms | `README.md:1` (the title names the course with "AP") and `README.md:158` (a non-affiliation statement that names the owner); `pyproject.toml:4` and `tools/apcy/__init__.py:1` (descriptions that name the course); process documents under `docs/clean-room/`, `docs/decisions/`, `docs/drafting/`, `reviews/`, `audits/wall/`; guard code and its tests (`tools/apcy/guard.py:33`, `tools/apcy/release_final.py:52`, `tests/test_guard.py`, `tests/test_project_readme.py`, `tests/test_release_archive.py`). See F-08. |
| Tracked file names (2,069) | all terms | none. The directory `tools/apcy/` and the repository name carry the project abbreviation (F-07). |
| Built web files, `release-dist` (71 files) and `app/dist` | all terms | none. `<title>` is `Practice Exam`. There are no image files; icons are inline. |
| AppImage, unpacked (1,308 files): file names | all terms | none. One file name carries the project abbreviation: `usr/lib/libapcy-relocate.so` (F-07). |
| AppImage, unpacked: file contents | owner names | none |
| AppImage: desktop metadata | all terms | none. `practice-exam.desktop` as in section 6.1, with an identical copy in `usr/share/applications/`. No AppStream metainfo file exists (F-09). |
| AppImage: icon | logos | `practice-exam.png`, 128 x 128, our own drawing |
| Window and page titles (desktop matrix evidence) | all terms | `Practice Exam`; `WM_CLASS` `practice-exam`. All 14 matrix runs passed in the kept evidence. |
| Release ZIP: 191 member names and `MANIFEST.json` | all terms | none |
| Release ZIP: 19 non-PDF files | all terms | none |
| PDFs (172): document metadata | all terms | none. Author, Creator and Producer are `Practice`; no PDF has a Title field; `all-keys.pdf` has no metadata at all (F-09). |
| PDFs (172): extracted text | all terms | no owner name. `AP` in 3 PDFs, each time as "(AP)" for access point. No `SAT` or `PSAT`. |
| Our icons and artwork (39 files) | logos | none resembles the owner's wordmark or symbol |

The Tauri binary compresses its embedded web files, so `strings` on the binary shows no page text. For the page
content inside the binary I relied on `release-dist` together with the bundle's `evidence/embedded-check.json`,
which records that the embedded files match it.

## 10. Findings

| Id | Severity | Class | Our location | Reference location | Measurement | Sanitized description |
|---|---|---|---|---|---|---|
| F-01 | blocking | too close, text | `app/src/text/catalogue.ts:26` `saveCaption`; the wording is fixed by `specs/ui/decisions.md:191` (DEC-58), and `specs/ui/flow-tools-section-2.md:291` (UI-FRQ-06) states the function with the same three words | caption above the typed-response toolbar, flow discovery note section 3 | content overlap 1.00 with a six-word reference sentence; ratio 0.86; same position, colour role and function | Our autosave caption uses the same subject, verb and adverb, in the same order, as the reference's caption in the same place. Reword the caption so that it gives the same reassurance with a different choice and order of content words, and reword the function statement in the clean spec so that it no longer carries those words. The sentence is short and functional, so the owner may rule it generic; by this audit's stated threshold it is too close. |
| F-02 | should-review | different, layout | `more--unscheduled-break-view` (O1 break screen); spec text at `specs/ui/flow-tools-section-2.md:240` gives no position for the right-hand group and no name | `ap-csp-unscheduled-break` | pill left edge at 38.3 percent of the width (ours) against 52.3 percent; bottom-left name absent in ours | The right-hand group (heading, two bullets, Resume Testing pill) sits about 14 percent of the width further left than in the reference, and the student's name is not shown at the bottom left. If fidelity is wanted here, start the right-hand group just right of the centre line and show the name at the bottom left as on the scheduled break screen. The clean spec is silent on both points, so the spec needs the two facts first. |
| F-03 | should-review | different, own screen | `visual--home-1920x1080` (S0) | `ap-qrg-dashboard`, `official-quickstart-choose-practice` | every column rated different | Our home screen shares no layout, control set or wording with the reference's home screen. The clean spec defines S0 as our own screen (UI-DEV-03, DEC-18), so no change is expected. Listed because every "different" rating is listed. |
| F-04 | should-review | label, not a control | `app/src/text/catalogue.ts:107` `reviewTitle` ("Check Your Work"), title of S4 and S9 | review page title | identical, 3 words | The review page title equals the reference's title for the same screen. It is a heading, not a means of operating the program, so constraint 7 does not plainly cover it. The owner should decide whether to keep it as the name of a step or have it reworded. |
| F-05 | should-review | generic, near the threshold, text | `app/src/text/catalogue.ts:541` `shortcutTimer` ("Hide or show the timer, or close the five-minute notice") | shortcut list, screens discovery note section 15 | content overlap 0.75; ratio 0.72; longest run 3 words | The description of the timer shortcut names the same two actions in the same order as the reference's row for that shortcut. It describes what the key does, which limits the ways to say it, and it is below the too-close threshold of 0.80. Listed so that the owner can confirm the generic class. |
| F-06 | should-review | generic, icon set | `app/src/assets/own/location.svg`, `unanswered.svg`, `bookmark.svg` as used together in the navigator legend | navigator legend, `ap-csp-question-navigator` | IoU 0.62 / 0.82, 0.28 / 0.59, 0.26 / 0.49 | Each drawing is our own and each is a stock pictogram, but the legend uses the same three ideas for the same three states as the reference: a pin for the open question, a dashed square for no answer and a red ribbon for marked. The captions and the corner mark on cells are our own. The owner should decide whether the set of three ideas is functional signalling or should use other ideas. |
| F-07 | should-review | mark, derived abbreviation | AppImage file `usr/lib/libapcy-relocate.so` (named in `AppRun`); identifier `dev.apcyprep.practice` (`app/src-tauri/tauri.conf.json`, embedded in `usr/bin/practice-exam`, and the fontconfig cache path in `etc/fonts/fonts.conf`); paths `tools/apcy/...` quoted in `usr/share/doc/practice-exam/NOTICE.md` | none | 1 shipped file name, 1 identifier, 2 quoted paths | The shipped package contains the project abbreviation "apcy", which is formed from the course name's initials. It is lower case, is never shown in the interface and is not the mark as such. The identifier also names the per-user data folder. Listed because the issue asks for installer metadata and file names to be searched; the owner decides whether a derived abbreviation matters. |
| F-08 | note | mark, repository documents | `README.md:1`, `README.md:158`, `pyproject.toml:4`, `tools/apcy/__init__.py:1` | none | 4 places | The repository's own documents name the course with "AP", and the README's non-affiliation statement names the owner. None of this text is in the built app, the AppImage, the ZIP or the PDFs. |
| F-09 | note | metadata, absent | AppImage (no AppStream metainfo file); 172 PDFs (no Title field); `all-keys.pdf` (no metadata) | none | 0 files with a title | There is no document title or store metadata to carry a mark. Nothing was found; recorded so that the empty result is not read as an unsearched place. |
| F-10 | note | text, development only | `app/src/text/gallery.ts:130` `sampleDialogBody` | move-on dialog body | longest run 6 words, holding 1 content word; ratio 0.66 | A sample sentence in the development gallery shares a six-word run of common function words, and its closing three words, with a sentence of the reference's move-on dialog. It is the closest string in the repository after F-01. The file is not in the release build (confirmed absent from `release-dist/app.js`), so the class is generic and nothing ships. If the gallery text is ever reused in a release screen, reword it first. |
| F-11 | note | generic icons, high overlap | `more.svg`, `close.svg`, `chevron-up.svg`, `location.svg`, `help.svg`, `warning.svg`, `battery.svg`, `clock.svg` | the matching reference icons; for `clock.svg` and `location.svg` also the third-party clone's icons | dilated IoU 0.80 to 0.92 | These are stock pictograms (three dots, a cross, a chevron, a pin, a ringed question mark, a warning triangle, a battery, a stopwatch). High overlap is expected for such shapes and none copies a distinctive detail. Recorded for completeness. |
| F-12 | note | typography | `more--unscheduled-break-dialog` title | `ap-csp-unscheduled-break-modal` | ours bold, about 18 px; reference regular, about 24 px | The dialog title is smaller and heavier than the reference's. The panel itself matches. |
| F-13 | note | colour values | question view, panels, sheets, break and completion screens | the matching captures | 18 exact values equal | Outside the separator, 18 measured colour values equal the reference's exactly, as the clean spec asks (for example the bar grey, the pill blue, the yellow pill, the two dark backgrounds and the navy completion background). Ruling R2 limits only the separator, which is our own. Recorded as a fact for the owner. |
| F-14 | note | labels and order | `annotate--sheet-new` | `ap-csp-annotate-panel` | 3 field labels reworded; swatch and label order swapped | The annotation sheet matches in size and colour, but our three field labels are our own wording and the swatch comes before its label. Rated close, not different. |

### 10.1 Counts

| Severity | Count |
|---|---|
| blocking | 1 |
| should-review | 6 |
| note | 7 |

| Class | Count | Ids |
|---|---|---|
| too close (text) | 1 | F-01 |
| different (layout or own screen) | 2 | F-02, F-03 |
| label that is not a control | 1 | F-04 |
| generic (text or icons) | 4 | F-05, F-06, F-10, F-11 |
| mark and metadata | 3 | F-07, F-08, F-09 |
| typography, colour, label order | 3 | F-12, F-13, F-14 |

### 10.2 Blocking findings, for filing

**F-01, autosave caption.** `app/src/text/catalogue.ts:26` (`saveCaption`), decided in `specs/ui/decisions.md:191`
(DEC-58) and described in `specs/ui/flow-tools-section-2.md:291` (UI-FRQ-06). The caption above the response-box
toolbar uses the same three content words in the same order as the reference's caption in the same place. Reword
the caption with a different choice and order of content words, and reword the spec's function statement so that it
does not carry them. Keep the function: tell the student that nothing needs to be done to keep the response.

## 11. What I could not do

1. **Response editor.** The capture of the reference's typed-response editor is not among the named references, so
   the editor, its toolbar icons and the special-characters picker were compared with the text description in the
   flow discovery note only. The twelve toolbar icons carry no pixel comparison.
2. **Screens without a reference capture.** S1, S2, S8, S9, the exit confirmation, the Help and Assistive Technology
   views, the five-minute notice, the hidden-timer state, the split layout, the line reader and the selected-choice state
   are not rated. The
   Shortcuts view was compared with the reference's shortcut list as text.
3. **Small captures.** The reference captures for S4 and S5 (582 x 436), S6 (477 x 358) and S10 (426 x 320) are
   small, and two are from the reference's other exam family. They support structure and colour only, so sizes there
   are rated close at best.
4. **Native macOS menu strings.** None exist in rc-1, which builds for Linux only.
5. **New runs.** I ran no container and did not start the app; every screen came from the kept e2e screenshots.
6. **Binary contents.** Page text inside the Tauri binary is compressed; see the last paragraph of section 9.
7. **Clone source.** Only the clone's 11 icon files were available at the named paths. Its commit is quoted from the
   discovery note, not checked against a clone.
8. **Unicode names.** The glyph names in `symbols.ts` were classed as a group, not row by row.
9. **Other auditor.** As instructed, I did not read any other report under `audits/visual/`.

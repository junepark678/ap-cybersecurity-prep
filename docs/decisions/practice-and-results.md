# Practice options, results and review

[Issue #89][issue] · B3.1 · ROOM-CLEAN · ENV-REVIEW

## Rulings

These decisions reconcile the [Astra findings][astra] and [Fable findings][fable].
**R10, R11, R14 and R17 are fixed inputs** from [#89][issue] and the
[UI rulings][ui]. DEC-19 already settles how the student selects a strict
timed sitting. This record supplies the remaining practice choices.

| Question | Decision | Reason |
|---|---|---|
| Break · R17, constraint 8 | Keep the ten-minute break. Always show **Skip Break** during the countdown, then **Resume Testing Now** at zero. | The student controls the start of Section II in every mode. |
| Early end · R10, DEC-19 | **Practice mode** starts on. Review Next requires confirmation to end a section. Turning the switch off requires timed sections to run to expiry. | One switch lets students rehearse either rule without conflicting settings. |
| Exit | A running section keeps its saved deadline while the attempt is closed. Explain this before exit and require acknowledgment. | Closing the app cannot buy extra working time. |
| Timing | Default to Standard. Also offer Time and a half and Untimed. Fix the choice at Begin. | Students can choose a paced sitting or study without a deadline before seeing questions. |
| Entry · R11 | Use our own Home and short Setup only. Omit sign-in, check-in, codes, pledge, proctor and device-lock steps. | A solo sitting needs no administrative simulation. |
| Student name | Require a typed, nonblank local name or alias. Show it in the left footer, at bottom left on the break, in history and on Results. | Students can identify their work without disclosing a real name. |
| Results | Open Results from a finished attempt on Home. Show MCQ counts and breakdowns immediately. | The same path works on finishing and on later visits. |
| Self-scoring | Show each response beside its guidelines. Require 14 explicit judgments before showing FRQ points and the weighted percentage. | An unscored criterion is not zero. |
| Review | Offer read-only answers, keys and explanations with combined filters as soon as Results opens. | Students can investigate missed questions while FRQ scoring is incomplete. |
| Attempts | Keep a local history per exam with Resume or Results, JSON export and import, and confirmed deletion. | Repeating a form should preserve earlier work. |
| Title · R14 | Name each form **Practice Exam N** using its number. Keep **Practice Exam** as the window title and Section I or Section II in the exam header. No College Board, Bluebook or AP marks in the UI. | Neutral titles distinguish forms without suggesting endorsement. |

## Deviations from a real sitting

1. **Skip Break** is available immediately and throughout the countdown, even
   with Practice mode off. One activation goes directly to part A (R17).
2. Confirmed early end from either review is on by default, including under
   standard timing. Setup lets the student disable it for a timed attempt (R10).
3. Students can choose 1.5× time without approval. Early end follows the switch
   for the entire extended duration. Passing the standard deadline never changes
   eligibility. Untimed removes section countdowns, warnings and automatic ends.
4. Home, Setup, a local alias and neutral numbered titles replace administrative
   entry, verified identity and branding. There is no device lock (R11, R14).
5. Students confirm exit and resume on their own from Home. The running
   deadline and one-way section locks still apply.
6. Completion saves locally without submission. Students can repeat a form,
   keep multiple attempts, transfer them by local file and delete them.
7. After completion students see scores and breakdowns, judge their own FRQ
   against the guidelines and explore filtered questions, keys and reasons.

The [certified flow][flow] describes the timing and entry differences.
These practice choices make no claims about unverified screens.

## Setup and clocks

On Home (S0), **Choose** opens Setup (S1) with the form title, durations,
Name, Timing, Practice mode, Back and Begin. Show the [storage notice][storage]
and the [small-window advisory][viewport] when applicable. Start each visit
with an empty name and the defaults below. Trim the name, enable Begin once
nonblank and pass `studentName` alongside `options` in [`startAttempt`][commands].
Begin fixes these [`PracticeOptions` fields][options] for this attempt.

| Field | Default | Setup rule |
|---|---|---|
| `timing` | `'standard'` | Use package section minutes, 80 and 50 on [full exams][format]. Also offer `'extended'` and `'untimed'`. |
| `extendedMinutes` | Omitted | Supply only for `'extended'`. Round each section's minutes × 1.5 up to a whole minute, giving `{ I: 120, II: 75 }` on full exams. |
| `allowEarlyEnd` | `true` | Practice mode is the only switch. Off sets `false` for either timed mode. Force on and disable the switch for Untimed. Restore its previous timed setting when leaving Untimed in Setup. |
| `breakMinutes` | `pkg.break_minutes` (10) | Same in all modes. No control or extension. |
| `clockOnExit` | `'runs'` | Fixed. No pause or freeze option. |

**Start and end.** Begin opens the off-clock Section I directions (S2).
Start opens question 1 with the full allowance. Next on question 60 or part E
opens review (S4 or S9) without locking. Only review Next opens S5. Explain
the permanent lock and any time forfeited. Start with the acknowledgment
unchecked. Checking it enables End Section, which sends `endSection` with
`confirmed: true`. Return to section, Close or Escape cancels to review.
In strict timed practice omit review Next and its shortcut until expiry,
keeping Back and jumps. Untimed always allows confirmed ending, including on
restore. Show “Untimed” with no Hide, timer shortcut or five-minute alert.
Keep the exit, early-end and unscheduled-break confirmations in Untimed,
with wording that omits warnings about lost time.

**Exit and recovery.** Explain how to Resume and that a live timer keeps
running. Require a fresh acknowledgment. Cancel leaves the screen unchanged.
Confirming Exit the Exam saves
and returns Home. Review, dialogs, unscheduled breaks, sleep, reload and
closure all consume timed section time. On return use the later of the saved
`lastObservedNow` and the device clock. Apply [missed deadlines][transitions]
before accepting input, keeping timely work and rejecting late edits.

| Event | Required outcome |
|---|---|
| Exit from review, then Resume with time left | Open the last working question or part with the remainder. A reload on review restores review. |
| Return with 1–300 seconds left | Force the timer visible and show the outstanding five-minute notice once on a live header. Expiry takes precedence. |
| I ends | Lock I. Start the scheduled break (S6) at I's deadline or the instant of confirmed early end. A return four minutes after expiry shows 6:00. After twelve minutes it waits at 0:00. |
| Activate Skip Break or Resume Testing Now | `skipBreak` during countdown or `resumeAfterBreak` at zero opens S8 at part A with the full II allowance. No prompt, S7 or automatic start. A skip crossing zero still works. Repeated activations cannot restart II. |
| II expires, including while closed | Lock II and show completion (S10) on reconciliation. A confirmed early end from S9 also goes to S10. |
| Confirmation reaches the engine at expiry | Lock first. Reject `endSection` with `timeExpired`. Honor an already confirmed exit by saving the new break or finished phase and returning Home (T21). |

The scheduled countdown runs even in Untimed and while closed. Waiting at
zero never consumes Section II time.

## Results and self-scoring

Keep S10's save status, Help, Home and Return to Homepage (DEC-30–31). Both
ways home request a save, preserve any warning and focus **Results** on this
attempt. On activation restore its `finished` record, load the matching local
[answers][package], validate the exam ID, hash and payload, and call
`openResults`. On failure keep the locked work, report the problem and offer
retry. Repeat validation and scoring on every open. Release answer data on
leaving Results. Home and live review never load it.

These are all the score figures for a full form. Use the [engine tallies][scores]
and the question numbers in the answer package.

| Display | Exact rule |
|---|---|
| Section I | **C/60 correct**, **W incorrect selections**, **B unanswered**. C counts choices equal to the key. B counts blanks. W = 60 − C − B. Every question counts once, including blanks. Marks and strikes carry no points. |
| By unit | **Correct / total** for Unit 1 through Unit 5, in order, from `byUnit`. |
| By skill category | **Correct / total** for 1 Analyze Risk, 2 Mitigate Risk and 3 Detect Attacks from `bySkillCategory`. Expand a category for the same counts by assessed skill code from `bySkill`. Start collapsed. Each table's top-level rows sum to C and 60. |
| Section II progress | **D/14 criteria scored**, where D counts explicit decisions of either 0 or 1. While D < 14 show only progress and a prompt to finish scoring. Withhold both the FRQ total and composite. |
| Section II points | At D = 14 show **F/14 points**, where F counts decisions of 1. |
| Composite | At D = 14 show **(70 × C / 60 + 30 × F / 14)%** with the student's counts and the 70% MCQ / 30% FRQ weights. Keep the exact fraction until `displayComposite(results)` rounds half up to two decimals. Append the percent sign. |

Always show **“No official score scale exists for this practice exam.”**
Give no 1–5 estimate, grade, cutoff, separate section percentages or provisional
composite. Short fixtures use their actual MCQ total and can only produce a
composite if exactly 14 one-point criteria exist and all are decided.

Place each A–E prompt and locked, formatted response beside its [scoring
guidelines][rubric]. Keep sources and evidence rows accessible. Group by
subpart alongside the shared response. Show earn and no-earn rules, examples,
notes and a model response the student can reveal. Only one-point earn rules
have controls. Use `criterionId(part, rule.id)` so a repeated local ID in a
different part or subpart addresses a separate decision.

Send `scoreCriterion` with that ID and **Earned** (1), **Not earned** (0) or
**Unscored** (`null`, initial or cleared). Even a blank response starts
unscored. Save each judgment locally and allow revision on reopening.
Clearing any judgment immediately hides the points total and composite.
In a read-only window disable scoring until takeover.

*Added on 2026-12-31.* Results can also print Section II for hand grading, as
one document: a score sheet, then each prompt, written response, criterion,
note and model response, then the sources. Every criterion has an empty box
for Earned and for Not earned, whatever was judged on screen, and the sheet
carries the no-official-scale statement. Points counted by hand are not entered
back except by judging the criteria in the app.

**Check.** With 40 correct, nine ones and four zeros give 13/14 scored and
no composite. A final zero gives 9/14 points and **65.95%**. Change that
zero to one for 10/14 and **68.10%**. Clear it and reopen to see 13/14
scored again. Fully decided zero and perfect attempts give **0.00%** and
**100.00%** respectively.

## Question review

Show all MCQs in form order by default. Each question includes its number,
stimulus, stem, A–D options, unit, skill, saved mark, strikes, highlights and
notes. Label the student's selection (or “No answer”) and key in words. Show
the explanation and the reason for every option from `option_evidence`.
Answers and annotations stay locked. Review Section II beside the rubric.

Combine filters by intersection. **Result** offers All, Wrong, Unanswered
and Correct. Wrong includes blanks, so its count is W + B. **Marked** tests
the saved flag even on a correct answer. **Unit** matches a unit number.
**Skill** matches a category or an exact code such as `2.A`. Back and Next
move within matches. Offer Clear filters, including when no questions match.
A marked blank passes Wrong + Marked. A marked correct answer fails that
combination. Filtering never changes scores or work.

## Attempts and privacy

*Amended for the Trainer on 2026-12-25: [sync through a folder](#amendment-2026-12-25-sync-through-a-folder-522).*

**Nothing leaves the device through the app.** There is no account, network
submission, sync, analytics or remote scoring. Say where work is kept on Home
and Setup. Use the [local app profile][profile] for the attempt ID index and
one [versioned snapshot][snapshot] per attempt, with storage bookkeeping.

- Save the attempt and exam IDs, exam hash, name, options, phase, positions,
  locks, end reasons, deadlines, highest observed time, timer and warning
  state, break state and view preferences.
- Save selections, strikes, marks, annotations and notes, formatted responses
  and the explicit 0/1 criterion decisions. An absent decision means unscored.
  Save the Results screen as `finished`. Both stored snapshots and exports exclude
  question content, answer keys, explanations, guidelines and calculated scores.

| Action | Behaviour |
|---|---|
| History | Group attempts by exam. List unfinished attempts with Resume above the available exams, then finished attempts with Results under each exam. Sort each list by latest observation first. Show form, name, timing, status, last observation and attempt ID. Show no scores on Home. Starting again keeps earlier attempts. Warn if an earlier clock is running. |
| Save failure | Announce memory-only operation on Home and Setup if storage is unavailable. Report saved only on storage acceptance. Retain unsaved work in memory with a warning, retry and Export, including on S10. Never truncate or silently prune attempts. |
| Export | On request write one local JSON file, including name, answers and notes in plain text. Warn before export. Use the [desktop download rule][download] with a generated filename and directions to check Downloads. The page cannot confirm completion. |
| Import | Validate the entire chosen JSON file before writing. Check version, shape, phase, compatibility with the timing rules above, locks, work and installed exam ID and hash. Preserve deadlines and decisions. Reconcile time before accepting input. Reject failures with a reason and leave history intact. |
| Duplicate ID | Reject older or equal revisions and any whose order is unknown. Ask before replacing with a demonstrably newer compatible record. Never roll back progress, change locked work, extend deadlines or replace a finished sitting with unfinished work. B0.6 owns revision ordering and file handling. |
| Delete | Identify the selected attempt and require acknowledgment before deleting its record and index entry. Cancel pending writes for it. Leave other attempts and exported files alone. Cancel changes nothing. |

Keep corrupt or unmatched stored attempts visible with their status. Offer
Export where readable and Delete. Do not offer Resume or Results for them.

## Reconciliation

Both reports agree on the four fixed inputs, DEC-19, timing modes, the
running clock, local-only storage, the four review filters and the 14-decision
threshold. The following choices resolve the differences and [Fable's open
points][gaps].

| Topic | Proposals and resolution |
|---|---|
| Name | Astra starts empty. Fable prefills the last name and adds a 60-character limit. Use Astra's empty field to avoid carrying another student's identity into a new sitting. DEC-18 and the engine require only a nonblank name. |
| Results entry | Astra adds View Results on S10 and Home. Fable keeps it on Home and moves focus there. Choose Fable to preserve the completion controls and give returning students the same route. |
| Score detail | Keep Fable's split of missed MCQs and expandable skill counts to help locate gaps. Keep Astra's progress-only display until all judgments are in. Omit Fable's partial and per-part totals and blank-part bulk zero button so each point receives a deliberate decision. |
| Review | Extend Astra's four filters with Fable's Correct and Unanswered choices and read-only annotations. These distinguish omissions and preserve the student's reasoning. Use numbered units and skill codes from alignment. Extra topic, difficulty and objective labels are unnecessary for these filters. |
| History and import | Astra proposes a new ID for every collision. Adopt Fable's revision check to preserve one history per sitting and protect newer work. The saved clock reading alone cannot establish revision order, start or finish dates, or time spent. |
| Untimed and extended | Keep Fable's unscheduled break and adapt the wording while preserving DEC-27. Follow both reports on the full-duration Practice mode switch. The engine has no separate standard-time threshold for extended attempts. |

### Corrections against the integrated engine

Both reports reviewed provisional engine A at `12ac94b`. Two details changed
the outcome of this review.

- Both include derived scores in storage. Fable also proposes a Home score
  line. [Snapshot v1][snapshot] persists decisions only for scoring. A new
  Results visit rebuilds the tallies with validated answers. Home cannot
  distinguish a never-opened result from one with all judgments cleared.
- [Astra's timing checks][astra-time] and [Fable's exit cases][fable-time]
  treat a late confirmation as refused. [T21 and G12][transitions] distinguish
  a confirmed exit from a late edit or early end. Only the latter two fail
  with `timeExpired` at that boundary.

## Review evidence

The independent reports are preserved at
[`reviews/practice/practice-and-results-astra.md`][astra-report] and
[`reviews/practice/practice-and-results-fable.md`][fable-report].
Both used [`d031bea8ca71f3522bcfdad74da78aa06d26280c`][base]. Its four
[certified UI inputs][wall] are unchanged from `949fc38`.

The integration review used `git show` at
`796aee62b05dcf38599842f0edbc01e56a363f45`. The linked copies at `ee13000`
have identical Git blobs for all four files. The examples are acceptance
checks for the screens that will implement these decisions.

| File reviewed | Findings |
|---|---|
| [`docs/app/session.md`][transitions] | T03–T21, C01–C07 and G05/G12/G17–18 cover section locks, clocks, exit and restore. [Snapshot v1][snapshot] and [Results][scores] separate stored work from calculated scores. |
| [`app/src/engine/types.ts`][commands] | `studentName` sits beside `options`. The commands include separate break actions, `openResults` and `scoreCriterion`. |
| [`app/src/contracts/session.ts`][options] | `PracticeOptions` requires extended minutes only in Extended. `SavedAttempt` omits the live `results` field. |
| [`app/src/engine/scoring.ts`][calculation] | Qualified IDs keep subparts distinct. The exact fraction requires 14 decisions and only its display rounds. |

## Amendment 2026-12-25: sync through a folder (#522)

The user asked on 2026-12-25 for an Android app and to "make progress able to be synchronized via syncthing". That request is the reason
this record changes. "Nothing leaves the device through the app" and "no sync" under Attempts and privacy now read:

- **Mock attempts:** unchanged. They stay on the device and leave it only in a file the student exports.
- **The Trainer:** the learner may pick one folder. The app then copies the Trainer's progress log and a short weak-skill report
  into it as plain text, and reads what other devices put there. It is off until a folder is picked. The app says beforehand that anyone
  who can open the folder can read the answers.
- **Finished mocks in the Trainer:** when the learner uses them, the log records for each question its id, skill, difficulty and whether it
  was right. It never records the question, the response or the student's name.
- There is still no network connection, account, analytics or remote scoring. Another program, such as Syncthing, moves the folder.

[0010](0010-trainer.md) sections 2.6, 3.6 and 3.7 hold the rules.

[issue]: https://github.com/junepark678/ap-cybersecurity-prep/issues/89
[base]: https://github.com/junepark678/ap-cybersecurity-prep/commit/d031bea8ca71f3522bcfdad74da78aa06d26280c
[astra-report]: ../../reviews/practice/practice-and-results-astra.md
[fable-report]: ../../reviews/practice/practice-and-results-fable.md
[astra]: ../../reviews/practice/practice-and-results-astra.md#rulings
[fable]: ../../reviews/practice/practice-and-results-fable.md#ac1-each-question-has-a-ruling-and-a-one-line-reason
[astra-time]: ../../reviews/practice/practice-and-results-astra.md#timing-checks
[fable-time]: ../../reviews/practice/practice-and-results-fable.md#the-clock
[gaps]: ../../reviews/practice/practice-and-results-fable.md#gaps
[wall]: ../clean-room/wall-log.md
[ui]: ../../specs/ui/decisions.md#starts-deadlines-and-recovery
[flow]: ../../specs/ui/flow-tools-section-2.md#31-what-the-reference-does-at-standard-timing
[format]: ../../specs/exam-format.md
[storage]: 0001-exam-app-architecture.md#5-persistence
[viewport]: 0001-exam-app-architecture.md#13-minimum-supported-viewport
[profile]: 0002-tauri-desktop-shell.md#4-storage
[download]: 0002-tauri-desktop-shell.md#3-native-surface
[package]: ../contracts.md#exam-package
[rubric]: ../contracts.md#frq-record
[transitions]: https://github.com/junepark678/ap-cybersecurity-prep/blob/ee13000d3711dc8163d22e9ec07d3187c9d5be0a/docs/app/session.md?plain=1#L47-L126
[snapshot]: https://github.com/junepark678/ap-cybersecurity-prep/blob/ee13000d3711dc8163d22e9ec07d3187c9d5be0a/docs/app/session.md?plain=1#L171-L199
[scores]: https://github.com/junepark678/ap-cybersecurity-prep/blob/ee13000d3711dc8163d22e9ec07d3187c9d5be0a/docs/app/session.md?plain=1#L201-L215
[commands]: https://github.com/junepark678/ap-cybersecurity-prep/blob/ee13000d3711dc8163d22e9ec07d3187c9d5be0a/app/src/engine/types.ts#L7-L38
[options]: https://github.com/junepark678/ap-cybersecurity-prep/blob/ee13000d3711dc8163d22e9ec07d3187c9d5be0a/app/src/contracts/session.ts#L37-L85
[calculation]: https://github.com/junepark678/ap-cybersecurity-prep/blob/ee13000d3711dc8163d22e9ec07d3187c9d5be0a/app/src/engine/scoring.ts#L6-L29

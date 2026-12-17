# Practice settings, scores and review

**Astra · independent design answer for [B3.1, issue #89][issue] · ROOM-CLEAN · ENV-REVIEW**

I reviewed [d031bea8ca71f3522bcfdad74da78aa06d26280c][base] and the provisional [engine A contract at 12ac94b08d7279de6fb7d7f103a5200be38bd3d9][engine]. These are product decisions and acceptance checks. I inspected documents and option types only.

## Rulings

R10, R11, R14 and R17 are **fixed inputs** from [#89][issue] and the [UI decisions][ui]. Keep all four in force across the timing choices.

| Question | Ruling | Reason |
|---|---|---|
| Break · R17, constraint 8 | Keep ten minutes and an immediately available Skip Break in every mode. At zero replace it with Resume Testing Now. | The student controls when Section II starts, even in strict practice. |
| Ending a section · R10 | Keep confirmed early end on both review pages. Use the existing Practice mode switch, on by default. Switching it off selects strict timing. | One switch lets students rehearse waiting for expiry without conflicting settings. |
| Exit | A timed section continues against its saved deadline while closed. Warn before exit and require acknowledgment. | Closing and reopening cannot grant extra working time. |
| Timing | Offer Standard by default, Extended at 1.5× and Untimed. Fix the choice at Begin. | Students can choose paced rehearsal or slower study before seeing questions. |
| Entry · R11 | Use our own Home and short Setup only. Omit check-in, sign-in, codes, pledge, proctor and device-lock steps. | A solo sitting needs no administrative simulation. |
| Name | Require a nonblank local display name at setup. Permit an alias. Show it in the [footer][foot] on work and review screens and at lower left on the break. | An alias identifies the attempt without requiring a real identity. |
| Results | Show MCQ results and guided FRQ self-scoring on opening Results. Reveal the weighted percentage only after all 14 decisions. | A missing judgment must never lower the student's score. |
| Review | Offer a read-only question review with explanations and four combinable filters as soon as results open. | Students can investigate a missed item before finishing self-scoring. |
| Attempts | Keep separate histories per exam, with Resume or Results, local JSON export and import, and confirmed deletion. | Repeating a form should preserve earlier work until the student removes it. |
| Title · R14 | Use **Practice Exam N** with the form number, e.g. **Practice Exam 3**, wherever the form is named. No College Board, Bluebook or AP marks in the UI. | A neutral title identifies the form without implying endorsement. |

## Setup and engine options

Home shows unfinished attempts above the available exams. Choose opens Setup with the form title, durations, timing selector, Practice mode, an initially empty Name field, Back and Begin. Reject whitespace-only names and pass the trimmed name as `studentName` beside `options` in `startAttempt`. Begin freezes this attempt's choices. Reset defaults for a new attempt.

Pass all required [`PracticeOptions` fields][options] explicitly. These examples use the full practice forms.

| Timing selection | `timing` | `extendedMinutes` | Section I / II | `allowEarlyEnd` |
|---|---|---|---|---|
| **Standard (default)** | `'standard'` | omit | 80 / 50 min | `true` by default, `false` for strict |
| Extended | `'extended'` | `{ I: 120, II: 75 }` | 120 / 75 min | Same as Standard |
| Untimed | `'untimed'` | omit | No section deadlines | `true` |

Set **`breakMinutes: 10`** and **`clockOnExit: 'runs'`** in every row. Offer no break-length, freeze or pause setting. Standard uses package minutes. For Extended, setup supplies each section's minutes multiplied by 1.5, rounded up if needed for the integer contract. The engine's 90/60-minute fixture yields 135/90, so it must not set production defaults. In Untimed, force Practice mode on and disable the switch with an explanation. Restore the previous timed choice when returning to a timed mode in setup. A restored untimed attempt always permits confirmed endings, even if its stored flag is false. See [DEC-18–26][ui] and [engine settings][settings].

## Timing checks

| Action | Required observation |
|---|---|
| Wait on the Section I intro after Begin, then press Start | The intro consumes no section time. Question 1 opens with the full selected time. Untimed displays “Untimed” without Hide, a warning or automatic expiry. |
| Go forward from question 60 or part E | Enter review S4 or S9 without locking. Only review Next can open the early-end dialog. In timed strict mode omit that Next and block the early-end shortcut throughout the selected duration, including all extended minutes. Keep Back and item jumps. |
| Open the early-end dialog twice | Each time start unchecked. Explain loss of remaining time where applicable and permanent lock. Enable End Section only after acknowledgment. Escape, Close or Return to section cancels to review. Confirmation locks the section and opens break S6 after I or completion S10 after II. Untimed uses this same path. |
| Exit a timed section through More | Explain “The timer keeps running while this attempt is closed. Choose Resume on Home to return.” Require a fresh checkbox. Cancel preserves the current screen. Confirm flushes work and opens Home. For untimed, acknowledge leaving and explain resumption without a running-clock warning. |
| Resume before expiry | Explicit exit from review resumes at the last working question or part. Reloading review restores review. An unscheduled break returns to its originating screen. The timer runs during review, dialogs, unscheduled breaks, sleep and closure. |
| Observe a deadline or move the clock back | Before accepting input, use `now = max(lastObservedNow, wallClockMs)` and `seconds = max(0, ceil((deadlineMs − now) / 1000))`. With 1–300 section seconds left, force the timer visible and warn once on the next live header. At or past the deadline lock first, retain timely work and reject late edits or confirmations. Expiry supersedes a missed warning. |
| Return 4 or 12 minutes after I expires | Show S6 at 6:00 or waiting at 0:00 respectively. Anchor the break to I's deadline or, for a manual finish, the confirmation instant. The ten-minute break runs even between untimed sections. Expired II goes straight to S10. |
| Activate Skip Break while positive, including a click delivered across zero, or Resume Testing Now at zero | Wait indefinitely at zero without consuming II time. Either activation opens S8 at part A immediately with the full selected allowance. No prompt, second intro or automatic start. Repeated or competing activations cannot restart II. |

These checks follow [the certified flow][flow], [DEC-20–31][ui] and [engine transitions T02–T16 and C01–C07][transitions].

## Results and self-scoring

Keep S10's save status and Home controls. Add **View Results** in its guidance card and on the completed attempt in Home. Lock both sections first. Load and validate the matching local answers only when opening results, including a reopened review. On a missing or mismatched key, keep the work, explain the problem and offer retry. Release answer data on leaving results. Live review never reveals correctness. See [answer separation][answers] and [snapshot and scoring][scoring].

| Display | Exact rule | Reason |
|---|---|---|
| MCQ | Show **C/60 correct**. C counts selected letters equal to the key. Every blank is in the denominator and earns no point. Marks and strikes have no independent effect. | Every question has equal weight. |
| Breakdown | Two MCQ tables show **correct / total** per unit (1–5) and per assessed skill category (1–3), in numeric order. Use each question's alignment once per table. Each table's columns sum to C and 60. | Counts show how much evidence underlies each result. |
| FRQ in progress | Show **D/14 criteria scored**. D counts explicit 0 or 1 decisions. Leave the FRQ total and composite absent while D < 14. | An unscored criterion is distinct from a zero, even for a blank response. |
| FRQ complete | Show **F/14 points**, where F counts the ones across the 14 decisions. | Every one-point criterion contributes once. |
| Composite | Only at D = 14, show **70% MCQ + 30% FRQ** and `(70 × C / 60 + 30 × F / 14)%`. Keep full precision until display, then use `displayComposite` to two decimal places. | Rounding each contribution first can change the total. |

Show **“No official score scale exists for this practice exam.”** Never provide a 1–5 estimate or conversion. For shorter test packages use actual MCQ denominators and withhold the composite if the 14 criteria are absent.

Place each locked A–E response beside its [scoring guidelines][rubric], including the corresponding subparts, evidence, model response, earn and no-earn rules, examples and any notes. Provide scoring controls only for one-point earn rules. Use part, optional subpart and rule ID together, so shared response boxes cannot merge judgments. Offer **Unscored** (`null`, initial or cleared), **Earned** (`1`) and **Not earned** (`0`). Save each change locally. Reopening restores decisions. Clearing any decision immediately hides the FRQ total and composite everywhere.

**Check.** For C = 40, nine ones and four zeros give 13/14 scored and no composite. An explicit final zero yields 9/14 points and **65.95%**. Change that zero to one for 10/14 and **68.10%**. Clear it to return to 13/14 scored. Fully decided all-zero and perfect attempts produce **0.00%** and **100.00%** respectively.

## Question review

Default to all MCQs in form order. For each, show its number, original stimulus if any, stem, A–D choices, mark, unit and skill, the student's selection or “No answer”, key, explanation and the [reason for each option][package]. Label the answer and key in text so colour is optional. Keep FRQ review with self-scoring.

**Wrong** includes blanks and incorrect selections. **Marked** uses the saved flag regardless of correctness. **Unit** and **Skill** match alignment, with exact skill codes such as `2.A` within their categories. Require every active filter to match. Show a no-matches message and Clear filters. A marked blank passes Wrong + Marked and a marked correct answer passes Marked alone. Filtering must leave the score tables and locked work unchanged.

## Attempts and privacy

**Nothing leaves the device through the app.** No account, sync, submission, analytics or remote scoring. Keep the [versioned attempt][scoring] and list index in the [local app profile][storage]. Include attempt ID, exam ID and hash, display name, options, phase and position, section locks, deadlines, last observed time, warning and break state, preferences, selections, marks, strikes, annotations and notes, formatted responses, aggregates and criterion decisions. Exclude package content, keys, explanations and scoring guidelines from both stored records and exports.

| Operation | Ruling and acceptance check | Reason |
|---|---|---|
| History | Group attempts by exam. Identify each by name, timing, status and an attempt identifier. Resume unfinished work after time reconciliation. Reopen completed work in Results with answers locked. | Repeated attempts with the same name must remain distinguishable. |
| Save failure | Indicate memory-only operation at Home and Setup. Report save success only on storage acceptance. If a write fails, keep current work in memory, warn, allow retry and export. | A storage failure must remain visible, including on S10. |
| Export | On explicit request create one local JSON file. Warn it includes the name, answers and notes in plain text. Direct the student to check Downloads without claiming completion. | The [desktop shell][download] gives the page no completion signal. |
| Import | Validate a chosen JSON file's version, shape, exam ID and hash before accepting it. Preserve locks, deadlines and decisions. Recompute results against the matching key when opened. If the ID exists, import a separate copy with a fresh ID. Reject invalid files without changing history. | A portable backup must never overwrite newer work or grant extra time. |
| Delete | Name the selected attempt, require confirmation, then remove only that record and index entry. Cancel changes nothing. Separate exported files remain. | Removal must be deliberate and limited to the selected data. |

**Check.** Export a completed record with one unset criterion, import it twice, then delete one copy. The others retain progress, no composite and locked responses. A different exam hash fails import. Verify the JSON contains the student's responses but no answer key, and that the app makes no external requests.

## Deviations from a standard sitting

1. **Skip Break** throughout the countdown, including strict and untimed sittings (R17, constraint 8).
2. **Confirmed early end** from review, enabled by default and removable for timed attempts (R10).
3. **Student-selected timing** including untimed and 1.5×. Extended practice permits immediate confirmed ending or strict waiting for the full extended deadline. Neither models a proctored eligibility check at the standard-time boundary.
4. **Independent entry and identity** through Home, Setup, a local alias and neutral numbered titles, with no check-in or device lock (R11, R14).
5. **Self-service recovery** from Home, including explicit exit confirmation and local deadline reconciliation.
6. **Local completion and history** with save feedback, repeat attempts, JSON transfer and deletion in place of submission.
7. **Post-exam feedback** with MCQ counts, breakdowns, FRQ self-scoring, a composite after all 14 decisions and filterable explanations.

The [certified flow specification][baseline] establishes the known timing and submission differences. Product additions above describe practice choices. No claim is made about unverified screens.

## Reconciliation and evidence

This is one independent answer. For the remaining joint acceptance criterion, the integrator should record both reports, each disagreement, the selected behavior and reason in `docs/decisions/practice-and-results.md`, then link that decision from the tracker log. No comparison or tracker change is claimed here.

The [certification record][wall] covers the UI inputs. I checked that the four certified blobs at `d031bea` match `949fc38`. The later UI decisions supply the fixed behaviors. Engine A is provisional. The examples above are design checks, with independently calculated percentage values. No app tests were run.

[issue]: https://github.com/junepark678/ap-cybersecurity-prep/issues/89
[base]: https://github.com/junepark678/ap-cybersecurity-prep/commit/d031bea8ca71f3522bcfdad74da78aa06d26280c
[engine]: https://github.com/junepark678/ap-cybersecurity-prep/blob/12ac94b08d7279de6fb7d7f103a5200be38bd3d9/docs/app/session.md
[ui]: https://github.com/junepark678/ap-cybersecurity-prep/blob/d031bea8ca71f3522bcfdad74da78aa06d26280c/specs/ui/decisions.md#L78-L108
[options]: https://github.com/junepark678/ap-cybersecurity-prep/blob/12ac94b08d7279de6fb7d7f103a5200be38bd3d9/app/src/contracts/session.ts#L37-L44
[settings]: https://github.com/junepark678/ap-cybersecurity-prep/blob/12ac94b08d7279de6fb7d7f103a5200be38bd3d9/docs/app/session.md#L96-L115
[flow]: https://github.com/junepark678/ap-cybersecurity-prep/blob/d031bea8ca71f3522bcfdad74da78aa06d26280c/specs/ui/flow-tools-section-2.md#L72-L103
[transitions]: https://github.com/junepark678/ap-cybersecurity-prep/blob/12ac94b08d7279de6fb7d7f103a5200be38bd3d9/docs/app/session.md#L47-L80
[answers]: https://github.com/junepark678/ap-cybersecurity-prep/blob/d031bea8ca71f3522bcfdad74da78aa06d26280c/docs/decisions/0001-exam-app-architecture.md#L64-L73
[scoring]: https://github.com/junepark678/ap-cybersecurity-prep/blob/12ac94b08d7279de6fb7d7f103a5200be38bd3d9/docs/app/session.md#L140-L172
[rubric]: https://github.com/junepark678/ap-cybersecurity-prep/blob/d031bea8ca71f3522bcfdad74da78aa06d26280c/docs/contracts.md#L157-L170
[package]: https://github.com/junepark678/ap-cybersecurity-prep/blob/d031bea8ca71f3522bcfdad74da78aa06d26280c/docs/contracts.md#L202-L215
[storage]: https://github.com/junepark678/ap-cybersecurity-prep/blob/d031bea8ca71f3522bcfdad74da78aa06d26280c/docs/decisions/0002-tauri-desktop-shell.md#L127-L161
[download]: https://github.com/junepark678/ap-cybersecurity-prep/blob/d031bea8ca71f3522bcfdad74da78aa06d26280c/docs/decisions/0002-tauri-desktop-shell.md#L93
[baseline]: https://github.com/junepark678/ap-cybersecurity-prep/blob/d031bea8ca71f3522bcfdad74da78aa06d26280c/specs/ui/flow-tools-section-2.md#L48-L66
[wall]: https://github.com/junepark678/ap-cybersecurity-prep/blob/d031bea8ca71f3522bcfdad74da78aa06d26280c/docs/clean-room/wall-log.md#L15-L18
[foot]: https://github.com/junepark678/ap-cybersecurity-prep/blob/d031bea8ca71f3522bcfdad74da78aa06d26280c/specs/ui/shell-and-section-1.md#L171-L175

# B3.1 practice options, results and review: Fable's independent answer

[Issue #89][issue] · B3.1 · ROOM-CLEAN · design sub-agent, Claude Fable 5.2 · 2026-12-17

This is one of the two independent answers the issue asks for. It was written without sight of the other answer, so it reconciles nothing (see [AC6](#ac6-reconciliation-and-the-decisions-log)). Rulings made here are numbered `P-nn` so they cannot be confused with the certified `DEC-nn` rulings or the project's `R-nn` rulings.

## Positions in brief

- **Options.** No field is added to the engine's options object. Defaults: `timing: 'standard'`, `allowEarlyEnd: true`, `breakMinutes` from the package (10), `clockOnExit: 'runs'`. Setup shows two option controls, Timing and Practice mode.
- **Strict switch.** The switch the issue proposes already exists as the certified Practice mode switch (DEC-19). It is one boolean, on by default. No second switch.
- **Exit.** The section clock keeps running against its stored deadline while an attempt is closed. Freezing is not offered.
- **Results.** One percentage is shown, `70 × c/t + 30 × p/14`, and only when all 14 criteria have a decision. An unscored criterion is never counted as zero.
- **Privacy.** Attempts live in the app's local storage only. The app makes no network request. A file the student exports is the only copy that exists outside that storage.
- **Gaps.** Six points could not be settled from the clean specs and are listed in [Gaps](#gaps).

## Basis

| Input | Commit | What was read |
|---|---|---|
| Repository archive, `main` | `d031bea8ca71f3522bcfdad74da78aa06d26280c` | In full: [UI rulings][decisions], [flow spec][flow], [decision record for #21][unknowns], [ADR 0001][adr1], [exam format][format], [clean-room protocol][protocol]. In part: the [flow records][flowyaml] for the requirement ids cited below; the [shell spec][shell] footer section and a keyword scan; [ADR 0002][adr2] summary, section 1, section 4, and the lines of sections 2, 3, 5 and 8 on policy, export, product name and updater; [contracts][contracts] FRQ record and exam package sections |
| Provisional engine A, branch `cand/74-a` | `12ac94b08d7279de6fb7d7f103a5200be38bd3d9` | [Session document][session] and the [`PracticeOptions` type][types] only |

Read with `git show` and `git ls-tree` against those commits. Nothing was checked out and nothing in the repository was written.

**Not read.** The `audits/` and `reviews/` folders, any reference material named in the room clause, the other answer to #89, and engine source other than the options type.

**Certification.** The [wall log][wall] certifies the four UI spec files at `949fc38`. `git log` at `d031bea` shows `949fc38` as the last commit to touch each of them, so they are unchanged since certification.

**Two disclosures.** The wall log was opened only for those four rows and the four dispositions that the UI rulings cite (F-20, E-1, E-2, E-3); the two certification reports it links were not opened. The lines of the contracts file that hold `PracticeOptions` also show the adjacent `SectionState`, `Tally` and `Results` declarations. They repeat the Snapshot v1 table of the session document, and no ruling below relies on more than that table says.

## AC1. Each question has a ruling and a one-line reason

Each row is one question from the issue. The check is what a reviewer or a test can observe.

| Id | Question | Ruling | Reason | Check |
|---|---|---|---|---|
| P-01 | Break (fixed) | `breakMinutes` equals the package's `break_minutes` in every timing mode, and setup has no break control. Skip Break shows from the first moment until zero, whether Practice mode is on or off. At zero the countdown holds 0:00 and Resume Testing Now takes its place. Either control starts Section II with its full time, once. | Constraint 8 and R17 fix the control, and one break length keeps every sitting a rehearsal of the real schedule. | For each timing mode and both switch positions, S6 opens at 10:00 with Skip Break, and the attempt records `breakMinutes === break_minutes`. |
| P-02 | Leaving a section early (R10 fixed), and a strict switch | The strict switch is the Practice mode switch of DEC-18 and DEC-19: on by default, mapped to `allowEarlyEnd`. Off is the strict sitting. There is no second switch. Choosing Untimed sets it on and disables it. The value is fixed at Begin. | The certified ruling already defines this control, and two switches for one boolean could contradict each other. | Default `startAttempt` carries `allowEarlyEnd: true`. With it off, S4 and S9 show no Next and `endSection` refuses with `notAllowedByOptions`. With Untimed, the switch is on and disabled and the record holds `true`. |
| P-03 | Exit and the clock | `clockOnExit` is always `'runs'`, and setup has no control for it. Details are in [AC8](#ac8-the-clock-while-an-attempt-is-closed-and-self-scoring). | The sitting's clock is absolute (UI-TIMER-21), and a frozen clock would be a pause the sitting does not have (UI-FLOW-09). | No path through setup produces `'freezes'`. The cases in the AC8 table pass. |
| P-04 | Timing modes | Three modes in one radio group: Standard (package minutes, 80 and 50 today), Time and a half (`extendedMinutes`, 120 and 75 today), Untimed. Standard is the default. The break is the same in all three. The five-minute state starts at 5:00 in both timed modes. | The three modes cover a rehearsal of the exam, a rehearsal with extra time, and study without time pressure. | The setup summary reads 80 and 50, then 120 and 75, then no time limit as each mode is chosen. The record holds the matching `timing` value. |
| P-05 | Pre-exam steps (R11 fixed) | Only S0 and S1 precede the exam. S1 holds the exam title, the time summary, Name, Timing, Practice mode, the storage and window advisories of ADR 0001, Back and Begin. Nothing imitates sign-in, a room code, a start code, a pledge or a device lock. | R11. | From launch to question 1 the student passes S0, S1 and S2 and no other screen. |
| P-06 | Student name | Required on S1. Leading and trailing spaces are removed, and the result is 1 to 60 characters. The field is prefilled from the most recently active stored attempt. The name appears in the footer's left zone, on the scheduled break screen, in S0 rows and in the results header. It is stored only inside the attempt record. | The footer needs a name to match the sitting (UI-FOOT-02), and keeping it only in the attempt means deleting the attempts deletes every copy. | Begin stays disabled for a blank or spaces-only name. After every attempt is deleted, the field opens empty. No storage key other than an attempt record holds the name. |
| P-07 | Results | Results open from a Results control on a finished attempt's row on S0. S10 keeps its certified controls and gains none. After Return to Homepage or Home on S10, focus lands on that attempt's Results control. The numbers are listed in [AC3](#ac3-the-numbers-shown-and-the-composite-formula). | The real app shows no score, so the score belongs on a screen of our own, and S10 stays as specified. | S10 has the controls of DEC-30 and DEC-31 and no results control. `openResults` is dispatched only from `finished`. |
| P-08 | Review | Inside results, Section I has a list of all questions with four filters that combine: Result (All, Wrong, Unanswered, Correct), Marked (All, Marked), Unit (All, 1 to 5) and Skill (All, a category, or one skill). Wrong means the point was not earned, so it includes unanswered. A row opens the question as it was sat, with "Your answer" and "Correct answer" labelled in words, the reason for each option, the explanation, and its unit, topic, learning-objective code, skill and difficulty. Back and Next move within the filtered set. The student's mark, eliminations, highlights and notes are shown and cannot be changed. Section II is reviewed in the self-scoring view. | A student learns most from the questions that cost a point, and the filters lead straight to them. | With 3 unanswered and 17 incorrect, Wrong lists 20 and Unanswered lists 3. Every filter at All lists `mcq.total` rows. No command that edits an answer is accepted in `results`. |
| P-09 | Attempts | S0 lists unfinished attempts first (DEC-18), then each exam with its finished attempts, newest first. Every attempt has Export and Delete. Unfinished ones have Resume and finished ones have Results. One Import control serves the screen. Any number of attempts per exam is allowed. Details are in [AC5](#ac5-what-is-stored-and-that-nothing-leaves-the-device). | Five forms are worth repeating, and a list per exam lets a student compare sittings of the same form. | Two finished attempts of one exam appear under that exam in order of last activity. |
| P-10 | Exam title (R14 fixed) | The catalogue title "Practice Exam N" names the exam on S0, S1, attempt rows, the delete dialog and the results header. The product and window title is "Practice Exam". The in-exam header keeps "Section I" and "Section II" (DEC-07). No results, review, export or import text, and no file name, carries a College Board, Bluebook or AP mark. | R14 and the room clause. | `apcy guard` and a scan of the text catalogue find none of the three marks. |

**Consequences of Untimed.** These follow from P-04, and no other issue owns them.

- The header shows the word "Untimed" where the digits sit. There is no Hide pill, no five-minute state, and the timer shortcut does nothing. S2 states that there is no time limit.
- A section ends only by a confirmed end from its review page, which the engine always allows when untimed.
- The break is still a 10-minute countdown with Skip Break, because the break is not a section clock.
- The early-end, exit and unscheduled-break dialogs keep their controls and their acknowledgment, since the engine requires confirmation. Their text must not mention lost time. See gap G3.

## AC2. Deviations, with the break skip first

Every ruling here or in the certified rulings that departs from the real sitting is listed. The order runs from the user's own constraint, through the project's fixed rulings, to the rulings made here.

| # | Departure from the real sitting | Ruling | Basis |
|---|---|---|---|
| 1 | The break can be skipped at any moment, and Section II then starts at once. | P-01, DEC-26, UI-DEV-01 | Constraint 8, R17 |
| 2 | A section can be ended before its time runs out, from its review page after an acknowledgment. This is on by default. | P-02, DEC-25, UI-DEV-02 | R10 |
| 3 | No check-in, room code, start code or sign-in. Our own home and setup screens stand in for them, and the student types the name. | P-05, P-06, DEC-18, UI-DEV-03 | R11 |
| 4 | The interface is titled "Practice Exam N" and carries no third-party mark. | P-10 | R14 |
| 5 | A student who exits re-enters the attempt alone from the home screen, with no proctor. The clock itself does not deviate: it keeps running. | P-03, DEC-28, DEC-29 | #21 |
| 6 | The exam ends with a local save. Nothing is submitted. | DEC-30 | #21 |
| 7 | The student chooses the timing. Time and a half needs no approved accommodation. | P-04 | This answer |
| 8 | Under time and a half the forward control does not wait for standard time to pass. It is there throughout with Practice mode on, and never with it off. The reference offers it to extended-time students once standard time has run out (UI-FLOW-04). | P-02, P-04 | This answer |
| 9 | An untimed sitting exists: no countdown, no five-minute alert, and sections end only by the student's confirmed choice. | P-04 | This answer |
| 10 | A score is shown: counts, two tables and a composite percentage. The real app shows none. | P-07, AC3 | This answer |
| 11 | After the exam the student sees every key, each option's reason and the explanation. | P-08 | This answer |
| 12 | The student scores Section II against the scoring guidelines. No reader does. | AC3, AC8 | This answer |
| 13 | A form can be sat many times. Attempts are listed and can be exported, imported and deleted. | P-09, AC5 | This answer |

**Kept as in the sitting, on purpose:** a 10-minute break, a clock that runs through an exit, no pause, full Section II time however the break ends, and no way back into a finished section.

## AC3. The numbers shown and the composite formula

**Formula.**

```text
composite = 70 × c / t + 30 × p / 14

c = Section I questions answered correctly
t = Section I questions in the form (60)
p = Section II criteria the student marked as earned
```

- A blank Section I answer is incorrect and stays in `t`. Nothing is deducted for a wrong answer.
- The composite is `null` until all 14 one-point criteria hold a decision of 0 or 1. A form without exactly 14 never has one (development fixtures only).
- It is displayed through `displayComposite`, with two decimals and a percent sign: `65.95%`.
- The formula is printed beside the result with the student's own numbers in it.

**Why two decimals are safe.** For `t = 60` the value times 100 equals `(49c + 90p) × 50 / 21`. The denominator is odd, so no result ever lies exactly on a rounding boundary, and the rounding rule cannot change what is displayed.

**Why the two parts are not shown as percentages.** Rounded separately they often fail to add up to the total: 160 of the 915 possible `(c, p)` pairs disagree at two decimals. With 40 and 9 the parts would read 46.67 and 19.29, which sum to 65.96 beside a composite of 65.95.

| c | p | Exact value | Displayed |
|---:|---:|---|---|
| 40 | 9 | 1385/21 | 65.95% |
| 0 | 0 | 0 | 0.00% |
| 60 | 14 | 100 | 100.00% |
| 45 | 7 | 135/2 | 67.50% |
| 59 | 13 | 4061/42 | 96.69% |
| 60 | 0 | 70 | 70.00% |
| 0 | 14 | 30 | 30.00% |

The first row is the hand count in the engine's own scoring tests.

**Numbers on the results screen.** This list is complete. `s` is the number of criteria that hold a decision.

| # | Number | Source | Shown |
|---|---|---|---|
| N1 | Section I correct and total, as "40 of 60" | `results.mcq` | Always |
| N2 | Section I incorrect and unanswered | Unanswered is the count of questions with no selection. Incorrect is total minus correct minus unanswered. | Always |
| N3 | Correct and total for each of Units 1 to 5 | `results.byUnit` | Always |
| N4 | Correct and total for each of skill categories 1 to 3 | `results.bySkillCategory` | Always |
| N5 | Correct and total for each skill in a category | `results.bySkill` | When that category's row is expanded; collapsed at first |
| N6 | Criteria scored, as "s of 14 scored" | Decisions in `results.criteria` that are not `null` | Always |
| N7 | Section II points | `results.frqPoints` | As "p of 14" only when `s = 14`. Before that, as "p earned so far, 14 − s not yet scored". |
| N8 | Points for each part, against the part's `points` | That part's criteria | By the same rule as N7, per part |
| N9 | Composite percentage | `results.composite` | Only when `s = 14`. Otherwise a dash and the line "Score all 14 criteria to see your composite." |
| N10 | The weights 70 and 30, inside the formula line | [Exam format][format] | Always |

The header also gives the sitting's conditions, which are not scores: the exam title, the name, the date of last activity, the timing mode with its minutes, whether Practice mode was on, how each section ended (time ran out, or ended by the student), and whether the break was skipped.

**Never shown.** A score from 1 to 5, any scaled or predicted score, a pass or fail line, a percentile, a letter grade, a percentage per table row, a Section I percentage, a provisional composite, a best-case or worst-case composite, and time used per section (gap G2).

**Reasons.** One percentage on the page cannot be mistaken for another. A unit with 6 questions moves 17 points per question, so a percentage per row would look more exact than it is. A provisional or best-case composite would show a number the student has not yet earned.

**The statement.** It is always visible beside the composite area, whether or not a composite is showing, and it is in our own words with no mark. Its content: this percentage is a practice measure; no official table converts it to an exam score; the app therefore gives no score estimate. The text catalogue owns the final wording.

**Self-scoring view.**

- Each part shows its prompt and the student's response on the left, read-only, with formatting and whitespace kept. The scoring guidelines are on the right: each criterion's text with its control, then what does not earn the point, then the examples. The model response sits in a disclosure that starts closed. The sources can be opened from this view.
- Each one-point criterion has two buttons, Earned and Not earned. Neither is pressed at first. Pressing one sends `scoreCriterion` with 1 or 0. Pressing the active one again sends `null`. A zero-point rule is shown as guidance with no control.
- A part with no response shows "No response" and one button that sets that part's criteria to Not earned. The app never sets a decision by itself, even for a blank part.
- Decisions can be changed at any time, with no lock, and are saved with the attempt.
- Subparts of one letter share the response on the left. Their criteria are grouped by subpart on the right.

## AC4. The options as fields of the engine's options object

The type at `12ac94b` is used as it stands. This decision needs no field beyond it.

```ts
// defaults built on S1 from the chosen package
{
  timing: 'standard',
  allowEarlyEnd: true,
  breakMinutes: pkg.break_minutes,   // 10 on the current forms
  clockOnExit: 'runs',
}
// extendedMinutes is present only when timing is 'extended'
```

| Field | Default | On setup | Values setup can produce | Rule |
|---|---|---|---|---|
| `timing` | `'standard'` | Radio group | `'standard'`, `'extended'`, `'untimed'` | P-04 |
| `extendedMinutes` | Absent | Not a control | `{ I: ceil(1.5 × section1.minutes), II: ceil(1.5 × section2.minutes) }`, only with `'extended'` | The shell computes it, because the engine chooses no multiplier. Rounding up favours the student by at most half a minute. |
| `allowEarlyEnd` | `true` | Practice mode switch | `true`, `false` | P-02. Always `true` when `timing` is `'untimed'`. |
| `breakMinutes` | `pkg.break_minutes` | Not a control | The package value only | P-01. The engine accepts 0 to 60, and setup never uses that range. |
| `clockOnExit` | `'runs'` | Not a control | `'runs'` only | P-03. The engine's `'freezes'` stays unused by the practice flow. |

Time and a half gives 120 and 75 minutes on the current forms, and 135 and 90 on the full fixture of 90 and 60.

| `timing` | `allowEarlyEnd` | A section ends by | Next on S4 and S9 |
|---|---|---|---|
| `standard` | `true` | Time running out, or a confirmed early end | Shown |
| `standard` | `false` | Time running out only | Omitted (DEC-25) |
| `extended` | `true` | Time running out, or a confirmed early end | Shown |
| `extended` | `false` | Time running out only | Omitted |
| `untimed` | `true`, forced | A confirmed end only | Shown |

**Setup behaviour.**

- Options are fixed at Begin (DEC-19) and never change during the attempt.
- Setup opens at the defaults every time. Only the name is carried over (P-06).
- Leaving Untimed restores the switch position the student last chose on this visit.
- A second attempt of an exam that already has an unfinished attempt is allowed. S1 says the earlier attempt exists and that its clock is still running.

## AC5. What is stored, and that nothing leaves the device

**Stored locally.** Storage is the webview's `localStorage` under the app's identifier. It holds one index key, `apcy:v1:index`, and one record per attempt, `apcy:v1:attempt:<id>`. A record holds the Snapshot v1 tree and the adapter's bookkeeping, and nothing more:

- identity: attempt id, exam id, exam hash, student name
- options, as in AC4
- the highest clock reading seen, and for each section its status, position, deadline or remainder, timer visibility, five-minute flags and how it ended
- per question: the selected option, eliminated options and the mark
- annotations, the five responses, the break state and view preferences
- results once opened: tallies, the criterion decisions, the points and the composite

A record never holds the answer key, an explanation or question content (ADR 0001 section 4). Zoom is not written to it (DEC-03). The app keeps no account, no profile key, no remembered setup options, no analytics and no device identifier.

**Nothing leaves the device.** The policy sets `connect-src 'none'`, the page calls no native API, and the app has no updater and no telemetry (ADR 0002 sections 2, 3 and 8). Export is the only action that writes outside the app's storage. It runs only when the student activates it, and the file stays on the device until the student moves it.

| Id | Ruling | Reason | Check |
|---|---|---|---|
| P-09a | S0 and S1 each carry one sentence saying that the name and answers are stored only on this device. When storage is unavailable, they say instead that the attempt lasts only until the app closes and that Export is the way to keep it. | A student should know where the work is before typing a name. | Both sentences are present. With storage blocked, the second replaces the first. |
| P-09b | A finished attempt's row shows the name, the date of last activity, the timing mode and one score line. The line reads "Results not opened yet" while `results` is `null`. After that it shows Section I correct of total with "s of 14 scored", and the composite once `s = 14`. S0 never loads an answers file. | Answers load only when results open (ADR 0001 section 10), so a row can show only what the record already holds. | With several finished attempts on S0, no answers script is requested. |
| P-09c | An unfinished attempt's row shows a status worked out from the stored record and the current time: the section and its time left, "On break", or "Time ended". Rendering the row writes nothing. | The row makes the running clock visible before the student reopens the attempt. | Advance the clock on S0 past the deadline: the row reads "Time ended" and the stored record is unchanged. |
| P-09d | Export writes the attempt's snapshot as one JSON file. The file holds the name and the student's work and no key. Its name is a fixed stem with a timestamp and never includes the student's name. The page says where to look and claims no result. | ADR 0002 section 3 builds the name in the shell and gives the page no completion signal. | An exported file contains no `keys` or `explanations` member. Its name matches the fixed pattern. |
| P-09e | Import reads a file the student picks. The whole file is validated before anything is written: it must parse strictly, be valid v1 data, and match the id and hash of an installed exam. A file that fails is refused with the reason, and nothing is stored. | A partial or unusable import would leave a row that cannot be opened. | A file with an unknown hash, bad JSON or an unsupported version leaves storage identical byte for byte. |
| P-09f | An import never changes a stored attempt without asking. If the id is already stored, an older or equal revision is refused, and a newer one asks before replacing. A finished attempt is never replaced by an unfinished one. | ADR 0002 section 4 forbids an older revision replacing a finished attempt. The revision rule belongs to B0.6. | Export, answer two more questions, import the old file: the stored attempt is unchanged. |
| P-09g | Delete opens the confirmation pattern. It names the exam, the name and the date, says the deletion cannot be undone, and enables Delete only after an acknowledgment. It removes that attempt's record and its index entry and cancels any write still pending for it. Attempts in progress can be deleted. | The other irreversible actions require an acknowledgment (DEC-13), and a late write must not bring a deleted attempt back. | Delete within 250 ms of an edit, then reload: the attempt is absent. |
| P-09h | The app never deletes or truncates an attempt by itself. Crossing a storage budget shows the ADR 0001 notice advising export and deletion. A stored attempt that is corrupt, or belongs to an exam version no longer installed, is listed with a plain status and offers only Export, where readable, and Delete. | ADR 0001 section 5 and ADR 0002 section 4. | With a record whose hash matches no exam, S0 lists it and Resume and Results are absent. |

An exported timed attempt keeps its absolute deadline. Importing it later gains no time, and may open at "Time ended".

## AC6. Reconciliation and the decisions log

**Not met by this report, by design.** A single independent answer cannot reconcile itself with one it has not seen, and the tracker's decisions log is the orchestrator's to update. The table gives what the reconciler needs: the points where the two answers are most likely to differ, and how firmly each is held here.

| Point | Position here | Held |
|---|---|---|
| Polarity and label of the early-end control | The certified Practice mode switch, on by default | Firmly. A different label or a second switch would reopen DEC-18 and DEC-19. |
| A freeze option on setup | Not offered | Firmly. See AC8. |
| Rounding of time and a half | Round up to the whole minute | Loosely. It does not matter for 80 and 50. |
| Where results open | From S0. S10 is unchanged. | Loosely. A control on S10 is acceptable if it is listed as a deviation of the completion screen. |
| Name prefill | From the most recently active attempt | Loosely |
| Highlights and notes in review | Shown, read-only | Loosely. Dropping them costs little. |
| Per-skill rows | Under each category, collapsed | Loosely |
| Unscheduled Break when untimed | Row kept, wording adapted | Loosely. Removing the row is acceptable if the More menu ruling allows four rows. |
| Blank part in self-scoring | One button for the part, never automatic | The button loosely. "Never automatic" firmly, since AC8 depends on it. |
| Import of an id already stored | Refuse an older file, ask before replacing with a newer one | Subject to the revision rule of B0.6 |

## AC7. R10, R11, R14 and R17 as fixed inputs

These were taken as given. No ruling above changes what any of them requires.

| Ruling | Fixed content | Where the archive records it | Applied in |
|---|---|---|---|
| R10 | In practice mode a section can be ended early, only through the confirmation dialog, and only from S4 and S9. | [UI rulings, Fixed inputs][fixed]; UI-DEV-02, UI-FLOW-15 and UI-DLG-09 in the [flow spec][flowdev]; DEC-25 | P-02 |
| R11 | Our own home and setup screens replace every pre-exam step. | [UI rulings, Fixed inputs][fixed]; UI-DEV-03, UI-FLOW-11 and UI-FLOW-12; DEC-18 | P-05, P-06 |
| R14 | The exam is titled "Practice Exam N", the product is "Practice Exam", and no College Board, Bluebook or AP mark appears. | [ADR 0002 section 5][adr2title] cites R14 for the product name. The full wording is in the issue only (gap G5). | P-10 |
| R17 | Skip Break is offered under constraint 8. Both break controls go straight from S6 to S8. | [UI rulings, Fixed inputs][fixed]; UI-DEV-01, UI-BRK-07, UI-BRK-08 and UI-FLOW-17; DEC-26; [ADR 0001 section 6][adr1timers] | P-01 |

Certified rulings relied on and not reopened: DEC-18, DEC-19, DEC-22 to DEC-31 and DEC-07.

## AC8. The clock while an attempt is closed, and self-scoring

### The clock

**Ruling.** A section's deadline is one absolute instant, fixed when the section starts. Exit the Exam, closing the window, a reload, sleep and a crash all leave it unchanged. While the attempt is closed the deadline still approaches, and no work can be added. The exit dialog says this and requires an acknowledgment (DEC-28).

On reopening, the engine takes the later of the stored highest clock reading and the current time, and applies whatever deadlines have passed before it accepts input:

- **Section I still has time.** The last question opens with the time that is left.
- **Section I has run out.** The section is locked with the work entered in time. The break screen shows what is left of the break, counted from the Section I deadline, or 0:00 with Resume Testing Now.
- **Section II has run out.** The responses are locked and the completion screen opens.
- **During the break.** The break countdown also runs while closed. Section II never starts while closed. It starts with its full time only when the student activates Skip Break or Resume Testing Now.
- **Untimed.** No clock exists, so nothing elapses, and the attempt reopens where it was left.

**Why not freeze.**

1. The sitting's clock is absolute, which is documented (UI-TIMER-21).
2. The certified exit and resume rulings are already written for a running clock.
3. A frozen clock is a pause, and the sitting has none (UI-FLOW-09). A timed result would no longer mean 80 minutes.
4. A student who wants no pressure has Untimed.

**Timing cases.** Each row is a test.

| Case | Expected |
|---|---|
| Exit Section I with 52:10 left and resume 20 minutes later | Last question, about 32:10 left |
| Exit Section I and resume 4 minutes after its deadline | S6 at 6:00 with Skip Break. Section I is locked as ended by time. |
| The same, 12 minutes after the deadline | S6 at 0:00 with Resume Testing Now. Section II has its full time on activation. |
| Exit Section II and resume after its deadline | S10. Responses typed before the deadline are kept. The save status is reported. |
| Close the window on S6 with 7:00 left and reopen 3 minutes later | S6 at 4:00 |
| Close on S6 and reopen the next day | S6 at 0:00. Section II has not started and has its full time. |
| Close on the Section I intro (S2) | S2 again. No time was consumed. |
| Untimed attempt closed for any length of time | Same question or part. Nothing elapsed. |
| System clock set back 30 minutes while closed | Time left is not increased |
| System clock set forward, or the device asleep | The time is consumed and is not given back |
| Exit dialog open when the section reaches zero | The deadline wins. The dialog closes and S6 or S10 opens. A late confirmation is refused with `timeExpired`. |
| Early-end dialog open when the section reaches zero | The section ends by time. The break counts from the deadline, not from a later click. |
| Early end confirmed with 31:00 left | The break ends 10 minutes after the confirmation. The 31 minutes are lost and are not added to Section II. |
| The 5:00 mark passes while closed and the attempt reopens at 3:00 | Red digits, Hide disabled, the notice shown once |
| Skip Break activated as the break reaches zero, then again | Accepted once. The second is a no-op and the Section II deadline is unchanged. |
| Window closed during an unscheduled break | Reopens on that break screen, or on S6 or S10 if the section ran out |
| Exit from a review page, then resume | The last question or part opens. A reload during review restores the review page. |
| A closed timed attempt's row on S0 | Status from the stored deadline and the current time. Nothing is written. |
| Time and a half, practice off, at the review page | No Next. The section ends at 120:00 or 75:00 of elapsed time. |

**An accepted cost.** A device clock set far ahead by mistake can expire an attempt, and correcting the clock does not restore the time. The same rule stops a student gaining time by setting the clock back.

### Self-scoring

**Ruling.** A criterion has three states: not scored, not earned (0) and earned (1). A criterion that is not scored is not zero. It adds nothing to the points and it is never displayed as 0.

The composite appears at the moment the fourteenth criterion receives a decision, and not before. If any decision is then cleared, the composite is withdrawn again in the same update. Until all 14 are decided the page shows a dash, the count "s of 14 scored", and the points as "earned so far".

| Case | Expected |
|---|---|
| Results first opened | All 14 criteria unscored. Composite `null`, shown as a dash. Section I counts and both tables already shown. |
| 13 criteria scored, 9 earned | "9 earned so far, 1 not yet scored". No composite. |
| The fourteenth scored as not earned, with `c = 40` | "9 of 14" and `65.95%` |
| One decision cleared afterwards | The composite returns to a dash at once. "13 of 14 scored". |
| A part left blank | Its criteria stay unscored until the student uses the part's button or scores each one |
| Results opened in a second, read-only window | Scoring is refused with `readOnly` and the stored decisions are unchanged |
| The answers file is missing or its hash does not match | `openResults` is refused with `invalidPayload`. The attempt stays finished. A readable message is shown and no partial result. |
| Results closed and reopened | Decisions and composite are as they were left |

**Reason.** Counting an undecided criterion as zero would understate the score and hide the fact that scoring is unfinished. Withholding the composite keeps the one percentage on the page true.

## Gaps

The room clause says to report a gap in the clean specs and not to fill it from outside. None of these blocks the rulings above.

| Id | Gap | Effect here | Suggested owner |
|---|---|---|---|
| G1 | Snapshot v1 documents no start time and no finish time for an attempt. The only time field is the highest clock reading. | Attempt rows and the results header can show only a date of last activity, which may move when results are reopened. | The engine or B0.6 |
| G2 | The session document does not say what a section's remaining time holds after the section ends. | Time used per section is not shown. | The engine, if pacing figures are wanted |
| G3 | The certified exit, early-end and unscheduled-break rulings describe their text in terms of a running clock and lost time. | Untimed needs a second wording for each of the three. The controls are unchanged. | The text catalogue, under this decision |
| G4 | The options object cannot express "early end only after standard time has elapsed". | Deviation 8. The reference's gate for extended time is not built. | None, unless reconciliation wants the gate |
| G5 | R14's wording is not in the archive. Only ADR 0002 cites it, for the product name. | P-10 takes the issue's sentence as the fixed input. | The orchestrator, when the decision file is written |
| G6 | It was not established whether unit titles reach the app. The answers data carries unit ids. | Table rows are labelled "Unit 1" to "Unit 5", and categories by number and title. | The results issue |

Engine A at `12ac94b` is provisional. If a different engine is adopted, the field names in AC4 and the command names in the checks need mapping again. The rulings themselves do not depend on them.

## Evidence

| Claim | Source |
|---|---|
| Fixed inputs R10, R11, R17 and their decisions | [UI rulings, Fixed inputs][fixed] |
| Setup controls and the Practice mode switch | [DEC-18 and DEC-19][dec18] |
| Countdown format, early end, break, exit, resume, completion | [DEC-22 to DEC-31][dec22] |
| What the reference does at standard timing, the state list, resuming after an exit | [Flow spec sections 3.1 to 3.4][flowstates] |
| Deviations UI-DEV-01 to UI-DEV-03 | [Flow spec section 10][flowdev] |
| Absolute clock, no pause, forward control for extended time | UI-TIMER-21, UI-FLOW-09 and UI-FLOW-04 in the [flow records][flowyaml] |
| Name in the footer's left zone | [Shell spec section 7][shellfoot] |
| Local storage, budgets, export | [ADR 0001 section 5][adr1storage] |
| Deadlines, highest clock reading, break anchoring | [ADR 0001 section 6][adr1timers] |
| Answers load only at results and are not secret | [ADR 0001 section 10][adr1answers] |
| Three criterion states and the withheld composite | [ADR 0001 section 11][adr1engine] |
| Download rule, export name, import by file input | [ADR 0002 section 3][adr2download] |
| Storage location, crash survival, revision rule | [ADR 0002 section 4][adr2storage] |
| Product name under R14 | [ADR 0002 section 5][adr2title] |
| No updater and no telemetry | [ADR 0002 section 8][adr2updater] |
| Weights of 70 and 30, 60 questions, 14 criteria | [Exam format][format] |
| Answer data: keys, explanations, option evidence, alignment, scoring | [Contracts, exam package][contractsanswers] |
| Options fields, transition table, clock rules, Snapshot v1, composite, the 1385/21 hand count | [Session document][session] |
| The options type | [`PracticeOptions`][types] |
| Certified commit of the four UI spec files | [Wall log][wall] |

[issue]: https://github.com/junepark678/ap-cybersecurity-prep/issues/89
[decisions]: https://github.com/junepark678/ap-cybersecurity-prep/blob/d031bea8ca71f3522bcfdad74da78aa06d26280c/specs/ui/decisions.md
[fixed]: https://github.com/junepark678/ap-cybersecurity-prep/blob/d031bea8ca71f3522bcfdad74da78aa06d26280c/specs/ui/decisions.md?plain=1#L13-L18
[dec18]: https://github.com/junepark678/ap-cybersecurity-prep/blob/d031bea8ca71f3522bcfdad74da78aa06d26280c/specs/ui/decisions.md?plain=1#L85-L86
[dec22]: https://github.com/junepark678/ap-cybersecurity-prep/blob/d031bea8ca71f3522bcfdad74da78aa06d26280c/specs/ui/decisions.md?plain=1#L89-L108
[flow]: https://github.com/junepark678/ap-cybersecurity-prep/blob/d031bea8ca71f3522bcfdad74da78aa06d26280c/specs/ui/flow-tools-section-2.md
[flowstates]: https://github.com/junepark678/ap-cybersecurity-prep/blob/d031bea8ca71f3522bcfdad74da78aa06d26280c/specs/ui/flow-tools-section-2.md?plain=1#L46-L102
[flowdev]: https://github.com/junepark678/ap-cybersecurity-prep/blob/d031bea8ca71f3522bcfdad74da78aa06d26280c/specs/ui/flow-tools-section-2.md?plain=1#L315-L323
[flowyaml]: https://github.com/junepark678/ap-cybersecurity-prep/blob/d031bea8ca71f3522bcfdad74da78aa06d26280c/specs/ui/requirements-flow.yaml
[shell]: https://github.com/junepark678/ap-cybersecurity-prep/blob/d031bea8ca71f3522bcfdad74da78aa06d26280c/specs/ui/shell-and-section-1.md
[shellfoot]: https://github.com/junepark678/ap-cybersecurity-prep/blob/d031bea8ca71f3522bcfdad74da78aa06d26280c/specs/ui/shell-and-section-1.md?plain=1#L167-L176
[unknowns]: https://github.com/junepark678/ap-cybersecurity-prep/blob/d031bea8ca71f3522bcfdad74da78aa06d26280c/docs/decisions/ui-unknowns.md
[adr1]: https://github.com/junepark678/ap-cybersecurity-prep/blob/d031bea8ca71f3522bcfdad74da78aa06d26280c/docs/decisions/0001-exam-app-architecture.md
[adr1storage]: https://github.com/junepark678/ap-cybersecurity-prep/blob/d031bea8ca71f3522bcfdad74da78aa06d26280c/docs/decisions/0001-exam-app-architecture.md?plain=1#L75-L92
[adr1timers]: https://github.com/junepark678/ap-cybersecurity-prep/blob/d031bea8ca71f3522bcfdad74da78aa06d26280c/docs/decisions/0001-exam-app-architecture.md?plain=1#L94-L110
[adr1answers]: https://github.com/junepark678/ap-cybersecurity-prep/blob/d031bea8ca71f3522bcfdad74da78aa06d26280c/docs/decisions/0001-exam-app-architecture.md?plain=1#L184-L188
[adr1engine]: https://github.com/junepark678/ap-cybersecurity-prep/blob/d031bea8ca71f3522bcfdad74da78aa06d26280c/docs/decisions/0001-exam-app-architecture.md?plain=1#L321
[adr2]: https://github.com/junepark678/ap-cybersecurity-prep/blob/d031bea8ca71f3522bcfdad74da78aa06d26280c/docs/decisions/0002-tauri-desktop-shell.md
[adr2download]: https://github.com/junepark678/ap-cybersecurity-prep/blob/d031bea8ca71f3522bcfdad74da78aa06d26280c/docs/decisions/0002-tauri-desktop-shell.md?plain=1#L93
[adr2storage]: https://github.com/junepark678/ap-cybersecurity-prep/blob/d031bea8ca71f3522bcfdad74da78aa06d26280c/docs/decisions/0002-tauri-desktop-shell.md?plain=1#L127-L158
[adr2title]: https://github.com/junepark678/ap-cybersecurity-prep/blob/d031bea8ca71f3522bcfdad74da78aa06d26280c/docs/decisions/0002-tauri-desktop-shell.md?plain=1#L173
[adr2updater]: https://github.com/junepark678/ap-cybersecurity-prep/blob/d031bea8ca71f3522bcfdad74da78aa06d26280c/docs/decisions/0002-tauri-desktop-shell.md?plain=1#L322
[format]: https://github.com/junepark678/ap-cybersecurity-prep/blob/d031bea8ca71f3522bcfdad74da78aa06d26280c/specs/exam-format.md
[contracts]: https://github.com/junepark678/ap-cybersecurity-prep/blob/d031bea8ca71f3522bcfdad74da78aa06d26280c/docs/contracts.md
[contractsanswers]: https://github.com/junepark678/ap-cybersecurity-prep/blob/d031bea8ca71f3522bcfdad74da78aa06d26280c/docs/contracts.md?plain=1#L189-L215
[protocol]: https://github.com/junepark678/ap-cybersecurity-prep/blob/d031bea8ca71f3522bcfdad74da78aa06d26280c/docs/clean-room/protocol.md
[wall]: https://github.com/junepark678/ap-cybersecurity-prep/blob/d031bea8ca71f3522bcfdad74da78aa06d26280c/docs/clean-room/wall-log.md
[session]: https://github.com/junepark678/ap-cybersecurity-prep/blob/12ac94b08d7279de6fb7d7f103a5200be38bd3d9/docs/app/session.md
[types]: https://github.com/junepark678/ap-cybersecurity-prep/blob/12ac94b08d7279de6fb7d7f103a5200be38bd3d9/app/src/contracts/session.ts#L37-L43

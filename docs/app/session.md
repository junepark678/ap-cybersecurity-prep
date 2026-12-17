# Session engine

Issue #74 (B0.5) · ROOM-CLEAN · code in `app/src/engine/`, `app/src/contracts/`, `app/src/storage/` and `app/src/testing/`.

The engine is one UI-free model of a sitting. Every screen reads its state and changes it only by dispatching commands. It has no DOM access, no timers and no view imports: time comes from an injected clock, the shell's ticker calls `tick`, and ESLint rejects any import of Preact, screens, components, render, editor or the shell from `src/engine/` (ADR 0001 section 12) and any use of browser globals, `Date.now` or `Math.random` there.

Sources: [ADR 0001](../decisions/0001-exam-app-architecture.md) sections 5, 6 and 11, [ADR 0002](../decisions/0002-tauri-desktop-shell.md) section 4 and its amendments to 0001, the [state list](../../specs/ui/flow-tools-section-2.md#32-our-state-list) and [section clocks](../../specs/ui/flow-tools-section-2.md#33-section-clocks), the [practice rulings](../../specs/ui/decisions.md) of #21 (DEC-18 to DEC-37, DEC-56 to DEC-61) and the [exam format](../../specs/exam-format.md) for the section weights.

## Interface

```ts
const engine = createEngine({ clock, newId, getQuestions });
engine.getState();            // frozen EngineState, replaced on every change
engine.dispatch(command);     // Result: { ok: true, changed } or { ok: false, reason, detail? }
engine.subscribe(listener);   // after every change
engine.on('timeUp', handler); // one event type
engine.snapshot();            // Snapshot | null
engine.restore(snapshot);     // Result
```

- `clock.now()` returns epoch milliseconds. The engine keeps the largest value it has seen (`lastObservedNow`) and works from the larger of that and the clock, so moving the clock backwards never adds time.
- `newId()` returns a fresh attempt id. The shell passes one built on `crypto.getRandomValues`; tests pass a counter.
- `getQuestions(examId)` returns the loaded question part, or `undefined`. The engine never sees answers until `openResults`.
- Every `dispatch` first reconciles time: it applies each automatic transition the clock has passed, in order, and only then the command. Refusals return a result and emit `commandRejected`; nothing throws.
- `changed: false` marks an accepted command with nothing to do: a repeated mark, the same answer again, a break command after Section II has started. Set-style commands are idempotent.
- Positions are zero-based (`index`); question records are keyed by the package question number (`1` to `N`, which the package rules make equal to `index + 1`).

## States

The phase `kind` is the screen. The S numbers are those of the certified state list; S5 (early-end confirmation), the exit confirmation and the unscheduled-break confirmation are dialogs the shell draws over the current phase, and their confirm buttons dispatch `endSection`, `exitToHome` and `startUnscheduledBreak`. S7 is retired (R17).

| Phase | State | Meaning |
|---|---|---|
| `home` | S0 | No attempt open. |
| `setup {examId}` | S1 | Name and practice options for one loaded exam. |
| `sectionIntro {section: 'I'}` | S2 | Untimed Section I directions; no clock running (DEC-20). |
| `question {section: 'I', index}` | S3 | Section I question view. |
| `review {section: 'I'}` | S4 | Section I review page. |
| `unscheduledBreak {section, returnTo}` | O1 | Full-screen unscheduled break; the section clock keeps running (DEC-27). |
| `break {ended}` | S6 | Scheduled break; `ended` once its clock reaches zero (Skip Break becomes Resume Testing Now, DEC-26). |
| `question {section: 'II', index}` | S8 | Section II working view; `index` is the current part (DEC-59). |
| `review {section: 'II'}` | S9 | Section II review page (DEC-60). |
| `finished` | S10 | Completion; both sections locked. |
| `results` | — | Results view; answers held in memory only. |

`readOnly` is a flag beside the phase, set by the storage adapter when another window takes over (browser build only; ADR 0002 makes it a backstop on desktop).

## Transitions

Every row is covered by a test named with its id in `app/src/engine/transitions.test.ts`; `app/src/engine/session-doc.test.ts` fails if a row has no test.

| Id | From | Trigger | To | Effect |
|---|---|---|---|---|
| T01 | `home` | `openSetup {examId}` | `setup` | |
| T02 | `setup` | `cancelSetup` | `home` | |
| T03 | `setup` | `startAttempt {studentName, options?}` | `sectionIntro` | New attempt; options merged over the defaults and fixed. |
| T04 | `sectionIntro` | `beginSection` | `question I 0` | Section I clock starts with its full duration. |
| T05 | `question s i` (not last) | `next` | `question s i+1` | |
| T06 | `question s` (last) | `next` | `review s` | No confirmation; the clock keeps running. |
| T07 | `question s i` (i > 0) | `back` | `question s i-1` | |
| T08 | `review s` | `back` | `question s` (last) | DEC-46. |
| T09 | `question s` or `review s` | `goToQuestion {index}` | `question s index` | Navigator, review cell, part menu, editor focus. |
| T10 | `question s` | `openReview` | `review s` | Repeated from `review` it changes nothing. |
| T11 | `review I` | `endSection {confirmed: true}` | `break` | Section I locked; break anchored at the confirmation instant (DEC-25, DEC-26). |
| T12 | `review II` | `endSection {confirmed: true}` | `finished` | Section II locked. |
| T13 | `question s` or `review s` | `startUnscheduledBreak` | `unscheduledBreak s` | `returnTo` remembers the screen. |
| T14 | `unscheduledBreak s` | `endUnscheduledBreak` | the remembered screen | Same question or part, or the review page. |
| T15 | any Section I phase | clock reaches the Section I deadline | `break` | Section I locked; `timeUp`; break anchored at the deadline, not at the moment it was observed. |
| T16 | `break {ended: false}` | clock reaches the break deadline | `break {ended: true}` | `breakEnded`; Section II does not start. |
| T17 | `break` (either) | `skipBreak` | `question II 0` | Section II clock starts with its full duration, once. |
| T18 | `break {ended: true}` | `resumeAfterBreak` | `question II 0` | As T17. |
| T19 | any Section II phase | clock reaches the Section II deadline | `finished` | Section II locked; `timeUp`. |
| T20 | `sectionIntro`, `question`, `review` | `exitToHome` | `home` | Attempt flushed and closed; its clock keeps running (DEC-28) or freezes (`clockOnExit: 'freezes'`). |
| T21 | `finished`, `results` | `exitToHome` | `home` | Attempt flushed and closed; answers dropped (DEC-31). |
| T22 | `finished` | `openResults {answers}` | `results` | Answers checked against the exam and held in memory. |
| T23 | `home` or `setup` | `restore(snapshot)` | stored phase, then T15, T16, T19 as due | DEC-29; an interrupted unscheduled break reopens its return screen; a frozen clock runs again from now. |
| T24 | any, read-only | `continueHere {snapshot}` | as T23 | Clears `readOnly`. |
| T25 | any | `setReadOnly {readOnly}` | same phase | Every other command except `tick` is then refused. |

One-way rule: no command leads from a Section II phase, `finished` or `results` to a Section I phase, and restore never moves a stored attempt back. The tests dispatch every command from every Section II phase to prove it.

### Automatic changes inside a phase

| Id | When | Effect |
|---|---|---|
| A01 | A running timed section reaches 300 whole seconds or fewer with time left | `fiveMinuteReached` set once per section; `timerHidden` forced off; event `fiveMinuteReached`. A jump straight to zero ends the section instead (expiry wins). |
| A02 | A section ends | `timerHidden` cleared. Section I's end also turns the eliminator off (DEC-36) and resets the divider (DEC-40). |
| A03 | Any accepted command that changed state | `changed`; plus `flushRequired` when the phase changed or on exit. |

## Guards

Refusals are checked in this order: `readOnly`, `timeExpired`, phase (`wrongPhase` or `sectionLocked`), payload (`invalidPayload`), range (`outOfRange`), options (`notAllowedByOptions`, `timerForcedVisible`), confirmation (`needsConfirmation`). Each row is tested by id in `transitions.test.ts`.

| Id | Command | Refused when | Reason |
|---|---|---|---|
| G01 | `openSetup` | not on `home` | `wrongPhase` |
| G02 | `openSetup` | exam not loaded | `invalidPayload` |
| G03 | `cancelSetup` | not on `setup` | `wrongPhase` |
| G04 | `startAttempt` | not on `setup` | `wrongPhase` |
| G05 | `startAttempt` | name blank after trimming | `invalidPayload` |
| G06 | `startAttempt` | an option outside its range or an unknown option | `invalidPayload` |
| G07 | `beginSection` | not on `sectionIntro` | `wrongPhase` |
| G08 | `next` | not on `question` | `wrongPhase` |
| G09 | `back` | on the first question or part | `outOfRange` |
| G10 | `back` | not on `question` or `review` | `wrongPhase` |
| G11 | `goToQuestion` | not on `question` or `review` | `wrongPhase` |
| G12 | `goToQuestion` | index outside the section | `outOfRange` |
| G13 | `goToQuestion` | index not a whole number | `invalidPayload` |
| G14 | `openReview` | not on `question` or `review` | `wrongPhase` |
| G15 | `endSection` | not on `review` | `wrongPhase` |
| G16 | `endSection` | timed sitting with `allowEarlyEnd: false` | `notAllowedByOptions` |
| G17 | `endSection` | `confirmed` not `true` | `needsConfirmation` |
| G18 | `startUnscheduledBreak` | not on `question` or `review` | `wrongPhase` |
| G19 | `endUnscheduledBreak` | not on `unscheduledBreak` | `wrongPhase` |
| G20 | `resumeAfterBreak` | break clock still running | `wrongPhase` |
| G21 | `skipBreak`, `resumeAfterBreak` | the break has not begun | `wrongPhase` |
| G22 | `exitToHome` | on `home`, `setup`, `break` or `unscheduledBreak` | `wrongPhase` |
| G23 | `openResults` | not on `finished` | `wrongPhase` |
| G24 | `openResults` | answers do not match the exam | `invalidPayload` |
| G25 | `selectOption`, `clearOption`, `setEliminated`, `setMarked` | Section I ended | `sectionLocked` |
| G26 | the same four | not on `question I` | `wrongPhase` |
| G27 | the same four | question number not in the exam | `outOfRange` |
| G28 | `selectOption`, `setEliminated` | option not A to D, or flag not boolean | `invalidPayload` |
| G29 | `setAnnotations` | not on `question` | `wrongPhase` |
| G30 | `setAnnotations` | scope empty or over 256 characters, or payload not plain JSON | `invalidPayload` |
| G31 | `setResponse` | Section II ended | `sectionLocked` |
| G32 | `setResponse` | not on `question II` | `wrongPhase` |
| G33 | `setResponse` | part letter not in the exam | `outOfRange` |
| G34 | `setResponse` | not a valid `ResponseDoc`, or over 20,000 characters | `invalidPayload` |
| G35 | `setTimerHidden` | not on `question` or `review` | `wrongPhase` |
| G36 | `setTimerHidden` | untimed sitting | `notAllowedByOptions` |
| G37 | `setTimerHidden {hidden: true}` | five-minute state reached | `timerForcedVisible` |
| G38 | `dismissFiveMinuteNotice` | five-minute state not reached in the current section | `wrongPhase` |
| G39 | `setPref` | no attempt, or on `finished` or `results` | `wrongPhase` |
| G40 | `setPref eliminatorMode` | Section I ended | `sectionLocked` |
| G41 | `setPref` | value of the wrong type or divider outside 0.3 to 0.7 | `invalidPayload` |
| G42 | `scoreCriterion` | not on `results` | `wrongPhase` |
| G43 | `scoreCriterion` | criterion id not in the answers | `outOfRange` |
| G44 | `scoreCriterion` | value not 0, 1 or null | `invalidPayload` |
| G45 | every time-sensitive command | a deadline passed in this same dispatch | `timeExpired` |
| G46 | every command but `tick`, `setReadOnly`, `continueHere`; also `restore` | read-only | `readOnly` |
| G47 | `continueHere` | not read-only | `wrongPhase` |
| G48 | `restore`, `continueHere` | snapshot malformed, of another version, of an unloaded exam, or of another exam hash | `invalidPayload` |
| G49 | `restore` | an attempt is open | `wrongPhase` |

Time-sensitive commands: `goToQuestion`, `next`, `back`, `openReview`, `endSection`, `selectOption`, `clearOption`, `setEliminated`, `setMarked`, `setAnnotations`, `setResponse`, `setTimerHidden`, `dismissFiveMinuteNotice`, `startUnscheduledBreak`, `endUnscheduledBreak`. Work that reached the engine before the deadline is kept.

## Commands

| Command | Payload | Notes |
|---|---|---|
| `openSetup` | `examId` | |
| `cancelSetup` | | |
| `startAttempt` | `studentName`, `options?` (partial `PracticeOptions`) | Name trimmed. |
| `beginSection` | | Section I only; Section II has no intro (R17). |
| `goToQuestion` | `index` | |
| `next`, `back`, `openReview` | | |
| `endSection` | `confirmed` | The S5 dialog's End Section. |
| `selectOption` | `question`, `option` | DEC-33, DEC-35: also restores a struck option. |
| `clearOption` | `question` | Repeating the selected choice clears it (the view maps it). |
| `setEliminated` | `question`, `option`, `eliminated` | Striking the selected option clears the answer (DEC-35). |
| `setMarked` | `question`, `marked` | Section I only (DEC-61). |
| `setAnnotations` | `scope`, `payload` | Opaque JSON owned by B2.3; `null` deletes the scope. |
| `setResponse` | `part`, `doc` | One `ResponseDoc` per part letter (DEC-56). |
| `setTimerHidden` | `hidden` | Never changes a deadline. |
| `dismissFiveMinuteNotice` | | Survives reload (DEC-24). |
| `setPref` | `key`, `value` | `eliminatorMode`, `dividerRatio` (0.3–0.7 or null), `lineReader`. |
| `startUnscheduledBreak`, `endUnscheduledBreak` | | |
| `skipBreak`, `resumeAfterBreak` | | Exactly once; later ones are accepted with `changed: false`. |
| `exitToHome` | | Exit the Exam, Home and Return to Homepage. |
| `openResults` | `answers` | The shell loads the answers file first. |
| `scoreCriterion` | `criterion`, `value` (0, 1 or null) | Null returns a criterion to unscored. |
| `tick` | | Reconcile only; `changed` when time moved the state. |
| `setReadOnly` | `readOnly` | From the storage adapter. |
| `continueHere` | `snapshot` | From the storage adapter after reloading the newest record. |

## Practice options

| Field | Values | Default (provisional until B3.1) |
|---|---|---|
| `timing` | `standard`, `extended`, `untimed` | `standard` |
| `extendedFactor` | above 1, at most 3; used only for `extended` | 1.5 |
| `allowEarlyEnd` | practice mode (DEC-19): early end from a review page | `true` |
| `breakMinutes` | whole minutes 0 to 60, or null for the package value | null |
| `clockOnExit` | `runs`, `freezes` | `runs` (DEC-28) |

An untimed sitting has no section clocks, no five-minute state and no hide control, and always allows a confirmed early end. Its break still has a clock.

## Timers

- Each running clock is an absolute deadline in epoch ms. `remainingMs = max(0, deadline − now)`, `remainingSeconds = ceil(remainingMs / 1000)`; time is up when `remainingMs ≤ 0`.
- Section I starts at `beginSection` with its full duration. Section II starts in the same transition as Skip Break or Resume Testing Now; its deadline is set once, because the Section II status moves from `notStarted` to `running` only once.
- The break deadline is the anchor plus the break length. The anchor is the Section I deadline after a time-out, however late the engine observes it (sleep, reload, a hidden window), and the confirmation instant after an early end.
- Hiding the timer changes only `timerHidden`. The five-minute state forces it off and refuses to hide again.
- `exitToHome` with `clockOnExit: 'freezes'` stores `{mode: 'frozen', remainingMs}`; restore turns it back into a deadline from the moment of resumption. With `runs` the deadline is untouched.
- The engine has no timers. A sitting left open does not advance until the shell dispatches `tick` (ADR 0001 section 6, about every 250 ms) or any other command.

## Events

| Event | Fields | Emitted when |
|---|---|---|
| `changed` | `durable` | After any change. `durable` is true when anything a snapshot holds changed other than the clock high-water mark; storage writes only on durable changes. |
| `phaseChanged` | `from`, `to`, `cause` (`command`, `timeUp`, `restore`) | The phase kind or section changed. |
| `positionChanged` | `section`, `index` | The current question or part changed. |
| `answerChanged`, `eliminationChanged`, `markChanged` | `question` | |
| `annotationsChanged` | `scope` | |
| `responseChanged` | `part` | |
| `timerChanged` | `section` | Whole seconds left, the hidden flag or the notice changed. |
| `fiveMinuteReached` | `section` | Once per section. |
| `timeUp` | `section` | A deadline ended a section. |
| `breakEnded` | | The break clock reached zero. |
| `sectionStarted` | `section`, `deadline` (null when untimed) | |
| `prefChanged` | `key` | |
| `scoreChanged` | | A criterion decision changed. |
| `readOnlyChanged` | `readOnly` | |
| `flushRequired` | `reason` (`phase`, `exit`, `restore`), `snapshot` | Any phase change with an attempt open, and exit (carrying the attempt as it was saved). Storage writes it at once (ADR 0002 section 4). |
| `commandRejected` | `command`, `reason` | A refusal. |

Events of one dispatch are delivered in order after the new state is in place; `subscribe` listeners run after them.

## Snapshot

`engine.snapshot()` returns a plain JSON object; `restore` and `continueHere` accept one. It holds no answer key and no score derived from one.

| Field | Meaning |
|---|---|
| `format` | `"apcy.attempt"` |
| `version` | `1`. Any other version is refused (G48). |
| `id`, `examId`, `examHash` | Attempt and exam identity; restore refuses a different exam hash. |
| `studentName` | Trimmed, nonblank. |
| `options` | The `PracticeOptions` fixed at start. |
| `createdAt` | Epoch ms. |
| `phase` | A sitting phase: `sectionIntro`, `question`, `review`, `unscheduledBreak`, `break` or `finished` (`results` is stored as `finished`). |
| `sections` | `I` and `II`, each with `status` (`notStarted`, `running`, `ended`), `index`, `durationMs` (null when untimed), `timer` (null until started; `deadline`, `frozen` or `untimed`), `startedAt`, `endedAt`, `endedBy` (`timeUp`, `student`), `timerHidden`, `fiveMinuteReached`, `fiveMinuteNoticeDismissed`. |
| `questions` | Question number to `{selected, eliminated, marked}`; only questions touched. |
| `annotations` | Scope id to opaque payload (B2.3). |
| `responses` | Part letter to `ResponseDoc` `{v: 1, paragraphs: [{indent, runs: [{text, marks}]}]}`. |
| `break` | `anchor`, `deadline`, `ended`, `resolution` (`skipped`, `resumed` or null). |
| `prefs` | `eliminatorMode`, `dividerRatio`, `lineReader`. Zoom is never stored (DEC-03). |
| `frqScores` | Criterion id to 0 or 1; an absent id is unscored. |
| `lastObservedNow` | Clock high-water mark. |

Restore validates the shape, the exam hash and the fit to the exam (question numbers, part letters, positions, section states agreeing with the phase), then applies the transitions the deadlines passed. It never crosses a transition that needs the student: a break that ended while the app was closed waits at 0:00.

## Scoring

- MCQ: a question is correct when its selected option equals the key in `answers.keys`. Tallies by unit, skill category and skill come from `answers.alignment`.
- FRQ: each one-point earn rule of `answers.scoring.parts` is one criterion, id `<part>/<rule>` or `<part>.<sub>/<rule>`. Unscored (absent), 0 and 1 are distinct.
- Composite: `70 × mcq / mcqTotal + 30 × frq / frqTotal`, the section weights of the exam format. It is kept as an exact fraction (`numerator / denominator`, plus `percent` as a float) and withheld (`null`) while any criterion is unscored. `formatPercent` rounds half up to two decimals from the exact fraction, for display only.

| Case | MCQ | FRQ | Composite |
|---|---|---|---|
| Nothing right | 0 of 60 | 0 of 14 | 0 (`0.00`) |
| Everything right | 60 of 60 | 14 of 14 | 100 (`100.00`) |
| Partial | 37 of 60 | 9 of 14 | 52460 / 840 = 62.452380952… (`62.45`) |

## Storage and durability

- `AttemptStore` is the adapter interface: `list`, `read`, `write`, `remove`, plus `kind` and `available`. `createMemoryStore` and `createLocalStore` implement it; the local one uses `apcy:v1:attempt:<id>` and `apcy:v1:index`, writes the record before the index, rebuilds a missing or corrupt index from the prefixed keys, never calls `clear()`, and reports `unavailable` when the property access, a probe write or the storage object fails.
- `attachPersistence(engine, store, timers)` writes on durable changes at most once per 250 ms and immediately on `flushRequired`; `flush()` is for visibility loss. It reports `saved`, `pending`, `failed` or `unavailable`, keeps the latest state in memory after a failed write, and retries on the next change or flush. It does not write while the engine is read-only.
- The durability bound is the 250 ms coalescing window plus the webview engine's commit delay, never the window alone (ADR 0002 section 4; 393 ms was the largest loss measured on WebKitGTK). `pagehide` is best effort and no engine rule depends on it.
- Fallbacks, revisions and writer ids, the multi-window rule, budgets and attempt files are B0.6 (#75).

## Fixtures

`buildSnapshotFixtures(questions)` in `app/src/testing/fixtures.ts` drives the engine with a fake clock and returns five `{name, now, snapshot}` fixtures: `fresh`, `midSectionOne` (answers, marks, strikes, annotations, eliminator on, timer hidden), `onBreak` (three minutes into the break after a time-out), `midSectionTwo` (break skipped, a forty-paragraph response) and `finished`. Restore each at its `now` for a stable screen; a later clock applies the transitions that time would have fired.

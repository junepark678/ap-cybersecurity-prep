# Exam session

[Issue #74](https://github.com/junepark678/ap-cybersecurity-prep/issues/74) · ROOM-CLEAN

[Engine](../../app/src/engine/index.ts) · [command and event types](../../app/src/engine/types.ts) ·
[shared data contracts](../../app/src/contracts/session.ts) · [storage](../../app/src/storage/index.ts)

The store follows [ADR 0001 §§6 and 11](../decisions/0001-exam-app-architecture.md),
[ADR 0002 §4](../decisions/0002-tauri-desktop-shell.md) and
[the practice rulings](../../specs/ui/decisions.md). It has no view, DOM,
ticker or loader. Supply the shell's synchronous lookup of validated question
packages. The default clock uses `Date.now()` and the default id uses 16
bytes from `crypto.getRandomValues`. Tests can inject both.

```ts
const engine = createEngine({ getQuestions, clock, newId });
const stop = engine.subscribe(() => renderState(engine.getState()));
const unwatch = engine.on('commandRejected', event => report(event.reason));
const result = engine.dispatch({ type: 'openSetup', examId });
const record = engine.snapshot();
stop();
unwatch();
```

`getState()` returns the current frozen tree with `phase`, `attempt` and
window-local `readOnly`. Commands commit synchronously. Both `dispatch`
and `restore` return `{ok: true}` or `{ok: false, reason}`. A refusal
leaves the requested edit unapplied. Elapsed time and automatic transitions
still take effect. Subscribers see the committed tree, including when one
observation crosses several deadlines.

## Transition and guard table

A working screen is `question` in I or II. A live header is available on a
working screen or its `review`. Indices are zero-based. MCQ numbers in
commands and records are the one-based package numbers. II has one index
per distinct part letter in package order. B.i and B.ii share the B editor.
An overlay, including the early-end dialog S5, belongs to the view. Cancel
sends no command and leaves the clock running.

Every row requires its source phase. Other phases refuse with `wrongPhase`
unless a more specific rule below applies. The labels match the tests in
[transitions](../../app/src/engine/transitions.test.ts),
[time](../../app/src/engine/time.test.ts) and
[snapshot](../../app/src/engine/snapshot.test.ts).

| Test | Source | Command or trigger and guard | Destination or effect |
|---|---|---|---|
| T01 | `home` S0 | `openSetup(examId)` requires the matching package | `setup` S1 |
| T01 | `setup` | `cancelSetup` | `home` |
| T02 | `setup` | `startAttempt(studentName, options)` requires nonblank name, valid settings and package still available | New attempt at `sectionIntro` S2 for I. No time consumed |
| T03 | `sectionIntro` | `beginSection` once | `question` S3, index 0, full I time |
| T04 | `question` S3 or S8 | `next` except last, `back` except first | Adjacent position. Back at 0 refuses with `outOfRange` |
| T05 | Either live header | `goToQuestion(index)` requires an integer in this section | `question` at that index |
| T06 | `question` | `openReview` or `next` on last | `review` S4 or S9, retaining position and clock |
| T06 | `review` | `back` | Last question or last part. Review Next opens S5 in the view |
| T07 | `review` | `endSection(confirmed)` requires untimed or early end enabled and fresh confirmation | Lock I and enter `break` S6, or lock II and enter `finished` S10 |
| T08 | Either live header | `startUnscheduledBreak(confirmed)` requires confirmation | `unscheduledBreak` with section and return screen, clock running |
| T09 | `unscheduledBreak` | `endUnscheduledBreak` before expiry | Restore the originating question, part or review |
| T10 | Either live header | `exitToHome(confirmed)` requires acknowledgment | `home` with a resumable record for the last question or part |
| T11 | `break` | `skipBreak` immediately, including a click delivered across zero | `question` S8 at part A, full II time |
| T12 | `break` | `resumeAfterBreak` requires zero | Same as T11. No S7, confirmation or automatic start |
| T13 | `finished` | `openResults(answers)` requires matching loader-validated answers | `results`, aggregate scores and criterion decisions |
| T14 | `finished` or `results` | `exitToHome` without acknowledgment | Save a finished record, then `home` |
| T15 | Open attempt | `setReadOnly(readOnly)` from storage | When true, block every command except `continueHere`, including ticks and attempts to clear the flag directly |
| T15 | Read-only attempt | `continueHere(snapshot)` requires the adapter's newest matching record | Restore, reconcile and clear read-only. Never reopen a locked section |
| T16 | Writable `home` | `restore(snapshot)` requires valid v1 data and a matching exam id and hash | Resume the recorded phase and reconcile before accepting input |
| C01 | Active section, including unscheduled break | First observation at 1–300 seconds | Force visible, latch warning. On return to a live header show any undismissed notice |
| C02 | Active section on any screen | Section deadline reached | Lock. I goes to S6, II to S10. Expiry wins over an unseen warning |
| C03–C05 | Any writable phase | `tick`, command or restore observes time | Reconcile live deadlines with the highest observed time |
| C06 | `break` | Break reaches zero | Stay in `break` with `ended: true` until activation |
| C07 | II already started | Repeated or competing T11 or T12 | Accepted no-op, original deadline retained |

Time-sensitive commands arriving at expiry refuse with `timeExpired`.
The tick that observes expiry succeeds. `sectionLocked` covers cross-section
edits and same-attempt regressions. Missing acknowledgment yields
`needsConfirmation`. Timing restrictions yield `notAllowedByOptions`.
A superseded writer gets `readOnly`. Missing packages, malformed data or
unsupported snapshot versions give `invalidPayload`. An invalid position,
question, part or criterion gives `outOfRange`.

### Edits and settings

| Test | Command | Preconditions and effect |
|---|---|---|
| E01 | `selectOption(question, option)`, `clearOption(question)` | Current I question only. Select A–D, removing its strike, or clear. Use `choiceCommand(attempt, question, option)` to translate a repeat activation into clear |
| E01 | `setEliminated(question, option, eliminated)` | Current I question, boolean. Striking the selection clears it. Undo preserves other choices. All four strikes are allowed |
| E01 | `setMarked(question, marked)` | Current I question, boolean independent of the answer |
| E02 | `setAnnotations(scope, payload)` | Working screen, JSON payload and nonempty content id prefixed by `I:` or `II:` for the active section. Reuse an id across shared stimuli or source tabs. B2.3 owns anchors and annotation limits |
| E03 | `setPref(key, value)` | Live header. `lineReader` and I-only `eliminatorMode` are booleans. `dividerRatio` is null or 0.30–0.70. End of I resets divider and eliminator. The shortcut enables elimination before striking |
| E04 | `setResponse(part, doc)` | II working screen, existing letter and valid ResponseDoc. All editors coexist. `isAnswered(doc)` requires non-whitespace text |
| C01 | `setTimerHidden(hidden)` | Timed live header, boolean. Cannot hide after the warning. Never changes the deadline |
| C01 | `dismissFiveMinuteNotice` | Live header after threshold. Dismissal latches through reload |
| Scoring | `scoreCriterion(criterion, value)` | Results only. Known criterion, value 0, 1 or null to unset |

Pass settings explicitly. B3.1 owns defaults. DEC-19 calls for practice
on initially, DEC-28 for a running clock on exit. `timing: 'standard'`
uses package minutes and `'untimed'` always allows confirmed endings. The
ADR's optional `'extended'` mode takes explicit positive integer
`extendedMinutes.I` and `extendedMinutes.II` so the engine chooses no
multiplier. The optional `clockOnExit: 'freezes'` stores milliseconds and
rebases on resume. The practice flow uses `'runs'`. `allowEarlyEnd` is
boolean. `breakMinutes` is an integer from 0 to 60, normally the package's
10. Both strict and practice sittings allow Skip Break.

## Clock and persistence

The shell sends `tick` about every 250 ms and on visibility change or page
show. Every active command samples the same clock once. Effective time is
`max(lastObservedNow, now)` in epoch milliseconds. Remaining seconds are
`max(0, ceil((deadline - effectiveTime) / 1000))`. I expiry anchors the
scheduled break to I's deadline, early end to the confirmation instant.
Waiting at zero never consumes II time. An unscheduled break consumes
section time. Exiting from review resumes the working position under
DEC-29. An ordinary reload during review restores review itself.

`createMemoryStorage()` and `createLocalStorage(storage)` provide
`list()`, `read(id)` and `write(snapshot)`. Pass the result of a guarded
host storage probe. Reads return null for absent ids and the caller passes
the unknown record to `restore`. Local writes replace
`apcy:v1:attempt:<id>` before updating `apcy:v1:index`, a sorted id array
rebuilt from the prefixed keys at startup. Corrupt records remain in place.

`attachStorage(engine, store, report)` coalesces ordinary changes from the
first dirty event. Phase and position changes, including exit and locking,
flush immediately. The editor must commit input before navigation and on
each edit. Forward blur to `flush()` and visibility loss to
`visibilityLost()`, which also ticks. A `pagehide` flush is best effort.
`dispose()` flushes and unsubscribes. The adapter reports `pending`, `saved`
or `failed`. A failed write keeps the live attempt for retry with `flush()`
or the next save. Storage acceptance is distinct from disk commit.

The durability bound is the 250 ms coalescing window plus the web engine's
commit delay. [ADR 0002 §4](../decisions/0002-tauri-desktop-shell.md)
reports up to 393 ms lost in WebKitGTK kill tests. B0.6 owns fallbacks,
revision and writer rules, recovery UI, attempt files and kill-test evidence.
Desktop normally has one window. Browser takeover uses T15. Windows kill
testing remains a release prerequisite under B0.8.

## Snapshot v1

`snapshot()` returns a detached JSON tree at the last observation. The
window's read-only flag, callbacks, package content and answer key stay
outside it. After exit, home retains the just-exited attempt for flushing.
Its durable phase is the resumable question or `finished`. Opening another
setup clears this local reference. Use the adapter to list and select attempts.

| Field | Value |
|---|---|
| `version` | 1 |
| `phase.kind` | `home`, `setup`, `sectionIntro`, `question`, `review`, `unscheduledBreak`, `break`, `finished` or `results` |
| Other phase fields | `examId` for setup. `section` for intro (I), question, review and unscheduled break. `index` for question. `returnTo` is question or review during an unscheduled break. `ended` for scheduled break |
| `attempt` | Null before a sitting, otherwise the following record |
| `id`, `examId`, `examHash`, `studentName` | Attempt id, package identity and name |
| `options` | `timing`, optional `extendedMinutes` for extended only, `allowEarlyEnd`, `breakMinutes`, `clockOnExit` |
| `lastObservedNow` | Highest clock reading for this sitting |
| `sections.I`, `sections.II` | Each has `status` (notStarted, running, ended), `index`, `timer`, `remainingSeconds` (null untimed), `timerHidden`, `fiveMinuteReached`, `fiveMinuteNoticeDismissed` and `endedBy` (null, timeUp, student) |
| `timer` | `mode` deadline with `deadline`, frozen with `remainingMs` (also before start), or untimed |
| `questions[number]` | `selected` letter or null, `eliminated` array, `marked` boolean |
| `annotations[scope]` | Opaque JSON |
| `responses[part]` | ResponseDoc with `v: 1`, nonempty `paragraphs` array of `indent` (nonnegative integer) and `runs` of `text` and unique `marks` (bold, italic, underline, superscript or subscript). Script marks exclude each other. Limit 20,000 UTF-16 code units including one per paragraph boundary |
| `break` | `deadline` and `remainingSeconds` (both null before entry), `ended` for reached zero, `skipped` for left early |
| `prefs` | `eliminatorMode`, `dividerRatio` (null means equal halves), `lineReader` |
| `results` | Null until scored. `mcq` and each entry of `byUnit`, `bySkill`, `bySkillCategory` hold `correct` and `total`. `criteria` maps qualified ids to decisions. `frqPoints` counts ones. `composite` is a percentage or null |

The shell loads the answer file only for results and releases it on exit.
The engine reads keys and alignment by question number. `criterionId(part, ruleId)`
joins part, optional subpart and local rule id with dots. Only one-point
earn rules need decisions. Blanks count in the MCQ denominator. All 14
decisions must be present for `70 × correct / total + 30 × frqPoints / 14`.
`displayComposite(results)` alone rounds to two decimal places. Short
fixtures with fewer criteria retain a null composite.

## Events

`on(type, handler)` returns an unsubscribe function. `subscribe(listener)`
listens to `changed`. Event data includes `type` plus these fields.

| Event | Fields or meaning |
|---|---|
| `changed` | Once per published state, after specific notifications |
| `phaseChanged` | `from`, `to`, `cause` (command, timeUp, restore) |
| `positionChanged` | `section`, `index` |
| `answerChanged`, `eliminationChanged`, `markChanged` | `question`. One action can change both answer and strikes |
| `annotationsChanged`, `responseChanged`, `prefChanged` | `scope`, `part` or `key` respectively |
| `timerChanged`, `fiveMinuteReached`, `timeUp` | `section`. Render the notice only while a live header is present |
| `breakEnded` | Scheduled countdown reached zero |
| `scoreChanged` | Initial results or a changed decision |
| `commandRejected` | `command` (including restore) and `reason` |

## Reproduction

After the frozen install and `pnpm gen` in `app/`, run
`pnpm exec vitest run src/engine src/storage` or `pnpm check`.
[sessionFixtures](../../app/src/testing/session-fixtures.ts) accepts the
`fx-full` question package and an optional epoch. It scripts five records
through the public API. Use the record's `attempt.lastObservedNow` as
the injected clock to reproduce `fresh` (intro), `sectionI` (work and
annotations), `onBreak`, `sectionII` (long formatted B response) and
`finished`. The synthetic full fixture specifies 90 and 60 minutes.
Boundary tests also use the [exam format](../../specs/exam-format.md)
durations of 80 and 50 minutes. [Scoring tests](../../app/src/engine/scoring.test.ts)
include a hand count of 40/60 and 9/14, or 1385/21 percent.
[Adapter tests](../../app/src/storage/index.test.ts) run with fake storage and timers.

# Exam session

[Issue #74](https://github.com/junepark678/ap-cybersecurity-prep/issues/74) · ROOM-CLEAN

[Engine](../../app/src/engine/index.ts) · [commands and events](../../app/src/engine/types.ts) ·
[data contracts](../../app/src/contracts/session.ts) · [storage](../../app/src/storage/index.ts)

The synchronous store follows [ADR 0001 §§5, 6 and 11](../decisions/0001-exam-app-architecture.md),
[ADR 0002 §4](../decisions/0002-tauri-desktop-shell.md) and
[the practice decisions](../../specs/ui/decisions.md). The host supplies
a clock, a fresh id generator and a synchronous lookup of validated question
packages. The browser defaults in `browserDependencies(getQuestions)` use
`Date.now()` and 16 random bytes from `crypto.getRandomValues`.
Tests inject a fake clock and deterministic ids.

```ts
const engine = createEngine({ getQuestions, clock, newId });
const saves = attachStorage(engine, store, showSaveStatus);
const stop = engine.subscribe(() => readState(engine.getState()));
const unwatch = engine.on('commandRejected', event => report(event.reason));
const result = engine.dispatch({ type: 'openSetup', examId });
// At teardown
stop();
unwatch();
saves.dispose();
```

`getState()` returns a recursively frozen tree containing `phase`,
`attempt` and window-local `readOnly`. Both `dispatch` and `restore`
return `{ok: true}` or `{ok: false, reason}`. A refusal leaves the
requested edit unapplied. Elapsed time and automatic transitions still
take effect. Subscribers see the committed state.

## Transition and guard tables

A working screen is a `question` in I or II. A live header is present
there and on either `review` screen. Indices are zero-based. Question
numbers are one-based. Each distinct part letter in package order gets
one index in II. B.i and B.ii share the B editor. Dialogs belong to the
view. Cancel sends no command and leaves the clock running.

The first column links each rule to a named test. The
[documentation test](../../app/src/engine/session-doc.test.ts) checks
the mapping and the [phase matrix](../../app/src/engine/matrix.test.ts)
runs all 28 commands from 13 writable starting screens.

| Test | Source | Command and guard | Destination or effect |
|---|---|---|---|
| T01 | `home` S0 | `openSetup` with a known examId | `setup` S1 |
| T02 | `setup` | `cancelSetup` | `home` |
| T03 | `setup` | `startAttempt` with studentName and options | New attempt at `sectionIntro` S2 for I, off the clock |
| T04 | `sectionIntro` | `exitToHome` confirmed | Save the intro, return home and leave I unstarted |
| T05 | `sectionIntro` | `beginSection` once | `question` S3 at index 0, full I time |
| T06 | `question` S3 or S8 | `next` except last, `back` except first | Adjacent position |
| T07 | Live header | `goToQuestion` with a valid index | `question` at that index |
| T08 | `question` | `openReview` or `next` on last | `review` S4 or S9, retaining position and clock |
| T09 | `review` | `back` | Last question or last part |
| T10 | `review` | `endSection` requires untimed or early end enabled and confirmation in S5 | Lock I and enter `break` S6, or lock II and enter `finished` S10 |
| T11 | Live header | `startUnscheduledBreak` confirmed | `unscheduledBreak` with the clock running |
| T12 | `unscheduledBreak` | `endUnscheduledBreak` before expiry | Restore the originating question, part or review |
| T13 | Live header | `exitToHome` confirmed | Save the last working position and return home |
| T14 | `break` | `skipBreak` immediately, including across zero | `question` S8, part A, full II time |
| T15 | `break` | `resumeAfterBreak` requires zero | Same as T14. No S7, confirmation or automatic start |
| T16 | `finished` | `openResults` with validated answers | `results` with freshly calculated scores |
| T17 | `finished` or `results` | `exitToHome` without acknowledgment | Save a finished record and return home |
| T18 | Open attempt | `setReadOnly` from storage | True blocks every command except takeover |
| T19 | Read-only attempt | `continueHere` with the adapter's newest matching record | Restore, reconcile and clear read-only |
| T20 | Writable `home` | `restore` with valid v1 data | Resume the recorded phase and reconcile before accepting input |
| T21 | Expiring section | An exit in progress or break activation arrives at expiry | Lock first, then honor confirmed exit or apply T14–T15 in the new phase |

| Test | Trigger | Effect |
|---|---|---|
| C01 | First observation at 1–300 seconds from any active screen | Force visible and latch the warning. Show an undismissed notice on return to a live header |
| C02 | Section deadline on any screen | Lock. I goes to S6, II to S10. Expiry wins over an unseen warning |
| C03 | `tick`, command or restore in a writable sitting | Observe time once and keep the largest reading |
| C04 | Frozen exit | Resume with the exact stored remainder |
| C05 | Running exit | Catch up across missed deadlines on restore |
| C06 | Scheduled break reaches zero | Stay in S6 with ended true until activation |
| C07 | II already started | Accept competing or repeated break commands without moving the deadline |

### Edits and settings

| Test | Command | Preconditions and effect |
|---|---|---|
| E01 | `selectOption`, `clearOption` | I working screen, valid question number. Select A–D and remove its strike, or clear. Use `choiceCommand(attempt, question, option)` for repeat activation under DEC-33 |
| E02 | `setEliminated` | I working screen, valid question number, option and boolean. Striking the selection clears it. All four strikes are allowed |
| E03 | `setMarked` | I working screen, valid question number and boolean independent of the answer |
| E04 | `setAnnotations` | Working screen, opaque JSON payload. The engine qualifies bare scope ids by `I:` or `II:` and rejects an explicit prefix from another section. Reuse ids for shared stimuli. B2.3 owns anchors and annotation limits |
| E05 | `setPref` | Live header. `lineReader` and I-only `eliminatorMode` are booleans. `dividerRatio` is null or 0.30–0.70. End of I resets divider and eliminator |
| E06 | `setResponse` | II working screen, existing letter and valid ResponseDoc. All editors coexist. `isAnswered(doc)` requires non-whitespace text |
| E07 | `setTimerHidden` | Timed live header, boolean. Cannot hide after the warning. Never changes the deadline |
| E08 | `dismissFiveMinuteNotice` | Live header after threshold. Dismissal survives reload |
| E09 | `scoreCriterion` | Results only, known criterion and 0, 1 or null to unset |

### Refusals

Each refusal emits one `commandRejected` event. At a fixed clock the
state retains its identity. The first applicable phase or payload guard
determines the reason.

| Test | Guard | Reason |
|---|---|---|
| G01 | Command unavailable in this phase | `wrongPhase` |
| G02 | Unknown package, blank name, malformed settings or reused attempt id | `invalidPayload` |
| G03 | Back at first position, fractional or missing index, index outside the section | `outOfRange` |
| G04 | Missing acknowledgment for early end, live exit, intro exit or unscheduled break | `needsConfirmation` |
| G05 | Strict timed early end | `notAllowedByOptions` |
| G06 | Resume before zero or break activation before S6 | `wrongPhase` |
| G07 | Missing A–D choice, malformed boolean or non-JSON annotation | `invalidPayload`. Invalid question numbers give `outOfRange` |
| G08 | Editing I from II or targeting another section's annotations | `sectionLocked` |
| G09 | Invalid scope, preference key or value | `invalidPayload` |
| G10 | Malformed or oversized editor document | `invalidPayload`. Unknown part gives `outOfRange` |
| G11 | Hide after warning or timer control while untimed | `notAllowedByOptions`. Dismiss before warning gives `wrongPhase` |
| G12 | Expiry races section edits, navigation, timer controls, unscheduled break controls or early end | `timeExpired`. Other commands use the new phase's guards |
| G13 | Inconsistent key, alignment, subpart, rubric or point count | `invalidPayload` |
| G14 | Unknown criterion or malformed decision | `outOfRange` for the id, `invalidPayload` for the value |
| G15 | Superseded writer, including ticks, direct restore and attempts to clear the flag | `readOnly` |
| G16 | Takeover from a writable state or with another attempt id | `wrongPhase` or `invalidPayload` respectively |
| G17 | Same-id restore or takeover regresses known progress or changes locked work | `sectionLocked` |
| G18 | Unsupported version, extra fields, different package hash, impossible phase, timing or work | `invalidPayload` |
| G19 | Missing command object or non-string type | `invalidPayload` |

Pass settings explicitly. B3.1 owns defaults. DEC-19 calls for practice
on initially, DEC-28 for a running clock on exit. Standard timing uses
package minutes. Untimed sections always allow confirmed endings. Extended
timing uses the supplied durations. All modes support Skip Break.

## Clock and persistence

The shell sends `tick` about every 250 ms. The storage binding ticks on
visibility change and page show. Effective time is
`max(lastObservedNow, now)` in epoch milliseconds.
Remaining seconds are `max(0, ceil((deadline - effectiveTime) / 1000))`.
Timeout anchors the break to I's deadline. Early end anchors it to the
confirmation instant. Waiting at zero never consumes II time. An unscheduled
break consumes section time. Explicit exit from review resumes the last
working position under DEC-29. An ordinary reload of review restores review.

The [storage contract](storage.md) covers local records, memory fallback,
attempt files and recovery. `createLocalStorage()` probes browser storage
before use. `createMemoryStorage()` provides a standalone test store.

`attachStorage(engine, store, report, timers?)` returns a binding for the
engine's lifetime. Use its `entries()` and `resume(id)` on home to include
unsaved records and check package identity. It coalesces edits from the
first dirty event. Clock-only updates schedule no ordinary writes.
Phase changes, position changes,
exit and locking flush immediately. Commit editor input before navigation
and on each edit. The binding forwards blur to `flush()` and visibility
loss to `visibilityLost()`, which also ticks and checkpoints the latest clock.
A `pagehide` flush is best effort. `dispose()` flushes and unsubscribes.

The adapter reports `pending`, `saved`, `failed`, `unavailable` or
`superseded`. Failed saves remain in memory by id across setup and attempt
changes. An edit or forced save replaces only that attempt's pending record.
One automatic retry follows on the next observation. Further retries wait for
an edit or explicit flush. Read-only windows stop writing. Storage acceptance
precedes disk commit.

The durability bound is the 250 ms coalescing window plus the web engine's
commit delay. [ADR 0002 §4](../decisions/0002-tauri-desktop-shell.md)
reports up to 393 ms lost in its WebKitGTK spike. See the
[adapter kill measurements](storage.md#linux-kill-measurements-2026-12-17)
for the response-edit workload. Desktop normally has one window.
Browser takeover uses T19 through the binding's `continueHere()`.
Windows kill testing remains a release prerequisite under B0.8.

## Snapshot v1

`snapshot()` returns a detached JSON tree at the last observation. After
exit, home retains the just-exited attempt for flushing. Opening setup
releases the current reference. For each id, the most recent writable
attempt guards ordinary restores, including memory-only progress. A
validated storage resume or takeover captures the record before
reconciliation, including when resuming after a conflict. This preserves
locks read from another window even if the next write fails.
After a successful write the binding calls `recordSaved` with the accepted
snapshot. This checkpoint protects locks, deadlines and break progress
on takeover and on resume after a conflict. A start or lock that lost
ownership cannot displace the owner's work. Local clock observations and
warning dismissals still count. On retry the latest clock reading
applies to that work before another edit. A finished sitting retains its
final clock and display even when a stale window saw a later time.
These checks last only for the
engine's lifetime. The binding checks local revisions and writer ids
across windows that share live storage.

| Field | Value |
|---|---|
| `version` | 1 |
| `phase` | `kind` is home, setup, sectionIntro, question, review, unscheduledBreak, break or finished. Results save as finished |
| Other phase fields | `examId` for setup. `section` for intro (I), question, review and unscheduled break. `index` for question. `returnTo` is question or review during an unscheduled break. `ended` for scheduled break |
| `attempt` | Null before a sitting, otherwise the following record |
| `id`, `examId`, `examHash`, `studentName` | Fresh attempt id, package identity and nonblank name |
| `options` | `timing` is standard, untimed or extended. Extended requires `extendedMinutes` with positive integer I and II values. `allowEarlyEnd` is boolean, `breakMinutes` is 0–60 whole minutes, `clockOnExit` is runs or freezes |
| `lastObservedNow` | Highest clock reading for the sitting |
| `sections` | `I` and `II` each have `status` (notStarted, running, ended), `index`, `timer`, `remainingSeconds` (null untimed), `timerHidden`, `fiveMinuteReached`, `fiveMinuteNoticeDismissed` and `endedBy` (null, timeUp, student) |
| `timer` | `mode` deadline with `deadline`, frozen with `remainingMs` (also before start), or untimed |
| `questions` | Each one-based number has `selected` letter or null, `eliminated` array and `marked` boolean |
| `annotations` | Section-qualified scope id to opaque JSON |
| `responses` | Part letter to ResponseDoc. `v` is 1. Nonempty `paragraphs` contain `indent` (nonnegative integer) and `runs` with `text` and unique `marks` (bold, italic, underline, superscript or subscript). Script marks exclude each other. Limit 20,000 UTF-16 code units including one per paragraph boundary |
| `break` | `deadline` and `remainingSeconds` (both null before entry), `ended` for reached zero, `skipped` for left early |
| `prefs` | `eliminatorMode`, `dividerRatio` (null means equal halves), `lineReader` |
| `decisions` | Qualified criterion id to 0 or 1. An absent decision is unscored |

## Results

The shell loads answers only for results. The engine reads the key and
alignment by question number and retains neither. The window's read-only
flag, package content and derived scores stay out of snapshots.
`openResults` rebuilds `results` from the supplied answers and saved decisions.
`mcq` and each entry of `byUnit`, `bySkill` and `bySkillCategory` hold
`correct` and `total`. Blanks count in the denominator. `criterionId(part, ruleId)`
joins part, optional subpart and local rule id with dots. `criteria` maps
each one-point earn rule to null, 0 or 1. `frqPoints` counts ones.

All 14 decisions must be present for `70 × correct / total + 30 × frqPoints / 14`.
Short fixtures with fewer criteria retain a null composite. The exact
`fraction` holds the integer `numerator` and `denominator`. Their quotient
is `composite`. Only `displayComposite(results)` rounds half up to two decimals.

## Events

`on(type, handler)` returns an unsubscribe function. `subscribe(listener)`
listens to `changed`. Events carry `type` and the following fields.

| Event | Fields or meaning |
|---|---|
| `changed` | Once per publication after specific notifications. The ADR §11 payload adds `durable` for edits and transitions and `flush` for phase or position changes |
| `phaseChanged` | `from`, `to`, `cause` (command, timeUp, restore) |
| `positionChanged` | `section`, `index` |
| `answerChanged`, `eliminationChanged`, `markChanged` | `question`. One action can change both answer and strikes |
| `annotationsChanged`, `responseChanged`, `prefChanged` | `scope`, `part` or `key` respectively |
| `timerChanged`, `fiveMinuteReached`, `timeUp` | `section`. Render the notice only while a live header is present |
| `breakEnded` | Scheduled countdown reached zero |
| `scoreChanged` | Initial results or a changed decision |
| `commandRejected` | `command` (also restore or unknown) and `reason` |

## Reproduction

After the frozen install and `pnpm gen` in `app/`, run
`pnpm exec vitest run src/engine src/storage` or `pnpm check`.
[sessionFixtures](../../app/src/testing/session-fixtures.ts) accepts
the `fx-full` question package and an optional starting epoch. It scripts five
records through the public API. Use each record's `attempt.lastObservedNow`
as the injected clock to reproduce `fresh` (intro), `sectionI` (work and
annotations), `onBreak`, `sectionII` (long formatted B response) and
`finished`. The synthetic full fixture specifies 90 and 60 minutes.
[Boundary tests](../../app/src/engine/time.test.ts) also use the
[exam format](../../specs/exam-format.md) durations of 80 and 50 minutes.
[Scoring tests](../../app/src/engine/scoring.test.ts) include 40/60 and
9/14, or 1385/21 percent, and all 915 full-form count pairs.
[Adapter tests](../../app/src/storage/index.test.ts) use fake storage and timers.

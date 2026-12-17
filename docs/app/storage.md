# Attempt storage

[Issue #75](https://github.com/junepark678/ap-cybersecurity-prep/issues/75) · ROOM-CLEAN

[Session contract](session.md) · [Adapter](../../app/src/storage/index.ts) ·
[Binding](../../app/src/storage/persistence.ts) · [Attempt files](../../app/src/storage/files.ts)

## Host integration

Create one store and binding per window. Supply the engine with a synchronous
lookup of loaded, validated question packages. The host owns the ticker and
the screens. The binding listens for browser lifecycle and storage events.

```ts
const engine = createEngine(browserDependencies(getQuestions));
const saves = attachStorage(engine, createLocalStorage(), showSaveStatus);
const rows = saves.entries();
const result = saves.resume(id);
// In a superseded window, on the student's request
const takeover = saves.continueHere();
// At teardown
saves.dispose();
```

Use `entries()` for the home list. It returns sorted `{id, status}` rows.
`list()` returns just ids. `read(id)` returns a detached, validated saved
snapshot or null. A failed save stays available by id across exit, setup
and other sittings. `resume(id)` reads again and uses the engine's normal
restore guards, clock high-water mark and deadline reconciliation. A
successful restore forces a save. Check the save status separately.
`reset(id)` removes only the chosen record, its pending retry and its
index entry. Exit that attempt before resetting it.

| Row status | Meaning |
|---|---|
| `ready` | The loaded question package and snapshot passed validation. |
| `unreadable` | JSON, revision metadata, id, version or snapshot structure is invalid. |
| `unknownExam` | No matching package is loaded. Load the questions and list again. |
| `examChanged` | The id matches but the exam hash differs. |

Listing never opens an attempt, advances a timer or requests answers.
Unreadable, newer and unmatched records stay in place. Only explicit
reset removes them. The low-level store checks the key, envelope and
version. The binding adds the engine's package and snapshot checks and
the in-memory fallback. Use the binding for student actions.

## Records and recovery

Each write replaces `apcy:v1:attempt:<id>` with one JSON object containing
`revision` (a positive safe integer), `writerId` (random per window) and
`snapshot` ([v1 fields](session.md#snapshot-v1)). The reader accepts a bare
B0.5 snapshot at revision zero. Its next successful save writes the envelope.
The [migration table](../../app/src/storage/snapshot.ts) has an identity
entry for v1, the only supported snapshot version. Unknown versions are refused.

`apcy:v1:index` is a JSON array of sorted attempt ids. The adapter scans
prefixed record keys on startup, even when the index parses. Record writes
precede index maintenance. If an index write fails, the authoritative records
remain readable by key and the next scan can repair the index. Unrelated
keys are left alone. No operation clears the storage area.

The startup probe guards property access and checks a unique probe key by
writing, reading back, removing and checking absence. On failure the binding
starts in memory. `usage()` reports total UTF-16 code units including keys
and index, ids above 400,000 units in `largeAttempts`, and `overBudget`
above 2,500,000 total. It returns null if unavailable. Either warning calls
for the `attemptBudget` notice advising export. Neither truncates work nor
deletes records.

| Save status | What the host can report |
|---|---|
| `pending` | An edit is waiting for the scheduled write. |
| `saved` | Storage accepted the record. Disk commit can come later. |
| `failed` | The write failed, for example on quota. Keep retry and export available. |
| `unavailable` | Storage is blocked or the capability check failed. Work can continue in memory. |
| `superseded` | Another writer or a removal invalidated the local copy. An open sitting is read-only. |

Ordinary durable edits share one timer starting at the first dirty event,
with a 250 ms delay. Clock-only changes require no ordinary save. After a
failure the next observation can schedule a retry. New edits replace that
attempt's queued copy. `flush()` retries immediately. Commit editor input to
the engine on edit and before navigation. Phase and position changes,
including section locks and exit, flush immediately. Blur flushes. Visibility
loss observes time and flushes. Return to visibility and `pageshow` check
ownership and tick before more input. `pagehide` is best effort and may
never fire. `dispose()` flushes and removes the listeners.

## Browser windows

Every write uses the revision and writer of the record the window resumed
or last saved. A new attempt expects an absent key. Listing, rereading and
receiving events cannot advance that baseline. Before replacing a record
the adapter compares the live revision and writer, checks for a finished
record, and checks the bytes again after serialization. It reads back its
replacement. A stale retry cannot turn a finished attempt into an open one.
A different writer at the same revision also invalidates the previous owner.
Storage events prompt a live read. Event payloads never grant ownership.

On conflict the binding cancels buffered edits for that id and dispatches
`setReadOnly` for an open sitting. `continueHere()` fetches the current
stored record, validates it, and dispatches the engine's takeover command.
It claims the next local revision via the synchronous restore flush.
If it cannot claim the write the sitting stays read-only. The engine still
rejects changed locks, inflated timers and incompatible progress. There is
no merge of divergent edits.

Individual replacements are atomic. Web Storage provides no atomic
compare-and-swap across windows. Two truly concurrent writers can both
pass the final comparison before either replacement is visible. Readback
and later ownership checks detect divergence, but cannot reconstruct the
lost write in that interval. Browser arbitration covers windows sharing
one storage area. Desktop normally permits one instance and denies new
windows. On Linux the single-instance guard needs a session bus. Separate
profiles or processes without shared live storage cannot coordinate here.

## Portable files

`saves.exportAttempt(id)` returns JSON, or null if unreadable. It includes
unflushed work in the current writable sitting. Pass the string to
`downloadAttempt(json)` from the user's action. The page creates an
`application/json` Blob, clicks a download anchor with the
`#attempt-export` marker and releases the URL later. The browser suggestion
is `practice-attempt.json`. The desktop guard and download hook choose a
fresh name in Downloads. The page cannot tell whether the download completed.

| Field | Format v1 |
|---|---|
| `format` | `"apcy-attempt"` |
| `version` | 1, independent of the snapshot version |
| `examId`, `examHash` | Exact copies of the attempt's package identity |
| `snapshot` | One validated attempt with no window state, revision, answer key or derived score |
| `results` | Finished only. Contains `decisions` and `scores`. Scores are the engine's report when results are open, otherwise null. Export never requests answers. |

At home pass `await file.text()` from a user-selected file to
`saves.importAttempt(json)`. A refusal supplies a `message` key for the
text catalogue. On `attemptConfirm` ask the user, then invoke the returned
`replace()` only on confirmation. Dismissal requires no call. Replacement
rechecks the saved revision and pending copy. A successful import returns
`{ok: true, id, status}`. Inspect the status for memory-only imports.

Import runs the same version, package, progress and shape checks as storage.
It refuses to overwrite unreadable records, roll back known progress, change
locked work or remove existing scores. Local revisions never travel in files.
Only the snapshot is retained. An imported report cannot grant points.
The engine verifies criterion ids and recomputes scores when results open
with validated answers. Attempt files contain personal work in plain text.

Updates and reinstalls preserve records only while the profile and origin
remain intact. Export and import are the portable path.

## Evidence and limits

Run `pnpm install --frozen-lockfile && pnpm check` in `app/`. The
[storage tests](../../app/src/storage/recovery.test.ts) include a 20,000
character response with alternating marks. [File tests](../../app/src/storage/files.test.ts)
cover confirmation, stale replacements and score recomputation. Run
`pnpm exec playwright test --trace on` after the build. Offline check 7
uses a [test-only entry](../../app/e2e/support/storage-page.ts) with the
real loader, engine, adapter and built `fx-mini` scripts. It runs in
Chromium over HTTP and `file://`, and WebKit over HTTP. The trace includes
blocked storage, visibility loss, reload, two windows taking turns,
download and reimport through a file input. The catalogue has no sitting UI.

### Linux kill measurements, 2026-12-17

The durability bound in [ADR 0002 §4](../decisions/0002-tauri-desktop-shell.md)
is the **250 ms coalescing window plus the web engine's commit delay**.
Timer dispatch can also run late. The ADR spike lost up to 393 ms with its
own workload. That observation is not a fixed upper limit.

For this test the repository's #132 Tauri development shell at `48c526e`
embedded a temporary copy of the development build plus the same test-only
entry. The shell was built offline with Rust 1.100.1 and run under Xvfb
and a session bus with WebKitGTK 2.50.6, an isolated home and the development
identifier. No production profile was used. Through WebDriver, start a new
`fx-mini` attempt, enter II, replace response A with the current epoch in
milliseconds every 25 ms, and sample the live and accepted edits immediately
before SIGKILL. Kill the app alone or the app and both WebKit helpers during
writes. Restart on the same profile after each kill and check the response
and readability of every earlier record.

The initial run measured the gap from the last sampled edit to the recovered
edit. App-only gaps were 176, 177, 76, 101 and 0 ms. In the last trial a
later edit reached disk after sampling. Killing all three processes gave
430, 682, 328, 606 and 757 ms. In that last trial the sampled edit was 252 ms
ahead of the accepted edit, which was 505 ms ahead of the recovered one.
These differences between edit timestamps include the input cadence.

A second run logged every input and the time each attempt `setItem` returned.
Delays before sampling were 1.20, 1.45, 1.60, 1.89 and 2.17 seconds in each
group. The age of the oldest missing edit uses the kill timestamp. The
last column measures how long the first missing accepted write had already
waited at kill time. It is zero if every accepted write survived.

| SIGKILL target | Edit gaps (ms) | Oldest missing edit (ms) | Accepted and still missing (ms) |
|---|---|---|---|
| App | 177, 177, 76, 126, 152 | 166, 165, 60, 102, 128 | 0, 0, 0, 0, 0 |
| App and helpers | 434, 660, 312, 588, 385 | 413, 663, 311, 593, 369 | 162, 413, 61, 339, 118 |

The largest measured age was 663 ms, including 413 ms after write acceptance.
The time from first missed input through acceptance was 250–254 ms in the
five helper kills, including callback scheduling and synchronous write time.
All 20 restarts recovered readable attempts. This measures process kills
only. It establishes no disk synchronization or power-loss guarantee.

The same Linux development shell downloaded a finished attempt through
its marked Blob hook. WebDriver selected the resulting file after reset
and import restored the exact snapshot. Release builds, Windows and macOS
were not tested here. The Windows kill test remains a release prerequisite
under #133.

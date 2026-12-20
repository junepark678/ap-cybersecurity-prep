# Clean desktop upgrade trial

Run the Linux AppImage trial before each release and on any Tauri version
change. Start with a clean account and keep its profile throughout the
upgrade. Record the result in the [native verification record](native-verification.md).

**Not run at `42e39f9`.** [The release list](../../exams/released.yaml) is empty.
There is no form on which to start a release attempt. A successful launch of
the empty catalogue, two fresh installs or a fixture round trip cannot answer
the upgrade question.

## Prepare the pair

1. Use a disposable OS account or VM with an empty Downloads folder, no
   running copy or installed version, and no app profile. Stop if any of
   those already exist. Never clear a user's data to prepare a test. Keep
   the installer pair, private evidence and backups outside the app, its
   data directory and the checkout. Use only synthetic work.
2. Take the previous release and the newer candidate for the same Linux
   architecture and launch method. For a first release, use
   an earlier versioned installer with a common playable form. Record where
   both came from, their versions, commits, Tauri versions from
   [Cargo.lock](../../app/src-tauri/Cargo.lock), filenames and SHA-256 hashes.
   For [bundle job](../../app/scripts/desktop-ci/README.md) artifacts, match
   each package to its own `SHA256SUMS` and the installed executable to its
   verification report. Keep job links and both `evidence/expected-page.json`
   files. Pick an entry with identical `catalogue.exams[].id` and `hash`
   in both. For a local rehearsal, record the build commands and use the
   corresponding release catalogues. Label the pair as local and keep it
   separate from release approval. No suitable pair means **not run**.
   Do not alter the manifest, seed storage or substitute
   `pnpm desktop:dev-build` (unbundled, separate `.dev` identifier).
3. Check [tauri.conf.json](../../app/src-tauri/tauri.conf.json) at both commits against
   [ADR 0002 §4](../decisions/0002-tauri-desktop-shell.md#4-storage).
   Require the identifier `dev.apcyprep.practice`, the origin
   `tauri://localhost` and the same persistent storage path for both images.
   With default XDG paths the local-storage file is
   `~/.local/share/dev.apcyprep.practice/localstorage/tauri_localhost_0.localstorage`.
   For a Tauri bump also attach both `storage.roundtrip` results.

From `app/`, the [release build](../../app/README.md#packaging-and-verification)
writes to `$APCY_DESKTOP_CACHE/out/` (the default cache is documented in the [Alpine build instructions](../../app/scripts/desktop-alpine/README.md)). Preserve the first
AppImage before building the second. Run the executable old image first.
Close it, replace it at the same path and run the candidate.

Capture the running binary's path, hash and origin on each side. Record the
profile directory created and reused. The corresponding
`evidence/appimage-page.json` can corroborate the origin. The normal
release launch check uses a fresh profile, so use the same profile
throughout this trial.

## Run the trial

1. Install old as above. Confirm Home lists the shared form and no attempts.
   Choose it, enter `Upgrade 133`, select Untimed, choose Begin and start
   Section I. On question 1 select B and mark it for review. Use More →
   Exit the Exam, acknowledge and confirm. Require one resumable Home row
   with the intended name and form, no save warning and no pending copy.
2. Export that row. Check the confirmation names its ID and form. Look in
   Downloads for one new `practice-attempt-YYYYMMDD-HHMMSS.json` (a counter
   may follow the timestamp). Save an untouched copy as `before.json`.
   Check the [v1 envelope](storage.md#portable-files), matching exam ID and
   hash, positive revision, attempt ID, name, question, B and review mark.
   Quit fully. Relaunch old, confirm the same row and export again without
   resuming. In a separate baseline directory, place copies of the first
   and second exports as `before.json` and `after.json`. Run the comparison
   below. If old cannot retain its work, stop and record a baseline failure.
   Quit and wait for the app and its helpers to exit. Save a pre-upgrade
   VM checkpoint if available.
3. Install new over old. Do not uninstall first, opt into data removal,
   change accounts, reset the profile, import, or copy any storage files.
   Confirm the installed executable changed to the candidate. Launch it.
   **Before Resume**, require exactly the same Home row and export it to
   a distinct file. Copy that export as `after.json`. Confirm the original
   download still exists unchanged. Compare the parsed files in the private
   evidence directory with this development-only command (Node, sh or pwsh).

   ```sh
   node --input-type=module -e '
   import { readFileSync } from "node:fs"
   import assert from "node:assert/strict"
   const read = name => JSON.parse(readFileSync(name, "utf8"))
   const a = read("before.json")
   assert.equal(a.format, "apcy-attempt")
   assert.equal(a.version, 1)
   assert.ok(Number.isSafeInteger(a.revision) && a.revision > 0)
   const t = a.snapshot.attempt
   assert.match(t.id, /^[a-f0-9]{32}$/)
   assert.equal(t.studentName, "Upgrade 133")
   assert.equal(t.options.timing, "untimed")
   assert.ok(a.examId && a.examHash)
   assert.equal(t.examId, a.examId)
   assert.equal(t.examHash, a.examHash)
   assert.equal(t.questions[1].selected, "B")
   assert.equal(t.questions[1].marked, true)
   assert.deepEqual(read("after.json"), a)
   console.log(t.id, a.examId, a.examHash, a.revision)
   '
   ```

4. Resume. Require the same name, question 1, B, review mark and untimed
   setting. Change B to C, exit to Home, quit fully and relaunch new.
   Export again to confirm the same ID, a higher saved revision and C with
   the mark still set. Resume again to verify the screen. Compare the
   original snapshots **before** Resume because
   [restoring forces a save](storage.md#host-integration).

## Verdict and recovery

Pass only with the observed profile and origin retained, the unchanged
pre-Resume export and successful resumed edits across restart. A silent
reset, missing or duplicate row, changed profile or origin, unreadable or
changed work, or failed save is a failure. Separate a changed or missing
exam package from lost storage. Preserve any `examChanged` or `unknownExam`
row and its recovery export. A mismatched package cannot prove resume.

On failure stop writes and retain both builds, the original backup, installer
logs, redacted paths and captures. Record the first failing step and open
a scoped follow-up. Keep the failed VM intact. Restore the pre-upgrade
checkpoint separately or install the matching old build in another fresh
test account. Use Home → Import an attempt file with a copy of the original
export if the attempt is absent. Require a saved import, matching export
and Resume with B and the mark. Stop on conflict or refusal. Never overwrite
the failed profile or edit a file to force acceptance. Report recovery
separately. It cannot turn a failed upgrade into a pass. Dispose of the
test environments after preserving the synthetic evidence.

| Trial evidence to append | Result |
|---|---|
| Date, operator, OS/build, CPU, engine, package route, clean profile proof | Missing |
| Old → new versions, commits, Tauri versions, installer and installed hashes, job links | Missing |
| Before → after origin, data path, attempt ID, exam ID/hash, revision and export comparison | Missing |
| Old restart, in-place install, new Resume, edit and second restart, capture links | Missing |
| Verdict, first failure, recovery result and follow-up issue if needed | Not run |

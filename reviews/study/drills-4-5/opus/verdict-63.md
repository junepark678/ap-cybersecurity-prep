# Verdict: issue #63 (A6.10 Unit 4–5 topic drills), A f62c30b vs B b992706

Reviewer: review sub-agent, ROOM-CLEAN. Sources read: `gh issue view 63`, `specs/framework/unit-{4,5}.yaml`, `specs/calibration.yaml` (avoid / sample LOs), `blueprints/exam-*.yaml` (fingerprints), `schemas/`, `docs/drafting/verify-hooks.md`, `study/drills/README.md`, `tools/apcy/drill_checks.py`. I opened no reviews, audits, UI specs, discovery files or outside references. I made no checkout and no GitHub changes, and I used no subagents.

## 1. Blind solve (done before any key was revealed)

- Export: `git archive <sha> study/drills` → `tools/blind.py` kept only `id`, `stimulus`, `stem` and `options` (`blindA.md`, `blindB.md`).
- Blind answers and reasons: `blind-answers-63.md`, sha256 `28c4e32e114a1e53c1577672f34ca764efa52d50e393fc3662ea7b26e213d585` (recorded before the keys were revealed; it still passes `sha256sum -c`).
- Result after the reveal: **A 40/40, B 40/40** of my blind answers match the keys. Each candidate has 10/10/10/10 keys across A–D (spread criterion met).

## 2. Gates on test trees (an archive of d7b7428 with each candidate's `unit-4`/`unit-5` laid on top)

| Gate | A as submitted | B as submitted |
|---|---|---|
| `apcy validate study/drills` | pass | pass |
| `apcy verify study/drills` | pass: 6 script-verified, 34 conceptual | pass: 6 script-verified, 34 conceptual |
| `apcy study drills` / `--check` | **FAIL**: `unit-5/topic-5.2/items/q04.yaml: fingerprint matches avoid.mcq Q03` | **FAIL**: `unit-4/topic-4.2/items/q01.yaml: … avoid.mcq Q21` and `unit-4/topic-4.2/items/q02.yaml: … avoid.mcq Q05` |
| Generated sheets committed | none (would fail `--check` as "missing or stale") | none (same) |
| `pytest tests/test_topic_drills.py` | 49 passed | 49 passed |

The base tree has a tooling gap: `test_topic_drills.py` passes even with these avoid collisions. Only `apcy study drills` (and so `make check`) catches them.

**After the corrections in §4 were applied in throwaway copies, then `apcy study drills` and the full `make check` were run:**

| | A (fixed) | B (fixed) |
|---|---|---|
| `apcy study drills` | generated 20 sheets / 10 topics / 40 items | same |
| `--check` | pass | pass |
| ruff | clean | clean |
| pytest (full) | 2287 passed, 19 skipped | 2287 passed, 19 skipped |
| `python -m apcy.gates` | exit 0 | exit 0 (3 non-failing option-length style warnings: 4.2-q02, 5.1-q02, 5.3-q04) |
| `apcy dupes` | 40 items, 0 failing | 40 items, 0 failing |
| Registry / safety / isolation | pass | pass |

Caveat: there are no exam items yet at d7b7428, so the cross-bank ≥0.50 duplicate gate only proves separation from fixtures and blueprint fingerprints. The 3-of-4 fingerprint rule against all five blueprints passes for both (this is checked in `check_plans`).

## 3. Collisions and specific corrections

### A: 1 collision (it is semantic, not just a tag clash)
- **A `5.2-q04`** (5.2.C, `choose`, concept role-and-rule-combination) collides with avoid **Q03** (5.2.C `choose`, "rule-based access", with a time/condition rule). The key is literally "rule-based access control for the hold", so the item is close to the sample's idea, not only its tag.
  - **Fix (tested, passes):** recast it as a consequence item. Fingerprint: `task_shape: predict`, `direction: consequence` (keep `role-and-rule-combination`, `cross-source-match`). Reword the stem: "The theater uses role-based access for duties and a rule-based check for the hold. During an active hold a coordinator on duty opens the seating plan and saves a change. What happens?" The key stays **A** (for unit balance): "Refused: the rule checked on each request blocks edits while the role is unchanged". Distractors: accepted because the role grants edit / refused because the role was removed / accepted because the owner granted access. This shares at most 1 field with the exam-5 slot 60 plan (`document`, rule-based-operation-condition).

### B: 2 collisions (both are shape-on-LO clashes; the concepts differ)
- **B `4.2-q01`** (4.2.C `classify`, issued-card possession) collides with avoid **Q21** (4.2.C `classify`, location factor). Note that `choose` is also blocked on 4.2.C (Q06).
  - **Fix (tested, passes):** use `task_shape: locate`. Add a small table of the lab's entry steps (for example: walk up, tap card, enter PIN, door logs time) and ask "Which step supplies a possession factor?" Avoid `predict`+`scenario-fact`+`consequence`, because that would equal 3 fields of the exam-5 slot 15 plan.
- **B `4.2-q02`** (4.2.A `infer`, digest length to algorithm) collides with avoid **Q05** (4.2.A `infer`, hash collision).
  - **Fix (tested, passes):** use `task_shape: apply-rule`. This is honest, because the item applies the hex-length → algorithm rule (hook `hashes.algorithm-of-digest`). It shares only 1 field with the exam-3 slot 54 and exam-2 slot 21 plans.

### Both candidates
- Run `uv run apcy study drills` and commit the 20 `worksheet.md`/`answers.md` files. Both branches predate the generator (ef1d65d), so they lack these files.

## 4. Technical accuracy findings (beyond the gates)

| Item | Severity | Finding | Correction |
|---|---|---|---|
| **B 5.5-q03** | important | The sanitizer strips only the literal `<script>`/`</script>` and keeps "other characters". So stored XSS is still open: through event-handler markup (`<img onerror=…>`), and through `<scr<script>ipt>` if the removal is a single pass. Option D ("stored XSS through a `<script>` tag") is therefore arguably a second key. The explanation also teaches that the field is safe from XSS, which contradicts framework 5.5.B.2 ("carries no control characters"). | Change the sanitizing row to "Encodes `<` and `>` as `&lt;`/`&gt;`; other characters are kept". SQLi stays open (quotes and `;` pass), D becomes cleanly false, and the D evidence becomes "angle brackets are encoded before display, so no tag can run." |
| **B 5.4-q04** | moderate | `openssl pkeyutl -encrypt -pubin -inkey public.pem -in loans.csv` fails for any input over 245 bytes with RSA-2048 PKCS#1. I verified this locally: an 818-byte file gives "data too large for key size". `loans.csv` is a study-registry file; the other candidate prints it at 818 bytes. | State that the file is small ("a 190-byte note"), or encrypt a short key file. Add one explanation sentence: RSA encrypts only small data, so real files use a symmetric key wrapped with RSA. |
| A 5.4-q03 | nit | Option B ("RSA-4096 stronger than AES-128") is true in practice (≈140- vs 128-bit strength). It is excluded only by "using the printed bit counts alone". | Keep that clause. Optionally change option B to compare RSA-2048 with AES-256 (setting 3 vs 2), which is false in both senses. |
| A 5.4-q02 | nit | `genrsa` writes a private-key file (it contains the public parameters). "Generate a new RSA key pair" is acceptable. | Optionally add "…saved as a private-key file" to the explanation. |
| B 5.1-q03 | nit (originality) | This item restates the framework's own moderate-tier example almost verbatim (a PII spreadsheet with a short key). The key is correct. | Move it further: use, for example, a lax share ACL in place of the short key, or a non-PII sensitive dataset. |
| B 5.3-q04, 5.4-q02 | nit | These are computable (65,536 → 16 bits; average 2^(n−1)) but marked conceptual. No registered recipe covers inverse keyspace or average guesses. | Acceptable. A `keys.average-guesses` recipe would let them be script-verified. |

I found no keying or accuracy defects in A beyond the nits. All six of A's hooks and all six of B's verify. In my own spot checks, the computable items without hooks (A 4.4-q02 memory budget, A 5.3-q04 timing/block size, B 4.2-q04 password policy, B 5.1-q02 path climb) all have correct keys.

## 5. Coverage, teaching and originality

| | A | B |
|---|---|---|
| Items / topics | 40 / 10 (4 each) | 40 / 10 (4 each) |
| Recognition, application and reasoning in every topic | yes | yes |
| LOs covered | 35/36 (missing **5.6.A**) | 35/36 (missing **5.6.B**) |
| Stimuli | 26/40 (15 tables, 14 excerpts, 2 logs, terminal/code) | 15/40 (7 tables, 3 logs, code/terminal) |
| Difficulty | 10 easy, 29 medium, 1 hard | 10 easy, 26 medium, 4 hard |
| Mean `est_seconds` | ≈54 s (tight "warm-up" drills) | ≈76 s (long stems) |
| Mean explanation length | ≈46 words | ≈79 words, two paragraphs that address each distractor |
| AI-support items | 1 (5.3-q04) | 1 (5.6-q04) |

The 5.6 gap is structural for both candidates: the topic has 5 LOs and the issue allows at most 4 items, so neither is penalized for it.

Teaching: B's explanations are richer and tie each distractor to a named misconception. Its best items are 5.1-q02 (the `../` count lands on `/srv/etc/passwd`, a good trap), 4.4-q02 (spray vs single-target), 4.2-q03, 5.4-q02 and 5.6-q03. A's items are tighter and more stimulus-driven, which fits the warm-up goal better. Its best items are 4.4-q02 (memory budget), 4.3-q04 (first-match firewall), 5.4-q04 (stale public key), 5.1-q04 (stored vs reflected XSS) and 5.6-q03. A's explanations are thinner.

Originality: both use only `study` registry names. Neither has a dupes hit. A's single avoid collision is semantically close to the sample. B's two are tag clashes, but B 5.1-q03 mirrors a framework example.

## 6. Scores (0–10 each, weight in brackets)

| Criterion | A | B |
|---|---|---|
| Key correctness / single-best answer [20] | 9.5 | 8.5 (5.5-q03 has an arguable second key) |
| Technical accuracy [20] | 9.0 | 7.5 (XSS filter lesson; RSA size limit) |
| Option evidence [10] | 8.5 | 9.0 |
| Teaching / explanations [15] | 8.0 | 9.0 |
| LO / topic coverage and item mix [10] | 8.5 | 8.5 |
| Originality and avoid-list hygiene [10] | 8.0 | 7.5 |
| Gates as submitted [10] | 6.0 | 6.0 |
| Fitness as short drills [5] | 9.0 | 7.5 |
| **Weighted total /100** | **84.5** | **80.3** |

## 7. Winner and ports

**Winner: A (f62c30b), 84.5 vs 80.3.** The margin is narrow. A has no substantive accuracy defects and is better shaped as short drills. B teaches more per item but carries two real accuracy issues and one more gate collision.

Required before merging A:
1. Apply the §3 fix to `unit-5/topic-5.2/items/q04.yaml` (a predict/consequence rewrite, key stays A).
2. Run `uv run apcy study drills` and commit the 20 generated sheets. Then run `make check`.

Ports from B into A (each keeps every topic's recognition/application/reasoning mix and its key spread; recheck spread after each):
1. **B 5.4-q02** (average guesses, 2^(n−1)), as a 5.4.B application item. It replaces A 5.4-q04 only if A's 5.4-q03 stays the reasoning item. Otherwise, add its distractor logic ("halve the bits" / "whole keyspace") to A 5.4-q03's explanation. This adds the search-effort computation that A lacks.
2. **B 5.1-q02** (`../` path climb to `/srv/etc/passwd`). It is a stronger 5.1.B application than A's recognition-plus-reasoning pair. If it is ported, take out A 5.1-q01 and re-mark A 5.1-q02 or the port as the recognition item. Alternatively, keep it for a later unit-5 refresh.
3. **B's explanation pattern**: a second paragraph that dismisses each distractor by its misconception tag. Bring this to A's ≈46-word explanations, starting with 4.1-q03, 4.3-q02, 5.2-q02 and 5.5-q01.
4. Optional: **B 4.2-q02** (digest length → SHA-1, `hashes.algorithm-of-digest`, re-shaped to `apply-rule`) as a seventh script-verified item, replacing A 4.2-q01 if 4.2.A stays covered by it.

Do not port B 5.5-q03 or B 5.4-q04 without the §4 corrections.

Tooling note for the maintainers: add `check_plans` (the avoid and plan-fingerprint check) to `tests/test_topic_drills.py`, so pytest alone also fails on avoid collisions.

## Files
- Blind answers: `blind-answers-63.md` (sha256 above, `blind-answers-63.sha256`)
- Blinded exports: `blindA.md`, `blindB.md`; export script `tools/blind.py`
- Test trees: `treeA/`, `treeB/` (as submitted), `fixA/`, `fixB/` (§3 fixes applied, sheets generated); logs `makecheckA.log`, `makecheckB.log`
All of these are under `/tmp/claude-1000/-home-june-ap-cy/f194d39e-305a-4631-90f1-ca2cd66b364a/scratchpad/`.

# Framework wall certification: reviewer O, round 4 (targeted recheck)

**Gate:** #19 (A1.7) · **Room:** ROOM-DIRTY-AUDIT · **Reviewer:** O
**This is an addendum to:** `wall/framework-O-r3.md` (round 3, reviewed `6d61e962e6e2e1197a51a124b8bc493ca9edb24d`).
**Commit reviewed:** `7111730bc642276c7557a30bcdf4c52b84c4519a`, the head of PR #135.
**Scope:** only `git diff 6d61e96..7111730 -- specs`. That covers B-1 (the "working labels" notes in units 1, 4 and 5) and N-2 (the LO 1.2.B task verb). N-1 already passed and is not re-opened.
**Reference:** the CED PDF and the scratchpad `ceb.txt` extract. I read no other reports. I quote no reference text here.

## Verdict

**CERTIFY.** B-1 is closed, and so is N-2. Nothing new is found.

## Changed files (6d61e96 → 7111730, specs/ only)

| File | Lines changed | Blob before → after |
|---|---|---|
| specs/framework/unit-1.yaml | 2 (LO 1.2.B paraphrase; unit "1" open_points note) | 3c47c82a678e → 45b2d076de37 |
| specs/framework/unit-4.yaml | 1 (unit "4" open_points note) | a2193250fbfe → 6d97d4b90eb5 |
| specs/framework/unit-5.yaml | 1 (unit "5" open_points note) | c92c3b60d1ee → 82ad59909e0a |

No other file under `specs/` changed. The other commits in the range touch only the `docs/`, `tests/` and `tools/` paths, which are out of scope.

## Measurements

- **Example labels left in the three changed notes.** Each count is the number of occurrences in the whole-file normalized reference text.
  - `network name`: 0. The framework term is SSID.
  - `device risk`: 0.
  - `5–10 stored hashes`: 0 as a label. The figure 5–10 is in the framework's password-history fact. The label wording "stored hashes" is ours (0 occurrences).
  - `capitalized SQL keywords`: 0. Neither "capitalized" nor "keyword" occurs in the reference.
  - `real-time detection`: 0 as a compound. "real time" occurs 3 times, and none of those occurrences sits next to detection wording.
- **Labels removed (the round-3 B-1 items).** `unknown device`, `personally significant date`, `behavior-based IoC` and `numeric method` are no longer listed in any note as our own labels.
- **The five unit notes together.** The unit-2 and unit-3 notes are unchanged since round 3. Their examples are power disruption, unlikely exploitation, control selection, firewall bypass, port-application mismatch and alert volume, and each has 0 occurrences. **No example in any of the five notes matches the framework's wording.**
- **Every remaining example is a real `terms` entry in its unit.** The locations are unit-1 L186; unit-4 L172 and L430; unit-5 L742 and L802.
- **LO 1.2.B.** The task verb is now "Explain", which matches the source LO's verb (2 of 2 occurrences of the LO code). The longest shared run with the reference is 3 of 14 tokens. The scope still covers 1.2.B.1–2.
- **Longest shared run in each new note:** 2 tokens (units 1, 4 and 5).
- **No run of 8 or more** words appears in any changed line, and no sample-question text appears.
- **`apcy framework check`** on a `git archive` of `7111730`, run with the project venv: **ok** (5/24/79/335/16).

## Disposition

| Item | Round 3 | Round 4 |
|---|---|---|
| B-1 (working-labels notes: units 1, 4, 5) | blocking | **closed**: the misidentified framework terms are removed and every remaining example has 0 reference occurrences |
| N-2 (1.2.B verb) | non-blocking | **closed**: the verb is "Explain", matching the source |
| N-1 (short-entry order-following) | non-blocking, passed | carried forward; not re-opened |
| 4.4.A fitness (conditional on B-1) | conditional | **PASS**: the framework's IoC category name is no longer barred |

One non-blocking observation, with no action needed: the new notes in units 1, 4 and 5 use softer wording than the unit-2 and unit-3 notes ("describe in context or use the corresponding framework terminology"). The guidance in all five notes is accurate and consistent.

## Per-file verdict at 7111730

| File | Blob (12) | Changed in 6d61e96..7111730 | Verdict |
|---|---|---|---|
| specs/framework/README.md | e003bd32f3fd | no | certify (carried forward from r3) |
| specs/framework/skills.yaml | a5b47f5b1f40 | no | certify (carried forward from r3) |
| specs/framework/unit-1.yaml | 45b2d076de37 | yes | **certify** (B-1 and N-2 closed) |
| specs/framework/unit-2.yaml | d979fac94758 | no | certify (carried forward from r3) |
| specs/framework/unit-3.yaml | c33db31e3c9d | no | certify (carried forward from r3) |
| specs/framework/unit-4.yaml | 6d97d4b90eb5 | yes | **certify** (B-1 closed) |
| specs/framework/unit-5.yaml | 82ad59909e0a | yes | **certify** (B-1 closed) |
| specs/exam-format.md | 6b8ce596b907 | no | certify (carried forward from r3) |
| specs/calibration.yaml | eb0b5b957bb9 | no | certify (carried forward from r3) |
| specs/scope-boundaries.md | 554a978fa8ce | no | certify (carried forward from r3) |

The orchestrator still needs to confirm that `main` matches these blobs after the merge.

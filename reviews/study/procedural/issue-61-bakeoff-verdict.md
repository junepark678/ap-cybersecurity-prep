# Bakeoff verdict for #61 (A6.8 generated hands-on drill sets)

- **Candidate A:** `df11436` "Generate and verify seeded procedural study worksheets (#61)"
- **Candidate B:** `e13f858` "Generate seeded procedural drill sets with helper-verified answers (#61)"
- **Base for both:** `a598bd3`. **Integration target:** `d7b7428` (#62/#63 topic drills plus the new `study/reference/` sheets).
- **Room:** ROOM-CLEAN. Sources read: issue #61, the repo framework (`specs/framework/unit-4.yaml` and `unit-5.yaml`), `study/guides/unit-5.md`, `study/reference/*` at `d7b7428`, the tools and both candidates. I read no audits, reviews, UI specs or external references.
- **Method:** I took `git archive` snapshots into a scratch directory. There was no checkout, no GitHub edit and no agent. I built the merges with `git merge-tree` and archived them the same way.

## Winner: **B (`e13f858`)**, by a narrow margin and only after the required ports below

Both candidates print correct answer keys, and I could not break either one. B is the better base for students. Its worksheets use the same notation as the repo's own unit 5 guide and the `d7b7428` reference sheets. It has more problem shapes, a benign request as a negative control, and multiple-choice distractors built from real mistakes. B's defects are tuning and dedupe problems that can be fixed in place. A's weaknesses are in its design: placeholder listings, abstract request tokens, invented password marks, and a rule-swap answer that is always the two matching rows. Fixing A would mean redesigning four kinds.

| Dimension (weight) | A | B |
| --- | --- | --- |
| Printed keys vs independent calculation (20) | 10 | 10 |
| Degenerate, ambiguous and repeated problems (15) | 8 | 6 |
| Determinism and test rigor (15) | 8 | 9 |
| Registry, namespace and safety (10) | 9 | 8 |
| Teaching quality and scope fidelity (20) | 5 | 8.5 |
| Integration with `d7b7428` (10) | 7.5 | 6.5 |
| Answers sourced from A0.5 helpers (5) | 8 | 5 |
| Docs (5) | 8 | 7.5 |
| **Weighted total /100** | **78.5** | **80.3** |

## How I checked

1. **Independent solvers.** I wrote solvers in `verify/common.py`, `check_a.py` and `check_b.py` that import nothing from either candidate or from `apcy`. They implement octal↔rwx conversion, `chmod` (absolute and symbolic, with `+ - =`, multiple clauses and an empty `=`), the owner→group→other class rule, first-match firewall evaluation (`ALL`/`any`, port ranges, CIDR, address ranges), window counting, the pattern rules worded on each worksheet, request indicators, confidentiality keys and 2^n arithmetic.
2. **Committed sets.** I parsed every printed worksheet and solved it **before** reading the answer page, then compared. For B I also counted how many options are correct, which must be exactly one.
3. **Fresh seeds.** I ran 50 fresh seeds per kind (5000–5049) from each candidate's own API through the same solvers.
4. **Ambiguity, degeneracy and repeats.** I measured these with my own rules: equal digits, no-op `chmod`, identical triplets, one-sided tables, irrelevant windows, ties, two indicators, semantic repeats within a sheet, and shortcut patterns.
5. **Negative controls.** I tampered with a committed key, added a stray file, and appended `8.8.8.8` and `db.example.com` to a worksheet. I also tried CLI edge cases (seed 0, negative seed, `--count 0`, unknown kind, `--count 500`) and output across processes under `PYTHONHASHSEED=1` and `2`.
6. **Suites and gates.** I ran full pytest, ruff, `registry check`, `lint safety`, `lint style`, `guard`, `study lint` and `python -m apcy.gates` on each candidate and on each candidate merged onto `d7b7428`.

## Results common to both

| Check | A | B |
| --- | --- | --- |
| Committed problems solved independently | 1200/1200 match | 1200/1200 match, exactly one correct option each |
| Fresh problems (50 seeds × 12 × 10 kinds) | 6000/6000 match | 6000/6000 match, exactly one correct option each |
| Key-letter balance (committed) | n/a (free response) | A 296, B 330, C 303, D 271 |
| Own drill tests | 67 pass | 85 pass (2 subprocess tests need `PYTHONPATH=tools`; see port 15) |
| Full suite on candidate | 2234 pass, 19 skip | 2252 pass, 19 skip |
| ruff, registry, safety, style, guard, study lint | pass | pass |
| Collection check | `drills generate --check`: 100 pairs verified | `drills build --check`: 100 pairs verified |
| Same output across processes and hash seeds | yes (I tested it; no test in A) | yes (tested in B) |
| Tampered key / stray file | caught / caught | caught / caught |
| `8.8.8.8` and `db.example.com` in a worksheet | `lint safety` and `registry check` fail, as they should | same |
| `--seed -5` | rejected, exit 1 | **accepted** (writes `seed--5`) |
| `--count 0` | clean error, exit 1 | **traceback** (unhandled `ValueError`) |
| `--count 500` (keyspace, keys, octal) | ok | ok |
| Merge onto `d7b7428` | conflicts: `docs/contracts.md`, `study/drills/README.md`, **`tools/apcy/content_lint.py`** (one-line `content_files(root, errors)` change, trivial) | conflicts: `docs/contracts.md`, `study/drills/README.md` (docs only) |
| Full suite on the resolved merge | **2354 pass** | **2371 pass, 1 FAIL** (`test_a_wider_reserved_pool_stays_inside_its_namespace`) |
| `python -m apcy.gates` on the merge | exit 0 | exit 0 |

On the B merge failure: `d7b7428` reserves `172.25.0.0/16` (and Nico Bell, `study-02` and others) for `study`. B's negative control expects that block to be unregistered, so the assertion can no longer fail as intended.

## Evidence per kind

### A (`df11436`)

| Kind | Independent result | Degeneracy and quality findings |
| --- | --- | --- |
| `numeric-to-string` | 120/120, 600/600 | No equal-digit modes. Collection is disjoint across sheets, so seed numbers skip (01,02,03,05,06,08,11,13,26,55). Uniform modes include unrealistic ones (`207` → `-w----rwx`). |
| `string-to-numeric` | 120/120, 600/600 | Same as above. |
| `chmod` | 120/120, 600/600 | 0 no-ops. **No real listing**: the prompt is one line, `-r--r----x  FILE     chmod u+rw FILE`. **Absolute octal is 54/120 (45%)** committed and 241/600 fresh, so the listing is irrelevant and the problem collapses into octal→string. No `=` and no multiple clauses. |
| `file-access` | 120/120, 600/600 | All three triplets differ in every problem. Owner 37, group 37, other 46. In 10 problems the owner is also in the group, which teaches precedence well. Numeric UIDs and GIDs only. |
| `packet-trace` | 120/120, 600/600 | Always exactly 2 matching rows with opposing actions, and never decided by row 1, which is good. Notation differs from `d7b7428` `firewall-tables.md`: lowercase, `any` direction, fixed-width text instead of a table. |
| `rule-swap` | Unique among neighbour swaps 120/120 | **The answer is always the two matching rows (120/120 committed, 600/600 fresh).** The student only has to find the matches, so the swap reasoning is never exercised. Only adjacent swaps are allowed. |
| `login-window` | 120/120, 600/600 | Counts every source (fits the scope). Spraying 64, stuffing 56. Always exactly 2 sources, with the first and last rows just outside the window. **The pattern is read from labels:** `mark` equality plus `common/leaked/preset`. This contradicts `d7b7428` `log-indicators.md`, which says a log cannot show whether attempts used the same password. Online guessing (EK 4.4.D.1) is missing. |
| `request-class` | 120/120, 600/600 | Exactly one indicator per problem (SQL 32, XSS 37, traversal 21, overflow 30). **No benign control.** Tokens such as `[QUOTE]`, `[DB-WORD]` and `[SCRIPT-TAG]` map one-to-one to answers, so the student never sees a quote, a keyword or `../`. This is inconsistent with the repo's own `unit-5.md` notation, `value=[…]` and `/../[omitted]`. |
| `key-exchange` | 120/120, 600/600 | Two lines, at least one using public keys, and the student names both keys per line. Solid drill. |
| `keyspace` | 120/120, 600/600 | **Ratio is the only shape.** No count, average guesses (EK 5.4.B, 2^(n-1)) or bits-to-add problems. |

### B (`e13f858`)

| Kind | Independent result | Degeneracy and quality findings |
| --- | --- | --- |
| `perm-string-to-octal` | 120/120 exactly one correct | **Semantic repeats within a sheet** (same bits, different file name or size): 9 committed; fresh 56, in 35/50 sheets. Distractors come from real mistakes (class reversal, r/x weight swap). |
| `perm-octal-to-string` | 120/120 | **Repeats:** 14 committed. For example, set-01 problems 5 and 9 are both `732`. Fresh: 51, in 32/50 sheets. |
| `chmod-apply` | 120/120 | Real `ls -l` listing and command. `=` appears in 29 and two clauses in 46. **11/46 two-clause commands contain a clause that a later clause fully overwrites** (e.g. `o-wx,o=r`, `o=rx,uo=w`). Fresh: 55/235. |
| `file-access` | 120/120 | Two shapes: rights for a class (88) and which classes hold a right (32). Fresh: 22 semantic repeats. |
| `firewall-trace` | 120/120 | 4–6 rows, numbering in 1s or 10s, CIDR and address ranges, matching `d7b7428` `firewall-tables.md`. **Row 1 decides 75/120 (62.5%)** committed and 333/600 fresh. 26/120 tables contain two rows with identical match fields. |
| `rule-swap` | 120/120, exactly one flipping option | Swaps need not be adjacent. Distractors move the deciding or a matching rule. Flipping pairs per table range from 1 to 6, so uniqueness holds among the printed options only, which is acceptable for multiple choice. |
| `failed-logins` | 120/120 | Guessing 54, spraying 33, stuffing 33. **All four options name the same source in 97/120 (81%)** committed and 468/600 fresh. Only the top source's count is asked, so the "per source" counting is only partly drilled. Stuffing covers preset (default) credentials only, not stolen ones. |
| `request-class` | 120/120 | Benign control `No attack indicator` in 22. The tokens `'`, `"`, `OR`, `1=1`, `--`, `<script>` and `/../[omitted]` match the repo's `unit-5.md` and `log-indicators.md`. Sizes have a gap between normal (<2000) and oversized (≥8000) bytes, and draws in the gap are rejected. |
| `key-step` | 120/120 | **Symmetric problems (25/120) are always "shared"**, which B's own "every step uses the same key" rule rejects only for asymmetric exchanges. |
| `keyspace` | 120/120 | Ratio 50, count 31, average 20, extra-bits 19. 5 semantic repeats within sheets and 20 across sheets. The `m/n` distractor prints as `1.09091`, which is noisy. |

## Concrete corrections

### B (required before merge, in priority order)

1. **Dedupe on meaning, not on rendered text.** `core.next_problem` keys `seen` on `stem + stimulus`, so the same mode with another file name gets through. Add a `fingerprint(spec)` to each kind, such as `bits`; `(bits, shape, subject)`; `(start, clauses)`; or `(shape, n, m)`. The docs sentence "A worksheet also never repeats a problem" is false until this is fixed.
2. **`firewall-trace`:** reject draws where row 1 decides, as A's `verdict.rule.number > 1` does, or cap that share well below a quarter. Also reject or limit tables with duplicate match fields; A uses `fw.shadowed_rules`.
3. **`chmod-apply`:** in `check`, reject any multi-clause command where dropping one clause gives the same final mode.
4. **`key-step`:** apply the same-key rejection to symmetric exchanges, or drop symmetric-only problems. Mixed exchanges are an option.
5. **`failed-logins`:** make "per source" real. Either ask for every source's count (port A's answer form) or require distractors that name other sources at least half the time.
6. **Post-merge test failure:** in `test_a_wider_reserved_pool_stays_inside_its_namespace`, use a block and names no namespace reserves at `d7b7428`, or build the "unreserved" registry by deleting them, rather than relying on `172.25.0.0/16` being free.
7. **CLI:** reject negative seeds, and turn `count < 1` into a clean `apcy drills: …` error with exit 1, not a traceback.
8. **Docs:** `docs/study/drills.md` claims `apcy lint style` reads `study/drills/`, but `style()` does not. Either wire it in or reword. Also fix the "never repeats" claim (correction 1).

### A (for the record, if A were chosen instead)

- `chmod`: print a real listing, keep absolute modes to a minority, and add `=` and multiple clauses.
- `request-class`: use the repo's inert notation from `unit-5.md` and `log-indicators.md`, and add a benign control.
- `login-window`: drop `mark` and the review labels. Classify from observable evidence as in EK 4.4.D.1, .3 and .4, and add online guessing.
- `rule-swap`: break the "answer = matching rows" shortcut by allowing non-adjacent options or three or more matches.
- `keyspace`: add the count, average and bits-to-add shapes.
- Restyle tables to match `firewall-tables.md`.
- Add a test for output across processes, and unit tests for `verify/helpers/indicators.py`.
- Resolve the `content_lint.py` conflict with `d7b7428`.

## Required ports from A into B

9. **Move the classifiers into `tools/apcy/verify/helpers/indicators.py`** (port A's module) with dedicated unit tests. B's `drills/requests.indicators` and `drills/signin.classify` then call the helper. This satisfies "Answers come from the A0.5 helpers", which B's docs openly concede it does not.
10. **Independent re-derivation test.** Port A's `tests/test_drill_answers.py` approach: parse the *rendered Markdown*, enumerate legal answers with test-local logic, and assert exactly one, for 200 seeds per kind. B's property test currently trusts the production `judge`.
11. **Disjoint committed collection.** Port A's `collection()` idea of no repeated problem across the ten committed sheets of a kind, or at least no semantic repeat within a sheet (correction 1). The committed sets have 20 repeated keyspace problems and 12 repeated octal→string problems across sheets.
12. **Narrow the scan path.** Change `study.DRILL_PATHS = (Path("study/drills"),)` to `study/drills/generated`, as A does. After `d7b7428`, `study/drills/unit-N/topic-N.M/worksheet.md` and `answers.md` (HTML blocks, already gated as YAML) would otherwise be rescanned as Markdown guides.
13. **Stage through the real gates.** Consider A's pattern of writing to a temp dir and running `check_registry` and `safety` on it in addition to B's in-memory `gate_errors`, so the CLI and the gates cannot drift. Keep B's `inert_errors`.
14. **Resolve the docs conflicts with `d7b7428`.** In `docs/contracts.md`, keep the topic-drill YAML sentence and add the generated-Markdown sentence. In `study/drills/README.md`, keep the "Topic worksheets" section and append B's generated-sets paragraph. The closing line of `d7b7428` ("The separate `apcy drills generate` command owns `study/drills/generated/`") should mention `apcy drills build --check` as well.
15. **Test environment.** `test_output_is_identical_across_processes_and_hash_seeds` and `test_generate_command_writes_…` launch `python -m apcy.cli` without `PYTHONPATH=tools`. Under an editable install that points at another tree, they import the wrong code: they failed here until I set it. Pass `env={..., "PYTHONPATH": str(REPO / "tools")}`.
16. *(Recommended)* Add `apcy drills build --check` to `registry/gates.txt` so `make check` names it directly instead of relying on a pytest case. Neither candidate does this.

## Bottom line

Take **B**. Apply corrections 1–8 and ports 9–15 (16 is optional), then rerun the full suite and `apcy.gates` on `d7b7428` and the 200-seed property test. Both candidates are mechanically correct: 7,200 problems each, solved independently with zero mismatches. B is the better teaching artifact and fits the repo's established notation. A's strengths are stricter rejection, cross-sheet disjointness, independent re-derivation, the helper placement and a narrow scan path. Those are exactly the ports listed above.

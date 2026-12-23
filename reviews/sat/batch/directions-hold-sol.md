# #517 renewed SAT bank review

**Decision — HOLD for the five-form bank.** The source, frozen slots, keys, routes, timing evidence and supplied print inventories passed the checks below. Reopen detector closure `sat-d-23044` and correct revision provenance before recording renewed bank acceptance. No renewed bank approval or checks.yaml attribution is authorized. This keyed review carries zero independent solve credit. Sol editorial and screen decisions are reserved for Astra. Integrated comparison remains under #414.

## Reviewed snapshot

- Staged tree `27de7ce3388da59f660fd26c730e1a86c26ce5ac`; SAT items match `707fb06a`.
- SAT manifest SHA-256 `4dc490d65462e8551fd9e1cc118de03c7225534b3276e2837c822ba877503ee0`.
- Screen SHA-256 `559e5e6b66f2bcfaf7474583384fd42fc611f8c14962f73c093d6049325779cb`.

## Blocking findings

1. **Opus closure `sat-d-23044` leaves the specific worked cue from `sat-d-23043` in place.** The alternate solution to SAT-5 upper Math q15 explicitly starts with the same total `x+y=8`, doubles it to `2(x+y)=16`, and subtracts 16 from a weighted equation to leave one variable term. SAT-3 lower Math q06 uses that exact baseline and subtraction to isolate `y`, and the remaining arithmetic is `22−16`. The closure correctly observes that the source omits the final target answer. It misses that the source gives the target's exact intermediate and the move that solves it. The shared intermediate and use together make this stronger than an overlap in the generic elimination technique. Reopen the closure and address the cue at the bank level.
2. **Revision provenance understates substantive changes.** SAT-2 lower Reading and Writing q23 replaces the canal-map outcome with recall of construction chronology and rewrites all four options and the keyed explanation. The new provenance sentence credits only shared directions. SAT-5 opening Reading and Writing q22 replaces the noise survey and response coding with a limestone drying trial, replaces every option, and rewrites support and explanations. Its new statement credits the shared direction and refers generally to earlier authorship and edits. SAT-4 upper Reading and Writing q03 also expands the passage and rewrites the response task and all choices, while its new credit names shared directions and a parallelism edit in C. Record the substantive revision and responsible editor where supported by the edit history. Original-author identifiers match the baseline.

## Detector review

All 34 live non-Sol closures were checked against both current keyed items, the matching detector row and earlier flags for the pair. They cover 25 unordered pairs and 41 unique items. The screen retains all 34 baseline rounds. The supplied current detector covers 269,745 unordered pairs, with 10,324 current matches and one unsuperseded closed row per match. Counts are 6 Terra, 28 Opus and 10,290 Sol. The Sol count is a coverage result.

| Closures | Finding on the earlier flags |
|---|---|
| Terra 29641, 37475 | Shared restrictive-clause rule rejects commas before “that.” The seating plan still requires checking the comma between the embedded subject and verb. |
| Terra 31367 | Both use comma plus “and.” The target has its own clause subjects and distinct fused and dependent-clause distractors. |
| Terra 32069, 32115 | The generic modifier rule applies. The archive target also tests a fragment and comma splice, and the permit-file target separately tests relative-clause attachment against the index facts. |
| Terra 33485 | The earlier planting and past-perfect description does not fit the current target. It tests the gerund parallel to “checking,” while the ice item tests past perfect. |
| Opus 3432, 3450, 3455 | Both contain a 3-by-4 rectangle, implicit as a missing corner in one. The simple rectangle already supplies its dimensions. Its area does not identify the missing region or the complete L-shaped area without reading the target. |
| Opus 3437, 3457 | The shifted parabolas have the same intercept separation. The target actually shows both crossings, and the first solution provides no basis for assuming the shift from its own equation alone. |
| Opus 3439, 3445 | The chord's 6–8–10 triple is proportional to the outer triangle, while the target requires the inner-angle sine. The exponential graph already displays the intercept shared with the falling line. |
| Opus 3452, 3453 | Same threshold and opposite strictness are a close pair. The shared 7 and 8 are plausible guesses, but the two displayed inequalities independently determine the bound and inclusion. The earlier explanation offers no evidence that the bound applies to the other inequality. |
| Opus 3459, 3463, 3464, 3465, 3466 | The common 15, solution point, coefficient 4 and left root occur in different expressions or systems. The target equations supply the link only after substitution or algebra. In 3459 the first expression also has an extra constant product. |
| Opus 3482, 3483, 3484, 3485, 3488 | Earlier coinciding triangles or ratios were the issue. The live candidates use the revised 20–99–101 triangle, 65–72–97 triangle, hypotenuse 20 with ratio 4/5, or legs 5 and 7. The old worked values no longer match the flagged counterpart. |
| Opus 3448, 3494, 3496, 3498, 3500, 3502, 3504, 3506 | These share rules about assignment, self-selection, handling or the scope of a causal inference. Those rules can narrow choices. The rates, recruitment, chance comparison and handling confound are supplied by the individual items. In the folder item two choices use random assignment and handling distinguishes them. |
| Opus 23044 | Reopen for the exact worked baseline and operation described above. |

## Reproduction and limits

- Used `git diff --cached --quiet <tree>`, `git diff --quiet`, scoped `git diff` and `git show` against `537e86a3` and `707fb06a`, and `sha256sum` on the two review inputs. Compared source hashes, original author identifiers, frozen blueprint bytes, slot bodies and slot hashes for all 735 items. All 288 modified item files are Reading and Writing. Each retains its answer key and slot. All 330 Math machine records completed.
- Used `.venv/bin/python` with `PYTHONPATH=tools:tests`, bytecode disabled and a private scratch TMPDIR. The bank check used `load_form_items`, `check_form`, `slot_hash`, `passage_length`, `read_proof`, `check_artifacts`, `load_compiled_package`, `package_from_plan`, `SolveModule.load` and `_verified_table`. The existing compiled payloads match their existing source plans in memory. All five package identities and all 528 stable proof entries verify, including 220 PDF files and all 10 render-check manifests. No output package or print build was run.
- Verified 30 modules and all 20 routes. Each route has 98 presented, 90 scored, eight pretests and 134 minutes. Lower and upper Reading and Writing lengths are 10,404/11,373, 10,610/11,600, 10,168/10,991, 10,846/11,677 and 11,812/12,319 normalized characters. The upper modules are within 10% of their lower partners. The route-panel checks for forms 2–5 and a recomputation using SAT-1's table and 71 current panel rows confirm ordering and a gap of at least 0.5 for presented and scored groups in both sections.
- Verified the 54 current answer-table seals present for 27 modules, representing 1,338 item timings. Both current returns agree with all 405 Reading and Writing keys. SAT-1's three unchanged Math modules use 132 historical timing cells. Their module hashes and reported times match the baseline, and raw SAT-1 Math seals were unavailable in the supplied timed directories. No checked time exceeds 150% of its slot budget. Model-session timing cannot establish human pacing.
- Used the supplied `scan7.json` and a Python join on rule, ordered items and ordered hashes, with supersession links and the repository's `check_screen` validator. The join covers all current matches. The keyed review covers all Terra and Opus current closures, including earlier flags. The detector was not rerun.
- Used `pdfinfo` and `pdftotext -layout` to spot-check the opening Reading and Writing booklet for each form in both paper sizes and to extract the three final revised items in SAT-2 and SAT-4 from the student and review PDFs in both sizes. This was hash, text and metadata sampling. It gives no independent page-by-page visual inspection or physical print certification.
- Offline read-only checkout and artifact review. Scratch contained the local review scripts and copies used to verify seals. No full test run, container, network, PR, independent re-sit, or edits to the checkout or supplied packages.

Signed by GPT-6.2 Sol, independent keyed bank reviewer, 2026-12-24.

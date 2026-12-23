# Independent Astra decision on #517

ROOM-CLEAN offline keyed review, 2026-12-24. This decision applies to tree `27de7ce3388da59f660fd26c730e1a86c26ce5ac`, SAT sources at `707fb06a` and manifest SHA-256 `4dc490d65462e8551fd9e1cc118de03c7225534b3276e2837c822ba877503ee0`. The provisional reviewer fields supplied no approval. The checkout moved during review. I used the pinned comparison and manifest for this decision and grant no approval to later changes.

## Decisions

| Form | Decision | Astra attribution for revision 1 dated 2026-12-24 |
|---|---|---|
| SAT-1 | ACCEPT | Yes, for the 147 rows in `reviews/sat/sat-1/checks.yaml` citing `pilot.md`, checks SHA-256 `5aa27068e8b3df7c8dd2f3aeb25889a9ef65e74b9f948e69662e8d032e404b98` |
| SAT-2 | HOLD | No. Missing adjudication history and inaccurate fingerprints |
| SAT-3 | HOLD | No. Missing adjudication history and an inaccurate description of a restored direction |
| SAT-4 | HOLD | No. Missing adjudication history and a stale fingerprint |
| SAT-5 | HOLD | No. Missing adjudication history, subject fit and stale metadata |
| Five-form bank | HOLD | No aggregate authorization |

I authorize attribution to `gpt-6.3-astra` (line `gpt-astra`) for SAT-1 only. The bank needs a corrected candidate and renewed checks. None of these decisions grants distribution approval.

## Evidence that needs correction

The version 2 protocol in `docs/drafting/review-model-lines.md` lines 24–34 and 74–90 requires the prior hash and original dissenting lines for a revising outcome. It carries exact-match adjudications forward. Compare `sat_drafts.refresh_ledger` with the staged ledgers. Every Reading and Writing adjudication in forms 2–5 is null. Today’s agreements alone pass the current validator. They cannot recover decisions cleared before validation.

1. Restore these seven records from `537e86a3`. Item hash, slot hash and author still match. Keep the fresh module returns. The locations below are lines in the pinned form's `drafts.yaml`.

| Form | Unchanged item and previous adjudication | Null field line |
|---|---|---|
| SAT-2 | r1-q07 A002, r2-lower-q10 A005 | 390, 2016 |
| SAT-3 | r2-upper-q12 A007 | 3588 |
| SAT-4 | r1-q07 A001, r1-q13 A002 | 390, 714 |
| SAT-5 | r1-q26 A001, r2-upper-q10 A006 | 1416, 3480 |

SAT-5 A001 carries Astra’s original photography dissent. The signed `timed5-photo.md` still exists. The missing structured link is material even though the revised answers agree.

2. Record Sol’s signed #517 revision outcomes in the version 2 ledgers. Two involve actual answer dissent. At SAT-2 line 3156, r2-upper-q04 supersedes `4b7a25ed993449cfb7b33d4fec8c958c58911308031d7859791c87549fa302d6` with dissent by `gpt-astra`. At SAT-3 line 282, r1-q05 supersedes `364d413b3d90d6db367fc53743739307eedec8b7a8ee486ae9513e138c5129c8` with dissent by both `gpt-astra` and `gpt-terra`. Both received revised alternatives, independent editorial passes and two fresh agreements. Neither dissent should be recoded as solver error. Use the signed reports for the other revision outcomes and an empty dissent list where appropriate. Keep intermediate decisions in the history.

| Form | Distinct items with a signed revise decision in the new timed reports |
|---|---|
| SAT-2 | r2-upper q04, q08, q24 |
| SAT-3 | r1 q05, q06 and r2-upper q09, q13, q15 |
| SAT-4 | r2-lower q05 and r2-upper q03 |
| SAT-5 | r1 q22, q24, r2-lower q04 and r2-upper q09, q15 |

The pilot uses a separate unversioned protocol. Its four affected tasks have signed review, later passes and verified retests. Its schema excludes the version 2 adjudication field.

## Content and assignment findings

- SAT-2 r1-q02 changed the fingerprint concept to the gardener’s deliberate preparations but retained `separate-growth-from-tolerance` as the direction. R1-q24 labels a transition decision `conventions`. Align both with the actual tasks. Fingerprints inform screening even though the canonical item hash excludes them.
- SAT-3 r2-upper-q13 has the same parsed stem as at `537e86a3`. The intermediate prompt supplied a cue to A. Commit `9e6c4727` removed that cue and restored the seven-token direction. The signed review and later pass cover the short run. Describe it as restored after review instead of crediting it as a new direction. This is a provenance correction. The cue is gone.
- SAT-4 r1-q04 now compares a bridge symbol across two dated map editions. Its fingerprint still says `material-stratigraphy` and `layering-and-records`. Update the source and checks and repeat the detector comparison. The dated-map explanation supports the keyed chronology.
- SAT-5 r1-q21 replaced printmaking with an account of wavelength filtering and refraction in a lens. The humanities slot now presents only optics. Its fingerprint still says `guide-instruction`. R2-upper-q01 replaced painted-panel analysis with a count at an unspecified public venue, leaving no clear humanities context. Make both contexts fit the frozen subject. R1-q22 describes repeated weighing before a report but its fingerprint says `ongoing-coding-before-past-presentation`. Credit the revised scenarios explicitly. Repeat affected evidence at changed hashes.

The pinned batch screen also exceeds this tree’s strict YAML limit. A recursive count of the parsed mapping keys, values, lists and scalars gives 1,398,964 nodes. The pinned `sat_cli._check_reviews` uses `load_yaml` with a 1,000,000-node cap. My separate structural check used PyYAML’s C safe loader. Verify the normal strict review path on the replacement tree.

## Verification and sampling

- Compared the index and working copy to the specified tree at intake and checked the SAT source tree against `707fb06a`. Relative to `537e86a3`, the five forms changed 72, 53, 51, 58 and 54 Reading and Writing files. Of 288 files, 283 changed stems and 286 changed canonical item hashes. SAT-1 upper q09 changed distractor metadata and provenance. SAT-3 upper q13 restored its stem. All original author identities, keys, Math sources and slot assignments remained unchanged. All changed files credit #517. Some abbreviated statements rely on Git history for earlier copy edits.
- Compared the internal finding IDs to parsed sources. All 233 stems in the 10-or-more group changed, as did 40 of 41 in the 6–9 group and all six notes leads of at least six tokens. I reviewed the restored stem separately. No external comparison was performed.
- Checked all 735 source, slot, fingerprint and review bindings, 2,203 manifest review entries, freeze evidence, current checked rows, module timing, demand medians and route inventories. Verified 52 new editorial packets covering 461 events against their recorded revisions. All 65 new editorial findings are marked fixed. Earlier editorial and finding lists remain intact. The recorded primary lines are Astra and Terra. Sol reviewed all changed sources and all pilot items. I found no live Reading and Writing first-answer discrepancy in these packets.
- Verified the 58 new module versions across seven passes, with 116 signed returns. Reconstructed their packet bindings from committed source versions and checked flagged item, YAML, source and return hashes against the four Sol reports. All 33 flagged item versions are covered. All 810 live Reading and Writing answers agree. Verified the 24 current Math returns for forms 2–5. For the pilot’s unchanged Math modules, I matched the earlier rows, source, packet and return digests and machine checks. The six raw pilot Math tables were unavailable in this tree.
- Sampled keyed wording and explanations, including the pilot’s village, warehouse, songbook and cactus, the balcony and 34-meter example, the baker and mirror, the mural and nested quotation, and the index, tag question and degree clause. The current balcony distractor no longer restates the method. The baker’s alternatives remove the competing chronology reading. The index fits the available page. The mural distinguishes design, execution and dating. I found no current wrong key in the sample.
- All 20 paths contain 98 questions, 90 scored, eight pretests and 134 minutes. Domain totals agree. Every opening demand mean lies between its branches, including scored-only means. The smallest gap is 14/27 for SAT-2 Reading and Writing. The largest reading-length difference is 990/10,610 on SAT-2, under 10%. No live observation exceeds 150% of budget.
- Verified 528 stable entries, all 220 PDFs by hash, 1,770 successful render checks, source and compiled questions, scored keys and explanations, plan identities and both paper sizes’ print-plan bindings. Read both page inspection reports. I did not rerender or inspect every page. All 10,324 detector matches across 269,745 pairs have one matching closure at current hashes and scores. Screen judgment merits belong to separate reviewers.

## Commands and limits

Used `.venv/bin/python` with `PYTHONPATH=tools:tests`, bytecode disabled and private temporary storage. Read-only commands included `git diff --cached`, `git diff 537e86a3 27de7ce -- items/sat`, `git show`, `git cat-file --batch` and `sha256sum`. The following focused run passed all 21 tests.

```sh
.venv/bin/python -m pytest -q -p no:cacheprovider \
  tests/test_sat_drafts.py::test_the_committed_ledger_is_current \
  tests/test_sat_drafts.py::test_pilot_checks_join_current_items_and_measured_primary_returns \
  tests/test_sat_drafts.py::test_pilot_observed_branch_separation \
  tests/test_sat_drafts.py::test_pilot_proof_references_match_the_archived_inventory \
  tests/test_sat_multi_drafts.py tests/test_sat_route_checks.py
```

Scratch Python checks used `sat_items.check_form`, `sat_evidence.check_checks`, `sat_solves.compare` and `import_solves`, `sat_machine_sat1.ledger`, the three `sat_acceptance_tables` generators for forms 2–5, `sat_bank_study.build_map`, `sat_bank_manifest.read_proof` and `check_artifacts`, `versioned.load_compiled_package`, `dupes.sat_screen.screen` and `sat_evidence.check_screen`. No full suite, builds, network or containers. No fresh solve, timing, rating or editorial first-pass credit. File bindings cannot prove session isolation or external originality. Same-provider errors are possible. Model timings do not establish human pacing. The independent integrated comparison remains #414.

Signed 2026-12-24 · OpenAI GPT-6.3 Astra · `gpt-6.3-astra`

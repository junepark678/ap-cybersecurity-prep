# BC-1 validator recheck

**Decision.** Hold for one failing completion-gate regression test. Both original Sol concerns are resolved.

**Evidence.** Reviewed all seven changed files from a70746bf to db9df1c2e11d62c914886d3588a264fbb68b84fb. The focused offline suite returned 281 passes and one failure. The repaired v3 fixture reaches the intended protocol rejection. Valid completion accepted all 65 rows. An independent completion probe rejected a one-second change to a written-response solve with its original seal. The tests confirmed rejection when each required evidence file was altered or absent.

**Finding.** The validator now requires sibling evidence files for ordinary v4 ledger checks as well as completion. The existing completion-gate test in tests/test_bc_ledger.py:787 copies only checks.yaml, so its expected ordinary pass fails before it can verify that completion rejects a drafted slot. The fixture needs the evidence alongside the copied ledger to exercise that gate under the new behavior.

**Limits.** Offline validator and fixture review only. Item merits, keyed decisions, and grading merits were outside scope. The checkout remained clean.

Signed — Codex, independent validator reviewer

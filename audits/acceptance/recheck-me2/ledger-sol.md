# BC-1 protocol implementation review

Decision **Hold** for a red policy test and a completion-time evidence binding gap.

- The focused suite returned 203 passes and one failure. The BC-1 v3 rejection test leaves v4-only prior decisions in its relabelled fixture. Schema validation rejects the fixture before the asserted protocol diagnostic, so the test fails and does not exercise the intended gate.
- Completion accepts a changed elapsed time copied into a written-response solve while the original whole-table seal remains attached. I reproduced this in memory by subtracting one second. Schema and completion both returned zero violations. The committed-fixture test compares the ledger with the sealed returns and Luna grades, but the completion path checks digest labels and ledger consistency without verifying the row data against that evidence.

The clean pinned checkout passed completion with independently generated current hashes for all 65 responses. I verified the pilot predecessor digest and preserved history against 81f5369f, both Euler superseded hashes and recorded dissent against 1ea62031, and both full table digests and the seal manifest against 1d981393. The pinned fixture has 130 solves and 46 written-response judgments. Focused tests covered pin and history mutations. Completion rejected missing, duplicate and non-blind returns, self-scoring and fresh dissent on a revised response. The two-return limit leaves no route to a solver-error decision requiring two eligible agreeing lines plus a dissenter.

Residual risk includes correlated errors across the single provider and the inability of seal and role checks to establish what each session saw. Exclusions include Sol-authored item merits, Sol decisions, keyed content, and the mathematical and grading merits of individual responses. The review was offline and left the checkout clean.

Signed — Sol, protocol code reviewer

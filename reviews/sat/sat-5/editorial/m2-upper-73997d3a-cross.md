# Cross review: 73997d3a form 5, m2-upper
Reviewer: Anthropic Claude Sonnet 5.6 (claude-sonnet-5-6, line claude-sonnet). Date: 2026-12-23. Offline nonauthor editorial screening (decision 0009); not timing or blind-solve evidence.

## Scope
sat-5-m2-upper-q05, q16, q17, q22.

## Cross-form findings
- q05 vs sat-5-m1-q17 and sat-5-m1-q06 (same form): equate-and-take-positive-root recurs; no number or answer carries over. Concern is distractor A only.
- q16 vs sat-2-m2-lower-q13 (tangency) and graph-intersection peers: tangency then shift is a distinct chain. Non-blocking: the calculator path uses level 9 without listing the minimum read (-16) that yields k=16.
- q17 vs sat-5-m2-lower-q17, sat-4-m1-q18, sat-2-m2-lower-q21: integer-counting skill recurs; inverse-parameter direction differs.
- q22 vs sat-1-m2-upper-q22, sat-2-m1-q21, sat-5-m2-lower-q22: parameter inference recurs; shifted exponential solution is not transferable.
- Non-blocking metadata: keyed "task" for q17 and q22 is truncated ("What is the least integer", "what is").

## Limitations
- peers.json has no keys or difficulty labels, so peer comparison rests on stems, options and figure descriptions; calibration is judgment.
- No UI attestation; calculator paths were assessed from their expressions only.
- Disclosure: one size-count command (`wc -c */student.json`) listed file names and byte sizes of other directories under the root. No content outside the three assigned directories was opened.

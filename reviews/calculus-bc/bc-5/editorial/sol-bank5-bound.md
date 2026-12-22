# #405 · BC-5 ROOM-CLEAN bound recheck

## bc-5-mcq-a-q23 — PASS

**Current item hash** `ab7ec785c6f1f2412723f1b757e1813de270eea8bab617bed99ff7fc0013aba3` at `d1c7c2d0633ba4a1e6b20b18bcb6bb1c662a432c`
**Previous item hash** `6f58088f49a2204d76071b4a7e6b7cb4bef693e33901d6941ecce5cbeb8dec3d` at `702ec21daccde6fcfb466e65507a15010a62c6b2`

**Disposition** `item-revised`. Proposed keyed editorial disposition under `bc-checks/3` with superseded solver dissent `[]`.

**Reviewer and scope.** GPT-6.2 Sol (`gpt-6.2-sol`, OpenAI), 2026-12-22. Offline keyed editorial recheck of A23 and hash verification of the other four reviewed items. I used the pinned source and ledgers, `sol-bank5-final.md`, `diff5`, `diff5b` and the earlier local Sol and Terra reviews.

**Bound and response criterion.** The two-sentence stem names the sine function, cubic polynomial, full interval and specified \(M=1\). It requests the uniform result of the degree-three Lagrange calculation and withholds the remainder formula. The rendered stem binding, task, worked solution, method summary and skeleton agree. The summary and skeleton now correctly describe \(1\) as a supplied upper bound on \(|f^{(4)}|\). Its attained maximum on this interval is \(\sin(3/4)\).

For \(0<x\le3/4\), Taylor's theorem gives \(R_3(x)=f^{(4)}(\xi)x^4/4!\) for some \(0<\xi<x\). At \(x=0\) the remainder is zero. As \(f^{(4)}=\sin\) and \(|\sin \xi|\le1\), the uniform result under the specified calculation is \((3/4)^4/4!=27/2048\). Exact choice D earns the MCQ point. The derivation is the route to a selected answer. The integral form independently yields the same specified upper bound by integrating \((x-t)^3/3!\) over \(0\le t\le x\).

- A gives \(1/6144\) by using \(x=1/4\).
- B gives \(27/10240\) by using \(5!\) with the fourth power.
- C gives \(9/2048\) by substituting \(M=1/3\).
- Each distractor note reproduces its option exactly. The four fractions are in strictly ascending order. A and C use conspicuously different inputs. B and C can bound the actual error under another argument, since \(P_4=P_3\) for sine and \((3/4)^5/5!\) is smaller than both. The specified degree and \(M\) make the keyed calculation unique.

**Slot and checks.** The frozen analytic Unit 10 `u10-lagrange` slot, skill group 3.B–3.D, is trigonometric, calculator-off, exact-number, hard, 170 seconds, with planned D. The work is short for that allowance because the polynomial and \(M\) are supplied. Deriving and applying the remainder relation fits the strand. The structural item check against the byte-identical blueprint and the pinned A23 machine check both passed at both commits.

**Previous dissent.** Terra's earlier ambiguity finding concerned multiple valid bounds, and the follow-up finding concerned a stem that omitted sine and supplied the bound formula. The current criterion fixes the degree and \(M\), names sine and leaves the formula to the solver. Preserve both historical findings on their own hashes. Sol preferred changing both degree and distance to break reuse of the evaluated factor \(1/384\). Terra regarded the common formula as ordinary recurrence and a distance change as optional. At distance \(3/4\), A23 has its own evaluated factor while the two unchanged written counterparts, BC-2 B04(b) and BC-4 B04(c), retain \(1/384\) and their respective derivative-bound work. Both previous-hash Astra and Terra solves selected D. Their sealed results stay pinned to the previous hash. The current ledger row has an empty solve list and null adjudication.

**Other four hashes.** Recomputed with the repository's canonical item hasher at both commits and matched to both ledgers, both diff files and the prior keyed report.

| Item | Hash at both commits |
| --- | --- |
| bc-5-mcq-a-q05 | `d3af55178d5dda3c2bf7c16d5cd2b6684a0ed6734fe9198b869d420d87e6e6b7` |
| bc-5-mcq-a-q09 | `5c674e7c4062382f53df2f52b6e6d820cf433d8b20953479d8cf154d11b6e0f2` |
| bc-5-mcq-b-q01 | `cc93067c779425da482104e0c50ee5aca1191bace398d9b02e321323392baf91` |
| bc-5-mcq-b-q07 | `3a62cc5ac71f8fa2150e135000da8626e982b4d6a9fa8ed02c84601970c7c21f` |

**Limits.** I authored the earlier keyed and collision notes and contributed to the BC-4 written counterpart. Terra previously reviewed A23 and scored the comparison forms. This source-level review supplies zero fresh blind solves, observed timings, scoring approvals, presentation checks or release clearance. The four carried rows received hash verification in this recheck.

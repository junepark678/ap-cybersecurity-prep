# SAT-5 upper module Q15 dissent adjudication

**Decision — Retain Q15 and key `7`. Revise the rationale’s independence claim and strengthen the checker.**

Item `sat-5-m2-upper-q15`, revision 1. Recorded item hash in `comparison.json` is `a23711ae50a945f8ca91d15231fc20776b95bf8a4e3ec5d9b10f14ee1ca4e337`. Raw item YAML SHA-256 is `ae962b1e2a12c61f4ee4f94ab6a236cddd0d92b9f362509549de81161a6ce1ba`. The source record and both seals identify module source digest `db3495378514ddbeff536281c8f6faf50bb164c3d68d92e0c56ee4c26d505c29`.

| Solver line | Version | Original Q15 answer | Verified answer seal SHA-256 |
| --- | --- | --- | --- |
| gpt-astra | gpt-6.3-astra | `7` | `167a88b365859b65e70a09a6600909e8601e5aafa0420158d78219959175067e` |
| gpt-terra | gpt-6.1-terra | `15` (dissent) | `d0a28cce9a14e1ddeb3d5f2991c4963c4594fd91e23c6d914d13e5ce9c3521f6` |

Each stored `answers.yaml` was hashed byte for byte. Both digests match the corresponding original `seal.json` and comparison record.

**Recomputation.** Using the given sum, subtract 16 from each original equation’s right-hand side by rewriting the left sides as `(a-2)x + 2(x+y)` and `(a-2)y + 2(x+y)`. This gives `(a-2)x=7` and `(a-2)y=1`. Since `a-2` is nonzero, `x=7y`. The given sum forces `y=1` and `x=7`, which in turn force `a=3`. The pair gives right-hand sides 23 and 17 and a unique product of 7.

**Dissent.** Terra correctly obtained `a=3`. Its proposed pair `(5,3)` has sum 8 and product 15, but its right-hand sides are 21 and 19. The disagreement comes from the coordinate solve. Both timed solvers rated the item medium against its planned hard band. The short solves and ratings warrant a calibration flag, with difficulty separate from the correctness ruling.

**Rationale and checker.** The rationale’s addition, subtraction, and substitution are correct. The final paragraph labeled “Independently” repeats the same elimination with the already derived value of `a`. Replace it with the substitution derivation above. In `tests/sat5_m2_upper_q11.py`, `q15()` requires the fixed inputs and declared task and bindings, computes `a` by addition, then inserts a literal 6 to compute the coordinates. It checks both original equations, their sum and difference, the product, and the three modeled errors, then passes a literal 7 to `entry_checks`. This is a fixed-instance consistency check. Derive `difference = (r1-r2)/(a-ay)` after confirming `ay == bx` and `a != ay`, then derive the coordinates and pass their computed product to `entry_checks`. The checker was inspected statically within the permitted file scope.

Keyed offline adjudication with possible prior editorial exposure. Zero solve credit.

Signed **gpt-6.2-sol**, **2026-12-24**.

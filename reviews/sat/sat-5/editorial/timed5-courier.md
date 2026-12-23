# SAT 5 module 2 lower — keyed adjudication

Pinned Git version `5de120c8a196bfb98a040ed65b4736a25ce5da89`. All three reviewed items are schema 1, revision 1. Comparison schema 1. Module source SHA-256 `59f709d40a5cddbf71cb8ab39d47cf9b13a0859c59a686de41c30909f650d2b4`. Comparison file SHA-256 `58ab6e880705694a794192a43e7d90f033ff19eda8b34cbe8167bb43eed1d4c8`.

## Solver seals

Both schema 1 seals match the comparison metadata, the declared module source, and the independently recomputed SHA-256 of the sealed answer bytes. Packet digests below are recorded from the seals.

- gpt-6.3-astra — answers `c8c661c33e14b529208bc314c89fc36e2c19dc5b9bae02570af5d446b6b8dcc0`, packet `24ae72a65f09df98718f5dd905de023581427079ef6138cfa4afca279cce83dd`
- gpt-6.1-terra — answers `05229c66d6c0c7eebb651466b4bb427401db30bfeab01686c63b38e019e40355`, packet `c2b8d3a81d310b87ff9eaf7fa0cfa7206ee744c98fb6f3d8489c461e5bde9d10`

## Item identity

The working files matched their pinned Git blobs byte for byte. The comparison item and slot hashes are recorded as supplied. Their derivation is unspecified in the permitted inputs.

| Item | Skill | Key | Comparison item hash | Comparison slot hash | Pinned YAML SHA-256 |
| --- | --- | --- | --- | --- | --- |
| Q11 | M-A-03 | D | `506f38749a8cb04180baf3c75dd3a29fee6da2aac949c9bed713d539c648104c` | `28b6e2e28be9c081d72f32e9cf0710d6c8f52772cc6378576344edcdbf89c305` | `a52e83152089b6e0bbb5f71ec69cfac8ee80814614e048c1dc586958ed7116c4` |
| Q13 | M-AM-01 | C | `61f8d4e1a59f97ba189d7cf9670a7a8409e0995b6c23ac116ceac5f116b345c3` | `002e2114641e9e46733c389e179cd5efe6b81dd600126adb9d038eebaeac00d3` | `eec68955b44a7c71722916fe8a311eee58ff07d3e968a3455b2d42bc0148b1e0` |
| Q16 | M-AM-02 | B | `d3e2465ae8a2ff1f23828c405bdfab24ef25027cd0256133eca4802971c6ff90` | `d379796c28d4b14ef20578d722123ffaf12728ac67606328af7fb785b05ff3e3` | `8e3b090d22c232757a50c158bfaf13952162c1e08073bb177b51d6ed583bb6b1` |

## Verdict

**Q11 — clarify the stem and retain D.** GPT-6.3 Astra flagged the implicit order count. With one order, the model is 12 + 4x + 15(y/3) = 102, giving D, 4x + 5y = 90. A charges the bundle rate for each express delivery, B swaps the delivery rates, and C omits the order fee. If deliveries span k orders, the right-hand side after subtracting fees is 102 − 12k. Specify that x and y count deliveries in a single order, including in the stem binding. This preserves M-A-03 and the intended two-variable linear model.

**Q13/Q16 — confirm task overlap and revise Q16 for distinct skill evidence.** GPT-6.3 Astra flagged Q16 against Q13. Q13 factors as (x − 5)(x − 12), with A = 5 as the smaller zero and C = 12 as the keyed greater zero. B = 8.5 is the vertex coordinate and D = 49 is the discriminant. Q16 factors as (x − 8)(x + 2), with D = 8 as the larger root and B = −2 as the keyed smaller root. A = −16 is the constant and C = 2 drops the sign. Both ask students to select one of two roots of a readily factorable monic quadratic, with both roots offered. The function-zero framing (M-AM-01) and equation framing (M-AM-02) lead to the same work. Q16's optional graphing path also yields the same roots. Retain Q13 and replace Q16's extreme-root task with a different nonlinear-equation task for M-AM-02. Revalidate the revised item and its key.

GPT-6.3 Astra raised both editorial flags. GPT-6.1 Terra raised neither. Both sealed solvers selected D, C, and B for Q11, Q13, and Q16, matching the pinned keys throughout. Answer dissent on these items was zero.

Signed **Sol**, keyed adjudicator. **Solve credit 0** due to possible prior editorial exposure.

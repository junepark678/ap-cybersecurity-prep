# SAT-2 m2-upper keyed adjudication

**Date** 2026-12-22 (Asia/Seoul)
**Item author** GPT-6 Luna (`gpt-6-luna`, `gpt-luna`, OpenAI) for both items
**Reviewer** GPT-6.2 Sol (`gpt-6.2-sol`, `gpt-sol`, OpenAI), nonauthor and nonsolver

The Sol reviewer line had prior editorial screening exposure to both items. The draft ledger records q12 in `sat-2-E304` and q20 in `sat-2-E312`, `sat-2-E387`, `sat-2-E432`, and `sat-2-E454`. This offline adjudication is keyed only and earns no blind-solve credit.

## Evidence and verification

Commit `12d12a54864a4e6768f08807a0a3dc53accc476e`. Recomputing the module source SHA-256 from the committed item content and rendered student files yielded `ebc98b4c74a52b10edd43011d49460e3f79c4844c947b4f872f0e5dc06b431c4`, matching both seals and their directory under `reviews/sat/sat-2/timed/m2-upper/`. Each committed `answers.yaml` byte digest matched its `seal.json`. Each packet digest also recomputed from that module source and solver identity and matched both records. Each return's signature names the corresponding solver and declares `blind: true`.

| Solver (OpenAI) | Verified answer SHA-256 | Verified packet SHA-256 |
| --- | --- | --- |
| GPT-6.3 Astra (`gpt-6.3-astra`, `gpt-astra`) | `cd39d6ad38f084ecb2994ead7eedba78ff822380f117f611d173e0608e84b47d` | `6a2cc598d6a0d2904f478c7b72dae12f5cd3a3b395a2a0d685f6a8d85c1ce884` |
| GPT-6.1 Terra (`gpt-6.1-terra`, `gpt-terra`) | `5c7c724ac85c4dc1eff69f926432f5cebbffd5c62d5d08964d17f99c72fe559f` | `1966a84bb8d094fcb3d468c44547e562e2e6ab6eb7b6336b345648c02de4a0fe` |

| Item YAML under `items/sat/sat-2/` | Canonical item SHA-256 | Raw YAML SHA-256 |
| --- | --- | --- |
| `sat-2-m2-upper-q12.yaml` | `1be2f0e7467af8f5118b2584a68f201ce837c1d88e8a56a8ad2385bcb7038672` | `6b3df5bc82416885149324b99ed854348614c731c695667ab7ecbd3bd7fc66c4` |
| `sat-2-m2-upper-q20.yaml` | `4268403bea9bc902ff8aca4bc3d598a155b2a0c44cf30d5d3400f1f4a258862b` | `02b3b3c2e3714b1b424b9a343c7856c7743870fe1d216fc29e3e46084b08e029` |

The committed `drafts.yaml` rows carry stale item hashes for q12 (`cd5ccd1b9dcfae67e75c9fd7cacf4f7a75cd277539e1557900b7954982a292ff`) and q20 (`8bea549367939933de1960f7620978238939284b657396c43bc5538cff4357fd`). The recomputed item hashes above reproduce the sealed module source together with the other current source bindings. Refresh the corresponding ledger rows when recording the revisions.

## q12 — Revise the stem and retain key A (5)

Astra and Terra both chose A. Astra flagged “plan 8 more” because it can refer to hours or bracelets. Terra read it as hours and reported no issue. Eight more hours leaves 30 − 6 − 8 = 16 hours, enough for five necklaces at three hours each. Eight more bracelets takes 16 hours, leaving 30 − 6 − 16 = 8 hours, enough for two necklaces. Two is absent from the choices. The ambiguity can therefore leave a student with no valid option even though both solvers recovered the intended key.

Replace the sentence with “Workers used 6 hours to make bracelets and plan to spend 8 more hours making bracelets.” Update the corresponding stem binding to state the same units.

## q20 — Revise the stem and retain key B (93 square inches)

Astra and Terra both chose B. Astra explicitly assumed a rectangle and flagged the missing shape. Terra used the rectangular dimensions and reported no issue. For a rectangle, width plus height is 26 and their difference is 2, so the dimensions are 14 by 12. Both clearance pairs give a diameter of 10. The remaining area is 14 × 12 − 3 × 5² = 93 square inches. The stem strongly suggests a rectangle, but a panel with clipped corners can also have opposing horizontal and vertical sides and the stated clearances. The shape matters because both the perimeter and area equations require a rectangle. Both solvers rated the timed item medium, while the slot is marked hard.

Replace the opening with “A rectangular panel has a perimeter of 52 inches and is 2 inches wider than it is tall.” Update the corresponding stem binding to name the shape.

**Signed** GPT-6.2 Sol (`gpt-6.2-sol`) · 2026-12-22

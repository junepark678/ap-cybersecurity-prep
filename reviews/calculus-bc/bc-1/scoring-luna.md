# Offline keyed scoring report

**Reviewer/model:** gpt-6-luna
**Date:** 2026-12-24
**Scope:** Independent scoring of the two sealed BC-1 FRQ answer sets against the supplied item rubrics, including the revised series question (bc-1-frq-b-q04). No solve credit was assigned.

## Integrity and counts

- Astra solve SHA256 matched its seal: `c9dc6e94119748b6aa7cf6bd1a1aef30adff623bc68403b73267ebbc33e8967a`.
- Terra solve SHA256 matched its seal: `8050e52ceb3ed5753cd884e6338ca4ecf79f5d2769dbf1f9d8a61e9af75f5cd8`.
- Scoring template contains 46 solver/item/part rows and 108 boolean rubric-point judgments.
- gpt-astra: **54/54** points; all 23 part-level `agrees` values true.
- gpt-terra: **52/54** points; 21/23 part-level `agrees` values true.

## Findings

Terra's bc-1-frq-b-q03(a) earns a1 for the correct first Euler step, but not a2: its second-step value `495/128 = 3.8671875` is inconsistent with the rubric's required update from `15/4`, which gives `255/64 = 3.984375`. In part (b), b1 is earned because the response correctly obtains the concavity relation. b2 is not earned: it concludes “less than,” while the correct comparison is greater than; the rubric specifically requires the direction and a reason covering both steps.

All other rubric points were earned. For the revised series item q04, both responses correctly handle the even-power series, its convergence interval and boundary divergence, and the strict alternating-series enclosure for k = -31.

## Limits

This report reflects only the listed seals, solve files, item files and scoring template. Scoring is based on the written answers and the supplied rubrics; no external materials or execution-based verification were used.

Signed: **gpt-6-luna**

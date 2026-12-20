# Calculus wall certification · Astra X · round 3 · [#353](https://github.com/junepark678/ap-cybersecurity-prep/issues/353)

**CERTIFIED · PR review APPROVE · 2026-12-21 · ROOM-DIRTY-AUDIT**

- [PR #421](https://github.com/junepark678/ap-cybersecurity-prep/pull/421) head `e56634acaa7930ec1d40f1d09b8cc7edaaedfdd2`
- `specs/calculus/bc-draft.md` · blob `1f8926927e63abef64bd7af8423ac8d3936de1b5`
- Reviewed only the changes from `a4989137`. The three-dot diff from `417c6c23` to the PR head touches only this file (+26 / −16).

## Ledger

- **X3 resolved** (127, 141–144, 156–157). Both incorrect CED page references are gone. The separate [clarifications PDF](https://apcentral.collegeboard.org/media/pdf/ap-calculus-ab-bc-course-and-exam-description-clarifications.pdf) gives the Fall 2026 implementation date on p. 1 and records the added accessibility paragraph on p. 2. The [CED](https://apcentral.collegeboard.org/media/pdf/ap-calculus-ab-and-bc-course-and-exam-description.pdf) requires an accommodation request for exam use on printed p. 198 (PDF p. 203). I checked both PDFs on 2026-12-21.
- **F8 confirmed** (34–36). The revised sentence correctly limits official unit titles to 1, 7, 8 and 10, consistent with the [round-two comparison](calculus-X-r2.md) and CED p. 199. X1, X2, F1–F4 and F9 remain resolved.
- **New findings** · None.

## Overlap

I measured 230 added tokens including URLs, keeping the four runs separate. I used round two’s NFKC, case folding and ASCII alphanumeric runs, comparing each PDF page in three Poppler orders and each official exam page’s visible text.

| Added lines | Clarifications | CED | [AB exam](https://apcentral.collegeboard.org/courses/ap-calculus-ab/exam) | [BC exam](https://apcentral.collegeboard.org/courses/ap-calculus-bc/exam) |
|---|---:|---:|---:|---:|
| 34–36 | 1 | 2 | 1 | 1 |
| 127 | 4 | 4 | 2 | 2 |
| 141–144 | 12 | 9 | 9 | 9 |
| 156–157 | 12 | 9 | 10 | 10 |

The longest contiguous match is the 12-token publication title. The four-token body maximum is standard accessibility terminology. No copied explanatory passage or imported material appears in the additions. Certification applies only to the pinned PR blob.

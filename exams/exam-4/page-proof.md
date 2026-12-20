# Practice Exam 4 print proof

The A4 inspection at 150 dpi covered every page of all seven documents.
Reviewers checked every changed page at `1ba13eb` and reused earlier
inspection only for matching images. The independent rebuild at `99ed1e2`
reproduced the same PDF and image hashes. Page numbers restart in each PDF.

| PDF | Prior → final | Changed | New | Identical | Opened in this pass | Prior inspection reused |
| --- | ---: | --- | --- | --- | --- | --- |
| section-i.pdf | 22 → 22 | 7, 20 | — | 1–6, 8–19, 21–22 | 7, 12–13, 20 | 1–6, 8–11, 14–19, 21–22 |
| section-ii.pdf | 19 → 19 | 9 | — | 1–8, 10–19 | 2, 4, 9 | 1, 3, 5–8, 10–19 |
| answer-sheet.pdf | 1 → 1 | — | — | 1 | 1 | — |
| answer-key.pdf | 2 → 2 | — | — | 1–2 | 1–2 | — |
| explanations.pdf | 16 → 16 | 10 | — | 1–9, 11–16 | 10 | 1–9, 11–16 |
| scoring-guidelines.pdf | 7 → 7 | 2 | — | 1, 3–7 | 2 | 1, 3–7 |
| score-worksheet.pdf | 1 → 1 | — | — | 1 | 1 | — |

## Layout

Section I pages 11 and 19 each have one complete item before the next
shared set. Layout extraction interleaves wrapped cells on Section II
page 2 and moves a credit label on scoring guidelines page 2. The page
images confirm the column order and label placement.

## Verification

All 60 answer rows matched the authored keys. The answer sheet, all 14
written criteria and their source references were checked. All 42 render
checks and 36 read-only checks passed. The student PDFs passed separation
checks. The leak scan reported no candidates for this form.

Assembly changed no question, source, key or scoring record. This proof
covers the digital pages. Physical print trials and council scoring remain
separate.

A4 `SHA256SUMS` digest for the individual build at `99ed1e2` is
`77b2707122ef1b2d33c1ded783ac3ef8ca55fcf413075c9aaa19b0ce3102ed79`.

## Later change (batch round 1)

On 2026-12-20, issue #53 revised Q12 for the first batch review. The
container render of the same content as `4282517` passed all render checks.
Page counts are unchanged: Section I 22 and explanations 16. Compared with
the render at `9628c80`, the changed pages are Section I 4 and explanations
3. Q12 and its four choices stay on Section I 4 between Q11 and Q13.
Inspection at 60 dpi found no overflow or clipping. Current page hashes are
in `build/exam-4/pdf/pages.json`.

## Later change (#319)

On 2026-12-20, issue #319 reworked FRQ Part E and grew the scoring
guidelines from 7 to 8 pages. The council reports for #319 record the
page checks.

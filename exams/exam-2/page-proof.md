# Practice Exam 2 print proof

The A4 inspection at 150 dpi covered every page of all seven documents.
Reviewers checked every changed page at `1ba13eb` and reused earlier
inspection only for matching images. The independent rebuild at `99ed1e2`
reproduced the same PDF and image hashes. Page numbers restart in each PDF.

| PDF | Pages | Changed and inspected | Identical and reinspected | Identical with prior inspection only |
| --- | ---: | --- | --- | --- |
| section-i.pdf | 20 | 6, 11, 19 | 5, 7, 10, 12, 18, 20 | 1–4, 8–9, 13–17 |
| section-ii.pdf | 19 | — | 1–2 | 3–19 |
| answer-sheet.pdf | 1 | — | 1 | — |
| answer-key.pdf | 2 | — | 1–2 | — |
| explanations.pdf | 15 | 5, 14 | 8 | 1–4, 6–7, 9–13, 15 |
| scoring-guidelines.pdf | 8 | — | 6 | 1–5, 7–8 |
| score-worksheet.pdf | 1 | — | 1 | — |

## Layout

Source S1 continues across Section II pages 1–2. Rows 7–16 follow rows
1–6 without a repeated heading. Source S2 begins on page 3. The E(i)
scorer note on page 6 of the guidelines reads in the correct order on
the page, although layout extraction moves its label.

## Verification

All 60 answer rows matched the authored keys. The answer sheet, all 14
written criteria and their source references were checked. All 42 render
checks and 36 read-only checks passed. The student PDFs passed separation
checks. The leak scan reported no candidates for this form.

Assembly changed no question, source, key or scoring record. This proof
covers the digital pages. Physical print trials and council scoring remain
separate.

A4 `SHA256SUMS` digest for the individual build at `99ed1e2` is
`be01756c5027fbcef392bfed8a48069c7cb56f9c66c89af3f2eb5ec4b7486e8a`.

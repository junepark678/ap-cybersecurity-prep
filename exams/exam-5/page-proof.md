# Practice Exam 5 print proof

The A4 inspection at 150 dpi covered every page of all seven documents.
Reviewers checked every changed page at `1ba13eb` and reused earlier
inspection only for matching images. The independent rebuild at `99ed1e2`
reproduced the same PDF and image hashes. Page numbers restart in each PDF.

| PDF | Prior → final | Changed | New | Identical | Opened in this pass | Prior inspection reused |
| --- | ---: | --- | --- | --- | --- | --- |
| section-i.pdf | 20 → 21 | 2, 13–20 | 21 | 1, 3–12 | 2, 6, 12–21 | 1, 3–5, 7–11 |
| section-ii.pdf | 19 → 19 | — | — | 1–19 | — | 1–19 |
| answer-sheet.pdf | 1 → 1 | — | — | 1 | 1 | — |
| answer-key.pdf | 2 → 2 | — | — | 1–2 | 1–2 | — |
| explanations.pdf | 16 → 16 | 2, 4 | — | 1, 3, 5–16 | 2, 4 | 1, 3, 5–16 |
| scoring-guidelines.pdf | 8 → 8 | — | — | 1–8 | 6 | 1–5, 7–8 |
| score-worksheet.pdf | 1 → 1 | — | — | 1 | 1 | — |

## Layout

The provisional booklet marked Q39 as a continuation after Q38 had
already ended. A break before Q37 leaves the source and Q35–36 on page 13.
Page 14 resumes the set with Q37–38, separates Q39 with a divider and
ends with Q40. A break before Q41 keeps Q41 and Q42 together on page 15.
The next continuation correctly carries Q51 onto page 19.

Later change (Fable round 1, fable-r1-01): the break before Q37 was
removed, so `layout.yaml` now breaks only before Q41. The whole Q35–38
set fits on page 13, and Q39–40 follow on page 14 with no continuation
header. The image hashes below belong to the historical proof above, not
to the current build. Current page hashes are in `build/exam-5/pdf/pages.json`.

The affected images in the qualification output are
`images/section-i-13.png`, `images/section-i-14.png` and
`images/section-i-15.png`. Regenerate them with the [print commands](README.md).
The page image SHA-256 values in order are

- `495d6af412296e2df2f5679cda1c77295a4752680a9f64da9a451f5b273258b8`
- `202930463e7a3da72d09d613a127c947b360496c06684332d9dd854770af032c`
- `935c7b868628b371627c27a7a6c23410d666c2b1b92bbd4247b985646e3d404d`

## Verification

All 60 answer rows matched the authored keys. The answer sheet, all 14
written criteria and their source references were checked. All 42 render
checks and 36 read-only checks passed. The student PDFs passed separation
checks. The leak scan reported no candidates for this form.

Assembly changed no question, source, key or scoring record. This proof
covers the digital pages. Physical print trials and council scoring remain
separate.

A4 `SHA256SUMS` digest for the individual build at `99ed1e2` is
`e119b21850eb642c893ff49ae47525baa716abd0f0d05fe617c243cc13b095b0`.

## Later change (batch round 1)

On 2026-12-20, issue #53 revised Q32 for the first batch review. The
container render of `4282517` passed all render checks. Page counts are
unchanged: Section I 21 and explanations 16. Compared with the render at
`9628c80`, the changed pages are Section I 12 and explanations 9. Q32 keeps
its log, the AI assessment and all four choices on Section I 12. Inspection
at 60 dpi found no overflow or clipping. Current page hashes are in
`build/exam-5/pdf/pages.json`.

## Later change (batch round 2)

On 2026-12-20, issue #53 revised Q08, Q29, Q30 and Q32 for the second
batch review. The container render of `2b8432f` passed all render checks. Page
counts are unchanged: Section I 21 and explanations 16. Compared with the
page inventory of the last recorded review, the changed pages are Section
I 3, 11 and 12 and explanations 3 and 9. Q08 keeps its camera log and
choices on Section I 3, Q29 and Q30 share page 11, and Q32 keeps its log,
the AI assessment and all four choices on page 12. Inspection at 60 dpi
found no overflow or clipping. Current page hashes are in
`build/exam-5/pdf/pages.json`.

## Later change (Astra round 8 fixes)

On 2026-12-20, issue #53 revised Q08, Q29, Q30 and Q32 for the Astra
round 8 findings. The container render of `eb2cf81` passed all render
checks with no overfull boxes. Page counts are unchanged: Section I 21 and
explanations 16. Compared with the page inventory of the Astra round 8
review, the changed pages are Section I 3–6 and 11 and explanations 3 and
9. Q08's camera log no longer wraps a row, so Q09 now fits on page 3 and
the breaks on pages 4–6 move. Q10–11, Q12–13 and Q14–15 now share pages
4, 5 and 6, and page 7 onward is unchanged. No question or exhibit is split
across pages. Q29 and Q30 still share page 11. Inspection at 60 dpi found
no overflow or clipping. Current page hashes are in
`build/exam-5/pdf/pages.json`.

## Later change (batch-astra-r3-01)

On 2026-12-20, issue #53 rewrote Q03 for batch finding `batch-astra-r3-01`
and reworded Q08 for Fable round 4 finding `fable-r4-01`. The container
render of `7fcbf7b` passed all render checks with no overfull boxes. Page
counts are unchanged: Section I 21 and explanations 16. Compared with a
render of the base `0b131a4`, the changed pages are Section I 1 and 3 and
explanations 1–3. Q03's redrawn figure, stem and all four choices stay on
Section I 1, and Q08 keeps its camera log and choices on page 3. The
explanation for Q03 is longer, so Q04 moves to explanations page 2 and Q07
to page 3. Explanations page 4 onward is unchanged. No question or exhibit
is split across pages.
Inspection at 100 dpi found no overflow or clipping. Current page hashes
are in `build/exam-5/pdf/pages.json`.

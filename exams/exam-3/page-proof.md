# Practice Exam 3 print proof

The A4 inspection at 150 dpi covered every page of all seven documents.
Reviewers checked every changed page at `1ba13eb` and reused earlier
inspection only for matching images. The independent rebuild at `99ed1e2`
reproduced the same PDF and image hashes. Page numbers restart in each PDF.

| PDF | Pages | Changed and inspected | Identical and reinspected | Identical with prior inspection only |
| --- | ---: | --- | --- | --- |
| section-i.pdf | 22 | 9 | 8, 10, 14–19 | 1–7, 11–13, 20–22 |
| section-ii.pdf | 18 | — | 8, 18 | 1–7, 9–17 |
| answer-sheet.pdf | 1 | — | 1 | — |
| answer-key.pdf | 2 | — | 1–2 | — |
| explanations.pdf | 15 | 7 | 6, 10 | 1–5, 8–9, 11–15 |
| scoring-guidelines.pdf | 7 | — | — | 1–7 |
| score-worksheet.pdf | 1 | — | 1 | — |

## Layout

The sets following Section I pages 8, 14 and 17 start with their sources
and all four choices intact. Q45 and Q52 refer to sources on the previous
page. Both sets have matching continuation labels. On explanations page 6,
Q23 B lacks the verdict prefix used on the other choices. The text agrees
with the authored evidence. Leave this wording for editorial review.

## Verification

All 60 answer rows matched the authored keys. The answer sheet, all 14
written criteria and their source references were checked. All 42 render
checks and 36 read-only checks passed. The student PDFs passed separation
checks. The leak scan reported no candidates for this form.

Assembly changed no question, source, key or scoring record. This proof
covers the digital pages. Physical print trials and council scoring remain
separate.

A4 `SHA256SUMS` digest for the individual build at `99ed1e2` is
`0951a2beb7e3838fd872fcfb8bf709afe6fb9f210d0cc70336a9eee64e1013a7`.

## Later change (batch round 1)

On 2026-12-20, issue #53 revised Q15 and Q53 for the first batch review.
The container render of `4282517` passed all render checks. Page counts are
unchanged: Section I 22 and explanations 15. Compared with the render at
`9628c80`, the changed pages are Section I 5 and 19 and explanations 4
and 13. Q15 and its four-row rule table stay together on Section I 5. Q53
stays on page 19 after the Q50–52 set closes. Inspection at 60 dpi found no
overflow, clipping or stranded set member. Current page hashes are in
`build/exam-3/pdf/pages.json`.

## Later change (batch round 2)

On 2026-12-20, issue #53 revised Q25, Q38, Q40 and Q56 for the second
batch review. The container render of `2b8432f` passed all render checks. Page
counts are unchanged: Section I 22 and explanations 15. Compared with the
page inventory of the last recorded review, the changed pages are Section
I 7, 13, 14 and 20 and explanations 6, 9, 10 and 14. Each revised question
keeps its log, terminal or stem with all four choices on one page.
Inspection at 60 dpi found no overflow, clipping or stranded set member.
Current page hashes are in `build/exam-3/pdf/pages.json`.

## Later change (Astra round 10 and Opus round 6 fixes)

On 2026-12-20, commits 7e18309 and 1b974f1 under issue #53 rewrote Q56's
options and changed Q38's choices C and D, its evidence for C and its
explanation. The container render of `1b974f1` passed all render checks.
Page counts are unchanged: Section I 22 and explanations 15. Q56's longer
explanation moved Q58 onto explanations page 15, so the changed pages since
the batch round 2 render are Section I 13 and 20 and explanations 9, 14 and
15. Q38 and Q56 each keep their exhibit or stem and all four choices on one
page. Inspection at 70 dpi found no overflow or clipping.

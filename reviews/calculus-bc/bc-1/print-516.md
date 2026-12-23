# Offline visual print review

**Scope:** Visual print review only for `bc-1-frq-b-q04` (Question 6), its rubric, and response pages. No scoring decisions or source files were edited.

**Reviewed source PDFs and pages**

- `out/bc-1/pdf-a4/booklet-frq-b.pdf`, page 5
- `out/bc-1/pdf-a4/review-frq-b.pdf`, page 6
- `out/bc-1/pdf-a4/responses-frq-b.pdf`, pages 14–16
- `out/bc-1/pdf-letter/booklet-frq-b.pdf`, page 5
- `out/bc-1/pdf-letter/review-frq-b.pdf`, page 6
- `out/bc-1/pdf-letter/responses-frq-b.pdf`, pages 14–16

**Findings:** In both sizes, Question 6 and its displayed mathematics are legible and remain within the page area. The review page contains the solution and rubric labels `b1`, `c1`, and `c3`; the rubric text is readable through its final lines above the footer. The response booklet gives parts (a), (b), and (c) separate pages, each with a clearly visible heading and large writing boundary. No clipping, overlap, or broken math/proof labels observed. A4 and Letter differ in wrapping and available writing-box dimensions as expected; all three response pages remain usable.

**Rendered files (300 dpi PNG; relative to this directory)**

- `a4-booklet-5.png` — booklet p. 5
- `a4-review-6.png` — review p. 6
- `a4-responses-14.png`, `a4-responses-15.png`, `a4-responses-16.png` — response pp. 14–16
- `letter-booklet-5.png` — booklet p. 5
- `letter-review-6.png` — review p. 6
- `letter-responses-14.png`, `letter-responses-15.png`, `letter-responses-16.png` — response pp. 14–16

**Commands:** `pdftoppm -f 5 -l 5 -r 300 -png <booklet.pdf> <prefix>`; `pdftoppm -f 6 -l 6 -r 300 -png <review.pdf> <prefix>`; `pdftoppm -f 14 -l 16 -r 300 -png <responses.pdf> <prefix>`. Each listed PNG was opened and visually inspected with `view_image`.

**Limits:** Static rendered pages only; no physical printer, handwriting, rubric correctness, or scoring validation was assessed.

**Signed:** Codex test sub-agent — 2026-12-24

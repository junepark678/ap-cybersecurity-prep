# Print proof recheck

## Scope and commands

Reviewed proof bundles e0415735 (sat-3) and af53987e (sat-5), including A4 and Letter render-check records and visual inspection of target booklet/review pages and adjacent continuation pages. Used `sha256sum -c proof.sha256` in each bundle; both manifests passed. Read `render-check.json`; all four size/form records report zero failures. Located page text with `pdftotext -layout`, checked PDF page counts with extracted page breaks, and rasterized relevant pages with `pdftoppm` at 100 dpi for visual inspection. Temporary files were kept in the designated check directory and removed.

## Findings

- **sat-3-m2-lower-q06:** The numeric response is 6. The review page shows the correct elimination: subtracting three times the total equation gives y = 6. Stem equations, units, symbols and punctuation match. The booklet stem fits completely on page 2; there are no answer choices for this numeric item. The following question starts cleanly on page 3. Review explanation is legible and fits on page 1 in both sizes.
- **sat-3-r2-lower-q20:** Key A is correct (“itself”); the rationale correctly identifies the blossom as both subject and object of “pollinate.” Passage and choice labels are intact. In A4 the booklet item appears on page 9; Letter moves it to page 10. In both, the full item stays together and the next item starts on the following page. Review rationale fits on page 5 in both sizes.
- **sat-5-r1-q21:** Key B (“forms”) is correct; the worked explanation accurately addresses singular agreement and parallel finite verbs. Passage wording, punctuation, labels and review text are intact. The booklet item is on page 10 in both sizes and continues cleanly into the next page’s following question. Review page placement differs (A4 page 4, Letter page 5); the answer and rationale are fully visible and fit.
- **sat-5-r2-upper-q01:** Key D (“understate”) fits the attendance evidence and rationale. Passage, choices, punctuation and labels are intact. The item begins on booklet page 1 and is complete before page 2; its review entry and explanation fit on page 1.

No clipping, overlap, missing text, malformed math, broken labels, or continuation-page defects were visible in the inspected pages. Visual review used 100 dpi previews; source print output is 300 dpi. The automated render checks passed for all PDFs in the four bundles, but this review did not inspect every page at full 300 dpi.

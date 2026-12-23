# ROOM-CLEAN offline print check

## Scope and result

Checked the requested student booklet and matching review pages in both `pdf-a4` and `pdf-letter` for sat-1 through sat-5. Review covered wrapping, quotation marks and punctuation, blank spacing, glyph rendering, answer visibility, clipping, and overlap in the listed questions. No visible print-layout defects were found in the inspected areas. Student booklet pages show prompts and choices without answer keys; the matching review pages contain the answer entries.

## Proof records

For each artifact, the complete `proof.sha256` manifest passed `sha256sum -c --quiet` from its artifact directory. “Proof digest” below is the SHA-256 digest of the manifest file itself.

| Artifact | Revision | Proof digest | build.log pass / failure markers |
|---|---|---|---:|
| sat-1 | `035cbbfae48c734d4518f377b3abc145783479e8` | `0feee403e3d90088ddcbc4abdd4f967c052658d13941bb389196e2313d64f40a` | 668 / 0 |
| sat-2 | `821f4ea3c033579bf55b4a714a813c3f1ba3127f` | `f186a2f50b784f31d1f45792efc4eb3b4e5842efa52a341c30c3dfe4999882c8` | 668 / 0 |
| sat-3 | `1cbda1e494c425c5a93bf26da570245b56bd371b` | `41baddf11d7d0a59beeea9ab017394befe50fdc45acdbf8099e8a784d20ac879` | 668 / 0 |
| sat-4 | `821f4ea3c033579bf55b4a714a813c3f1ba3127f` | `c8bf741feb5964680875dd78f731dccb804bf0aed7a3cfe8ec862199c7f8d897` | 668 / 0 |
| sat-5 | `821f4ea3c033579bf55b4a714a813c3f1ba3127f` | `128526e9b19e9667a3db4b1a983da87a606fc5f9cd802868e9388f2e740f6241` | 668 / 0 |

Counts are literal `PASS` and `FAIL`/`Error`/`error` markers in each `build.log`; they are log marker counts, not independent test totals.

## Page map

Page numbers are PDF page numbers. Each entry lists the student booklet page followed by its matching review page, as `A4 booklet/review; Letter booklet/review`.

| Artifact / form / question | A4 pages | Letter pages |
|---|---:|---:|
| sat-1 r1 Q23 | 11 / 5 | 11 / 6 |
| sat-2 r1 Q22 | 11 / 5 | 11 / 5 |
| sat-2 r2-upper Q8 | 4 / 2 | 4 / 2 |
| sat-3 r1 Q5 | 2 / 1 | 2 / 2 |
| sat-4 r2-upper Q15 | 9 / 4 | 9 / 4 |
| sat-4 r2-upper Q16 | 9 / 4 | 9 / 4 |
| sat-4 r2-upper Q17 | 9 / 4 | 9 / 4 |
| sat-4 r2-upper Q19 | 10 / 5 | 10 / 5 |
| sat-4 r2-upper Q24 | 12 / 6 | 12 / 6 |
| sat-5 r1 Q24 | 11 / 5 | 11 / 5 |
| sat-5 r1 Q25 | 12 / 5 | 12 / 5 |
| sat-5 r2-upper Q15 | 9 / 4 | 9 / 4 |
| sat-5 r2-upper Q18 | 10 / 5 | 10 / 5 |

## Commands and limitations

Commands used: `sha256sum -c --quiet proof.sha256`, `sha256sum proof.sha256`, `pdftotext -layout`, `pdfinfo`, and `pdftoppm -r 300` (single pages). Rendered pages were viewed at 300 dpi. Temporary text extracts, scripts, and image renders were removed after inspection.

This was an offline visual check of the listed pages and neighboring content visible on those pages. It does not certify uninspected pages, printer-specific output, physical print behavior, answer correctness, or the full proof build beyond manifest validation and the recorded build-log markers. No private paths or source text reproductions are included.

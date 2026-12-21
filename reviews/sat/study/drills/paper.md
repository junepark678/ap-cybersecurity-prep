# SAT study material review

## Scope and method

Reviewed the supplied cache at `/home/june/.cache/apcy-407.GZwqoLIu` and commit `00c982f1a8c0dd364885619c9fb30a9535615a4c` via `git show`. No web sources were used. The repository diff changes the SAT pilot flow to Untimed, updates the graphing calculator instructions to use `Expression 1/2` and `Add expression`, and updates the matching worked key. The generated proof source manifests include five new set sources and their five corresponding answer sources in both page-size runs.

Verified all 146 entries in `study.sha256` with `sha256sum -c`; every entry passed. Reviewed `render1.log` and `render2.log` separately: each has 1,098 PASS lines and ends with `render check: 0 failure(s)`. Each log has 140 each for fonts, latex, layout, links, metadata, and text; 182 page; 70 typeset; 4 canonical; and 2 pages checks. The A4 and Letter `render-check.json` summaries report zero failures (291 and 292 checks respectively).

Used `pdfinfo` on all PDFs in both proof directories and compared actual page counts with `pages.json`: 35 PDFs per size, with no per-document mismatch. Aggregate counts are 45 A4 pages and 46 Letter pages. The additional Letter page is `set-answers-mixed.pdf` (2 pages versus 1 on A4); both mixed student sets are 2 pages at either size. The five new student sheets and five worked keys were rasterized and visually inspected at both sizes. First pages of all 35 PDFs per size were also raster reviewed; the geometry/trigonometry guide’s prism diagram is present and legible at print scale. Temporary raster artifacts are under `paper-tmp/`.

## Findings

- No blocking layout or content-link findings. Both proof sizes render the five new student sheets and five corresponding worked keys with readable text, page numbering, margins, and intended continuation pages. No clipped application instructions were apparent.
- No inadvertent worked-answer disclosure was apparent in the student sheets. The only answer-key references are end-of-sheet prompts (for example, to open the key after completing the work); question choices, supplied data, and calculator expressions are part of the exercises.
- The graphing worksheet and key agree on `y=18+4*x` and `y=6+6*x`, selecting **Graphing**, **Add expression**, and the Bounds values. The pilot diff follows the same calculator workflow and selects the untimed plan.
- The plan and proof source manifests include the intended study resources. All five set names (`reference`, `graphing`, `regression`, `mixed`, `mixed-two`) and matching answer sources are represented in both size builds; render link checks passed.

## Limits

Visual review establishes the appearance of the generated PDFs, not interactive behavior in the app. The student sheets themselves do not contain geometry illustrations; the existing geometry guide contains a prism diagram, which was visible in the raster proof. The quick first-page raster review of the full proof set does not substitute for line-by-line editorial review of every pre-existing guide and key. The new ten-sheet set was inspected across all pages and both sizes.

# ROOM-CLEAN offline read-only verification

## Scope and coverage

Verified the three supplied proof bundles only. For each bundle, ran `sha256sum --quiet -c proof.sha256`; all listed files matched. Then extracted and rendered with `pdftoppm` the student booklet and answer explanation page containing each requested item, in both A4 and Letter. This produced 48 page renders (3 bundles × 4 targets × 2 document types × 2 sizes). `pdftotext -layout` was used to locate targets and check text and answer content. Rendered pages were visually inspected for labels, math, choices, answer explanations, breaks, and legibility.

| Proof bundle | Full SHA-256 of `proof.sha256` | Build log automated checks |
|---|---|---|
| `ea477885-3-3A6lR` | `22d8c65ce223dacd97db5f0eef88de463835473909c094842fea0e1088e4e0de` | 668 PASS; 0 failure/error lines |
| `ea477885-4-8rQ7n` | `b9fb34da7b91664e1be20619ed06a677a63ccd835432dd275bd076c5a44d3784` | 668 PASS; 0 failure/error lines |
| `afe32b37-5-DkTUE` | `f8ade52597ec72ff874143eb215d9fb046e263129c6e920392bef9357f1a1707` | 668 PASS; 0 failure/error lines |

Each log includes automated checks for source leakage, inventory, canonical print plan, LaTeX/typesetting, metadata, fonts, extracted text, references and page maps; its render check reports zero failures.

## Page targets

Numbers are PDF page numbers. Each cell is `booklet / review`. First page pair is A4; second is Letter.

| Requested item | `ea477885-3-3A6lR` A4 | Letter | `ea477885-4-8rQ7n` A4 | Letter | `afe32b37-5-DkTUE` A4 | Letter |
|---|---:|---:|---:|---:|---:|---:|
| SAT-3 r2-upper q10 | 5 / 3 | 5 / 3 | 5 / 3 | 5 / 3 | 5 / 3 | 6 / 3 |
| SAT-4 r2-lower q10 | 4 / 2 | 4 / 2 | 5 / 2 | 5 / 3 | 4 / 3 | 5 / 3 |
| SAT-5 m2-lower q11 | 4 / 2 | 4 / 2 | 5 / 2 | 5 / 3 | 4 / 2 | 5 / 2 |
| SAT-5 m2-lower q16 | 6 / 3 | 6 / 3 | 6 / 3 | 6 / 4 | 5 / 3 | 6 / 3 |

## Outcomes

- All manifest checks passed and all three build logs had 668 PASS entries and no failure/error lines.
- The requested labels and question numbers were present on the located pages. The student pages showed the associated question text and choices; review pages showed the corresponding keyed answers and explanations.
- Cross-checked target answers: SAT-3 r2-upper q10 = B; SAT-4 r2-lower q10 = A; SAT-5 m2-lower q11 = D; SAT-5 m2-lower q16 = B. The two math explanations include the stated algebra and solutions, and their choices agree with the keys.
- Visual inspection found clear text and math, consistent headers/footers, readable type, and page breaks that keep the target questions and explanations intact. No clipping or legibility issue was observed in the sampled pages.

## Commands and limits

Commands used: `sha256sum --quiet -c proof.sha256`, `sha256sum proof.sha256`, `rg`/`grep` over `build.log`, `pdfinfo`, `pdftotext -f/-l -layout`, `pdftoppm -f/-l -png`, and ImageMagick `montage` for visual review. No network or checkout access was used.

This is a targeted visual sample: the specified items and both output sizes were inspected, with neighboring content visible on each page. It does not certify every page or every possible printer, viewer, or physical print condition.

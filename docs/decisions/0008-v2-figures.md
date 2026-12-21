# 0008: Figures in versioned plans

- Status: accepted (2026-12-21), issue #448 (ME0.15)
- Applies to: the schema-v2 `figure` block, `apcy compile-plan` and `tools/apcy/svg_safe.py`, the package manifest's
  `figures` inventory, the app's v2 renderer and loader, the plan catalogue at packaging, `apcy render` for plans, and
  `bc items plan`
- Room: clean. Every drawing, fixture and word here is our own; no exam description, reference screenshot or other
  restricted material was read.
- Authors: the orchestrator's ruling on #448, which combined independent proposals by Claude Fable 5.2 and GPT-6.3
  Astra and, where they differed, took the smaller design that still carries real BC and SAT figures offline; recorded
  and built by Claude Opus 5.5 as the ui-route owner

## Summary

A v2 stem can hold a figure: one SVG file of the package, named by its path and its SHA-256 digest, with alt text, a
long description and an optional caption. Compile reads each file once, checks its digest and checks it against a
closed SVG subset, then packages and prints exactly those bytes. The app draws it as an `<img>` of the package's own
file, with the long description in a disclosure, and refuses anything its manifest inventory does not list. Print
converts it through the existing `prepare()` path at its own size. Packages without figures are byte-identical to
before.

## 1. The block

**Ruling.** The block is closed and identical in the plan source and the compiled questions asset:
`{ type: "figure", src, sha256, alt, long_description, caption? }`.

- `src` matches `^figures/[a-z0-9][a-z0-9._-]*\.svg$`, relative to the plan directory. Authors keep readable names,
  and BC keeps its file names.
- `sha256` is the 64-hex digest of the file's raw bytes. Compile fails when the file does not match it, so an SVG
  edited without its reference fails loudly. Astra addressed files by digest and Fable by path with a digest map; the
  block carries both.
- `alt` (1 to 300 characters) and `long_description` (1 to 4000, paragraphs split at `\n`) are required; `caption` (1
  to 200) is optional. All are plain text: a math delimiter, a blank paragraph or a control character fails as
  `figure.text`, and so does a line break in `alt` or `caption`. The long description gives what is needed to answer
  from it alone, such as labels, scales, units and values or trends, and never explains the answer.
- There are no panels and no sizing field (Astra). A multi-panel figure, such as graphs as answer choices, is one SVG
  with visible A, B, C and D labels; its long description names the panels in order, and the options read "Graph A".
  Independent graphics are separate blocks. Size comes only from the SVG's own `width`, `height` and `viewBox`.
- A figure is never inline and never a `data:` or `blob:` URL. The app keeps `img-src 'self'` and `connect-src 'none'`.
- Figures are allowed in item stems, written-part stems (ADR 0006) and so in included prompts, and in #373's
  `passage`. They are not allowed in options, rationales, worked answers or directions; the schemas refuse them
  there.

## 2. The compile-time SVG check

**Ruling.** `tools/apcy/svg_safe.py`, called from `package_from_plan` for every reference in every module and branch,
hidden route alternatives included.

- **The file.** A regular file reached with no symbolic link (the plan's `figures` directory included), strict UTF-8,
  at most 256 KiB. Compile reads it once, verifies the digest, and only then validates it; the same bytes are staged
  for packaging and print. Bytes that do not match the block's digest are reported as `figure.digest` and never judged
  as a drawing. Nothing is repaired or reserialized.
- **Parsing.** No DTD, entities, processing instructions or external resolution: any `<!` or `<?` in the bytes is
  refused before parsing (Fable), which also refuses comments, CDATA and the XML declaration. One `svg` root in the SVG
  namespace, as the default namespace, and no other namespace.
- **The root.** `width` and `height` are finite, positive, unitless numbers of at most 4096; `viewBox` is
  `0 0 width height`; `role="img"` is optional.
- **Elements.** `svg g defs title desc rect circle ellipse line polyline polygon path text tspan clipPath pattern`.
- **Attributes.** Fable's list: geometry, transforms, paint, stroke, opacity, text, and `id`, `class`, `role` and
  `data-*` with token values. Every value is checked against its own grammar, and malformed geometry is refused: path
  data follows SVG 1.1's grammar (a leading moveto, each command with whole sets of its own count of numbers, arc
  flags of 0 or 1 and no negative arc radius, no stray comma); each transform function takes its own count of
  arguments (`matrix` 6, `translate` and `scale` 1 or 2, `rotate` 1 or 3, `skewX` and `skewY` 1); `width`, `height`,
  `r`, `rx` and `ry` are never negative; `points` are x,y pairs; every number is finite.
- **References.** Only `url(#id)`, only in `fill`, `stroke` or `clip-path`, naming a `pattern` (paint) or a `clipPath`
  (clip) in the same file. BC needs clipping and hatching.
- **Paint is grey.** `fill` and `stroke` take `none`, a grey hex colour with equal channels, or a local `url(#id)`. The
  print grayscale check becomes a compile rule.
- **Fonts.** `font-family` is `sans-serif`, `serif` or `monospace`.
- **Refused:** everything else, including `href` in any namespace, `xml:base`, `style` and CSS, `script`, `on*`
  handlers, animation, `a`, `image`, `use`, `foreignObject`, font elements and every other URL form.
- **Errors** name the item, the block and the reason: `figure.missing`, `figure.digest`, `figure.unsafe`,
  `figure.size` and `figure.text`. All four BC pilot SVGs pass unchanged.

## 3. Hashing

**Ruling.**

- The digest and the texts are in the block, so the existing canonical questions digest and `plan_hash` cover the
  bytes and words with no change to the hash recipe, figures on hidden branches included.
- The manifest gains an optional `figures` map, `{ src: sha256 }`, sorted, covered by `manifest_hash`. It is the exact
  inventory for staging, `_owned_output`, the app loader and packaging. A plan with no figures has neither the field
  nor the `figures/` directory.
- #355's BC item hash and its ledger rows are unchanged: v2 has no item hash, and none is added.
- Legacy, v1 and v2 packages without figures are byte-identical; `tests/test_figures.py` pins the seven earlier
  fixtures.

## 4. The app

**Ruling.** In Chromium and WebKit:

- A figure is a `<figure>` holding `<img src="<catalogue directory>/<src>" alt>` and an optional `<figcaption>`. The
  catalogue entry's validated directory (`exams/...`) is passed down through `PlanBlocks` as a `FigureSource`
  with the manifest's inventory; it is never made from a form ID. The URL is made only for a `src` of the pattern that
  the inventory lists by the block's digest.
- The long description is a native `<details>`/`<summary>` ("Description of figure") after the figure, closed by
  default; Tab reaches it, and Enter or Space toggles it with no script. The summary carries `tabindex="0"`, since
  WebKit leaves a summary out of the tab order otherwise. A figure in the next prompt starts closed.
- A missing or undecodable image leaves a visible box with the alt text, named the same for assistive technology; the
  description still opens.
- **Size.** The image's own width, capped at the column, `height: auto`, and never shrunk below 15rem; a column
  narrower than that scrolls it sideways in ADR 0005's overflow region, a stop only while it overflows, with shaded
  edges. The floor is the lesser of the image's own width and 15rem: a drawing narrower than 15rem keeps its own size,
  is never scaled up, and fits a narrow column without scrolling (`max-width: max(100%, 15rem)` on an image of its own
  width). The page never grows wider: at 320 px and at 200% zoom only the frame scrolls, inside its 960 px minimum
  (DEC-02, ADR 0006). No lightbox, pan or zoom.
- **Annotations (ADR 0007).** A figure plans no runs, so its image, caption and description take no offsets, and the
  Annotate menu offers no block for it. A selection that starts or ends inside it is refused
  (`data-apcy-figure`, checked in `captureSelection`); one around it takes only the text beside it.
- Figures draw wherever a prompt does: the open prompt, an included prompt, a prompt reopened from review, the
  question review and the results' marking view, in the stem, a written part's stem and a passage (#373). Marking
  shows a written question's passage first, as the review does, with its saved highlights painted to read.
- The app never reads or hashes figure bytes. The loader refuses a question asset whose figure is not in the
  manifest's inventory by the same digest (`figure.inventory`) or whose texts are not plain (`figure.text`).
  `apcy compile-plan`, `app/scripts/plan-catalogue.mjs` at packaging and `apcy render --check` verify the bytes.

## 5. Print

**Ruling.** In the #343 pipeline:

- `plan_blocks` has a `figure` case. `apcy render` stages the checked bytes in its work directory and sends them through
  `prepare()`: `rsvg-convert`, Source Sans 3 and the missing-glyph check.
- A figure prints at 0.75 pt per user unit, capped at 0.94 of the line width and 135 mm high, its aspect kept and
  centred. The legacy 70 mm cap would shrink BC axis labels to about 4.5 pt (Astra). The caption is in one box with the
  drawing, so no page parts them.
- The alt text and long description are not printed.
- Figures print in question booklets only, included prompts there included. Answer sheets, keys and ADR 0006 response
  pages carry none.
- `print-plan.json` holds the manifest and so the inventory; `--check` refuses a changed figure, since compile does.

## 6. Migration and fixture

- `bc items plan` writes each figure as a figure block in place of the "Figure. alt" paragraph: the same file name,
  the record's own digest (`figure_bytes_sha256`), and its generated alt text and long description. All eight BC pilot
  items compile, and so does BC-1 as drafted after #463: 23 items, five with figures.
- `exams/fixtures/fx-figure` is our own synthetic form: a single graph with a caption, a four-panel "which graph"
  figure lettered A to D, a two-panel data graphic in a passage (#373), and a handwritten question with a small
  (160 by 64) sign chart in its passage and a graph in a written part, with pytest, vitest, Playwright and print
  proofs.

## 7. Out of scope

Raster images; inline SVG and data URIs; interactive or animated figures; colour; TeX labels inside SVGs; figures in
options, rationales, worked answers or directions; annotating figure text; a lightbox; checking bytes at runtime;
printed long descriptions (Astra's appendix is a follow-up only if a reader asks for it); a SAT figure generator, which
belongs to the SAT drafting issues as #355 did for BC.

## Framing corrections

- v2 has no item hash, so only the package hashes move.
- Hash coverage is checked at compile and packaging time, not at load.
- "Multi-panel" is drawn as one lettered SVG.

## Implementation notes

These follow the ruling where it left a detail open.

- A `fill` or `stroke` reference must name a `pattern` and a `clip-path` reference a `clipPath`, not either.
- `role` is allowed on the root only, as `img`; a nested `svg` is refused. A `data-*` value is a token of
  `[A-Za-z0-9._+\-*/^()]`, which BC's `data-expr` needs, and never holds `url(`. It may be empty: a curve drawn
  through its points alone (`bc-1-mcq-a-q27`) has an empty `data-expr`.
- A symbolic link or anything but a regular file is `figure.unsafe`; an absent file is `figure.missing`; a root size
  out of range is `figure.size`.
- `figure.text` also refuses control characters, a line break in `alt` or `caption`, and a blank paragraph in the long
  description, so the screen's paragraphs and the source's lines agree.
- A selection endpoint on the figure's own edge, just before or after everything it holds, counts as beside it.
- `plan-catalogue.mjs` also refuses a `figures` directory holding a file the manifest does not list, or one beside a
  plan that lists none.

## Consequences

- #373's `passage` merged first, so this change wires it: a passage's figures are checked, listed in the inventory,
  drawn in the passage pane and printed under the PASSAGE caption by the same rules as a stem's.
- Release builds list no plans yet; when they do, the catalogue check runs on their figures too.

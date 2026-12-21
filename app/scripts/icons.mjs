// Our own icon set (#73): every `src/assets/own/<name>.svg` except the app icon becomes one entry of the generated
// module `src/assets/generated/icons.ts`, which `components/Icon` draws as inline SVG through Preact (no HTML string,
// no <img>, no data: URI). Node only.
//
// Each file is checked on the way: a first-line function note, a viewBox, and only the elements and attributes of
// a plain vector drawing. Anything else (raster images, links, scripts, styles, foreign content, colours other than
// currentColor, none and white) fails generation, so a copied or exported drawing cannot slip in unnoticed.
import { readFileSync, readdirSync } from 'node:fs';
import { resolve } from 'node:path';

export const ownDir = resolve(import.meta.dirname, '..', 'src', 'assets', 'own');
/** Drawn by us but not part of the UI set: the desktop icon source that `tauri icon` reads (ADR 0002 section 9). */
export const NOT_UI_ICONS = new Set(['app-icon.svg']);

const ELEMENTS = new Set(['svg', 'g', 'path', 'circle', 'rect', 'line', 'polyline', 'polygon', 'ellipse']);
const ATTRIBUTES = new Set(['xmlns', 'viewBox', 'width', 'height', 'd', 'cx', 'cy', 'r', 'rx', 'ry', 'x', 'y', 'x1', 'y1', 'x2', 'y2',
  'points', 'fill', 'stroke', 'stroke-width', 'stroke-linecap', 'stroke-linejoin', 'stroke-dasharray', 'fill-rule', 'clip-rule',
  'class', 'transform', 'opacity']);
const PAINT = /^(none|currentColor|#fff|#ffffff)$/;
/** Artwork (src/assets/own/artwork) keeps its own colours: any six-digit hex, or none. */
const ARTWORK_PAINT = /^(none|#[0-9a-f]{6})$/;
const NOTE = /^<!-- Function: ([^\n]+?) -->\n/;
const AUTHOR = /^<!-- Function: [^\n]+ -->\n<!-- Drawn by: ([^\n]+?) -->\n/;

/**
 * Parses the small XML subset our icons use into [tag, attributes, children]. `paint` is the rule fill and stroke
 * values must meet: currentColor, none or white for UI icons; the artwork passes its own.
 */
export function parseSvg(source, name = 'icon', paint = PAINT) {
  return parseTree(source, name, { paint, elements: ELEMENTS, attributes: ATTRIBUTES, text: new Set() });
}

/**
 * The parser behind `parseSvg` and `parseFigure`: `elements` and `attributes` are the allowed names, `paint` the rule
 * for fill and stroke, and `text` the elements that may hold text (none for an icon). Text is kept as it is written,
 * as a string child; an entity or character reference is refused, so a figure's words are exactly its bytes.
 */
function parseTree(source, name, { paint, elements, attributes: allowed, text }) {
  const fail = message => { throw new Error(`${name}: ${message}`); };
  let at = 0;
  const skip = () => {
    for (;;) {
      while (/\s/.test(source[at] ?? '')) at += 1;
      if (source.startsWith('<!--', at)) { const end = source.indexOf('-->', at); if (end < 0) fail('unterminated comment'); at = end + 3; }
      else return;
    }
  };
  const element = () => {
    skip();
    const open = /^<([a-zA-Z][\w-]*)/.exec(source.slice(at));
    if (!open) fail(`expected an element at offset ${at}`);
    const tag = open[1];
    if (!elements.has(tag)) fail(`element <${tag}> is not allowed`);
    at += open[0].length;
    const attributes = {};
    for (;;) {
      while (/\s/.test(source[at])) at += 1;
      if (source.startsWith('/>', at)) { at += 2; return [tag, attributes, []]; }
      if (source[at] === '>') { at += 1; break; }
      const attribute = /^([a-zA-Z][\w:-]*)="([^"<>]*)"/.exec(source.slice(at));
      if (!attribute) fail(`malformed attribute in <${tag}> at offset ${at}`);
      const [, key, value] = attribute;
      if (!allowed.has(key)) fail(`attribute ${key} is not allowed`);
      if ((key === 'fill' || key === 'stroke') && !paint.test(value)) fail(`${key}="${value}" is not an allowed paint (${paint.source})`);
      if (key in attributes) fail(`attribute ${key} repeated`);
      attributes[key] = value;
      at += attribute[0].length;
    }
    const children = [];
    for (;;) {
      if (text.has(tag)) {
        const end = source.indexOf('<', at);
        const words = source.slice(at, end < 0 ? source.length : end);
        if (words.includes('&')) fail(`a character reference is not allowed in <${tag}>`);
        // Line breaks and indents between elements are layout of the file, not words.
        if (words && !/^\s*\n\s*$/.test(words)) children.push(words);
        at += words.length;
      } else skip();
      if (source.startsWith(`</${tag}>`, at)) { at += tag.length + 3; return [tag, attributes, children]; }
      if (source[at] !== '<') fail(`text content is not allowed in <${tag}>`);
      children.push(element());
    }
  };
  const root = element();
  skip();
  if (at !== source.length) fail('content after the root element');
  if (root[0] !== 'svg') fail('the root element must be <svg>');
  if (!/^0 0 \d+(\.\d+)? \d+(\.\d+)?$/.test(root[1].viewBox ?? '')) fail('the root needs a viewBox "0 0 w h"');
  return root;
}

/** Reads every UI icon, sorted by name. */
export function readIcons(dir = ownDir) {
  return readdirSync(dir).filter(file => file.endsWith('.svg') && !NOT_UI_ICONS.has(file)).sort().map(file => {
    const source = readFileSync(resolve(dir, file), 'utf8');
    const note = NOTE.exec(source)?.[1];
    if (!note) throw new Error(`${file}: the first line must be <!-- Function: ... -->`);
    const [, attributes, children] = parseSvg(source, file);
    const { xmlns, viewBox, width, height, ...paint } = attributes;
    void xmlns; void width; void height;
    return { name: file.replace(/\.svg$/, ''), file, note, viewBox, paint, children };
  });
}

/**
 * Our own artwork (#94): the illustrations and decoration of whole screens, in `src/assets/own/artwork`. Each file
 * carries the same function note as an icon, then a `<!-- Drawn by: ... -->` line naming who drew it, and passes the
 * same element and attribute checks; unlike an icon it keeps its own colours (six-digit hex only).
 */
export const artworkDir = resolve(ownDir, 'artwork');

export function readArtwork(dir = artworkDir) {
  return readdirSync(dir).filter(file => file.endsWith('.svg')).sort().map(file => {
    const source = readFileSync(resolve(dir, file), 'utf8');
    const note = NOTE.exec(source)?.[1];
    if (!note) throw new Error(`${file}: the first line must be <!-- Function: ... -->`);
    const author = AUTHOR.exec(source)?.[1];
    if (!author) throw new Error(`${file}: the second line must be <!-- Drawn by: ... -->`);
    const [, attributes, children] = parseSvg(source, file, ARTWORK_PAINT);
    const { xmlns, viewBox, width, height, ...paint } = attributes;
    void xmlns; void width; void height;
    return { name: file.replace(/\.svg$/, ''), file, note, author, viewBox, paint, children };
  });
}

/** The generated artwork module. */
export function artworkModule(artwork) {
  const entries = artwork.map(item => `  ${JSON.stringify(item.name)}: ${JSON.stringify({ viewBox: item.viewBox, note: item.note, paint: item.paint, nodes: item.children })},`);
  return [
    '// Generated by app/scripts/icons.mjs from src/assets/own/artwork/*.svg. Do not edit; run `pnpm gen`.',
    "import type { IconData } from './icons';",
    'export const artwork = {',
    ...entries,
    '} satisfies Record<string, IconData>;',
    'export type ArtworkName = keyof typeof artwork;',
    '',
  ].join('\n');
}

/**
 * The figures of the reference sheet (#377): `src/assets/own/reference/<name>.svg`, our own grayscale diagrams with
 * their labels. Each file is a figure in the closed subset of ADR 0008 (`tools/apcy/svg_safe.py`, run over them by
 * `tests/test_reference_figures.py`), so it holds no comment: its first element is a `<title>` that says what it shows.
 * Here each one is read into the same node tree the icons use, text included, for the sheet to draw inline: gray paint
 * only, and only the elements and attributes the figures need. The title is for the file's reader and is left out; the
 * sheet names each figure in its own words.
 */
export const referenceDir = resolve(ownDir, 'reference');
const FIGURE_ELEMENTS = new Set(['svg', 'title', 'path', 'circle', 'rect', 'line', 'polyline', 'polygon', 'ellipse', 'text', 'tspan']);
const FIGURE_ATTRIBUTES = new Set([...ATTRIBUTES, 'role', 'font-family', 'font-style', 'font-size', 'text-anchor']);
const FIGURE_TEXT = new Set(['title', 'text', 'tspan']);
/** svg_safe's grays: #rgb or #rrggbb with equal channels, or none. */
const FIGURE_PAINT = /^(none|#([0-9a-f])\2\2|#([0-9a-f]{2})\3\3)$/;

export function parseFigure(source, name = 'figure') {
  return parseTree(source, name, { paint: FIGURE_PAINT, elements: FIGURE_ELEMENTS, attributes: FIGURE_ATTRIBUTES, text: FIGURE_TEXT });
}

export function readReferenceFigures(dir = referenceDir) {
  return readdirSync(dir).filter(file => file.endsWith('.svg')).sort().map(file => {
    const [, attributes, children] = parseFigure(readFileSync(resolve(dir, file), 'utf8'), file);
    const [first] = children;
    if (!Array.isArray(first) || first[0] !== 'title' || typeof first[2][0] !== 'string') throw new Error(`${file}: the first element must be a <title>`);
    const { viewBox, width, height } = attributes;
    if (viewBox !== `0 0 ${width} ${height}`) throw new Error(`${file}: the viewBox must be "0 0 width height"`);
    return { name: file.replace(/\.svg$/, ''), file, title: first[2].join(''), viewBox, width: Number(width), height: Number(height),
      children: children.slice(1) };
  });
}

/** The generated reference figure module. */
export function referenceModule(figures) {
  const entries = figures.map(item => `  ${JSON.stringify(item.name)}: ${JSON.stringify({ viewBox: item.viewBox, width: item.width, height: item.height, nodes: item.children })},`);
  return [
    '// Generated by app/scripts/icons.mjs from src/assets/own/reference/*.svg. Do not edit; run `pnpm gen`.',
    'export type FigureNode = [tag: string, attributes: Record<string, string>, children: (FigureNode | string)[]];',
    'export type FigureData = { viewBox: string; width: number; height: number; nodes: FigureNode[] };',
    'export const referenceFigures = {',
    ...entries,
    '} satisfies Record<string, FigureData>;',
    'export type ReferenceFigureName = keyof typeof referenceFigures;',
    '',
  ].join('\n');
}

/** The generated TypeScript module. */
export function iconModule(icons) {
  const entries = icons.map(icon => `  ${JSON.stringify(icon.name)}: ${JSON.stringify({ viewBox: icon.viewBox, note: icon.note, paint: icon.paint, nodes: icon.children })},`);
  return [
    '// Generated by app/scripts/icons.mjs from src/assets/own/*.svg. Do not edit; run `pnpm gen`.',
    'export type IconNode = [tag: string, attributes: Record<string, string>, children: IconNode[]];',
    'export type IconData = { viewBox: string; note: string; paint: Record<string, string>; nodes: IconNode[] };',
    'export const icons = {',
    ...entries,
    '} satisfies Record<string, IconData>;',
    'export type IconName = keyof typeof icons;',
    '',
  ].join('\n');
}

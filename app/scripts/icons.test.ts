import { readFileSync, readdirSync } from 'node:fs';
import { resolve } from 'node:path';
import { describe, expect, it } from 'vitest';
import {
  artworkDir, artworkModule, iconModule, NOT_UI_ICONS, ownDir, parseFigure, parseSvg, readArtwork, readIcons, readReferenceFigures, referenceDir,
  referenceModule,
} from './icons.mjs';
import type { FigureNode } from './icons.mjs';

const files = readdirSync(ownDir);
const readme = readFileSync(resolve(ownDir, 'README.md'), 'utf8');

describe('our own icons (src/assets/own)', () => {
  it('holds SVG drawings, their README and the artwork and reference folders only: no raster, no other kind of file', () => {
    expect(files.filter(file => !/\.svg$/.test(file) && !['README.md', 'artwork', 'reference'].includes(file))).toEqual([]);
    expect(readdirSync(artworkDir).filter(file => !/\.svg$/.test(file))).toEqual([]);
    expect(readdirSync(referenceDir).filter(file => !/\.svg$/.test(file))).toEqual([]);
  });

  it('gives every UI icon a one-line function note, a viewBox and only plain vector content', () => {
    const icons = readIcons();
    expect(icons.length).toBe(files.filter(file => file.endsWith('.svg')).length - NOT_UI_ICONS.size);
    for (const icon of icons) {
      expect(icon.note.length, icon.file).toBeGreaterThan(10);
      expect(icon.note).not.toMatch(/\n/);
      expect(icon.viewBox).toMatch(/^0 0 \d+(\.\d+)? \d+(\.\d+)?$/);
    }
  });

  it('lists every drawing, the app icon included, with its function in the README', () => {
    for (const file of files.filter(name => name.endsWith('.svg'))) expect(readme, file).toMatch(new RegExp(`^\\| \`${file.replace('.', '\\.')}\` \\| \\S`, 'm'));
    for (const icon of readIcons()) expect(readme).toContain(`| \`${icon.file}\` | ${icon.note} |`);
  });

  it('keeps the app icon an SVG of our own that parses as a plain drawing', () => {
    const source = readFileSync(resolve(ownDir, 'app-icon.svg'), 'utf8');
    expect(source).not.toMatch(/<image|<text|<script|<foreignObject|href=|data:/);
    expect(source).toMatch(/viewBox="0 0 512 512"/);
  });

  it('refuses raster, links, script, text and foreign paint', () => {
    for (const bad of [
      '<svg viewBox="0 0 1 1"><image href="x.png"/></svg>',
      '<svg viewBox="0 0 1 1"><script/></svg>',
      '<svg viewBox="0 0 1 1"><path d="M0 0" fill="#ff0000"/></svg>',
      '<svg viewBox="0 0 1 1"><path d="M0 0" onclick="x"/></svg>',
      '<svg viewBox="0 0 1 1">text</svg>',
      '<svg><path d="M0 0"/></svg>',
    ]) expect(() => parseSvg(bad, 'bad.svg'), bad).toThrow(/bad\.svg/);
    expect(parseSvg('<svg viewBox="0 0 2 2"><path d="M0 0" stroke="currentColor"/></svg>')[0]).toBe('svg');
  });

  it('matches the generated module', () => {
    expect(readFileSync(resolve(ownDir, '..', 'generated', 'icons.ts'), 'utf8')).toBe(iconModule(readIcons()));
  });
});

describe('our own screen artwork (src/assets/own/artwork, #94)', () => {
  const artwork = readArtwork();

  it('holds the completion illustration and motif', () => {
    expect(artwork.map(item => item.file)).toEqual(['completion-illustration.svg', 'completion-motif.svg']);
  });

  it('gives each drawing a function note and a note of who drew it, both repeated in the README', () => {
    for (const item of artwork) {
      expect(item.note.length, item.file).toBeGreaterThan(10);
      expect(item.author, item.file).toMatch(/^Claude \(Opus 5\.5\), the implementation agent for issue #94/);
      expect(readme).toContain(`| \`artwork/${item.file}\` | ${item.note} | ${item.author} |`);
    }
  });

  it('is plain vector content with no raster, link, script, text or embedded data', () => {
    for (const item of artwork) {
      const source = readFileSync(resolve(artworkDir, item.file), 'utf8');
      expect(source, item.file).not.toMatch(/<image|<text|<script|<foreignObject|<style|href=|data:|url\(/);
      expect(item.viewBox).toMatch(/^0 0 \d+ \d+$/);
    }
  });

  it('keeps its own hex colours but refuses named, rgb() and currentColor paint, and a missing author line', () => {
    expect(() => parseSvg('<svg viewBox="0 0 1 1"><path d="M0 0" fill="#1b2264"/></svg>', 'art.svg', /^(none|#[0-9a-f]{6})$/)).not.toThrow();
    for (const paint of ['red', 'rgb(1,2,3)', 'currentColor', 'url(#g)'])
      expect(() => parseSvg(`<svg viewBox="0 0 1 1"><path d="M0 0" fill="${paint}"/></svg>`, 'art.svg', /^(none|#[0-9a-f]{6})$/), paint).toThrow(/art\.svg/);
    expect(() => readArtwork(ownDir)).toThrow(/Drawn by/);
  });

  it('matches the generated module', () => {
    expect(readFileSync(resolve(ownDir, '..', 'generated', 'artwork.ts'), 'utf8')).toBe(artworkModule(artwork));
  });
});

describe('our own reference sheet figures (src/assets/own/reference, #377)', () => {
  const figures = readReferenceFigures();
  type Node = FigureNode | string;
  const texts = (nodes: Node[]): string[] => nodes.flatMap(node => typeof node === 'string' ? [node] : texts(node[2]));
  const fills = (nodes: Node[]): string[] => nodes.flatMap(node => typeof node === 'string' ? []
    : [node[1].fill].filter((value): value is string => !!value).concat(fills(node[2])));

  it('lists every figure with what it shows in the README', () => {
    for (const figure of figures) expect(readme).toContain(`| \`reference/${figure.file}\` | ${figure.title} |`);
  });

  it('opens each figure with its title and sizes it by its own viewBox', () => {
    for (const figure of figures) {
      expect(figure.title.length, figure.file).toBeGreaterThan(10);
      expect(figure.viewBox).toBe(`0 0 ${figure.width} ${figure.height}`);
      expect(figure.children.some(node => node[0] === 'title'), figure.file).toBe(false);
    }
  });

  it('labels with plain letters, digits and symbols, in a serif face', () => {
    const labels = figures.flatMap(figure => texts(figure.children));
    expect(labels.length).toBeGreaterThan(20);
    for (const label of labels) expect(label).toMatch(/^[a-zA-Zℓ0-9°√ ]+$/);
    const raw = figures.map(figure => readFileSync(resolve(referenceDir, figure.file), 'utf8')).join('');
    expect(raw.match(/<text /g)?.length).toBe(raw.match(/<text [^>]*font-family="serif"/g)?.length);
  });

  it('fills only with the grays the forced-colours rules know (ReferencePanel.css), which take every stroke', () => {
    const css = readFileSync(resolve(ownDir, '..', '..', 'screens', 'frame', 'ReferencePanel.css'), 'utf8');
    for (const fill of new Set(figures.flatMap(figure => fills(figure.children)))) if (fill !== 'none') expect(css, fill).toContain(`[fill="${fill}"]`);
  });

  it('refuses colour, links, script, character references and text outside a text element', () => {
    for (const bad of [
      '<svg viewBox="0 0 1 1"><path d="M0 0" fill="#ff0000"/></svg>',
      '<svg viewBox="0 0 1 1"><path d="M0 0" fill="#123456"/></svg>',
      '<svg viewBox="0 0 1 1"><path d="M0 0" stroke="currentColor"/></svg>',
      '<svg viewBox="0 0 1 1"><image href="x.png"/></svg>',
      '<svg viewBox="0 0 1 1"><script/></svg>',
      '<svg viewBox="0 0 1 1"><text>a &amp; b</text></svg>',
      '<svg viewBox="0 0 1 1"><path d="M0 0">r</path></svg>',
      '<svg viewBox="0 0 1 1">r</svg>',
    ]) expect(() => parseFigure(bad, 'bad.svg'), bad).toThrow(/bad\.svg/);
    expect(parseFigure('<svg viewBox="0 0 2 2"><text fill="#111">r</text></svg>')).toEqual(['svg', { viewBox: '0 0 2 2' }, [['text', { fill: '#111' }, ['r']]]]);
  });

  it('matches the generated module', () => {
    expect(readFileSync(resolve(ownDir, '..', 'generated', 'reference-figures.ts'), 'utf8')).toBe(referenceModule(figures));
  });
});

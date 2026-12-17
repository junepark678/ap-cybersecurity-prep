import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { describe, expect, it } from 'vitest';
import { ALL_SYMBOLS, codePoint, SYMBOLS, symbolCategoryNames, symbolsIn } from './symbols';

type Face = { unicodeRange: string };
const manifest = JSON.parse(readFileSync(resolve(import.meta.dirname, '..', 'assets', 'fonts', 'fonts.json'), 'utf8')) as
  { roles: Record<string, { faces: Face[] }> };
// The response box draws in the reading face, then the symbol face (DEC-57, --font-reading).
const ranges = ['reading', 'symbols'].flatMap(role => manifest.roles[role].faces).flatMap(face => face.unicodeRange.split(','))
  .map(range => range.replace('U+', '').split('-').map(hex => Number.parseInt(hex, 16)))
  .map(([from, to]) => [from, to ?? from] as const);
const covered = (char: string) => ranges.some(([from, to]) => char.codePointAt(0)! >= from && char.codePointAt(0)! <= to);

describe('special-character table (UI-FRQ-08)', () => {
  it('offers the documented categories, All first', () => {
    expect(Object.keys(symbolCategoryNames)).toEqual(['all', 'common', 'currency', 'greek', 'latin', 'mathematical', 'arrows', 'text']);
    for (const category of Object.keys(SYMBOLS) as (keyof typeof SYMBOLS)[]) expect(SYMBOLS[category].length, category).toBeGreaterThan(10);
    expect(symbolsIn('all')).toBe(ALL_SYMBOLS);
  });

  it('draws every glyph from a vendored face, offline', () => {
    const missing = ALL_SYMBOLS.filter(glyph => !covered(glyph.char)).map(glyph => `${glyph.char} ${codePoint(glyph.char)}`);
    expect(missing).toEqual([]);
  });

  it('lists each glyph once per category, one character each, with one consistent name', () => {
    const names = new Map<string, string>();
    for (const [category, glyphs] of Object.entries(SYMBOLS)) {
      expect(new Set(glyphs.map(g => g.char)).size, category).toBe(glyphs.length);
      for (const glyph of glyphs) {
        expect([...glyph.char], glyph.name).toHaveLength(1);
        expect(glyph.char).not.toMatch(/[\p{Cc}\p{Cf}\s]/u);
        expect(names.get(glyph.char) ?? glyph.name, glyph.char).toBe(glyph.name);
        names.set(glyph.char, glyph.name);
      }
    }
    expect(new Set(ALL_SYMBOLS.map(g => g.char)).size).toBe(ALL_SYMBOLS.length);
  });

  it('writes code points as U+ and at least four hex digits', () => {
    expect(codePoint('α')).toBe('U+03B1');
    expect(codePoint('$')).toBe('U+0024');
    expect(codePoint('₿')).toBe('U+20BF');
  });
});

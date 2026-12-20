import { describe, expect, it } from 'vitest';
import corpus from './math-corpus.json';
import { checkMathText, checkTex, parseTex, splitMath, type MathNode } from './math';

describe('closed TeX subset: the shared corpus (#342, ADR 0005)', () => {
  it.each(corpus.accept)('accepts $name', ({ tex }) => {
    expect(checkTex(tex)).toBeNull();
  });

  it.each(corpus.reject)('rejects $name', (entry) => {
    const problem = checkTex(entry.tex);
    expect(problem?.code).toBe(entry.code);
    // Offsets are UTF-16 units into the formula, the same in the compiler.
    if ('at' in entry) expect(problem?.at).toBe(entry.at);
  });

  it.each(corpus.text)('content string: $name', (entry) => {
    const problem = checkMathText(entry.text);
    if (entry.code === null) {
      expect(problem).toBeNull();
      const split = splitMath(entry.text);
      expect(split.ok && split.segments.filter(segment => segment.kind === 'math')).toHaveLength(entry.formulas as number);
    } else {
      expect(problem?.code).toBe(entry.code);
      if ('at' in entry) expect(problem?.at).toBe(entry.at);
    }
  });

  it('counts positions in UTF-16 units, as the compiler does', () => {
    expect(checkMathText('\u{1d400} \\(\\color{x}\\)')).toMatchObject({ code: 'math.unsupported', at: 5 });
  });
});

const parsed = (tex: string): MathNode => {
  const result = parseTex(tex);
  if (!result.ok) throw new Error(result.problem.detail);
  return result.node;
};

describe('closed TeX subset: structure', () => {
  it('reads a number as one token but a script or bare argument as one digit', () => {
    expect(parsed('x^23')).toEqual({ t: 'row', items: [
      { t: 'scripts', base: { t: 'mi', text: 'x' }, sup: { t: 'mn', text: '2' } }, { t: 'mn', text: '3' },
    ] });
    expect(parsed('\\frac12')).toEqual({ t: 'frac', num: { t: 'mn', text: '1' }, den: { t: 'mn', text: '2' } });
    expect(parsed('3.25')).toEqual({ t: 'mn', text: '3.25' });
  });

  it('puts limits on sums and limit functions, and beside integrals', () => {
    expect(parsed('\\sum_{n=1}^{3}')).toMatchObject({ t: 'scripts', base: { t: 'mo', text: '∑', role: 'large', limits: true } });
    expect(parsed('\\int_0^1')).toMatchObject({ t: 'scripts', base: { t: 'mo', text: '∫', role: 'large', limits: false } });
    expect(parsed('\\lim_{x\\to 0}')).toMatchObject({ t: 'scripts', base: { t: 'fn', name: 'lim', limits: true } });
  });

  it('gathers primes into the superscript', () => {
    expect(parsed("f''")).toEqual({ t: 'scripts', base: { t: 'mi', text: 'f' }, sup: { t: 'row', items: [
      { t: 'mo', text: '′', role: 'ord' }, { t: 'mo', text: '′', role: 'ord' },
    ] } });
    expect(parsed("y'^2")).toMatchObject({ sup: { t: 'row', items: [{ text: '′' }, { t: 'mn', text: '2' }] } });
  });

  it('builds matrices and cases row by row, ignoring a trailing row break', () => {
    const node = parsed('\\begin{bmatrix} 1 & 2 \\\\ 3 & 4 \\\\ \\end{bmatrix}');
    expect(node).toMatchObject({ t: 'table', env: 'bmatrix' });
    expect(node.t === 'table' && node.rows.map(row => row.length)).toEqual([2, 2]);
    const cases = parsed('\\begin{cases} x & x \\ge 0 \\\\ -x & \\text{otherwise} \\end{cases}');
    expect(cases).toMatchObject({ t: 'table', env: 'cases', rows: [[{ t: 'mi' }, { t: 'row' }], [{ t: 'row' }, { t: 'mtext', text: 'otherwise' }]] });
  });

  it('keeps fences of \\left and \\right, with the invisible dot as an empty fence', () => {
    expect(parsed('\\left. x \\right|')).toEqual({ t: 'fenced', open: '', close: '|', body: { t: 'mi', text: 'x' } });
  });

  it('maps \\mathbb letters to their double-struck characters', () => {
    expect(parsed('\\mathbb{R}')).toEqual({ t: 'mi', text: 'ℝ' });
    expect(parsed('\\mathbb{A}')).toEqual({ t: 'mi', text: '\u{1d538}' });
  });

  it('reports the offending command', () => {
    expect(checkTex('x + \\mathcal{L}')).toEqual({ code: 'math.unsupported', at: 4, detail: '\\mathcal' });
  });

  it('splits prose and formulas, keeping each formula\'s source with its delimiters', () => {
    expect(splitMath('Let \\(x\\) and \\[y\\].')).toEqual({ ok: true, segments: [
      { kind: 'text', text: 'Let ', start: 0 },
      { kind: 'math', display: false, tex: 'x', source: '\\(x\\)', start: 4 },
      { kind: 'text', text: ' and ', start: 9 },
      { kind: 'math', display: true, tex: 'y', source: '\\[y\\]', start: 14 },
      { kind: 'text', text: '.', start: 19 },
    ] });
  });
});

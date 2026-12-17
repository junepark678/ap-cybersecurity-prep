// @vitest-environment jsdom
// Marks as a rendering input (#84): runs cut at mark edges, drawn by Preact, with the #77 contract intact.
import { h, render } from 'preact';
import { afterEach, describe, expect, it } from 'vitest';
import type { ContentBlock } from '../content/types';
import { Blocks } from './Blocks';
import { MARK_ATTRIBUTE, OFFSET_ATTRIBUTE, runsOf, scopeText, type TextMark } from './dom-contract';
import { piecesOf } from './marks';
import { planBlocks, planText, type Run } from './plan';

const run: Run = { kind: 'text', text: 'abcdefghij', start: 10 };
const mark = (id: string, start: number, end: number, rest: Partial<TextMark> = {}): TextMark => ({ id, start, end, colour: 'yellow', underline: 'none', ...rest });

describe('piecesOf', () => {
  it('leaves a run no mark touches alone', () => {
    expect(piecesOf(run, [])).toBeNull();
    expect(piecesOf(run, [mark('1', 0, 10), mark('2', 20, 30)])).toBeNull();
  });

  it('cuts at every mark edge inside the run and lists the marks over each piece in the order given', () => {
    const pieces = piecesOf(run, [mark('1', 5, 15), mark('2', 13, 18), mark('3', 19, 40)])!;
    expect(pieces.map((piece) => [piece.start, piece.text, piece.marks.map((item) => item.id)])).toEqual([
      [10, 'abc', ['1']], [13, 'de', ['1', '2']], [15, 'fgh', ['2']], [18, 'i', []], [19, 'j', ['3']],
    ]);
  });

  it('skips marks that cannot be drawn and never splits a surrogate pair', () => {
    expect(piecesOf(run, [mark('1', 14, 14), mark('2', 15, 12), mark('3', 1.5, 12)])).toBeNull();
    const emoji: Run = { kind: 'text', text: 'a\u{1F511}b', start: 0 }; // a, a key (two code units), b
    expect(piecesOf(emoji, [mark('1', 2, 3)])!.map((piece) => [piece.text, piece.marks.length])).toEqual([['a', 0], ['\u{1F511}', 1], ['b', 0]]);
  });
});

describe('<Blocks marks>', () => {
  const blocks: ContentBlock[] = [
    { type: 'paragraph', text: ['Read ', { code: 'auth.log' }, ' and ', { em: 'compare' }, ' rows.'] },
    { type: 'log', rows: [{ n: 3, text: 'row three' }, { n: 4, text: 'row four' }] },
  ];
  const text = planText(planBlocks(blocks));
  const host = document.createElement('div');
  afterEach(() => { render(null, host); host.remove(); });
  const draw = (marks?: TextMark[]) => { document.body.append(host); render(h(Blocks, { blocks, scope: 'ex-q01.stem', exam: 'fx-full', marks }), host); return host.firstElementChild!; };

  it('draws unmarked content exactly as without the prop', () => {
    const markup = (element: Element) => new XMLSerializer().serializeToString(element);
    const plain = markup(draw());
    expect(markup(draw([]))).toBe(plain);
    expect(markup(draw([mark('1', 0, 0)]))).toBe(plain);
    expect(plain).toContain('data-apcy-o="0"');
  });

  it('wraps each marked piece, nesting a later mark inside an earlier one, and keeps the offsets contract', () => {
    const scope = draw([mark('1', text.indexOf('log'), text.indexOf('row four') + 3, { colour: 'blue' }), mark('2', text.indexOf('and'), text.indexOf('compare') + 4, { underline: 'solid', active: true })]);
    expect(scopeText(scope)).toBe(text);
    let at = 0;
    for (const item of runsOf(scope)) { expect(item.start).toBe(at); at = item.end; }
    const marks = Array.from(scope.querySelectorAll(`[${MARK_ATTRIBUTE}]`));
    expect(marks.every((element) => element.tagName === 'MARK' && element.querySelectorAll(`[${OFFSET_ATTRIBUTE}]`).length === 1)).toBe(true);
    const join = (id: string) => marks.filter((element) => element.getAttribute(MARK_ATTRIBUTE) === id).map((element) => element.textContent).join('');
    expect(join('1')).toBe(text.slice(text.indexOf('log'), text.indexOf('row four') + 3));
    expect(join('2')).toBe(text.slice(text.indexOf('and'), text.indexOf('compare') + 4));
    const inner = scope.querySelector(`[${MARK_ATTRIBUTE}="1"] > [${MARK_ATTRIBUTE}="2"]`)!;
    expect(inner.className).toBe('Mark Mark--yellow Mark--underline Mark--active');
    expect(inner.parentElement!.className).toBe('Mark Mark--blue');
    // The run element keeps its look: the chip and the emphasis still hold their pieces.
    expect(scope.querySelector('.Blocks__chip')!.textContent).toBe('auth.log');
    expect(scope.querySelector('.Blocks__chip')!.hasAttribute(OFFSET_ATTRIBUTE)).toBe(false);
    expect(scope.querySelector('.Log__n')!.textContent).toBe('');
  });
});

// @vitest-environment jsdom
import { h, render } from 'preact';
import { act } from 'preact/test-utils';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { LineValue, lineId, useLines, type Lines } from './line';

/** The rows' parts on a page that is no calculator (#717). */
describe('lines on their own', () => {
  let host: HTMLElement | null = null;
  afterEach(() => { if (host) { render(null, host); host.remove(); host = null; } });

  it('reads the lines together: a number at the end of one, a curve of another', async () => {
    let seen: Lines | null = null;
    function Paper({ texts }: { texts: readonly string[] }) {
      seen = useLines(texts, 'radians');
      const second = seen.lines[1]!.shown;
      return second.kind === 'value' ? h(LineValue, { value: second.value, look: 'phone' }) : null;
    }
    host = document.body.appendChild(document.createElement('div'));
    await act(() => { render(h(Paper, { texts: ['a=3', '2a+1/2', 'y=ax^2', '2+'] }), host!); });
    await vi.waitFor(() => expect(seen!.lines[1]!.shown).toEqual({ kind: 'value', value: 6.5 }));
    const lines = seen as unknown as Lines;
    expect(lines.lines.map(line => line.id)).toEqual([0, 1, 2, 3].map(lineId));
    // A number that is only stated shows nothing; a curve shows nothing and is drawn; an unfinished line is a problem.
    expect(lines.lines[0]!.shown.kind).toBe('none');
    expect(lines.lines[2]).toMatchObject({ curve: true, shown: { kind: 'none' } });
    expect(lines.lines[3]!.shown.kind).toBe('problem');
    // The graph has every line, the one that is only a number hidden.
    expect(lines.rows.map(row => [row.id, row.visible])).toEqual([['e1', true], ['e2', false], ['e3', true], ['e4', true]]);
    const number = host.querySelector('.WkLine[data-look="phone"] .WkResult')!;
    expect(number.getAttribute('data-value')).toBe('6.5');
    expect(number.tagName).toBe('BUTTON');
  });
});

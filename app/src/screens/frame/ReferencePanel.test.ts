// @vitest-environment jsdom
import { h, render } from 'preact';
import { act } from 'preact/test-utils';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { referenceFigures } from '../../assets/generated/reference-figures';
import { checkMathText, splitMath } from '../../content/math';
import { referenceText, type ReferenceTextKey } from '../../text/reference';
import { BOTH_DOCK, REFERENCE_SHEET, ReferencePanel, useReferenceTool, type ReferenceTool } from './ReferencePanel';

let host: HTMLElement;
beforeEach(() => { host = document.body.appendChild(document.createElement('div')); });
afterEach(() => {
  act(() => render(null, host));
  host.remove();
  vi.unstubAllGlobals();
});

const entries = REFERENCE_SHEET.flatMap(group => group.entries);
const keys = (): ReferenceTextKey[] => [
  'title', 'close', 'contents', 'lead',
  ...REFERENCE_SHEET.flatMap(group => [group.heading, ...group.entries.flatMap(entry => [entry.name, entry.description, ...entry.lines])]),
];

describe('the reference sheet\'s content (#377)', () => {
  it('lists the reference content of the certified spec (specs/sat/blueprint.md), each rule once', () => {
    // The rules, not the notes that say them again in words.
    const formulas = entries.flatMap(entry => entry.lines.filter(line => !line.endsWith('Note')).map(line => referenceText[line]))
      .flatMap(line => { const split = splitMath(line); return split.ok ? split.segments.filter(segment => segment.kind === 'math').map(segment => segment.tex) : []; });
    expect(formulas).toEqual([
      'A = \\ell w', 'A = \\frac{1}{2}bh', 'A = \\pi r^2', 'C = 2\\pi r',
      'a^2 + b^2 = c^2', 'x', 'x\\sqrt{3}', '2x', 's', 's', 's\\sqrt{2}',
      'V = \\ell wh', 'V = \\pi r^2 h', 'V = \\frac{4}{3}\\pi r^3', 'V = \\frac{1}{3}\\pi r^2 h', 'V = \\frac{1}{3}\\ell wh',
      '2\\pi', 'a + b + c = 180',
    ]);
    expect(referenceText.fullTurnRule).toMatch(/360°/);
  });

  it('writes every formula in the math subset (ADR 0005), and uses every word of its text once', () => {
    for (const key of keys()) expect(checkMathText(referenceText[key]), key).toBeNull();
    expect(new Set(keys()).size).toBe(keys().length);
    expect([...new Set(keys())].sort()).toEqual(Object.keys(referenceText).sort());
  });

  it('draws each figure once, from our own drawings, and names it in words', () => {
    expect(entries.map(entry => entry.figure).sort()).toEqual(Object.keys(referenceFigures).sort());
    for (const entry of entries) expect(referenceText[entry.description].length, entry.id).toBeGreaterThan(30);
  });
});

describe('the reference sheet\'s panel (#377)', () => {
  it('is a non-modal dialog named by its title, with the sheet focused on opening, and figures named in words', () => {
    let closed = 0;
    act(() => { render(h(ReferencePanel, { onClose: () => { closed += 1; } }), host); });
    const dialog = host.querySelector<HTMLElement>('[role="dialog"]')!;
    expect(dialog.getAttribute('aria-modal')).toBe('false');
    expect(document.getElementById(dialog.getAttribute('aria-labelledby')!)!.textContent).toBe(referenceText.title);
    const body = host.querySelector<HTMLElement>('.RefPanel__body')!;
    expect(document.activeElement).toBe(body);
    expect([body.getAttribute('role'), body.getAttribute('aria-label'), body.tabIndex]).toEqual(['region', referenceText.contents, 0]);
    const figures = Array.from(host.querySelectorAll<HTMLElement>('.RefSheet__figure'));
    expect(figures.map(figure => figure.getAttribute('aria-label'))).toEqual(entries.map(entry => referenceText[entry.description]));
    for (const figure of figures) {
      expect(figure.getAttribute('role')).toBe('img');
      expect(figure.querySelector('svg')!.getAttribute('aria-hidden')).toBe('true');
      expect(figure.querySelector('image, use, foreignObject, script, [href]')).toBeNull();
    }
    expect(Array.from(host.querySelectorAll('h3')).map(heading => heading.textContent)).toEqual(REFERENCE_SHEET.map(group => referenceText[group.heading]));
    // Escape anywhere in it, and Close, close it.
    act(() => { body.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true, cancelable: true })); });
    act(() => { host.querySelector<HTMLButtonElement>(`button[aria-label="${referenceText.close}"]`)!.click(); });
    expect(closed).toBe(2);
  });
});

describe('the Reference tool (#377)', () => {
  let tool: ReferenceTool;
  function Host({ allowed, scope }: { allowed: boolean; scope: string | null }) {
    tool = useReferenceTool({ allowed, scope });
    return h('div', null, h('button', { type: 'button', id: 'reference', ref: tool.buttonRef, onClick: tool.toggle }, 'Reference'), tool.panel);
  }
  const draw = (allowed: boolean, scope: string | null) => act(() => { render(h(Host, { allowed, scope }), host); });
  const sheet = () => host.querySelector('.RefPanel');

  it('opens only where the part allows it, stays open from prompt to prompt, and returns focus to Reference on closing', () => {
    draw(false, 'A/m1');
    act(() => { tool.toggle(); });
    expect([tool.available, tool.open, sheet()]).toEqual([false, false, null]);
    draw(true, 'A/m1');
    act(() => { tool.toggle(); });
    expect(tool.open).toBe(true);
    expect(document.activeElement).toBe(host.querySelector('.RefPanel__body'));
    // A new prompt of the same part draws the host again: the sheet stays.
    draw(true, 'A/m1');
    expect(sheet()).not.toBeNull();
    act(() => { tool.close(); });
    expect(sheet()).toBeNull();
    expect(document.activeElement).toBe(host.querySelector('#reference'));
  });

  it('closes for a new part, a part without it, and a screen with no working part, and is closed on the way back', () => {
    for (const [allowed, scope] of [[true, 'A/m2'], [false, 'A/r1'], [true, null]] as const) {
      draw(true, 'A/m1');
      act(() => { if (!tool.open) tool.toggle(); });
      expect(tool.open).toBe(true);
      draw(allowed, scope);
      expect(sheet()).toBeNull();
      draw(true, 'A/m1');
      expect(tool.open).toBe(false);
    }
  });

  it('crowds the calculator only while open in a window narrower than the frame floor and the sheet together', () => {
    expect(BOTH_DOCK).toBe('(min-width: 1280px)');
    let wide = false;
    const listeners = new Set<() => void>();
    vi.stubGlobal('matchMedia', (query: string) => ({
      get matches() { return query === BOTH_DOCK && wide; },
      addEventListener: (_: string, listener: () => void) => { listeners.add(listener); },
      removeEventListener: (_: string, listener: () => void) => { listeners.delete(listener); },
    }));
    draw(true, 'A/m1');
    expect(tool.crowds).toBe(false);
    act(() => { tool.toggle(); });
    expect(tool.crowds).toBe(true);
    // The window widens past 1280 px: room for both.
    wide = true;
    act(() => { listeners.forEach(listener => listener()); });
    expect([tool.open, tool.crowds]).toEqual([true, false]);
    wide = false;
    act(() => { listeners.forEach(listener => listener()); });
    expect(tool.crowds).toBe(true);
    act(() => { tool.close(); });
    expect(tool.crowds).toBe(false);
  });
});

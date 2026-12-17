// @vitest-environment jsdom
import { h, render } from 'preact';
import { act } from 'preact/test-utils';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { annotationScope, type AnnotationPayload } from '../annotations';
import { rangeFor } from '../render';
import { HINT_MS } from '../screens/annotate';
import { full, harness } from '../testing/session-support';
import { text } from '../text/catalogue';
import { EngineContext } from './hooks';
import { SittingScreen } from './root';

/**
 * The annotate tool in the sitting screen over the real engine (#85): what reaches the engine, and when. Geometry,
 * colours and the two browser engines are e2e/annotate.spec.ts.
 */
let h0: ReturnType<typeof harness>;
let host: HTMLElement;
beforeEach(() => {
  h0 = harness();
  h0.start('I');
  host = document.body.appendChild(document.createElement('div'));
  const session = { takeRestoreWarning: () => false, recoveryFiles: () => [], continueHere: () => { throw new Error('Unexpected takeover'); } };
  act(() => { render(h(EngineContext.Provider, { value: h0.engine }, h(SittingScreen, { questions: full.pack, session })), host); });
});
afterEach(() => {
  act(() => render(null, host));
  host.remove();
  document.getSelection()?.removeAllRanges();
  vi.useRealTimers();
});

const $ = <E extends Element = HTMLElement>(selector: string) => host.querySelector<E>(selector);
const scope = (id: string) => $(`[data-apcy-scope="${id}"]`)!;
const annotate = () => $<HTMLButtonElement>('.ExamFrame__tool--annotate button')!;
const sheet = () => $('[role="dialog"].AnnotationSheet');
const notes = () => $<HTMLTextAreaElement>('.AnnotationSheet__notes')!;
const button = (label: string, root: ParentNode = host) =>
  Array.from(root.querySelectorAll<HTMLButtonElement>('button')).find(item => item.textContent === label || item.getAttribute('aria-label') === label)!;
const stored = (key: string) => h0.attempt().annotations[key] as AnnotationPayload | undefined;
const stem = annotationScope.stem(1);

function select(id: string, start: number, end: number) {
  const selection = document.getSelection()!;
  selection.removeAllRanges();
  selection.addRange(rangeFor(scope(id), start, end)!);
}
const click = (element: Element) => act(() => { element.dispatchEvent(new MouseEvent('click', { bubbles: true, cancelable: true, detail: 1 })); });
const key = (element: Element, name: string, code = name) => act(() => {
  element.dispatchEvent(new KeyboardEvent('keydown', { key: name, code, bubbles: true, cancelable: true }));
});
function type(value: string) {
  act(() => {
    notes().value = value;
    notes().dispatchEvent(new Event('input', { bubbles: true }));
  });
}

describe('the annotate tool in a Section I sitting', () => {
  it('DEC-47: without selected reading text it opens nothing and shows the hint for four seconds', () => {
    vi.useFakeTimers();
    click(annotate());
    expect(sheet()).toBeNull();
    expect($('.AnnotateHint[role="status"]')!.textContent).toBe(text.annotateNeedsSelection);
    act(() => { vi.advanceTimersByTime(HINT_MS); });
    expect($('.AnnotateHint[role="status"]')!.textContent).toBe('');
  });

  it('opens a provisional highlight as a dialog, writes nothing until Save, and saves style and note', () => {
    select('q1-stem', 0, 11);
    click(annotate());
    const dialog = sheet()!;
    expect(dialog.getAttribute('aria-labelledby')).toBeTruthy();
    expect(host.querySelector('#' + dialog.getAttribute('aria-labelledby'))!.textContent).toContain(text.sheetNew);
    expect(document.activeElement).toBe(notes());
    expect(annotate().getAttribute('aria-expanded')).toBe('true');
    expect(annotate().classList.contains('ToolButton--muted')).toBe(true);
    expect(annotate().classList.contains('ToolButton--open')).toBe(false);
    expect($('.ExamFrame__footer')!.hasAttribute('inert')).toBe(true);
    expect(scope('q1-stem').querySelector('mark.Blocks__mark--editing')).not.toBeNull();
    expect(button(text.deleteHighlight, dialog)).toBeUndefined();
    expect(stored(stem)).toBeUndefined();

    type('Check the port');
    click(dialog.querySelector('.AnnotationSheet__swatch')!);
    click(button(text.colourBlue, dialog));
    click(button(text.underline, dialog));
    expect(stored(stem)).toBeUndefined();
    click(button(text.save, dialog));
    expect(sheet()).toBeNull();
    expect(stored(stem)!.items).toEqual([expect.objectContaining({ order: 1, note: 'Check the port', style: { colour: 'blue', underline: true } })]);
    const mark = scope('q1-stem').querySelector('mark')!;
    expect(mark.className).toBe('Blocks__mark Blocks__mark--blue Blocks__mark--underline');
    expect(mark.getAttribute('tabindex')).toBe('0');
  });

  it('reopens a saved highlight by click, Enter and Space; Cancel and Escape keep it, Delete removes it (DEC-50, DEC-52)', () => {
    select('q1-stem', 0, 11);
    click(annotate());
    type('First');
    click(button(text.save, sheet()!));
    const mark = () => scope('q1-stem').querySelector<HTMLElement>('mark[data-apcy-start="1"]')!;

    click(mark());
    expect(sheet()!.textContent).toContain(text.sheetEdit);
    expect(notes().value).toBe('First');
    type('Changed');
    click(button(text.cancel, sheet()!));
    expect(stored(stem)!.items[0].note).toBe('First');

    key(mark(), 'Enter');
    type('Changed');
    click(button(text.underline, sheet()!));
    key(notes(), 'Escape');
    expect(sheet()).toBeNull();
    expect(stored(stem)!.items[0]).toMatchObject({ note: 'First', style: { underline: false } });
    expect(document.activeElement).toBe(mark());

    key(mark(), ' ', 'Space');
    click(button(text.deleteHighlight, sheet()!));
    expect(sheet()).toBeNull();
    expect(stored(stem)!.items).toEqual([]);
    expect(scope('q1-stem').querySelector('mark')).toBeNull();
  });

  it('discards a new draft on Cancel, CLOSE, Annotate again and a change of question (DEC-14, DEC-52)', () => {
    const dismissals: (() => void)[] = [
      () => click(button(text.cancel, sheet()!)),
      () => click(sheet()!.querySelector('.AnnotationSheet__close')!),
      () => click(annotate()),
      () => act(() => { h0.send({ type: 'next' }); }),
    ];
    for (const dismiss of dismissals) {
      if (h0.phase().kind === 'question' && (h0.phase() as { index: number }).index !== 0) act(() => { h0.send({ type: 'back' }); });
      select('q1-stem', 2, 9);
      click(annotate());
      expect(sheet()).not.toBeNull();
      dismiss();
      expect(sheet()).toBeNull();
      expect(host.querySelector('mark')).toBeNull();
    }
    expect(h0.attempt().annotations).toEqual({});
  });

  it('a click on a highlight inside an answer choice edits it without choosing the answer', () => {
    select('q1-option-B', 0, 4);
    click(annotate());
    click(button(text.save, sheet()!));
    expect(stored(annotationScope.choice(1, 'B'))!.items).toHaveLength(1);
    click(scope('q1-option-B').querySelector('mark')!);
    expect(sheet()).not.toBeNull();
    expect(h0.attempt().questions[1]?.selected ?? null).toBeNull();
  });

  it('the colour menu is keyboard operable and Escape closes the menu alone', () => {
    select('q1-stem', 0, 11);
    click(annotate());
    const swatch = sheet()!.querySelector<HTMLButtonElement>('.AnnotationSheet__swatch')!;
    click(swatch);
    const menu = sheet()!.querySelector('[role="menu"]')!;
    expect(document.activeElement?.getAttribute('data-colour')).toBe('yellow');
    key(document.activeElement!, 'ArrowDown');
    key(document.activeElement!, 'ArrowDown');
    expect(document.activeElement?.getAttribute('data-colour')).toBe('pink');
    key(document.activeElement!, 'End');
    key(document.activeElement!, 'Home');
    expect(document.activeElement?.getAttribute('data-colour')).toBe('yellow');
    key(menu, 'Escape');
    expect(sheet()).not.toBeNull();
    expect(sheet()!.querySelector('[role="menu"]')).toBeNull();
    expect(document.activeElement).toBe(swatch);
    expect(swatch.getAttribute('aria-label')).toBe('Highlight colour: Yellow');
  });
});

// @vitest-environment jsdom
import { h, render } from 'preact';
import { act } from 'preact/test-utils';
import { afterEach, beforeAll, describe, expect, it } from 'vitest';
import { captureSelection, saveAnnotation, defaultStyle } from '../annotations';
import { ANNOTATIONS_ATTRIBUTE, rangeFor, runsOf } from '../render';
import { practice } from '../testing/session-fixtures';
import { full, harness } from '../testing/session-support';
import { t, text } from '../text/catalogue';
import { EngineContext } from './hooks';
import { SittingScreen } from './root';

/**
 * The Section II working screen and its review page (#92) as the shell draws them, on the real engine in jsdom. Layout
 * (pane widths, scrolling, the reading rule) needs a browser and is in e2e/workspace.spec.ts.
 */
beforeAll(() => {
  const rect = { x: 0, y: 0, top: 0, left: 0, right: 0, bottom: 0, width: 0, height: 0, toJSON: () => ({}) } as DOMRect;
  Range.prototype.getClientRects = () => Object.assign([rect], { item: () => rect }) as unknown as DOMRectList;
  Range.prototype.getBoundingClientRect = () => rect;
  // jsdom has no layout; the grid's keep-in-view observer has nothing to observe.
  globalThis.ResizeObserver ??= class { observe() {} unobserve() {} disconnect() {} } as unknown as typeof ResizeObserver;
});

let host: HTMLElement | null = null;
afterEach(() => {
  if (host) act(() => { render(null, host!); });
  host?.remove();
  host = null;
});

function open(options = practice) {
  const run = harness(full.pack);
  run.start('II', options);
  host = document.body.appendChild(document.createElement('div'));
  const session = { takeRestoreWarning: () => false, recoveryFiles: () => [], continueHere: () => { throw new Error('Unexpected takeover'); } };
  act(() => { render(h(EngineContext.Provider, { value: run.engine }, h(SittingScreen, { questions: full.pack, session })), host!); });
  const root = host;
  const all = (selector: string) => [...root.querySelectorAll<HTMLElement>(selector)];
  const one = (selector: string) => root.querySelector<HTMLElement>(selector);
  const button = (name: string) => all('button').find(element => element.textContent?.trim() === name || element.getAttribute('aria-label') === name);
  const click = (element: HTMLElement | null | undefined) => {
    if (!element) throw new Error('nothing to click');
    act(() => { element.click(); });
  };
  const send = (command: Parameters<typeof run.send>[0]) => act(() => { run.send(command); });
  return { run, root, all, one, button, click, send };
}
const textOf = (doc: { paragraphs: { runs: { text: string }[] }[] }) => doc.paragraphs.map(p => p.runs.map(r => r.text).join('')).join('\n');

describe('the Section II workspace (#92, S8)', () => {
  it('draws All Sources and a tab per source, then the lead and five parts with their own boxes (DEC-54 to DEC-56)', () => {
    const s = open();
    const tabs = s.all('[role="tab"]');
    expect(tabs.map(tab => tab.textContent)).toEqual([text.allSources, ...full.pack.section2.sources.map((source, i) => t('sourceName', { number: i + 1, title: source.title }))]);
    expect(tabs.map(tab => tab.getAttribute('aria-selected'))).toEqual(['true', 'false', 'false', 'false', 'false', 'false', 'false']);
    expect(tabs.map(tab => tab.tabIndex)).toEqual([0, -1, -1, -1, -1, -1, -1]);
    expect(s.all('.SourceBlock').map(block => block.dataset.source)).toEqual(['S1', 'S2', 'S3', 'S4', 'S5', 'S6']);
    expect(s.all('.PartSection__heading').map(heading => heading.textContent)).toEqual(['Part A', 'Part B', 'Part C', 'Part D', 'Part E']);
    expect(s.all('.ResponseEditor__label').map(label => label.textContent)).toEqual(['A', 'B', 'C', 'D', 'E'].map(part => t('partResponse', { part })));
    expect(s.all('[contenteditable="true"]')).toHaveLength(5);
    // Subparts B(i) and B(ii) share part B's box.
    expect(s.all('[data-part-section="B"] .PartSection__sub').map(label => label.textContent)).toEqual(['(i)', '(ii)']);
    // The lead comes first in the right pane, then part A (DEC-20).
    const right = s.one('.SplitPanes__scroll--right')!;
    expect(right.querySelector('.PartsColumn')!.firstElementChild!.classList.contains('DirectionsLead')).toBe(true);
    expect(s.one('.SplitPanes__divider')!.getAttribute('aria-valuenow')).toBe('50');
    expect(s.one('.ExamFrame__title')!.textContent).toBe(text.sectionII);
    expect(s.button('Part A of E')).toBeTruthy();
    expect(s.button(text.back)).toBeUndefined();
    expect(s.button(text.next)).toBeTruthy();
    expect(s.one('.ExamFrame__content--panes')).not.toBeNull();
  });

  it('selects exactly one tab by click or by Left, Right, Home and End (DEC-55)', () => {
    const s = open();
    const tab = (index: number) => s.all('[role="tab"]')[index];
    const shown = () => s.all('.SourceBlock').map(block => block.dataset.source);
    s.click(tab(2));
    expect(shown()).toEqual(['S2']);
    const panel = s.one('[role="tabpanel"]')!;
    expect(panel.getAttribute('aria-labelledby')).toBe(tab(2).id);
    expect(tab(2).getAttribute('aria-controls')).toBe(panel.id);
    expect(s.all('[aria-selected="true"]')).toEqual([tab(2)]);
    const key = (name: string) => act(() => { s.one('[aria-selected="true"]')!.dispatchEvent(new KeyboardEvent('keydown', { key: name, bubbles: true })); });
    key('ArrowRight');
    expect(shown()).toEqual(['S3']);
    key('End');
    expect(shown()).toEqual(['S6']);
    key('ArrowRight');
    expect(shown()).toEqual(['S1', 'S2', 'S3', 'S4', 'S5', 'S6']);
    key('ArrowLeft');
    expect(shown()).toEqual(['S6']);
    key('Home');
    expect(s.all('[aria-selected="true"]').map(element => element.textContent)).toEqual([text.allSources]);
    expect(document.activeElement).toBe(tab(0));
  });

  it('draws a single reader on the last reading region through tab changes and editor jumps (DEC-53, UI-FRQ-15)', () => {
    const s = open();
    const activePane = () => {
      expect(s.one('.ExamFrame__contentOverlay')).toBeNull();
      return s.all('.LineReader').map(mask => mask.parentElement!.querySelector('.SplitPanes__scroll'));
    };
    expect(activePane()).toEqual([]);
    s.send({ type: 'setPref', key: 'lineReader', value: true });
    const first = s.one('[role="tabpanel"]');
    expect(activePane()).toEqual([first]);
    s.click(s.one('[data-tab="S2"]'));
    const left = s.one('[role="tabpanel"]');
    expect(left).not.toBe(first);
    expect(activePane()).toEqual([left]);
    s.click(s.button(text.next));
    expect(document.activeElement).toBe(s.one('#part-B-box'));
    expect(activePane()).toEqual([left]);
    const right = s.one('.SplitPanes__scroll--right')!;
    act(() => { right.focus(); });
    expect(activePane()).toEqual([right]);
    s.send({ type: 'openReview' });
    expect(activePane()).toEqual([]);
    expect(s.run.attempt().prefs.lineReader).toBe(true);
  });

  it('shares a source\'s saved highlight between its tab and All Sources (DEC-51, the #84 annotation API)', () => {
    const s = open();
    const scope = s.one(`[${ANNOTATIONS_ATTRIBUTE}="II:source:S2"]`)!;
    const runs = runsOf(scope);
    const all = runs.map(run => run.text.data).join('');
    const start = all.indexOf('10.0.0.2');
    const selection = document.getSelection()!;
    selection.removeAllRanges();
    selection.addRange(rangeFor(scope, start, start + '10.0.0.2'.length)!);
    const target = captureSelection(selection)!;
    expect(target.anchor.scope).toBe('II:source:S2');
    const command = saveAnnotation(s.run.attempt().annotations, { ...target, style: defaultStyle, note: '' })!;
    selection.removeAllRanges();
    s.send(command);
    const marks = () => s.all('[data-source="S2"] mark').map(mark => mark.textContent).join('');
    expect(marks()).toBe('10.0.0.2');
    s.click(s.all('[role="tab"]')[2]);
    expect(marks()).toBe('10.0.0.2');
    // Response boxes are not reading text: a selection inside one is never captured (UI-FRQ-15, DEC-53).
    expect(s.one('[data-part-section="A"] .PartSection__response')!.hasAttribute('data-apcy-no-annotate')).toBe(true);
  });

  it('draws saved prompt highlights in the right pane (DEC-51, DEC-53)', () => {
    const s = open();
    const scope = s.one(`[${ANNOTATIONS_ATTRIBUTE}="II:prompt:B:ii"]`)!;
    const selection = document.getSelection()!;
    selection.removeAllRanges();
    selection.addRange(rangeFor(scope, 0, 11)!);
    const command = saveAnnotation(s.run.attempt().annotations, { ...captureSelection(selection)!, style: defaultStyle, note: '' })!;
    selection.removeAllRanges();
    s.send(command);
    expect(s.all('[data-part-section="B"] mark').map(mark => mark.textContent).join('')).toBe('Placeholder');
  });

  it('makes a part current when focus enters its editor or toolbar (DEC-59)', () => {
    const s = open();
    act(() => { s.one('#part-C-box')!.dispatchEvent(new FocusEvent('focusin', { bubbles: true })); });
    expect(s.run.phase()).toEqual({ kind: 'question', section: 'II', index: 2 });
    expect(s.button('Part C of E')).toBeTruthy();
    expect(s.one('.Workspace')!.dataset.current).toBe('C');
    act(() => { s.one('[data-part-section="E"] [role="toolbar"] button')!.dispatchEvent(new FocusEvent('focusin', { bubbles: true })); });
    expect(s.run.phase()).toMatchObject({ index: 4 });
    // Focus in a prompt or a source changes nothing.
    act(() => { s.one('.SplitPanes__scroll--left')!.dispatchEvent(new FocusEvent('focusin', { bubbles: true })); });
    expect(s.run.phase()).toMatchObject({ index: 4 });
  });

  it('shows a stored response in its box and stores what is typed (DEC-58)', () => {
    const s = open();
    s.send({ type: 'setResponse', part: 'C', doc: { v: 1, paragraphs: [{ indent: 0, runs: [{ text: 'deny tcp 23', marks: [] }] }] } });
    expect(s.one('#part-C-box')!.textContent).toBe('deny tcp 23');
    expect(s.one('#part-A-box')!.textContent).toBe('');
  });

  it('reads unreported input into the engine before Next moves on (DEC-58, docs/app/editor.md)', () => {
    const s = open();
    s.send({ type: 'setResponse', part: 'A', doc: { v: 1, paragraphs: [{ indent: 0, runs: [{ text: 'kept', marks: [] }] }] } });
    // A keystroke the browser has not yet reported to the editor.
    s.one('#part-A-box p')!.firstChild!.textContent += '!';
    s.click(s.button(text.next));
    expect(textOf(s.run.attempt().responses.A)).toBe('kept!');
    expect(s.run.phase()).toMatchObject({ index: 1 });
    expect(s.button('Part B of E')).toBeTruthy();
    expect(s.button(text.back)).toBeTruthy();
  });

  it('opens S9 from Next on part E without ending the section (DEC-59, DEC-60)', () => {
    const s = open();
    s.send({ type: 'goToQuestion', index: 4 });
    s.click(s.button(text.next));
    expect(s.run.phase()).toEqual({ kind: 'review', section: 'II' });
    expect(s.run.attempt().sections.II.status).toBe('running');
    expect(s.one('.Workspace')).toBeNull();
  });

  it('suppresses the context menu outside the response boxes only (ADR 0002 section 3, B3.5)', () => {
    const s = open();
    const menu = (element: Element) => {
      const event = new MouseEvent('contextmenu', { bubbles: true, cancelable: true });
      element.dispatchEvent(event);
      return event.defaultPrevented;
    };
    expect(menu(s.one('[data-source="S1"]')!)).toBe(true);
    expect(menu(s.one('.PartSection__heading')!)).toBe(true);
    expect(menu(s.one('#part-B-box')!)).toBe(false);
    expect(menu(s.one('#part-B-box')!.parentElement!)).toBe(true);
  });

  it('offers the parts menu with the current part and no marks (DEC-59, DEC-61)', () => {
    const s = open();
    s.send({ type: 'setResponse', part: 'B', doc: { v: 1, paragraphs: [{ indent: 0, runs: [{ text: 'x', marks: [] }] }] } });
    s.click(s.button('Part A of E'));
    const popup = s.one('.Navigator')!;
    expect(popup.querySelector('.Navigator__title')!.textContent).toBe('Section II Parts');
    expect([...popup.querySelectorAll('.Legend__caption')].map(caption => caption.textContent)).toEqual([text.legendCurrent, text.legendUnanswered]);
    const cells = [...popup.querySelectorAll<HTMLElement>('.QuestionCell')];
    expect(cells.map(cell => cell.textContent)).toEqual(['A', 'B', 'C', 'D', 'E']);
    expect(cells.map(cell => cell.classList.contains('QuestionCell--answered'))).toEqual([false, true, false, false, false]);
    expect(cells[0].getAttribute('aria-current')).toBe('location');
    expect(popup.querySelector('.QuestionCell__mark')).toBeNull();
    s.click(cells[3]);
    expect(s.run.phase()).toMatchObject({ section: 'II', index: 3 });
    expect(s.one('.Navigator')).toBeNull();
  });
});

describe('the Section II review page (#92, S9)', () => {
  it('lists the five parts by letter with "No answer" as the only legend entry (DEC-44, DEC-60, DEC-61)', () => {
    const s = open();
    s.send({ type: 'setResponse', part: 'C', doc: { v: 1, paragraphs: [{ indent: 0, runs: [{ text: 'answer', marks: [] }] }] } });
    s.send({ type: 'setResponse', part: 'D', doc: { v: 1, paragraphs: [{ indent: 0, runs: [{ text: '   ', marks: [] }] }] } });
    s.send({ type: 'openReview' });
    expect(s.one('.ReviewPage__title')!.textContent).toBe(text.reviewTitle);
    expect(s.one('.ReviewPage__guidance')!.textContent).toBe('Check for any parts you left blank. Choose a letter to return to that part.');
    expect(s.one('.ReviewCard__title')!.textContent).toBe('Section II Parts');
    expect(s.all('.ReviewCard .Legend__caption').map(caption => caption.textContent)).toEqual([text.legendUnanswered]);
    const cells = s.all('.ReviewCard .QuestionCell');
    expect(cells.map(cell => cell.textContent)).toEqual(['A', 'B', 'C', 'D', 'E']);
    expect(cells.map(cell => cell.classList.contains('QuestionCell--answered'))).toEqual([false, false, true, false, false]);
    expect(cells.map(cell => cell.getAttribute('aria-label'))).toEqual([
      `Part A, ${text.cellUnanswered}`, `Part B, ${text.cellUnanswered}`, `Part C, ${text.cellAnswered}`, `Part D, ${text.cellUnanswered}`, `Part E, ${text.cellUnanswered}`]);
    // DEC-46: no centre pill; Back and, in Practice mode, Next.
    expect(s.one('.ExamFrame__foot .ExamFrame__zone--centre button')).toBeNull();
    expect(s.button(text.back)).toBeTruthy();
    expect(s.button(text.next)).toBeTruthy();
  });

  it('returns to the chosen part from its letter, and to part E from Back (DEC-46, DEC-60)', () => {
    const s = open();
    s.send({ type: 'openReview' });
    s.click(s.all('.ReviewCard .QuestionCell')[2]);
    expect(s.run.phase()).toEqual({ kind: 'question', section: 'II', index: 2 });
    expect(s.one('.Workspace')).not.toBeNull();
    s.send({ type: 'openReview' });
    s.click(s.button(text.back));
    expect(s.run.phase()).toEqual({ kind: 'question', section: 'II', index: 4 });
    expect(s.button('Part E of E')).toBeTruthy();
  });

  it('keeps the selected source tab across a visit to the review page (DEC-54, DEC-55)', () => {
    const s = open();
    s.click(s.all('[role="tab"]')[4]);
    s.send({ type: 'openReview' });
    s.click(s.all('.ReviewCard .QuestionCell')[0]);
    expect(s.all('[aria-selected="true"]').map(tab => tab.textContent)).toEqual([t('sourceName', { number: 4, title: full.pack.section2.sources[3].title })]);
    expect(s.all('.SourceBlock').map(block => block.dataset.source)).toEqual(['S4']);
  });

  it('ends the exam only through the confirmation, unchecked at first (DEC-25, DEC-60)', () => {
    const s = open();
    s.send({ type: 'openReview' });
    s.click(s.button(text.next));
    const dialog = document.querySelector<HTMLElement>('[role="dialog"]')!;
    expect(dialog.textContent).toContain(t('earlyEndTitle', { section: text.sectionII }));
    expect(dialog.textContent).toContain(text.earlyEndLockII);
    const end = [...dialog.querySelectorAll('button')].find(button => button.textContent === text.endSection)!;
    expect(end.getAttribute('aria-disabled')).toBe('true');
    act(() => { end.click(); });
    expect(s.run.phase()).toEqual({ kind: 'review', section: 'II' });
    act(() => { dialog.querySelector<HTMLInputElement>('input[type="checkbox"]')!.click(); });
    act(() => { end.click(); });
    expect(s.run.phase()).toEqual({ kind: 'finished' });
    expect(s.run.attempt().sections.II).toMatchObject({ status: 'ended', endedBy: 'student' });
  });

  it('has no review Next under strict timing (DEC-25)', () => {
    const s = open({ ...practice, allowEarlyEnd: false });
    s.send({ type: 'openReview' });
    expect(s.button(text.next)).toBeUndefined();
    expect(s.button(text.back)).toBeTruthy();
  });
});

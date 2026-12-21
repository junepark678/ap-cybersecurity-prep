// @vitest-environment jsdom
import { h, render } from 'preact';
import { act } from 'preact/test-utils';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { planScope } from '../annotations';
import { createPlanSession, type PlanOptions } from '../engine/plan-session';
import { fitsPlanSnapshot, inspectPlanSnapshot, planIdentity } from '../engine/plan-snapshot';
import { rangeFor } from '../render';
import { scopeText } from '../render/dom-contract';
import { createPlanAttempts } from '../storage/plan-attempts';
import { local } from '../testing/local-storage';
import { finishPart, planFixture } from '../testing/plan-fixture';
import { text } from '../text/catalogue';
import { PlanSittingScreen } from './plan-sitting';

/**
 * The annotate tool in a live plan sitting (#452, ADR 0007): what reaches the session, and when. Geometry, the two
 * browser engines and the pointer are e2e/plan-annotate.spec.ts.
 */
const options: PlanOptions = { timing: 'standard', allowEarlyEnd: true, clockOnExit: 'freezes' };
const Q1 = 'fx-math-m1-q01';

function deferred() {
  let resolve!: () => void;
  const promise = new Promise<void>(done => { resolve = done; });
  return { promise, resolve };
}

let host: HTMLElement | undefined;
afterEach(() => {
  if (host) act(() => render(null, host!));
  host?.remove();
  host = undefined;
  document.getSelection()?.removeAllRanges();
  vi.restoreAllMocks();
});

/** fx-math's first part, open on q01, through the browser store, with its lock and edit budget in the test's hands. */
async function sitting(form = 'fx-math') {
  const { exam } = planFixture(form);
  const control = { held: undefined as ReturnType<typeof deferred> | undefined, refuse: false };
  const store = createPlanAttempts({ inspect: inspectPlanSnapshot, fits: fitsPlanSnapshot }, local(),
    operation => control.held ? control.held.promise.then(operation) : operation());
  const base = store.start(exam, { id: 'first', examId: planIdentity(exam), examHash: exam.manifest.plan_hash, options });
  const persistence = { ...base, fitsEdit: (state: Parameters<typeof base.fitsEdit>[0]) => !control.refuse && base.fitsEdit(state) };
  const session = createPlanSession({ exam, id: 'first', options, clock: { now: () => 1000 }, persistence });
  await session.ready;
  await session.dispatch({ type: 'begin' });
  host = document.body.appendChild(document.createElement('div'));
  let exported = false;
  const onExport = async () => { const done = !!await session.stateAfterEdits(); exported = true; return done; };
  act(() => render(h(PlanSittingScreen, { session, title: 'Synthetic Math', onExport, onLeave: vi.fn() }), host!));
  return { session, control, exported: () => exported, reopen: () => store.open(exam, 'first') };
}

const $ = <E extends Element = HTMLElement>(selector: string) => host!.querySelector<E>(selector);
const scope = (key: string) => $(`[data-apcy-annotations="${key}"]`)!;
const annotate = () => $<HTMLButtonElement>('.ExamFrame__tool--annotate button')!;
const sheet = () => $('[role="dialog"].AnnotationSheet');
const button = (label: string, root: ParentNode = host!) =>
  Array.from(root.querySelectorAll<HTMLButtonElement>('button')).find(item => item.textContent === label || item.getAttribute('aria-label') === label)!;
const click = (element: Element) => act(() => { element.dispatchEvent(new MouseEvent('click', { bubbles: true, cancelable: true, detail: 1 })); });
function select(key: string, start: number, end: number) {
  const selection = document.getSelection()!;
  selection.removeAllRanges();
  selection.addRange(rangeFor(scope(key), start, end)!);
}
function note(value: string) {
  const notes = $<HTMLTextAreaElement>('.AnnotationSheet__notes')!;
  act(() => {
    notes.value = value;
    notes.dispatchEvent(new Event('input', { bubbles: true }));
  });
}
const settle = (session: Awaited<ReturnType<typeof sitting>>['session']) => act(async () => { await session.stateAfterEdits(); });

describe('Annotate in a plan sitting', () => {
  it('keeps a draft painted and Save pending until the session saves it, and Export waits for it', async () => {
    const { session, control, exported } = await sitting();
    const stem = planScope(Q1, 'stem');
    expect(annotate().disabled).toBe(false);
    select(stem, 0, 4);
    click(annotate());
    expect(sheet()).not.toBeNull();
    note('Watch the sign');
    const gate = control.held = deferred();
    click(button(text.save));
    expect(button(text.sheetSaving).getAttribute('aria-disabled')).toBe('true');
    expect(scope(stem).querySelector('mark.Blocks__mark--editing')).not.toBeNull();
    click(button(text.more));
    click(button(text.planMoreExport));
    expect(exported()).toBe(false);
    control.held = undefined;
    gate.resolve();
    await settle(session);
    expect(exported()).toBe(true);
    expect(sheet()).toBeNull();
    expect(session.getState().items[Q1].annotations).toEqual({ v: 1, scopes: { stem: [
      { anchor: { startBlock: '0', endBlock: '0', start: 0, end: 4 }, style: { colour: 'yellow', underline: false }, note: 'Watch the sign', order: 1 },
    ] } });
    expect(scope(stem).querySelector('mark')?.textContent).toBe(scope(stem).textContent!.slice(0, 4));
  });

  it('shows a refused save in the sheet with Retry, and Retry saves once there is room', async () => {
    const { session, control } = await sitting();
    const stem = planScope(Q1, 'stem');
    select(stem, 0, 4);
    click(annotate());
    control.refuse = true;
    click(button(text.save));
    await settle(session);
    expect(sheet()).not.toBeNull();
    expect(sheet()!.querySelector('[role="alert"]')?.textContent).toContain(text.sheetRefused);
    expect(session.getState().items[Q1].annotations).toBeUndefined();
    control.refuse = false;
    click(button(text.planRetry, sheet()!));
    await settle(session);
    expect(sheet()).toBeNull();
    expect((session.getState().items[Q1].annotations as { scopes: Record<string, unknown[]> }).scopes.stem).toHaveLength(1);
  });

  it('discards a draft when Directions opens, and when the prompt changes under it', async () => {
    const { session } = await sitting();
    select(planScope(Q1, 'stem'), 0, 4);
    click(annotate());
    // The footer waits while the sheet is open, as in a legacy sitting.
    expect($('.ExamFrame__footer')!.hasAttribute('inert')).toBe(true);
    note('Unsaved');
    click(button(text.directions));
    expect(sheet()).toBeNull();
    click(button(text.directions));
    select(planScope(Q1, 'stem'), 0, 4);
    click(annotate());
    note('Unsaved');
    await act(async () => { await session.dispatch({ type: 'next' }); });
    expect(session.getState().phase).toEqual({ kind: 'item', id: 'fx-math-m1-q02' });
    expect(sheet()).toBeNull();
    expect($('mark')).toBeNull();
    expect(session.getState().items[Q1].annotations).toBeUndefined();
  });

  it('highlights, notes and removes on a choice without changing its answer, strikes or mark', async () => {
    const { session } = await sitting();
    await act(async () => {
      await session.dispatch({ type: 'respond', id: Q1, value: 'C' });
      await session.dispatch({ type: 'eliminate', id: Q1, option: 'A', eliminated: true });
      await session.dispatch({ type: 'mark', id: Q1, marked: true });
    });
    const work = () => { const { annotations: _, ...rest } = session.getState().items[Q1]; return rest; };
    const before = work();
    const choice = planScope(Q1, 'choice:B');
    // Each of q01's choices is one formula, which a selection takes whole.
    select(choice, 0, scopeText(scope(choice)).length);
    click(annotate());
    click(button(text.save));
    await settle(session);
    expect(work()).toEqual(before);
    // The choice's highlight stop sits after the radio group, so it reopens the highlight and never chooses.
    expect($('[role="radiogroup"] .Choices__highlight')).toBeNull();
    click($<HTMLButtonElement>('.Choices__highlight')!);
    expect(sheet()?.getAttribute('data-mode')).toBe('edit');
    note('Too large');
    click(button(text.save));
    await settle(session);
    expect(work()).toEqual(before);
    click($<HTMLButtonElement>('.Choices__highlight')!);
    click(button(text.deleteHighlight));
    await settle(session);
    expect(work()).toEqual(before);
    expect(session.getState().items[Q1].annotations).toEqual({ v: 1, scopes: {} });
  });

  it('offers the blocks in view when nothing is selected, so the keyboard alone can highlight', async () => {
    vi.spyOn(Element.prototype, 'getBoundingClientRect').mockReturnValue(DOMRect.fromRect({ x: 0, y: 0, width: 100, height: 20 }));
    const { session } = await sitting();
    document.getSelection()!.removeAllRanges();
    click(annotate());
    const menu = $('.AnnotateBlocks [role="menu"]')!;
    const rows = [...menu.querySelectorAll('[role="menuitem"]')].map(row => row.textContent);
    expect(rows[0]).toMatch(/^Question, block 1: /);
    expect(rows.slice(-4).map(row => row!.slice(0, 'Choice A'.length))).toEqual(['Choice A', 'Choice B', 'Choice C', 'Choice D']);
    expect(annotate().getAttribute('aria-expanded')).toBe('true');
    click(menu.querySelector('[role="menuitem"]')!);
    expect(sheet()?.getAttribute('data-mode')).toBe('new');
    click(button(text.save));
    await settle(session);
    const saved = (session.getState().items[Q1].annotations as { scopes: { stem: { anchor: { start: number; end: number } }[] } }).scopes.stem[0];
    expect(saved.anchor.start).toBe(0);
    expect(saved.anchor.end).toBeGreaterThan(0);
  });

  it('says a prompt shown to read cannot be annotated, and paints its highlights with no stops', async () => {
    const { exam } = planFixture('fx-paper4');
    exam.manifest.plan.modules.find(module => module.id === 'm4')!.review = 'all';
    const session = createPlanSession({ exam, id: 'first', options, clock: { now: () => 1000 } });
    await session.ready;
    const earlier = 'fx-paper4-m1-q01';
    await session.dispatch({ type: 'begin' });
    const saved = { v: 1, scopes: { stem: [{ anchor: { startBlock: '0', endBlock: '0', start: 0, end: 3 }, style: { colour: 'pink', underline: true }, note: 'n', order: 1 }] } };
    expect(await session.dispatch({ type: 'annotate', id: earlier, payload: saved })).toBe(true);
    await finishPart(session);
    await session.dispatch({ type: 'begin' });
    await finishPart(session);
    await session.dispatch({ type: 'skipBreak' });
    await session.dispatch({ type: 'begin' });
    await finishPart(session);
    await session.dispatch({ type: 'begin' });
    await session.dispatch({ type: 'review' });
    await session.dispatch({ type: 'go', id: earlier });
    host = document.body.appendChild(document.createElement('div'));
    act(() => render(h(PlanSittingScreen, { session, title: 'Synthetic Paper Four', onLeave: vi.fn() }), host!));
    const stem = scope(planScope(earlier, 'stem'));
    expect(stem.querySelector('mark')).not.toBeNull();
    expect(host.querySelector('[data-apcy-start]')).toBeNull();
    expect(stem.querySelector('mark')!.hasAttribute('tabindex')).toBe(false);
    select(planScope(earlier, 'stem'), 0, 3);
    click(annotate());
    expect(sheet()).toBeNull();
    expect($('.AnnotateHint[role="status"]')!.textContent).toBe(text.annotateReadOnly);
  });
});

describe('a click inside text selected over a saved choice highlight (#452, review)', () => {
  const Q5 = 'fx-math-m1-q05';
  const pointer = (type: string, target: Element, x: number) => act(() => {
    target.dispatchEvent(new PointerEvent(type, { bubbles: true, cancelable: true, button: 0, isPrimary: true, clientX: x, clientY: 10 }));
  });

  it('opens the highlight and never chooses, after a drag that selected it; the answer, strikes and mark survive a reload', async () => {
    const { session, reopen } = await sitting();
    await act(async () => { await session.dispatch({ type: 'go', id: Q5 }); });
    // Choose B with a plain click.
    const choiceB = $('.QuestionPane .Choice[data-option="B"]')!;
    pointer('pointerdown', choiceB, 5);
    pointer('pointerup', choiceB, 5);
    click(choiceB);
    await settle(session);
    expect(session.getState().items[Q5].response).toBe('B');

    // Highlight the words of choice D, with a note.
    const key = planScope(Q5, 'choice:D');
    const words = scopeText(scope(key));
    expect(words).toBe('The series diverges.');
    select(key, words.indexOf('series'), words.indexOf('.'));
    click(annotate());
    note('Compare the ratio');
    click(button(text.save));
    await settle(session);
    expect(sheet()).toBeNull();
    const mark = () => scope(key).querySelector('mark')!;
    expect(mark().textContent).toBe('series diverges');
    const work = () => { const { annotations: _, ...rest } = session.getState().items[Q5]; return rest; };
    const before = work();
    expect(before).toEqual({ response: 'B', marked: false, eliminated: [] });

    // A drag across the saved highlight selects its text: no sheet, no choice.
    pointer('pointerdown', mark(), 10);
    pointer('pointermove', mark(), 40);
    select(key, words.indexOf('series'), words.indexOf('.'));
    pointer('pointerup', mark(), 40);
    click(mark());
    await settle(session);
    expect(sheet()).toBeNull();
    expect(document.getSelection()!.toString()).toBe('series diverges');
    expect(work()).toEqual(before);

    // One click inside that selection, which it keeps: the highlight opens, and D is not chosen.
    pointer('pointerdown', mark(), 20);
    pointer('pointerup', mark(), 20);
    const event = new MouseEvent('click', { bubbles: true, cancelable: true, detail: 1 });
    act(() => { mark().dispatchEvent(event); });
    await settle(session);
    expect(event.defaultPrevented).toBe(true);
    expect(sheet()?.getAttribute('data-mode')).toBe('edit');
    expect($<HTMLTextAreaElement>('.AnnotationSheet__notes')!.value).toBe('Compare the ratio');
    expect($('.QuestionPane .Choice[data-option="D"]')!.getAttribute('aria-checked')).toBe('false');
    expect(work()).toEqual(before);
    click(button(text.cancel));

    // Reloaded from the store: the same answer, strikes and mark, and the note.
    const restored = await reopen();
    const { annotations, ...kept } = restored.initial.items[Q5];
    expect(kept).toEqual(before);
    expect(annotations).toEqual({ v: 1, scopes: { 'choice:D': [expect.objectContaining({ note: 'Compare the ratio' })] } });
  });
});

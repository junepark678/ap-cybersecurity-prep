// @vitest-environment jsdom
import { afterEach, describe, expect, it } from 'vitest';
import { rangeFor, runsOf, scopeText } from '../render/dom-contract';
import { draw, unmount } from '../testing/annotation-view';
import { full, harness } from '../testing/session-support';
import {
  annotationScope as key, annotationsFor, choiceGesture, clickChoice, defaultStyle, firstOverlap, removeAnnotation,
  restoreAnchor, saveAnnotation, selectionAnchor, type Anchor,
} from './index';

const host = document.createElement('div');
document.body.append(host);
const stem = key.stem(1);
const plain = [{ type: 'paragraph', text: 'one two one three' }] as const;
const passage: Parameters<typeof draw>[1] = [
  { type: 'paragraph', text: ['Go 😀 ', { code: 'cat' }, ' ', { em: 'now' }] },
  { type: 'paragraph', text: 'Again' },
  { type: 'table', columns: ['A', 'B'], rows: [['Alice', 'Bob'], ['Carol', 'Dan']], row_numbers: true },
  { type: 'log', rows: [{ n: 91, text: 'alpha' }, { n: 92, text: 'bravo' }, { n: 93, text: 'charlie' }] },
  { type: 'message', headers: [{ name: 'From', value: 'Pat' }], body: [{ type: 'paragraph', text: 'Hello' }] },
  { type: 'excerpt', title: 'List', body: [{ type: 'list', style: 'ordered', items: ['one', 'two'] }, { type: 'code', text: 'echo' }] },
];

afterEach(() => {
  document.getSelection()!.removeAllRanges();
  unmount(host);
  document.body.replaceChildren(host);
});

function select(range: Range, backwards = false) {
  const selection = document.getSelection()!;
  selection.removeAllRanges();
  if (backwards) selection.setBaseAndExtent(range.endContainer, range.endOffset, range.startContainer, range.startOffset);
  else selection.addRange(range);
  return selectionAnchor(selection);
}

function painted(scope: Element, order: number) {
  return [...scope.querySelectorAll('[data-apcy-mark~="' + order + '"]')].map(element => element.textContent).join('');
}

const draft = (anchor: Anchor) => ({ element: host.firstElementChild!, anchor, style: defaultStyle, note: 'check <again>' });

it.each([
  ['one block, including a surrogate pair', '😀', '0', '0'],
  ['inline code and emphasis', 'o 😀 cat no', '0', '0'],
  ['several blocks', 'at nowAgai', '0', '1'],
  ['table cells and rows', 'iceBobCar', '2', '2'],
  ['log rows without gutters', 'habravochar', '3', '3'],
  ['message headers and body', 'romPatHel', '4', '4.0'],
  ['nested list and preformatted code', 'Listonetwoec', '5', '5.1'],
])('select, serialize, remount and restore %s', (_, quote, startBlock, endBlock) => {
  const scope = draw(host, passage, annotationsFor({}, stem));
  const original = scopeText(scope);
  const start = original.indexOf(quote);
  const end = start + quote.length;
  const anchor = select(rangeFor(scope, start, end)!, true);
  expect(anchor).toEqual({ scope: stem, start, end, startBlock, endBlock });
  const { payload } = saveAnnotation({}, draft(anchor!))!;
  unmount(host);
  const snapshot = JSON.parse(JSON.stringify({ [stem]: payload }));
  const layer = annotationsFor(snapshot, stem);
  const fresh = draw(host, structuredClone(passage), layer);
  expect(fresh).not.toBe(scope);
  expect(scopeText(fresh)).toBe(original);
  expect(fresh.textContent).toBe(original);
  expect(painted(fresh, 1)).toBe(quote);
  expect(fresh.querySelector('[data-n] mark')).toBeNull();
  for (const run of runsOf(fresh)) expect(original.slice(run.start, run.end)).toBe(run.data);
  const restored = restoreAnchor(fresh, layer.records[0].anchor)!;
  expect(restored.toString()).toBe(quote);
  expect(select(restored)).toEqual(anchor);
});

it('anchors an element boundary to the included text and rejects an anchor after its block changes', () => {
  const scope = draw(host, passage, annotationsFor({}, stem));
  const range = document.createRange();
  range.selectNode(scope.children[1]);
  const anchor = select(range)!;
  expect(anchor).toMatchObject({ startBlock: '1', endBlock: '1' });
  expect(restoreAnchor(scope, anchor)?.toString()).toBe('Again');
  const layer = { scope: stem, records: [{ anchor, style: defaultStyle, order: 1 }] };
  const different = draw(host, [{ type: 'paragraph', text: scopeText(scope) }], layer);
  expect(restoreAnchor(different, anchor)).toBeNull();
  expect(different.querySelector('mark')).toBeNull();
});

it('uses the selected occurrence after a remount, even when the text occurs twice', () => {
  const scope = draw(host, plain, annotationsFor({}, stem));
  const range = document.createRange();
  const text = scope.querySelector('p span')!.firstChild!;
  range.setStart(text, 8);
  range.setEnd(text, 11);
  const anchor = select(range)!;
  unmount(host);
  const fresh = draw(host, plain, { scope: stem, records: [{ anchor, style: defaultStyle, order: 1 }] });
  expect(painted(fresh, 1)).toBe('one');
  expect(fresh.querySelector('mark')?.getAttribute('data-apcy-o')).toBe('8');
  expect(fresh.querySelector('mark')?.previousSibling?.textContent).toBe('one two ');
});

it('restores an overlap captured on painted runs, removes either record and finally rejoins the text', () => {
  const scope = draw(host, plain, annotationsFor({}, stem));
  const first = select(rangeFor(scope, 0, 7)!)!;
  const one = { [stem]: saveAnnotation({}, draft(first))!.payload };
  draw(host, plain, annotationsFor(one, stem));
  const second = select(rangeFor(scope, 4, 11)!)!;
  const two = { [stem]: saveAnnotation(one, { ...draft(second), style: { colour: 'pink', underline: true } })!.payload };
  unmount(host);
  const fresh = draw(host, plain, annotationsFor(JSON.parse(JSON.stringify(two)), stem));
  expect(painted(fresh, 1)).toBe('one two');
  expect(painted(fresh, 2)).toBe('two one');
  expect(fresh.querySelector('[data-apcy-mark="1 2"]')?.textContent).toBe('two');
  expect(firstOverlap(two, { element: fresh, anchor: second })?.order).toBe(1);
  expect(firstOverlap(two, { element: fresh, anchor: { ...second, start: 7 } })?.order).toBe(2);
  expect(restoreAnchor(fresh, second)?.toString()).toBe('two one');
  for (const order of [1, 2]) {
    const remaining = { [stem]: removeAnnotation(two, stem, order)!.payload };
    draw(host, plain, annotationsFor(remaining, stem));
    expect(painted(fresh, order)).toBe('');
    expect(painted(fresh, 3 - order)).toBe(order === 1 ? 'two one' : 'one two');
    if (order === 1) expect(fresh.querySelector('mark')?.classList.contains('Blocks__mark--underline')).toBe(true);
    draw(host, plain, annotationsFor(two, stem));
  }
  draw(host, plain, annotationsFor({}, stem));
  expect(runsOf(fresh)).toHaveLength(1);
  expect(fresh.textContent).toBe(plain[0].text);
});

it('rejects blank, collapsed, absent and read-only selections and clips in document order', () => {
  const scope = draw(host, plain, annotationsFor({}, stem));
  expect(selectionAnchor(null)).toBeNull();
  expect(select(rangeFor(scope, 3, 4)!)).toBeNull();
  const range = rangeFor(scope, 0, 3)!;
  range.collapse(true);
  expect(select(range)).toBeNull();
  const other = document.createElement('div');
  document.body.append(other);
  const choice = draw(other, plain, annotationsFor({}, key.choice(1, 'A')), 'choice');
  range.setEnd(runsOf(choice)[0].text!, 3);
  const clipped = { scope: stem, startBlock: '0', endBlock: '0', start: 0, end: plain[0].text.length };
  expect(select(range)).toEqual(clipped);
  expect(select(range, true)).toEqual(clipped);
  range.setStart(runsOf(scope)[0].text!, plain[0].text.length);
  expect(select(range)).toEqual({ ...clipped, scope: key.choice(1, 'A'), end: 3 });
  range.setStartBefore(scope);
  expect(select(range, true)).toEqual({ ...clipped, scope: key.choice(1, 'A'), end: 3 });
  const directions = draw(other, plain);
  expect(select(rangeFor(directions, 0, 3)!)).toBeNull();
  unmount(other);
});

it('ignores response editors, notes and a stale document selection while the note has focus', () => {
  const scope = draw(host, plain, annotationsFor({}, stem));
  const response = document.createElement('div');
  response.setAttribute('contenteditable', 'true');
  response.textContent = 'my response';
  const notes = document.createElement('textarea');
  notes.textContent = 'private note';
  document.body.append(response, notes);
  for (const field of [response, notes]) {
    const range = document.createRange();
    range.selectNodeContents(field);
    expect(select(range)).toBeNull();
    // Crossing into an editor must not fall back to the otherwise eligible stem.
    range.setStart(runsOf(scope)[0].text!, 0);
    expect(select(range)).toBeNull();
    expect(select(range, true)).toBeNull();
  }
  notes.focus();
  notes.select();
  expect(selectionAnchor(document.getSelection())).toBeNull();
  expect(select(rangeFor(scope, 0, 3)!)).toBeNull();
});

it('round trips question and shared set annotations through navigation and a fresh engine snapshot restore', () => {
  const h = harness();
  h.start();
  h.send({ type: 'goToQuestion', index: 9 });
  const questions = full.pack.section1.questions;
  const shared = (index: number) => key.stimulus((questions[index].stimulus as { ref: string }).ref);
  const blocks = full.pack.section1.stimuli.find(item => shared(9) === key.stimulus(item.id))!.blocks;
  for (const [scope, content] of [[key.stem(10), questions[9].stem], [shared(9), blocks]] as const) {
    const root = draw(host, content, annotationsFor(h.attempt().annotations, scope));
    const anchor = select(rangeFor(root, 0, 5)!)!;
    h.send(saveAnnotation(h.attempt().annotations, draft(anchor))!);
  }
  h.send({ type: 'next' });
  const other = harness();
  expect(other.engine.restore(JSON.parse(JSON.stringify(h.engine.snapshot())))).toEqual({ ok: true });
  const store = other.attempt().annotations;
  expect(annotationsFor(store, key.stem(11)).records).toEqual([]);
  const layer = annotationsFor(store, shared(10));
  expect(layer.records[0]).toMatchObject({ order: 2, note: 'check <again>', style: defaultStyle });
  const root = draw(host, blocks, layer, 'next-question');
  expect(painted(root, 2)).toBe(scopeText(root).slice(0, 5));
  other.send({ type: 'back' });
  expect(annotationsFor(other.attempt().annotations, key.stem(10)).records).toHaveLength(1);
});

it('shares a source between its tab and All Sources without leaking to a prompt or another source', () => {
  const source = key.source('S1');
  const root = draw(host, plain, annotationsFor({}, source), 'tab');
  const anchor = select(rangeFor(root, 4, 7)!)!;
  const h = harness();
  h.start('II');
  h.send(saveAnnotation(h.attempt().annotations, draft(anchor))!);
  for (const scope of [source, key.source('S2'), key.prompt('A', null)]) {
    const view = draw(host, plain, annotationsFor(h.attempt().annotations, scope), 'all-' + scope);
    expect(painted(view, 1)).toBe(scope === source ? 'two' : '');
    expect(!!restoreAnchor(view, anchor)).toBe(scope === source);
  }
});

it('rejects either half of a surrogate pair at capture, save, restoration and paint', () => {
  const blocks = [{ type: 'paragraph', text: 'a🔑b' }] as const;
  const scope = draw(host, blocks, annotationsFor({}, stem));
  const whole = select(rangeFor(scope, 1, 3)!)!;
  const original = scope.cloneNode(true);
  for (const [start, end] of [[1, 2], [2, 3]]) {
    expect(select(rangeFor(scope, start, end)!)).toBeNull();
    const anchor = { ...whole, start, end };
    expect(saveAnnotation({}, draft(anchor))).toBeNull();
    expect(restoreAnchor(scope, anchor)).toBeNull();
    const payload = { v: 1, items: [{ anchor, order: 1, style: defaultStyle, note: '' }] };
    const store = { [stem]: payload };
    draw(host, blocks, annotationsFor(store, stem));
    expect(scope.isEqualNode(original)).toBe(true);
    expect(firstOverlap(store, { element: scope, anchor: whole })).toBeUndefined();
  }
  const saved = saveAnnotation({}, draft(whole))!;
  draw(host, blocks, annotationsFor({ [stem]: saved.payload }, stem));
  expect(painted(scope, 1)).toBe('🔑');
  expect(restoreAnchor(scope, whole)?.toString()).toBe('🔑');
});

it('never paints partial, reversed or fractional ranges, even on a direct render input', () => {
  const blocks = [{ type: 'paragraph', text: 'alpha' }] as const;
  const scope = draw(host, blocks, annotationsFor({}, stem));
  const original = scope.cloneNode(true);
  for (const [start, end] of [[2, 10], [4, 2], [-1, 2], [0.5, 2], [2, 3.5], [1, 1]]) {
    const anchor = { scope: stem, startBlock: '0', endBlock: '0', start, end };
    expect(restoreAnchor(scope, anchor)).toBeNull();
    expect(saveAnnotation({}, draft(anchor))).toBeNull();
    draw(host, blocks, { scope: stem, records: [{ anchor, order: 1, style: defaultStyle }] });
    expect(scope.isEqualNode(original)).toBe(true);
  }
});

it('keeps nested and coincident marks flat and restores the original markup on removal', () => {
  const blocks = [{ type: 'paragraph', text: 'x'.repeat(165) }] as const;
  const scope = draw(host, blocks, annotationsFor({}, stem));
  const original = scope.cloneNode(true);
  for (const count of [80, 400]) {
    const records = Array.from({ length: count }, (_, i) => {
      const inset = count === 400 ? 0 : i;
      const anchor = { scope: stem, startBlock: '0', endBlock: '0', start: inset, end: 165 - inset };
      return { anchor, order: i + 1, style: defaultStyle };
    });
    draw(host, blocks, { scope: stem, records });
    expect(scope.querySelector('mark mark')).toBeNull();
    expect(scope.querySelectorAll('mark')).toHaveLength(count === 400 ? 1 : 159);
    expect(painted(scope, 1)).toBe(blocks[0].text);
    expect(painted(scope, count)).toBe(count === 400 ? blocks[0].text : 'x'.repeat(7));
    draw(host, blocks, annotationsFor({}, stem));
    expect(scope.isEqualNode(original)).toBe(true);
  }
});

describe('a click on a choice whose text can be selected', () => {
  const choice = (text: string) => {
    const element = document.createElement('div');
    element.textContent = text;
    host.append(element);
    return element;
  };
  const click = (detail: number, x = 10, y = 10) => new MouseEvent('click', { detail, clientX: x, clientY: y });
  const select = (element: Element | null) => {
    const selection = document.getSelection()!;
    if (element) selection.selectAllChildren(element);
    else selection.removeAllRanges();
  };
  afterEach(() => { select(null); host.replaceChildren(); });

  it('chooses at once on a plain click, and on a click inside text a drag left selected', () => {
    const b = choice('two words');
    const gesture = choiceGesture<string>();
    expect(clickChoice(gesture, click(1), b, 'C')).toEqual({ act: 'choose' });
    select(b);
    expect(clickChoice(gesture, click(1), b, 'B')).toEqual({ act: 'choose' });
    expect(clickChoice(gesture, click(0), b, 'B'), 'a click with no count, as assistive technology sends').toEqual({ act: 'choose' });
  });

  it('chooses nothing when a drag ends with text selected in the choice', () => {
    const b = choice('two words');
    const gesture = choiceGesture<string>();
    gesture.start = { x: 10, y: 10 };
    select(b);
    expect(clickChoice(gesture, click(1, 60, 10), b, 'C')).toEqual({ act: 'none' });
    expect(gesture.first).toBeNull();
  });

  it('puts back the state from before a double click that selects a word, once, and a triple click too', () => {
    const b = choice('two words');
    const gesture = choiceGesture<string>();
    expect(clickChoice(gesture, click(1), b, 'C')).toEqual({ act: 'choose' });
    select(b);
    expect(clickChoice(gesture, click(2), b, 'B')).toEqual({ act: 'restore', before: 'C' });
    expect(clickChoice(gesture, click(3), b, 'C'), 'the third click restores nothing more').toEqual({ act: 'none' });
    select(null);
    expect(clickChoice(gesture, click(1), b, 'C')).toEqual({ act: 'choose' });
    expect(clickChoice(gesture, click(2), b, 'B'), 'the second click of a triple click selects nothing yet').toEqual({ act: 'choose' });
    select(b);
    expect(clickChoice(gesture, click(3), b, 'C'), 'the first click\'s state, not the second\'s').toEqual({ act: 'restore', before: 'C' });
  });

  it('treats a double click that selects nothing as two clicks, and never restores another choice\'s state', () => {
    const [b, c] = [choice('two words'), choice('three words')];
    const gesture = choiceGesture<string>();
    expect(clickChoice(gesture, click(1), b, 'C')).toEqual({ act: 'choose' });
    expect(clickChoice(gesture, click(2), b, 'B')).toEqual({ act: 'choose' });
    select(c);
    expect(clickChoice(gesture, click(2), c, 'B'), 'a selecting click on another choice').toEqual({ act: 'none' });
  });
});

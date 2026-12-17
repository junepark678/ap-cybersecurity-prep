// @vitest-environment jsdom
import { expect, it } from 'vitest';
import { draw, unmount } from '../testing/annotation-view';
import {
  annotationScope as key, annotationsFor, defaultStyle, firstOverlap, removeAnnotation, saveAnnotation,
  updateAnnotation, type Annotation,
} from './index';

const scope = key.stem(1);
const sample = (scope: string, order: number): Annotation => ({
  anchor: { scope, startBlock: '0', endBlock: '0', start: 0, end: 6 }, style: defaultStyle, note: 'review', order,
});
const payload = (items: Annotation[]) => ({ v: 1, items });
const blocks = [{ type: 'paragraph', text: 'abcdefghij' }] as const;

it('enforces both DEC-51 limits across sections and permits editing and removal at capacity', () => {
  const prompt = key.prompt('B', 'i');
  const source = key.source('S1');
  const previous = {
    [scope]: payload(Array.from({ length: 200 }, (_, i) => sample(scope, i + 1))),
    [source]: payload(Array.from({ length: 199 }, (_, i) => sample(source, i + 201))),
  };
  const host = document.createElement('div');
  const element = draw(host, blocks, annotationsFor(previous, prompt));
  const draft = { element, anchor: sample(prompt, 400).anchor, style: defaultStyle, note: 'x'.repeat(250) };
  expect(saveAnnotation(previous, { ...draft, note: draft.note + 'x' })).toBeNull();
  const last = saveAnnotation(previous, draft)!;
  expect(last.payload.items[0].order).toBe(400);
  const full = { ...previous, [prompt]: last.payload };
  expect(saveAnnotation(full, draft)).toBeNull();
  expect(updateAnnotation(full, prompt, 400, { note: 'y'.repeat(251) })).toBeNull();
  const edit = updateAnnotation(full, prompt, 400, { style: { colour: 'blue', underline: true }, note: 'new' })!;
  expect(edit.payload.items).toEqual([{ anchor: draft.anchor, order: 400, note: 'new', style: { colour: 'blue', underline: true } }]);
  expect(full[prompt].items[0].note).toBe(draft.note);
  expect(removeAnnotation(full, prompt, 400)?.payload.items).toEqual([]);
  expect(removeAnnotation(full, prompt, 1)).toBeNull();
  expect(updateAnnotation(full, prompt, 1, { note: 'wrong owner' })).toBeNull();
  unmount(host);
});

it('edits only note and style on the earliest overlap, preserving both original endpoints and the other record', () => {
  const first = sample(scope, 1);
  const second = { ...sample(scope, 2), anchor: { ...first.anchor, start: 4, end: 9 } };
  const store = { [scope]: payload([first, second]) };
  const host = document.createElement('div');
  const element = draw(host, blocks, annotationsFor(store, scope, 2));
  const hit = firstOverlap(store, { element, anchor: { ...first.anchor, start: 5, end: 7 } })!;
  expect(hit.order).toBe(1);
  expect(element.querySelector('[data-apcy-mark="1 2"]')?.classList.contains('Blocks__mark--editing')).toBe(true);
  const change = updateAnnotation(store, scope, hit.order, { note: 'new', style: { underline: true } })!;
  expect(change.payload.items).toEqual([{ ...first, note: 'new', style: { ...defaultStyle, underline: true } }, second]);
  const layer = annotationsFor({ [scope]: change.payload }, scope);
  draw(host, blocks, layer);
  expect(element.querySelector('.Blocks__mark--editing')).toBeNull();
  expect([...element.querySelectorAll('[data-apcy-mark~="1"]')].map(mark => mark.textContent).join('')).toBe('abcdef');
  expect(first).toEqual(sample(scope, 1));
  unmount(host);
});

it('ignores foreign versions, malformed snapshot entries and duplicate ids, ordering records by creation', () => {
  const item = sample(scope, 3);
  const choice = key.choice(1, 'B');
  const store = { [scope]: { v: 1, items: [
    null, item, sample(scope, 1), { ...item, note: 'duplicate' }, sample(choice, 2),
    { ...sample(scope, 2), note: 'x'.repeat(251) }, { ...sample(scope, 4), style: { colour: 'unexpected', underline: true } },
    { ...sample(scope, 5), anchor: { ...item.anchor, start: 0.4 } }, { ...item, order: -1 },
  ] }, [choice]: payload([sample(choice, 1), sample(choice, 2)]) };
  expect(annotationsFor(store, scope).records).toEqual([sample(scope, 1), item]);
  expect(annotationsFor(store, choice).records).toEqual([sample(choice, 2)]);
  for (const value of [null, [item], { note: 'legacy' }, { v: 2, items: [item] }, { v: 1, items: {} }])
    expect(annotationsFor({ [scope]: value }, scope).records).toEqual([]);
});

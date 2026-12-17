import { expect, it } from 'vitest';
import { annotationScope as key, annotationsFor, defaultStyle, removeAnnotation, saveAnnotation, type Annotation } from './index';

const scope = key.stem(1);
const sample = (scope: string, order: number): Annotation => ({
  anchor: { scope, startBlock: '0', endBlock: '1', start: 6, end: 10 }, style: defaultStyle, note: 'review', order,
});

it('enforces both DEC-51 limits across sections and permits editing and removal at capacity', () => {
  const prompt = key.prompt('B', 'i');
  const earlier = Array.from({ length: 399 }, (_, i) => sample(scope, i + 1));
  const previous = { [scope]: earlier };
  const draft = { anchor: sample(prompt, 400).anchor, style: defaultStyle, note: 'x'.repeat(250) };
  expect(saveAnnotation(previous, { ...draft, note: draft.note + 'x' })).toBeNull();
  const last = saveAnnotation(previous, draft)!;
  expect(last.payload[0].order).toBe(400);
  const full = { ...previous, [prompt]: last.payload };
  expect(saveAnnotation(full, draft)).toBeNull();
  const edit = saveAnnotation(full, { ...last.payload[0], style: { colour: 'blue', underline: true }, note: 'new' })!;
  expect(edit.payload).toEqual([{ ...draft, order: 400, note: 'new', style: { colour: 'blue', underline: true } }]);
  expect(full[prompt][0].note).toBe(draft.note);
  expect(removeAnnotation(full, prompt, 400)?.payload).toEqual([]);
  expect(removeAnnotation(full, prompt, 1)).toBeNull();
  expect(saveAnnotation(full, { ...draft, order: 1 })).toBeNull();
});

it('ignores unusable opaque snapshot entries and orders unique records by creation', () => {
  const item = sample(scope, 3);
  const store = { [scope]: [
    null, item, sample(scope, 1), { ...item, note: 'duplicate' }, sample(key.choice(1, 'B'), 2),
    { ...sample(scope, 2), note: 'x'.repeat(251) }, { ...sample(scope, 4), style: { colour: 'unexpected', underline: true } },
    { ...sample(scope, 5), anchor: { ...item.anchor, start: 0.4 } }, { ...item, order: -1 },
  ] };
  expect(annotationsFor(store, scope).records).toEqual([sample(scope, 1), item]);
  expect(annotationsFor({ [scope]: { note: 'legacy' } }, scope).records).toEqual([]);
});

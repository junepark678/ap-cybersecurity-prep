// Annotation records are plain data (#84): no DOM here, so this runs in the node environment.
import { describe, expect, it } from 'vitest';
import {
  addAnnotation, annotationsAt, countAnnotations, DEFAULT_STYLE, marksFor, MAX_ANNOTATIONS, MAX_NOTE_LENGTH,
  readAnnotations, removeAnnotation, toPayload, updateAnnotation, type Annotation,
} from './model';
import { annotationCommand, annotationKey, annotationsOf, isAnnotatableScope, ownerOf, questionScopes } from './scopes';

const anchor = (start: number, end: number, scope = 'ex-q01.stem') => ({ scope, start, end });
function build(...anchors: ReturnType<typeof anchor>[]): Annotation[] {
  let list: Annotation[] = [];
  for (const item of anchors) { const result = addAnnotation(list, item); if (!result.ok) throw new Error(result.reason); list = result.list; }
  return list;
}

describe('records', () => {
  it('get increasing created orders that are never reused while a larger one remains', () => {
    const list = build(anchor(0, 4), anchor(2, 9), anchor(5, 6));
    expect(list.map((item) => item.order)).toEqual([1, 2, 3]);
    const without = removeAnnotation(list, 2);
    expect(without.map((item) => item.order)).toEqual([1, 3]);
    const added = addAnnotation(without, anchor(1, 2));
    expect(added.ok && added.annotation.order).toBe(4);
    expect(list[0].style).toEqual(DEFAULT_STYLE);
  });

  it('round-trip through JSON as the payload the engine stores', () => {
    const list = build(anchor(0, 4), anchor(3, 8, 'ex-s01.stimulus'));
    const edited = updateAnnotation(list, 2, { style: { colour: 'blue', underline: 'solid' }, note: 'Row 4 is the first failure.' });
    if (!edited.ok) throw new Error(edited.reason);
    const payload = JSON.parse(JSON.stringify(toPayload(edited.list)));
    expect(payload).toEqual({ v: 1, items: edited.list });
    expect(readAnnotations(payload)).toEqual(edited.list);
    expect(edited.list[1].anchor).toEqual(list[1].anchor);
  });

  it('read a foreign or damaged payload as what checks out, never throwing', () => {
    const good = toPayload(build(anchor(0, 4))).items[0];
    for (const payload of [undefined, null, [], [good], { v: 2, items: [good] }, { v: 1 }, { v: 1, items: 'x' }]) expect(readAnnotations(payload)).toEqual([]);
    const bad = [
      { ...good, order: -1 }, { ...good, order: 1.5 }, { ...good, anchor: { scope: ' ', start: 0, end: 1 } },
      { ...good, anchor: { scope: 's', start: 3, end: 3 } }, { ...good, anchor: { scope: 's', start: 4, end: 2 } },
      { ...good, style: { colour: 'green', underline: 'none' } }, { ...good, style: { colour: 'yellow', underline: 'wavy' } },
      { ...good, note: 'x'.repeat(MAX_NOTE_LENGTH + 1) }, { ...good, note: 3 }, 'text',
    ];
    expect(readAnnotations({ v: 1, items: [...bad, good, { ...good, note: 'second with the same order' }] })).toEqual([good]);
  });

  it('keep notes to 250 characters and an attempt to 400 records (DEC-51)', () => {
    expect(addAnnotation([], anchor(0, 1), { note: 'x'.repeat(MAX_NOTE_LENGTH) }).ok).toBe(true);
    expect(addAnnotation([], anchor(0, 1), { note: 'x'.repeat(MAX_NOTE_LENGTH + 1) })).toEqual({ ok: false, reason: 'noteTooLong' });
    expect(addAnnotation([], anchor(0, 1), { attemptCount: MAX_ANNOTATIONS })).toEqual({ ok: false, reason: 'limitReached' });
    expect(addAnnotation([], anchor(2, 2))).toEqual({ ok: false, reason: 'invalidAnchor' });
    expect(updateAnnotation([], 1, { note: '' })).toEqual({ ok: false, reason: 'notFound' });
    expect(updateAnnotation(build(anchor(0, 1)), 1, { note: 'x'.repeat(MAX_NOTE_LENGTH + 1) })).toEqual({ ok: false, reason: 'noteTooLong' });
    const all = { 'I:a': toPayload(build(anchor(0, 1), anchor(1, 2))), 'I:b': toPayload(build(anchor(0, 1))), 'II:c': [{ note: 'foreign' }] };
    expect(countAnnotations(all)).toBe(3);
  });

  it('become marks per scope in created order, the one being edited marked active', () => {
    const list = build(anchor(5, 9), anchor(0, 4, 'ex-q01.option-A'), anchor(2, 7));
    expect(marksFor([...list].reverse(), 'ex-q01.stem', 3)).toEqual([
      { id: '1', start: 5, end: 9, colour: 'yellow', underline: 'none' },
      { id: '3', start: 2, end: 7, colour: 'yellow', underline: 'none', active: true },
    ]);
    expect(annotationsAt(list, anchor(6, 7)).map((item) => item.order)).toEqual([1, 3]);
    expect(annotationsAt(list, anchor(9, 12))).toEqual([]);
  });
});

describe('owners and scopes', () => {
  it('give a set question its own records and its set stimulus records', () => {
    const inSet = questionScopes({ id: 'ex-q10', stimulus: { ref: 'ex-s01' } });
    expect(inSet).toEqual({
      stem: 'ex-q10.stem', stimulus: 'ex-s01.stimulus', owners: ['ex-q10', 'ex-s01'],
      options: { A: 'ex-q10.option-A', B: 'ex-q10.option-B', C: 'ex-q10.option-C', D: 'ex-q10.option-D' },
    });
    expect(questionScopes({ id: 'ex-q05', stimulus: { blocks: [] } }).stimulus).toBe('ex-q05.stimulus');
    expect(questionScopes({ id: 'ex-q01', stimulus: null })).toMatchObject({ stimulus: null, owners: ['ex-q01'] });
    expect(ownerOf('ex-s01.stimulus')).toBe('ex-s01');
    expect(ownerOf('ex.directions')).toBeNull();
    expect(['ex-q1.stem', 'ex-q1.option-D', 'ex-s1.stimulus', 'ex-S1.source', 'ex-B-i.prompt'].every(isAnnotatableScope)).toBe(true);
    expect(['ex.directions', 'ex-q1.explanation', 'ex-q1.option-E', 'stem', '.stem', 'a b.stem'].some(isAnnotatableScope)).toBe(false);
  });

  it('store each owner under its section key with the engine command', () => {
    const list = build(anchor(0, 3, 'ex-s01.stimulus'));
    const command = annotationCommand('I', 'ex-s01', list);
    expect(command).toEqual({ type: 'setAnnotations', scope: 'I:ex-s01', payload: toPayload(list) });
    expect(annotationKey('II', 'ex-S1')).toBe('II:ex-S1');
    expect(annotationsOf({ [command.scope]: command.payload }, 'I', ['ex-q10', 'ex-s01'])).toEqual(list);
    expect(annotationsOf({ [command.scope]: command.payload }, 'II', ['ex-s01'])).toEqual([]);
  });
});

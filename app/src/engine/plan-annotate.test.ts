import { describe, expect, it } from 'vitest';
import { finishPart as finish, planFixture as fixture } from '../testing/plan-fixture';
import type { PlanAnnotation } from './plan-annotations';

// ADR 0007 (#452): what the session's `annotate` command accepts. The payload format itself is plan-annotations.test.ts.
const record = (order: number, note = ''): PlanAnnotation =>
  ({ anchor: { startBlock: '0', endBlock: '0', start: 0, end: 4 }, style: { colour: 'yellow', underline: false }, note, order });
const payload = (scopes: Record<string, PlanAnnotation[]>) => ({ v: 1, scopes });
const Q1 = 'fx-math-m1-q01';
const Q2 = 'fx-math-m1-q02';

async function open(form = 'fx-math') {
  const { start } = fixture(form);
  const session = start();
  await session.ready;
  expect(await session.dispatch({ type: 'begin' })).toBe(true);
  return session;
}

describe('the annotate command on a plan item', () => {
  it('saves highlights and notes on the open item and changes nothing else', async () => {
    const session = await open();
    await session.dispatch({ type: 'respond', id: Q1, value: 'B' });
    await session.dispatch({ type: 'eliminate', id: Q1, option: 'C', eliminated: true });
    await session.dispatch({ type: 'mark', id: Q1, marked: true });
    const before = structuredClone(session.getState());
    const saved = payload({ stem: [record(1)], 'choice:B': [record(2, 'Check the sign.')], 'choice:D': [] });
    expect(await session.dispatch({ type: 'annotate', id: Q1, payload: saved })).toBe(true);
    const after = session.getState();
    expect(after.items[Q1]).toEqual({ ...before.items[Q1], annotations: saved });
    expect({ ...after, items: { ...after.items, [Q1]: before.items[Q1] } }).toEqual(before);
    saved.scopes.stem[0].note = 'changed after saving';
    expect((after.items[Q1].annotations as typeof saved).scopes.stem[0].note).toBe('');
    expect(await session.dispatch({ type: 'annotate', id: Q1, payload: payload({}) })).toBe(true);
    expect(session.getState().items[Q1]).toEqual({ ...before.items[Q1], annotations: payload({}) });
  });

  it.each([
    ['a future version', { v: 2, scopes: {} }],
    ['the legacy shape', { v: 1, items: [] }],
    ['a passage on an item without one', payload({ passage: [record(1)] })],
    ['a fifth choice', payload({ 'choice:E': [record(1)] })],
    ['the directions', payload({ directions: [record(1)] })],
    ['an order twice', payload({ stem: [record(1)], 'choice:A': [record(1)] })],
    ['a note too long', payload({ stem: [record(1, 'x'.repeat(251))] })],
  ])('refuses %s', async (_, value) => {
    const session = await open();
    const before = session.getState();
    expect(await session.dispatch({ type: 'annotate', id: Q1, payload: value })).toBe(false);
    expect(session.getState()).toBe(before);
  });

  it('refuses an item that is not open, a choice on a written item, and anything outside a sitting', async () => {
    const { start } = fixture('fx-math');
    const session = start();
    await session.ready;
    expect(await session.dispatch({ type: 'annotate', id: Q1, payload: payload({ stem: [record(1)] }) })).toBe(false);
    await session.dispatch({ type: 'begin' });
    expect(await session.dispatch({ type: 'annotate', id: Q2, payload: payload({ stem: [record(1)] }) })).toBe(false);
    await session.dispatch({ type: 'review' });
    expect(await session.dispatch({ type: 'annotate', id: Q1, payload: payload({ stem: [record(1)] }) })).toBe(false);
    await session.dispatch({ type: 'finish', confirmed: true });
    await session.dispatch({ type: 'skipBreak' });
    await session.dispatch({ type: 'begin' });
    const typed = 'fx-math-m2-q01';
    expect(await session.dispatch({ type: 'annotate', id: typed, payload: payload({ 'choice:A': [record(1)] }) })).toBe(false);
    expect(await session.dispatch({ type: 'annotate', id: typed, payload: payload({ stem: [record(1)] }) })).toBe(true);
    expect(session.getState().items[Q1].annotations).toBeUndefined();
  });

  it('counts orders and the 400-record limit across the attempt, and edits and removes at capacity', async () => {
    const session = await open();
    const block = (from: number, count: number) => Array.from({ length: count }, (_, i) => record(from + i));
    expect(await session.dispatch({ type: 'annotate', id: Q1, payload: payload({ stem: block(1, 200), 'choice:A': block(201, 199) }) })).toBe(true);
    await session.dispatch({ type: 'next' });
    expect(await session.dispatch({ type: 'annotate', id: Q2, payload: payload({ stem: [record(5)] }) })).toBe(false);
    expect(await session.dispatch({ type: 'annotate', id: Q2, payload: payload({ stem: block(400, 2) }) })).toBe(false);
    expect(await session.dispatch({ type: 'annotate', id: Q2, payload: payload({ stem: [record(400)] }) })).toBe(true);
    await session.dispatch({ type: 'back' });
    expect(await session.dispatch({ type: 'annotate', id: Q1, payload: payload({ stem: block(1, 200), 'choice:A': block(201, 200) }) })).toBe(false);
    const edited = block(1, 200).map(item => item.order === 7 ? { ...item, note: 'edited at capacity' } : item);
    expect(await session.dispatch({ type: 'annotate', id: Q1, payload: payload({ stem: edited, 'choice:A': block(201, 199) }) })).toBe(true);
    expect(await session.dispatch({ type: 'annotate', id: Q1, payload: payload({ stem: edited.slice(1), 'choice:A': block(201, 199) }) })).toBe(true);
    expect(await session.dispatch({ type: 'annotate', id: Q1, payload: payload({ stem: [...edited.slice(1), record(1)], 'choice:A': block(201, 199) }) })).toBe(true);
  });

  it('refuses a prompt included to read only in a later part', async () => {
    const { start, exam } = fixture('fx-paper4');
    exam.manifest.plan.modules.find(module => module.id === 'm4')!.review = 'all';
    const session = start();
    await session.ready;
    const earlier = 'fx-paper4-m1-q01';
    await session.dispatch({ type: 'begin' });
    expect(await session.dispatch({ type: 'annotate', id: earlier, payload: payload({ stem: [record(1)] }) })).toBe(true);
    await finish(session);
    await session.dispatch({ type: 'begin' });
    await finish(session);
    await session.dispatch({ type: 'skipBreak' });
    await session.dispatch({ type: 'begin' });
    await finish(session);
    await session.dispatch({ type: 'begin' });
    await session.dispatch({ type: 'review' });
    expect(await session.dispatch({ type: 'go', id: earlier })).toBe(true);
    expect(session.policy()?.current).toMatchObject({ id: earlier, writable: false });
    expect(await session.dispatch({ type: 'annotate', id: earlier, payload: payload({}) })).toBe(false);
    expect(session.getState().items[earlier].annotations).toEqual(payload({ stem: [record(1)] }));
  });
});

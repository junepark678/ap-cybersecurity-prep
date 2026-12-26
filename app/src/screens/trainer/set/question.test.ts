import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { runInNewContext } from 'node:vm';
import { describe, expect, it, vi } from 'vitest';
import type { SetPlan, TrainerIndex, TrainerItem, TrainerPack } from '../../../trainer/types';
import { setText } from '../../../text/trainer-set';
import { createItems, numberProblem, optionOrder, shortcut } from './question';

const registry: Record<string, unknown> = {};
for (const file of ['index', 'packs/cy-1-1', 'packs/cy-1-2', 'packs/cy-3-4'])
  runInNewContext(readFileSync(resolve(import.meta.dirname, `../../../../e2e/fixtures/trainer/compiled/${file}.js`), 'utf8'), { self: { APCY_DATA: registry } });
const index = registry['trainer/index'] as TrainerIndex;
const packOf = (id: string) => registry[`trainer/pack/${id}`] as TrainerPack;
const item = (id: string): TrainerItem => [...packOf('cy-1-1').items, ...packOf('cy-1-2').items, ...packOf('cy-3-4').items].find(found => found.id === id)!;
const ids = (set: string, id = 'x-fxtrainer-001') => optionOrder(set, item(id)).map(option => option.id).join('');

describe('the order of the options (#532)', () => {
  it('is the same each time for a set and a question, and fixed where the question says so', () => {
    expect(ids('5e7')).toBe(ids('5e7'));
    expect([...ids('5e7')].sort().join('')).toBe('abcd');
    expect(new Set(Array.from({ length: 50 }, (_, k) => ids(`set${k}`, 'x-fxtrainer-014')))).toEqual(new Set(['abcd']));
  });

  it('puts every option in every place about equally often, in all 24 orders', () => {
    const orders = Array.from({ length: 4800 }, (_, k) => ids((k * 7919).toString(16).padStart(32, '0')));
    expect(new Set(orders).size).toBe(24);
    for (const option of 'abcd') for (let place = 0; place < 4; place += 1) {
      const share = orders.filter(order => order[place] === option).length / orders.length;
      expect(share, `${option} at ${place}`).toBeGreaterThan(0.2);
      expect(share, `${option} at ${place}`).toBeLessThan(0.3);
    }
  });
});

describe('the questions at hand', () => {
  const pick = { item: 'x-fxtrainer-001', rev: 1, skill: 'cy-1-1', why: 'new' as const };

  it('are there at once when the pack is loaded', async () => {
    const asked: string[] = [];
    const items = createItems(index, async group => { asked.push(group); return packOf(group); });
    expect(items.ready(pick)).toBeUndefined();
    await items.load(pick);
    expect(items.ready(pick)?.id).toBe(pick.item);
    expect(items.ready({ ...pick, item: 'x-fxtrainer-007', skill: 'cy-1-2' })).toBeUndefined();
    expect(asked).toEqual(['cy-1-1']);
  });

  it('are null when the pack holds no such question, and a pack that failed can be asked for again', async () => {
    let fail = true;
    const items = createItems(index, async group => { if (fail) throw new Error('missing'); return packOf(group); });
    await expect(items.load(pick)).rejects.toThrow('missing');
    expect(items.ready(pick)).toBeUndefined();
    fail = false;
    await items.load(pick);
    expect(items.ready({ ...pick, rev: 9 })).toBeNull();
  });

  it('are fetched ahead, with the pack of a sheet too, and a failure is left for the time they are needed', async () => {
    const asked: string[] = [];
    let fail = false;
    const items = createItems(index, async group => { asked.push(group); if (fail) throw new Error('missing'); return packOf(group); });
    const plan: SetPlan = { set: 'a', mode: 'quick', minutes: 5, program: null, skills: [] };
    items.ahead(null);
    expect(asked).toEqual([]);
    items.ahead({ plan, skill: pick.skill, pick });
    await new Promise(done => { setTimeout(done); });
    expect(items.ready(pick)?.id).toBe(pick.item);
    items.ahead({ plan, skill: pick.skill, pick });
    expect(asked, 'once').toEqual(['cy-1-1']);
    fail = true;
    items.ahead({ plan, skill: 'cy-3-4', pick: null });
    await new Promise(done => { setTimeout(done); });
    expect(asked).toEqual(['cy-1-1', 'cy-3-4']);
  });

  it('are not there before their drawing is, and are there without one that does not load', async () => {
    const images: { src: string; onload(): void; onerror(): void }[] = [];
    vi.stubGlobal('Image', class { constructor() { images.push(this as never); } });
    try {
      const stem = [{ type: 'figure', src: 'figures/cy-1-1/a.svg' }];
      const drawn = { ...packOf('cy-1-1'), items: packOf('cy-1-1').items.map(found => ({ ...found, stem })) } as unknown as TrainerPack;
      for (const end of ['onload', 'onerror'] as const) {
        const items = createItems(index, async () => drawn), loaded = items.load(pick);
        await Promise.resolve();
        await Promise.resolve();
        expect(items.ready(pick)).toBeUndefined();
        const image = images.pop()!;
        expect(image.src).toBe('trainer/figures/cy-1-1/a.svg');
        image[end]();
        await loaded;
        expect(items.ready(pick)?.id).toBe(pick.item);
      }
    } finally { vi.unstubAllGlobals(); }
  });

  it('are shown without a drawing that has not come in three seconds', async () => {
    vi.useFakeTimers();
    vi.stubGlobal('Image', class {});
    try {
      const stem = [{ type: 'figure', src: 'figures/cy-1-1/a.svg' }];
      const items = createItems(index, async () => ({ ...packOf('cy-1-1'), items: packOf('cy-1-1').items.map(found => ({ ...found, stem })) }) as unknown as TrainerPack);
      const loaded = items.load(pick);
      await vi.advanceTimersByTimeAsync(2900);
      expect(items.ready(pick)).toBeUndefined();
      await vi.advanceTimersByTimeAsync(200);
      await loaded;
      expect(items.ready(pick)?.id).toBe(pick.item);
    } finally {
      vi.unstubAllGlobals();
      vi.useRealTimers();
    }
  });
});

it('says of a number that it is too long, and of anything else that it is no number', () => {
  for (const text of ['1.5000000000000000', '-1.500000000000000', '\u22121.500000000000000', '10000000000/3000000000'])
    expect(numberProblem('plain', text), text).toBe('This number is too long. Use at most 16 characters.');
  expect(numberProblem('sat', '3.14159')).toBe('This number is too long. Use at most 5 characters.');
  expect(numberProblem('sat', '-3.14159')).toBe('This number is too long. Use at most 6 characters.');
  for (const text of ['1 1/2', '3/', '1.5.0', 'one and a half, or 3/2', '1,500,000,000,000,000']) for (const entry of ['plain', 'sat'] as const)
    expect(numberProblem(entry, text), text).toBe(setText.notANumber);
});

it('reads a shortcut by its letter, or by its place on the keyboard where the layout types none', () => {
  expect(shortcut({ key: 'D', code: 'KeyD' })).toBe('d');
  expect(shortcut({ key: 'd', code: 'KeyE' }), 'another Latin layout').toBe('d');
  expect(shortcut({ key: 'ㅇ', code: 'KeyD' })).toBe('d');
  expect(shortcut({ key: 'Unidentified', code: 'Numpad3' })).toBe('3');
  expect(shortcut({ key: 'Enter', code: 'NumpadEnter' })).toBe('enter');
  expect(shortcut({ key: 'ArrowDown', code: 'ArrowDown' })).toBe('');
});

import { expect, it } from 'vitest';
import { practiceStore } from './practice-calculator';

const KEY = 'apcy:calculator';
const held = (values = new Map<string, string>()) => ({
  values, getItem: (key: string) => values.get(key) ?? null, setItem: (key: string, value: string) => { values.set(key, value); },
});

it('keeps what is typed under one key of the device and opens with it again', () => {
  const storage = held();
  const store = practiceStore(storage);
  expect(store.modes).toEqual(['graphing']);
  expect(storage.values.size).toBe(0);
  store.edit('e1', '7*6');
  expect([...storage.values.keys()]).toEqual([KEY]);
  const again = practiceStore(storage);
  expect(again.state.expressions.map(({ text }) => text)).toEqual(['7*6']);
  expect(again.resetNotice).toBe(false);
});

it('starts empty over what cannot be read, and goes on without a storage that takes nothing', () => {
  const broken = practiceStore(held(new Map([[KEY, '{not json']])));
  expect(broken.state.expressions.map(({ text }) => text)).toEqual(['']);
  const full = practiceStore({ getItem: () => null, setItem: () => { throw new Error('full'); } });
  full.edit('e1', '1+1');
  expect(full.state.expressions[0]!.text).toBe('1+1');
});

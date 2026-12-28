import { expect, it } from 'vitest';
import { CHUNK_CODE, SHARED_PACKAGES, SHARED_SOURCES } from '../../../../scripts/paper-chunk.mjs';
import { SHARED } from './shared';

it('gives the chunk every name that its build leads to the page', () => {
  expect(Object.keys(SHARED).sort()).toEqual([...SHARED_PACKAGES, ...Object.keys(SHARED_SOURCES)].sort());
  for (const [key, { names }] of Object.entries(SHARED_SOURCES)) {
    const held = SHARED[key as keyof typeof SHARED] as Record<string, unknown>;
    expect(Object.keys(held).sort(), key).toEqual([...names].sort());
    for (const name of names) expect(held[name], `${key}: ${name}`).toBeDefined();
  }
});

it('keeps the paper and the calculator out of what the phone loads at its start', () => {
  for (const file of ['src/calculator/field/MathField.tsx', 'src/calculator/session.ts', 'src/shell/phone/paper/Paper.tsx', 'src/shell/phone/paper/line.ts', 'src/shell/phone/paper/index.ts'])
    expect(CHUNK_CODE.test(file), file).toBe(true);
  for (const file of ['src/shell/phone/paper/slot.ts', 'src/shell/phone/paper/shared.ts', 'src/shell/phone/Keys.tsx', 'src/trainer/calculator.ts', 'src/screens/trainer/set/notes.ts'])
    expect(CHUNK_CODE.test(file), file).toBe(false);
});

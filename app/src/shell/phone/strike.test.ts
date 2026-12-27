import { expect, it } from 'vitest';
import { strikesOut } from './strike';

it('a swipe strikes past a third of the choice or with speed, either way, and not when it is thrown back', () => {
  const width = 380;
  expect(strikesOut(130, 0, width)).toBe(true);
  expect(strikesOut(-130, 0, width)).toBe(true);
  expect(strikesOut(120, 0, width)).toBe(false);
  expect(strikesOut(-60, -0.8, width), 'a short throw to the left').toBe(true);
  expect(strikesOut(60, 0.8, width), 'and to the right').toBe(true);
  expect(strikesOut(20, 0.8, width), 'not before it has left its place').toBe(false);
  expect(strikesOut(200, -0.4, width), 'thrown back').toBe(false);
  expect(strikesOut(-200, 0.4, width)).toBe(false);
  expect(strikesOut(0, 0, width)).toBe(false);
});

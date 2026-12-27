import { expect, it } from 'vitest';
import { goesOn, speed } from './swipe';

const WIDTH = 412;

it('reads the speed of the page from its last tenth of a second', () => {
  expect(speed([])).toBe(0);
  expect(speed([{ t: 0, x: 0 }])).toBe(0);
  // A finger that went slowly and then threw the page.
  expect(speed([{ t: 0, x: 0 }, { t: 400, x: -20 }, { t: 450, x: -40 }, { t: 500, x: -90 }])).toBeCloseTo(-0.7);
  // One that stopped before it let go.
  expect(speed([{ t: 0, x: 0 }, { t: 100, x: -200 }, { t: 300, x: -200 }, { t: 380, x: -200 }])).toBe(0);
});

it.each([
  ['past a third and at rest', -140, 0, true],
  ['under a third and slow', -130, -0.2, false],
  ['a short throw to the left', -40, -0.8, true],
  ['a throw that has hardly left its place', -10, -0.8, false],
  ['past a third, thrown back', -200, 0.6, false],
  ['past a third, still going', -200, -0.1, true],
  ['where it was', 0, 0, false],
])('a page let go %s goes on or stays', (_, x, v, on) => {
  expect(goesOn(x, v, WIDTH)).toBe(on);
});

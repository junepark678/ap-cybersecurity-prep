import type { Point } from '../calculator/fit/fit';

/** The rows of the surface lab's presets, and the table of the one that has a table. */
export const surfaceLab: { readonly presets: Record<string, readonly string[]>; readonly table: readonly Point[] } = {
  presets: {
    start: ['x^2-3', 'sin(x)'],
    // Three heavy rows among ten: tan(x), an implicit relation, and an integral of x. They come last: the engine gives a row
    // an equal share of the steps that are left, and the integral needs what the plain rows did not spend.
    ten: ['x^2-3', 'sin(x)', '2x+1', 'sqrt(x+8)', '1/x', 'abs(x)-5', 'cos(2x)+4', 'tan(x)', 'x^2+y^2=36', 'integral(x,0,x)'],
    trig: ['sin(x)', 'cos(x)'],
    relations: ['y<2x+1', 'y>=-x-2', 'x^2+y^2<=25', 'x=3'],
    pieces: ['{x < 1: x, x >= 1: 3}', '{-8 < x <= -4: -6}', 'floor(x)'],
    paths: ['r = 4 + 3cos(3theta)', '(6cos(t), 3sin(t))', '(t, 8/t) : 1 <= t < 8'],
    sequence: ['seq(n^2 - 3, n, -2, 5)', 'seq(8/n, n, 1, 10)'],
    table: ['x/2'],
    slider: ['a = 1', 'b = -2', 'a x + b', 'a x^2 + b'],
    fine: ['sin(1000000x)', 'x/2'],
    six: ['x+6', 'x+3', 'x', 'x-3', 'x-6', 'x-9'],
    empty: []
  },
  table: [{ x: -6, y: -4.1 }, { x: -3, y: -1.2 }, { x: -1, y: 0.4 }, { x: 2, y: 2.9 }, { x: 4, y: 4.2 }, { x: 7, y: 7.6 }]
};

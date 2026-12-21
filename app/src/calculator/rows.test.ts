import { describe, expect, it } from 'vitest';
import { evaluateRows, isDefined, isFailure, isValue, LIMITS, type RowInput, type RowOutput } from './index';
import { expectFailure, valueOf } from './testing';

const rows = (...texts: string[]): RowInput[] => texts.map((text, index) => ({ id: `r${index}`, text }));
const last = <T>(list: readonly T[]): T => list[list.length - 1]!;
const byId = (outputs: readonly RowOutput[]) => Object.fromEntries(outputs.map(output => [output.id, output.result]));

describe('variables and one-argument functions across rows', () => {
  const sample: RowInput[] = [
    { id: 'call', text: 'f(3)' },
    { id: 'a', text: 'a=2' },
    { id: 'f', text: 'f(x)=x^2+a' }
  ];

  it('resolves names in dependency order, whatever the row order', () => {
    const results = byId(evaluateRows(sample));
    expect(results.call).toEqual({ value: 11 });
    expect(results.a).toEqual({ value: 2 });
    expect(results.f).toEqual({ defined: { kind: 'function', name: 'f', parameter: 'x' } });
  });

  it('gives the same result for each row under all six row orders', () => {
    const permutations = [[0, 1, 2], [0, 2, 1], [1, 0, 2], [1, 2, 0], [2, 0, 1], [2, 1, 0]];
    for (const order of permutations) {
      expect(byId(evaluateRows(order.map(index => sample[index]!)))).toEqual(byId(evaluateRows(sample)));
    }
  });

  it('supports chains, shadowing by the parameter and functions that call functions', () => {
    const results = byId(evaluateRows([
      { id: 'c', text: 'c=b*2' }, { id: 'b', text: 'b=a+1' }, { id: 'a', text: 'a=3' },
      { id: 'x', text: 'x=5' }, { id: 'inc', text: 'inc(x)=x+1' }, { id: 'twice', text: 'twice(y)=inc(inc(y))' },
      { id: 'useInc', text: 'inc(1)' }, { id: 'useTwice', text: 'twice(1)+x' }, { id: 'useX', text: 'x*2' },
      { id: 'mixed', text: '2c+sin(a)' }
    ], 'radians'));
    expect(results.c).toEqual({ value: 8 });
    expect(results.useInc).toEqual({ value: 2 }); // the parameter x shadows the row x=5
    expect(results.useTwice).toEqual({ value: 8 }); // inc(inc(1)) + 5
    expect(results.useX).toEqual({ value: 10 });
    expect(valueOf(results.mixed!)).toBeCloseTo(16 + Math.sin(3), 12);
  });

  it('lets a parameter shadow a function of the same name when it is called, not just when it is read', () => {
    const results = byId(evaluateRows(rows('x(t)=42', 'f(x)=x(3)', 'f(2)')));
    expect(results.r0).toEqual({ defined: { kind: 'function', name: 'x', parameter: 't' } });
    // x is the number 2 inside f: calling it is the same mistake as calling a variable, with the same hint.
    expectFailure(results.r1!, 'unknownName', { start: 5, end: 6 });
    expectFailure(results.r2!, 'unknownName', { start: 0, end: 4 });
    expect(results.r1).toMatchObject({ message: expect.stringContaining('x*(...)') });
    expect(results.r2).toMatchObject({ message: expect.stringContaining('write x*(...) to multiply') });
  });

  it('a shadowed call is no dependency, and writing the multiplication out works', () => {
    const results = byId(evaluateRows(rows('x(t)=42', 'g(x)=x*(3)', 'g(2)', 'h(x)=x(x)', 'x=h(1)')));
    expect(results.r2).toEqual({ value: 6 });
    expectFailure(results.r3!, 'unknownName', { start: 5, end: 6 });
    // `x=h(1)` is a variable and `x(t)=42` a function: two definitions of x make the name ambiguous, which is its own failure.
    expect(results.r4).toMatchObject({ code: 'unknownName' });
    expect(results.r0).toEqual({ defined: { kind: 'function', name: 'x', parameter: 't' } });
  });

  it('applies the angle mode inside user functions', () => {
    const results = byId(evaluateRows(rows('s(t)=sin(t)', 's(30)'), 'degrees'));
    expect(valueOf(results.r1!)).toBeCloseTo(0.5, 12);
  });

  it('reports each row kind', () => {
    expect(evaluateRows(rows('', 'a=1', 'f(x)=x', '1+1', '1+')).map(output => output.kind))
      .toEqual(['blank', 'variable', 'function', 'expression', 'invalid']);
  });
});

describe('definition rows', () => {
  it('yield a defined result, never a number', () => {
    const [definition] = evaluateRows(rows('f(x)=x^2+1'));
    expect(definition!.result).toEqual({ defined: { kind: 'function', name: 'f', parameter: 'x' } });
    expect(isDefined(definition!.result)).toBe(true);
    expect(isValue(definition!.result)).toBe(false);
    expect(definition!.result).not.toHaveProperty('value');
  });

  it('a definition is not evaluated until it is called, so a body that fails for some inputs is still defined', () => {
    const results = byId(evaluateRows(rows('f(x)=1/x', 'f(2)', 'f(0)')));
    expect(isDefined(results.r0!)).toBe(true);
    expect(results.r1).toEqual({ value: 0.5 });
    expectFailure(results.r2!, 'divisionByZero', { start: 0, end: 4 });
    expect(results.r2).toMatchObject({ message: expect.stringContaining('In f') });
  });

  it('a blank row is its own result', () => {
    expect(evaluateRows(rows('  ', ''))[1]!.result).toEqual({ blank: true });
  });
});

describe('names that do not resolve', () => {
  it.each<[string[], number, string, number, number]>([
    [['a=zz+1'], 0, 'unknownName', 2, 4],
    [['f(x)=x+zz'], 0, 'unknownName', 7, 9],
    [['a=1', 'a(3)'], 1, 'unknownName', 0, 1], // a variable is not a function
    [['f(x)=x', 'f+1'], 1, 'unknownName', 0, 1], // a function is not a value
    [['f(x)=x', 'f(1,2)'], 1, 'arity', 0, 6],
    [['f(x)=x', 'f()'], 1, 'arity', 0, 3],
    [['a=1', 'a=2', 'b=a'], 2, 'unknownName', 2, 3], // two rows define a
    [['2+', 'b=a'], 1, 'unknownName', 2, 3] // a row that does not parse defines nothing
  ])('%j row %d fails with %s at [%d, %d)', (texts, row, code, start, end) => {
    expectFailure(evaluateRows(rows(...texts))[row]!.result, code, { start, end });
  });

  it('explains an ambiguous name', () => {
    expect(evaluateRows(rows('a=1', 'a=2', 'b=a'))[2]!.result).toMatchObject({ message: expect.stringContaining('more than one row') });
  });

  it('cannot redefine a constant or a built-in function', () => {
    expectFailure(evaluateRows(rows('e=2'))[0]!.result, 'syntax', { start: 0, end: 1 });
    // A built-in call on the left is a comparison (#376), which has no value: it fails at its operator and says so.
    const builtin = evaluateRows(rows('sqrt(x)=x'))[0]!.result;
    expectFailure(builtin, 'syntax', { start: 7, end: 8 });
    expect(builtin).toMatchObject({ message: expect.stringContaining('A comparison has no single value') });
  });
});

describe('errors travel along dependencies', () => {
  it('a row that uses a failed row fails with the same code at the use', () => {
    const results = byId(evaluateRows(rows('a=1/0', 'b=a+1', 'c=b*2')));
    expectFailure(results.r0!, 'divisionByZero', { start: 2, end: 5 });
    expectFailure(results.r1!, 'divisionByZero', { start: 2, end: 3 });
    expectFailure(results.r2!, 'divisionByZero', { start: 2, end: 3 });
  });

  it('a function that uses a failed row is itself reported, and so are its callers', () => {
    const results = byId(evaluateRows(rows('a=1/0', 'f(x)=x+a', 'f(1)', 'g(x)=x+zz', 'g(2)')));
    expectFailure(results.r1!, 'divisionByZero', { start: 7, end: 8 });
    expectFailure(results.r2!, 'divisionByZero', { start: 0, end: 4 });
    expectFailure(results.r3!, 'unknownName', { start: 7, end: 9 });
    expectFailure(results.r4!, 'unknownName', { start: 0, end: 4 });
  });

  it('keeps unrelated rows evaluating', () => {
    const results = byId(evaluateRows(rows('a=1/0', 'b=a', 'ok=2+2', 'sqrt(-1)', 'fine(x)=x', 'fine(7)')));
    expect(results.r2).toEqual({ value: 4 });
    expect(results.r5).toEqual({ value: 7 });
  });
});

describe('cycles', () => {
  const cycle = (result: RowOutput['result'], start: number, end: number) => expectFailure(result, 'cycle', { start, end });

  it('flags a row that uses itself', () => {
    cycle(evaluateRows(rows('a=a+1'))[0]!.result, 2, 3);
  });

  it('flags two rows that use each other', () => {
    const [a, b] = evaluateRows(rows('a=b', 'b=a+1'));
    cycle(a!.result, 2, 3);
    cycle(b!.result, 2, 3);
  });

  it('flags every row of a longer indirect cycle, wherever the rows sit, and evaluates unrelated rows', () => {
    const results = byId(evaluateRows(rows('d=1', 'a=b+1', 'k=d+1', 'b=c*2', 'unrelated=2', 'c=a')));
    for (const id of ['r1', 'r3', 'r5']) expect(results[id], id).toMatchObject({ code: 'cycle' });
    expect(results.r0).toEqual({ value: 1 });
    expect(results.r2).toEqual({ value: 2 });
    expect(results.r4).toEqual({ value: 2 });
  });

  it('flags a cycle mediated by a function, in both the variable and the function row', () => {
    const [variable, definition] = evaluateRows(rows('a=f(1)', 'f(x)=x+a'));
    cycle(variable!.result, 2, 3);
    cycle(definition!.result, 7, 8);
  });

  it('flags functions that call each other and a function that calls itself', () => {
    const results = byId(evaluateRows(rows('f(x)=g(x)', 'g(x)=f(x)', 'h(x)=h(x-1)')));
    expectFailure(results.r0!, 'cycle', { start: 5, end: 6 });
    expectFailure(results.r1!, 'cycle', { start: 5, end: 6 });
    expectFailure(results.r2!, 'cycle', { start: 5, end: 6 });
  });

  it('a row that merely uses a cycle fails with cycle at its use, and is not part of the cycle', () => {
    const results = byId(evaluateRows(rows('a=b', 'b=a', 'c=a+1', 'd=c')));
    expectFailure(results.r2!, 'cycle', { start: 2, end: 3 });
    expectFailure(results.r3!, 'cycle', { start: 2, end: 3 });
  });

  it('names the rows involved', () => {
    expect(evaluateRows(rows('a=b', 'b=a'))[0]!.result).toMatchObject({ message: expect.stringMatching(/cycle: a, b/) });
  });
});

describe('ADR 0004 limits', () => {
  const none = (result: RowOutput['result']) => expect(result).not.toHaveProperty('value');

  it('evaluates 32 rows and rejects every row past the 32nd, with the whole row as the span', () => {
    const many = Array.from({ length: LIMITS.maxRows + 2 }, (_, index) => ({ id: `r${index}`, text: `${index}+1` }));
    const results = evaluateRows(many);
    expect(results.slice(0, 32).every(output => isValue(output.result))).toBe(true);
    expectFailure(results[32]!.result, 'limitExceeded', { start: 0, end: 4 });
    expectFailure(results[33]!.result, 'limitExceeded', { start: 0, end: 4 });
    none(results[32]!.result);
  });

  it('a row past the limit defines nothing', () => {
    const many = [{ id: 'user', text: 'z+1' }, ...Array.from({ length: 31 }, (_, index) => ({ id: `r${index}`, text: '1' })), { id: 'late', text: 'z=5' }];
    const results = evaluateRows(many);
    expect(results[results.length - 1]!.result).toMatchObject({ code: 'limitExceeded' });
    expect(results[0]!.result).toMatchObject({ code: 'unknownName' });
  });

  it('limits characters and nodes per row, leaving other rows alone', () => {
    const [chars, nodes, fine] = evaluateRows(rows(`1${'+1'.repeat(300)}`, `1${'+1'.repeat(128)}`, '1+1'));
    expectFailure(chars!.result, 'limitExceeded', { start: 512, end: 601 });
    expectFailure(nodes!.result, 'limitExceeded', { start: 0, end: 257 });
    expect(fine!.result).toEqual({ value: 2 });
  });

  it('limits nesting depth', () => {
    const [deep] = evaluateRows(rows(`${'('.repeat(33)}1${')'.repeat(33)}`));
    expectFailure(deep!.result, 'limitExceeded', { start: 32, end: 33 });
  });

  /** g0(x)=x, g1(x)=g0(x)+g0(x), ... : g<n> costs 6*2^n-5 steps per call, so work doubles with each row. */
  const ladder = (top: number): string[] => [
    'g0(x)=x',
    ...Array.from({ length: top }, (_, index) => `g${index + 1}(x)=g${index}(x)+g${index}(x)`)
  ];

  it('stops a single expensive row at the 100,000 step budget with budgetExceeded at the call', () => {
    const result = last(evaluateRows(rows(...ladder(15), 'out=g15(1)'))).result;
    expectFailure(result, 'budgetExceeded', { start: 4, end: 10 });
    none(result);
  });

  it('still finishes a row that stays under the budget (g13 costs about 49,000 steps)', () => {
    const result = last(evaluateRows(rows(...ladder(13), 'out=g13(1)'))).result;
    expect(result).toEqual({ value: 8192 });
  });

  it('shares one budget across the rows of a job', () => {
    // Each of a, b, c costs about 49,000 steps: two fit in 100,000, the third does not.
    const results = evaluateRows(rows(...ladder(13), 'a=g13(1)', 'b=g13(2)', 'c=g13(3)'));
    const [a, b, c] = results.slice(-3);
    expect(a!.result).toEqual({ value: 8192 });
    expect(b!.result).toEqual({ value: 16384 });
    expectFailure(c!.result, 'budgetExceeded', { start: 2, end: 8 });
  });
});

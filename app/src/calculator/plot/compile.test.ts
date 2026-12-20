import { describe, expect, it } from 'vitest';
import { evaluateRows } from '../index';
import { compileFunction } from './compile';

describe('compiling a row as a function of x', () => {
  it('reads a definition and a bare expression the same way, and agrees with the evaluator on rows', () => {
    const definition = compileFunction({ id: 'a', text: 'f(t)=t^2+1' }, 0, 'radians');
    const bare = compileFunction({ id: 'b', text: 'x^2+1' }, 1, 'radians');
    if (!definition.ok || !bare.ok) throw new Error('compile');
    expect(definition.label).toBe('f(t)');
    expect(bare.label).toBe('y2');
    for (const x of [-3, 0, 0.5, 7]) {
      expect(definition.valueAt(x)).toBe(x * x + 1);
      expect(bare.valueAt(x)).toBe(x * x + 1);
      // The calculator's own row evaluator, called through a definition, gives the same number.
      const [, call] = evaluateRows([{ id: 'f', text: 'f(t)=t^2+1' }, { id: 'c', text: `f(${x})` }]);
      expect(call!.result).toEqual({ value: x * x + 1 });
    }
  });

  it('gives a failure, not a number, where the function is undefined', () => {
    const fn = compileFunction({ id: 'a', text: '1/x' }, 0, 'radians');
    if (!fn.ok) throw new Error('compile');
    expect(fn.valueAt(0)).toMatchObject({ code: 'divisionByZero' });
    expect(fn.valueAt(0)).not.toHaveProperty('value');
    expect(fn.valueAt(4)).toBe(0.25);
  });

  it('honours the angle mode and caller-supplied numbers', () => {
    const degrees = compileFunction({ id: 'a', text: 'sin(x)' }, 0, 'degrees');
    if (!degrees.ok) throw new Error('compile');
    expect(degrees.valueAt(90)).toBe(1);
    const scaled = compileFunction({ id: 'b', text: 'a*x' }, 0, 'radians', { a: 3 });
    if (!scaled.ok) throw new Error('compile');
    expect(scaled.valueAt(2)).toBe(6);
  });

  it('refuses rows that are not graphable, with the reason', () => {
    expect(compileFunction({ id: 'a', text: '   ' }, 0, 'radians')).toMatchObject({ ok: false, reason: 'blank' });
    expect(compileFunction({ id: 'a', text: 'a=3' }, 0, 'radians')).toMatchObject({ ok: false, reason: 'notFunction', label: 'a' });
    expect(compileFunction({ id: 'a', text: 'x+' }, 0, 'radians')).toMatchObject({ ok: false, reason: 'failure', failure: { code: 'syntax' } });
    expect(compileFunction({ id: 'a', text: 'q*x' }, 0, 'radians')).toMatchObject({ ok: false, failure: { code: 'unknownName', span: { start: 0, end: 1 } } });
    expect(compileFunction({ id: 'a', text: 'sqrt(x,2)' }, 0, 'radians')).toMatchObject({ ok: false, failure: { code: 'arity' } });
    expect(compileFunction({ id: 'a', text: 'g(x)' }, 0, 'radians')).toMatchObject({ ok: false, failure: { code: 'unknownName' } });
  });

  it('shares no state between evaluations, so jobs can interleave', () => {
    const fn = compileFunction({ id: 'a', text: 'x*x' }, 0, 'radians');
    if (!fn.ok) throw new Error('compile');
    const first = fn.evaluate(3, { remaining: 1000 });
    const second = fn.evaluate(5, { remaining: 1000 });
    first.next();
    second.next();
    let a = first.next(), b = second.next();
    while (!a.done) a = first.next();
    while (!b.done) b = second.next();
    expect([a.value, b.value]).toEqual([9, 25]);
  });
});

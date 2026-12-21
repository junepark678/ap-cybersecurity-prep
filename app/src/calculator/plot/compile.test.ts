import { describe, expect, it } from 'vitest';
import { evaluateRows, finish } from '../index';
import { compileAll, compileFunction } from './compile';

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

  it('honours the angle mode', () => {
    const degrees = compileFunction({ id: 'a', text: 'sin(x)' }, 0, 'degrees');
    if (!degrees.ok) throw new Error('compile');
    expect(degrees.valueAt(90)).toBe(1);
  });

  it('refuses rows that are not graphable, with the reason', () => {
    expect(compileFunction({ id: 'a', text: '   ' }, 0, 'radians')).toMatchObject({ ok: false, reason: 'blank' });
    expect(compileFunction({ id: 'a', text: 'a=3' }, 0, 'radians')).toMatchObject({ ok: false, reason: 'notFunction', label: 'a' });
    expect(compileFunction({ id: 'a', text: 'x+' }, 0, 'radians')).toMatchObject({ ok: false, reason: 'failure', failure: { code: 'syntax' } });
    expect(compileFunction({ id: 'a', text: 'q*x' }, 0, 'radians')).toMatchObject({ ok: false, failure: { code: 'unknownName', span: { start: 0, end: 1 } } });
    expect(compileFunction({ id: 'a', text: 'f' }, 0, 'radians')).toMatchObject({ ok: false, failure: { code: 'unknownName' } });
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

  describe('names resolve through the row model (ADR 0004 section 2)', () => {
    const rows = (...texts: string[]) => texts.map((text, index) => ({ id: `r${index}`, text }));
    const plotted = (fns: ReturnType<typeof compileAll>, id: string) => {
      const fn = fns.find(candidate => candidate.id === id);
      if (!fn?.ok) throw new Error(`${id} is not plottable: ${JSON.stringify(fn)}`);
      return fn;
    };

    it('lets a bare expression use another row\'s value: a*x beside a=3', () => {
      const fns = compileAll(rows('a=3', 'a*x'), 'radians');
      expect(fns[0]).toMatchObject({ ok: false, reason: 'notFunction', label: 'a' });
      expect(plotted(fns, 'r1').valueAt(2)).toBe(6);
      expect(plotted(fns, 'r1').label).toBe('y2');
    });

    it('lets a function use another function, hidden or not: g(x)=f(x)+1 with f(x)=x^2', () => {
      const fns = compileAll([{ id: 'f', text: 'f(x)=x^2', visible: false }, { id: 'g', text: 'g(x)=f(x)+1' }, { id: 'h', text: 'f(x)*a' }, { id: 'a', text: 'a=2', visible: false }], 'radians');
      expect(fns.map(fn => fn.id)).toEqual(['g', 'h']); // the hidden rows are not listed, but they are used
      expect(plotted(fns, 'g').valueAt(3)).toBe(10);
      expect(plotted(fns, 'h').valueAt(3)).toBe(18);
    });

    it('gives the same numbers as the calculator\'s own rows for the same text', () => {
      const texts = ['k=1.5', 'f(t)=t^2-k', 'g(x)=f(x)/(x+1)', 'g(x)+f(3)'];
      const fns = compileAll(rows(...texts), 'radians');
      for (const x of [-0.5, 0, 2, 7.25]) {
        const outputs = evaluateRows([...texts.slice(0, 3).map((text, index) => ({ id: `r${index}`, text })), { id: 'c', text: `g(${x})+f(3)` }]);
        const expected = outputs[outputs.length - 1]!.result;
        expect(plotted(fns, 'r3').valueAt(x)).toBe((expected as { value: number }).value);
      }
    });

    it('keeps a function\'s parameter apart from a row of the same name', () => {
      // t is a row, and also the parameter of f; g uses the row t, so f(2) is g(2) = 2 + 5, not 2 + 2.
      const fns = compileAll(rows('t=5', 'g(u)=u+t', 'f(t)=g(t)'), 'radians');
      expect(plotted(fns, 'r2').valueAt(2)).toBe(7);
      // A bare expression is a function of x even beside a row called x.
      const bare = compileAll(rows('x=3', 'x+1'), 'radians');
      expect(plotted(bare, 'r1').valueAt(10)).toBe(11);
    });

    it('explains a row that names something missing, ambiguous or circular', () => {
      const missing = compileAll(rows('g(x)=f(x)+1'), 'radians')[0]!;
      expect(missing).toMatchObject({ ok: false, reason: 'failure', failure: { code: 'unknownName' } });
      const twice = compileAll(rows('a=1', 'a=2', 'a*x'), 'radians')[2]!;
      expect(twice).toMatchObject({ ok: false, failure: { code: 'unknownName' } });
      const loop = compileAll(rows('f(x)=g(x)', 'g(x)=f(x)'), 'radians');
      expect(loop.map(fn => (fn.ok ? null : fn.failure?.code))).toEqual(['cycle', 'cycle']);
    });

    it('fails every sample, not the whole graph, when a row it names has an error', () => {
      const fns = compileAll(rows('a=1/0', 'a*x', 'x+1'), 'radians');
      const bad = plotted(fns, 'r1');
      expect(finish(bad.definition())).toMatchObject({ code: 'divisionByZero' });
      expect(bad.valueAt(2)).toMatchObject({ code: 'divisionByZero' });
      expect(plotted(fns, 'r2').valueAt(2)).toBe(3);
      expect(finish(plotted(fns, 'r2').definition())).toBeNull();
    });

    it('reports a failure in the text of the row, never under the hidden name the row model gives a bare expression', () => {
      const fns = compileAll(rows('1/x', 'f(x)=1/x'), 'radians');
      for (const fn of fns) {
        const failure = (fn as { valueAt: (x: number) => unknown }).valueAt(0) as { message: string };
        expect(failure.message).toBe('Division by zero.');
      }
      expect(JSON.stringify(fns)).not.toContain('@');
    });

    it('rejects two rows with one id, as the calculator does', () => {
      expect(() => compileAll([{ id: 'a', text: 'x' }, { id: 'a', text: 'x^2' }], 'radians')).toThrow(TypeError);
    });
  });
});

import { describe, expect, it } from 'vitest';
import { evaluateRows, RowEngine, type Angle, type RowInput, type RowOutput } from './index';
import { valueOf } from './testing';

/** An engine that records which rows it computes, in order. */
function counting() {
  const computed: string[] = [];
  const engine = new RowEngine({ onRowComputed: id => computed.push(id) });
  /** Runs a request to completion, commits it and returns the ids it recomputed (cleared for the next call). */
  const update = (rows: readonly RowInput[], angle: Angle = 'radians') => {
    computed.length = 0;
    const job = engine.plan(rows, angle);
    const steps = job.run();
    let step = steps.next();
    while (!step.done) step = steps.next();
    job.commit();
    return { recomputed: [...computed], planned: job.recomputed, outputs: step.value };
  };
  return { engine, update };
}

const make = (...entries: [string, string][]): RowInput[] => entries.map(([id, text]) => ({ id, text }));
const base = (override: Record<string, string> = {}): RowInput[] => make(
  ['a', override.a ?? 'a=2'],
  ['b', override.b ?? 'b=a+1'],
  ['c', override.c ?? 'c=b*2'],
  ['d', override.d ?? 'd=5'],
  ['k', override.k ?? 'k=d+1'],
  ['f', override.f ?? 'f(x)=x^2+a'],
  ['g', override.g ?? 'g=f(3)']
);
const results = (outputs: readonly RowOutput[]) => Object.fromEntries(outputs.map(output => [output.id, output.result]));
const sorted = (ids: string[]) => [...ids].sort();

describe('incremental recompute', () => {
  it('computes every row the first time, each exactly once and after the rows it depends on', () => {
    const { update } = counting();
    const { recomputed, outputs } = update(base());
    expect(sorted(recomputed)).toEqual(['a', 'b', 'c', 'd', 'f', 'g', 'k']);
    expect(recomputed.indexOf('a')).toBeLessThan(recomputed.indexOf('b'));
    expect(recomputed.indexOf('b')).toBeLessThan(recomputed.indexOf('c'));
    expect(recomputed.indexOf('f')).toBeLessThan(recomputed.indexOf('g'));
    expect(results(outputs)).toMatchObject({ a: { value: 2 }, b: { value: 3 }, c: { value: 6 }, d: { value: 5 }, k: { value: 6 }, g: { value: 11 } });
  });

  it('recomputes an edited row and exactly its transitive dependents, nothing else', () => {
    const { update } = counting();
    update(base());
    const { recomputed, outputs } = update(base({ a: 'a=10' }));
    // b and f use a; c uses b; g calls f. d and k do not depend on a.
    expect(sorted(recomputed)).toEqual(['a', 'b', 'c', 'f', 'g']);
    expect(recomputed).toHaveLength(5); // once each, never twice
    expect(results(outputs)).toMatchObject({ a: { value: 10 }, b: { value: 11 }, c: { value: 22 }, d: { value: 5 }, k: { value: 6 }, g: { value: 19 } });
  });

  it('recomputes only a leaf when only a leaf depends on nothing else', () => {
    const { update } = counting();
    update(base());
    expect(sorted(update(base({ c: 'c=b*3' })).recomputed)).toEqual(['c']);
    expect(sorted(update(base({ c: 'c=b*3', d: 'd=7' })).recomputed)).toEqual(['d', 'k']);
  });

  it('recomputes nothing when the request repeats the committed rows', () => {
    const { update } = counting();
    update(base());
    const second = update(base());
    expect(second.recomputed).toEqual([]);
    expect(results(second.outputs)).toEqual(results(evaluateRows(base())));
  });

  it('keeps cached values for rows it did not recompute (their text may move around in the request)', () => {
    const { update } = counting();
    update(base());
    const reordered = [...base()].reverse();
    expect(update(reordered).recomputed).toEqual([]);
  });

  it('recomputes the users of a name that starts or stops being defined', () => {
    const { update } = counting();
    const user = ['u', 'u=zz*2'] as [string, string];
    const first = update(make(user, ['p', 'p=1']));
    expect(results(first.outputs).u).toMatchObject({ code: 'unknownName' });
    const defined = update(make(user, ['p', 'p=1'], ['zz', 'zz=4']));
    expect(sorted(defined.recomputed)).toEqual(['u', 'zz']);
    expect(results(defined.outputs).u).toEqual({ value: 8 });
    const removed = update(make(user, ['p', 'p=1']));
    expect(removed.recomputed).toEqual(['u']);
    expect(results(removed.outputs).u).toMatchObject({ code: 'unknownName' });
    const renamed = update(make(user, ['p', 'zz=4']));
    expect(sorted(renamed.recomputed)).toEqual(['p', 'u']);
    expect(results(renamed.outputs).u).toEqual({ value: 8 });
  });

  it('changing the angle recomputes only rows that use trigonometry, and what depends on them', () => {
    const { update } = counting();
    const rows = make(['s', 's=sin(30)'], ['t', 't=s*2'], ['n', 'n=7'], ['m', 'm=n+1']);
    update(rows, 'degrees');
    const radians = update(rows, 'radians');
    expect(sorted(radians.recomputed)).toEqual(['s', 't']);
    expect(results(radians.outputs).s).toEqual({ value: Math.sin(30) });
    const back = update(rows, 'degrees');
    expect(sorted(back.recomputed)).toEqual(['s', 't']);
    expect(valueOf(results(back.outputs).t!)).toBeCloseTo(1, 12);
  });

  it('recomputes a row that crosses the 32-row limit', () => {
    const { update } = counting();
    const filler = Array.from({ length: 32 }, (_, index) => ['r' + index, `${index}`] as [string, string]);
    update(make(['first', '1'], ...filler.slice(0, 31)));
    const grown = update(make(['first', '1'], ...filler.slice(0, 31), ['last', '2']));
    expect(grown.recomputed).toEqual(['last']);
    expect(results(grown.outputs).last).toMatchObject({ code: 'limitExceeded' });
    const shifted = update(make(['new', '9'], ['first', '1'], ...filler.slice(0, 31), ['last', '2']));
    // "r30" moved from row 31 to row 32, past the limit; "last" was already past it and stays cached.
    expect(sorted(shifted.recomputed)).toEqual(['new', 'r30']);
    expect(results(shifted.outputs).r30).toMatchObject({ code: 'limitExceeded' });
  });

  it('breaking a cycle clears it everywhere, and closing one flags every row in it', () => {
    const { update } = counting();
    const cyclic = make(['a', 'a=b+1'], ['b', 'b=a'], ['c', 'c=a'], ['z', 'z=1']);
    const first = update(cyclic);
    expect(results(first.outputs)).toMatchObject({ a: { code: 'cycle' }, b: { code: 'cycle' }, c: { code: 'cycle' }, z: { value: 1 } });
    const fixed = update(make(['a', 'a=4'], ['b', 'b=a'], ['c', 'c=a'], ['z', 'z=1']));
    expect(sorted(fixed.recomputed)).toEqual(['a', 'b', 'c']);
    expect(results(fixed.outputs)).toMatchObject({ a: { value: 4 }, b: { value: 4 }, c: { value: 4 } });
    const closed = update(make(['a', 'a=b+1'], ['b', 'b=a'], ['c', 'c=a'], ['z', 'z=1']));
    expect(results(closed.outputs)).toMatchObject({ a: { code: 'cycle' }, b: { code: 'cycle' } });
    expect(sorted(closed.recomputed)).toEqual(['a', 'b', 'c']);
  });
});

describe('failures that belong to the job, not the row', () => {
  /** g0(x)=x, g1(x)=g0(x)+g0(x), ... : g<n> costs about 6*2^n steps, so g15 alone is over the 100,000-step budget. */
  const ladder = (top: number): [string, string][] => [
    ['g0', 'g0(x)=x'],
    ...Array.from({ length: top }, (_, index) => [`g${index + 1}`, `g${index + 1}(x)=g${index}(x)+g${index}(x)`] as [string, string])
  ];
  const fresh = (rows: readonly RowInput[]) => JSON.stringify(evaluateRows(rows));

  it('drops a budgetExceeded failure when the row that spent the budget is removed', () => {
    const { update } = counting();
    const withOut = make(...ladder(15), ['out', 'out=g15(1)'], ['quick', 'quick=1+1']);
    const first = update(withOut);
    expect(results(first.outputs).out).toMatchObject({ code: 'budgetExceeded' });
    expect(results(first.outputs).quick).toMatchObject({ code: 'budgetExceeded' }); // no budget was left for it
    const withoutOut = withOut.filter(row => row.id !== 'out');
    const second = update(withoutOut);
    expect(results(second.outputs).quick).toEqual({ value: 2 });
    expect(JSON.stringify(second.outputs)).toBe(fresh(withoutOut));
    // Nothing is left over: the same request again recomputes nothing, and bringing the row back fails it again.
    expect(update(withoutOut).recomputed).toEqual([]);
    expect(results(update(withOut).outputs).out).toMatchObject({ code: 'budgetExceeded' });
    // That incremental job gave `quick` a fresh budget (the documented exception); the next request settles on
    // exactly what a from-scratch evaluation gives, and keeps giving it.
    for (let repeat = 0; repeat < 2; repeat += 1) expect(JSON.stringify(update(withOut).outputs)).toBe(fresh(withOut));
  });

  it('recomputes the users of a row whose budget failure is gone, and keeps matching a fresh evaluation', () => {
    const { update } = counting();
    const rows = (...extra: [string, string][]) => make(...ladder(15), ['out', 'out=g15(1)'], ['quick', 'quick=1+1'], ['after', 'after=quick+1'], ...extra);
    update(rows());
    const edited = rows(['note', 'note=7']).filter(row => row.id !== 'out');
    const { outputs } = update(edited);
    expect(results(outputs)).toMatchObject({ quick: { value: 2 }, after: { value: 3 }, note: { value: 7 } });
    expect(JSON.stringify(outputs)).toBe(fresh(edited));
  });

  it('gives a repeated request the output of a from-scratch one even when a later row ran out of budget', () => {
    const { update } = counting();
    const ladder13 = ladder(13);
    // Each of a, b, c costs about 49,000 steps; two fit in 100,000 and the third does not, however often we ask.
    const shared = make(...ladder13, ['a', 'a=g13(1)'], ['b', 'b=g13(2)'], ['c', 'c=g13(3)']);
    expect(results(update(shared).outputs).c).toMatchObject({ code: 'budgetExceeded' });
    for (let repeat = 0; repeat < 3; repeat += 1) expect(JSON.stringify(update(shared).outputs)).toBe(fresh(shared));
  });
});

describe('determinism', () => {
  it('gives byte-identical output for identical input, fresh or repeated', () => {
    const first = JSON.stringify(evaluateRows(base()));
    expect(JSON.stringify(evaluateRows(base()))).toBe(first);
    expect(JSON.stringify(evaluateRows(base()))).toBe(first);
  });

  it('an incremental update gives exactly what a from-scratch evaluation of the same rows gives', () => {
    const { update } = counting();
    const edits: Record<string, string>[] = [
      {}, { a: 'a=10' }, { a: 'a=10', b: 'b=' }, { b: 'b=a/0' }, { c: 'c=b' }, { d: 'd=a^2', f: 'f(x)=x+d' },
      { a: 'a=k', k: 'k=a' }, { a: 'a=1', k: 'k=d+1' }, { g: 'g=f(f(2))' }, { f: 'f(x)=1/(x-3)', g: 'g=f(3)' }, {}
    ];
    for (const edit of edits) {
      const rows = base(edit);
      expect(JSON.stringify(update(rows).outputs), JSON.stringify(edit)).toBe(JSON.stringify(evaluateRows(rows)));
    }
  });

  it('a job planned from an outdated state cannot be committed over a newer one', () => {
    const engine = new RowEngine();
    const stale = engine.plan(base());
    const newer = engine.plan(base());
    for (const job of [newer, stale]) {
      const steps = job.run();
      while (!steps.next().done);
    }
    newer.commit();
    expect(() => stale.commit()).toThrow(/older state/);
  });

  it('refuses duplicate row ids and an unfinished commit', () => {
    const engine = new RowEngine();
    expect(() => engine.plan(make(['x', '1'], ['x', '2']))).toThrow(TypeError);
    expect(() => engine.plan(base()).commit()).toThrow(/finished/);
  });
});

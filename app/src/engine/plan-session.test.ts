import { describe, expect, it, vi } from 'vitest';
import { recoverPlanRoute, validPaperResponse, validPlanResponse, type CalculatorState } from './plan-session';
import { planIdentity, validPlanSnapshot } from './plan-snapshot';
import { partAt } from './plan';
import { minute } from './time';
import { finishPart as finish, planFixture as fixture, readRepoJson } from '../testing/plan-fixture';

describe('written parts of a handwritten question (#360)', () => {
  const id = 'fx-bc-frq-frq-a-q01';

  it('takes the letters of the parts marked complete, once each and in the item\'s order, or the flag without parts', () => {
    const parts = ['a', 'b', 'c', 'd'];
    for (const value of [[], ['a'], ['b', 'd'], ['a', 'b', 'c', 'd']]) expect(validPaperResponse(value, parts)).toBe(true);
    for (const value of [true, false, 'a', ['d', 'b'], ['a', 'a'], ['e'], ['A'], [1], [null], {}, ['a', 'b', 'c', 'd', 'e']])
      expect(validPaperResponse(value, parts)).toBe(false);
    expect(validPaperResponse(true, undefined)).toBe(true);
    expect(validPaperResponse(['a'], undefined)).toBe(false);
    expect(validPlanResponse('paper', null, 4, parts)).toBe(true);
    expect(validPlanResponse('typed', ['a'], 4)).toBe(false);
  });

  it('marks parts with no typed answer, refuses any other shape, and loads no answers or keys in the sitting', async () => {
    const { start, exam } = fixture('fx-bc-frq');
    const session = start();
    await session.ready;
    await session.dispatch({ type: 'begin' });
    expect(session.getState().items[id].response).toBeNull();
    expect(await session.dispatch({ type: 'respond', id, value: ['a', 'c'] })).toBe(true);
    for (const value of [true, ['c', 'a'], ['e'], ['a', 'a'], { v: 1, paragraphs: [] }])
      expect(await session.dispatch({ type: 'respond', id, value: value as never })).toBe(false);
    expect(session.getState().items[id].response).toEqual(['a', 'c']);
    expect(await session.dispatch({ type: 'respond', id, value: [] })).toBe(true);
    expect(session.getState().items[id].response).toEqual([]);
    expect(exam.answers).not.toHaveBeenCalled();
    expect(exam.routeKeys).not.toHaveBeenCalled();
  });

  it('reopens on the same marks, and a second attempt\'s marks are its own', async () => {
    const { start } = fixture('fx-bc-frq', { clockOnExit: 'freezes' });
    const first = start(), second = start('second');
    await Promise.all([first.ready, second.ready]);
    await first.dispatch({ type: 'begin' });
    await second.dispatch({ type: 'begin' });
    await first.dispatch({ type: 'respond', id, value: ['b', 'd'] });
    await second.dispatch({ type: 'respond', id, value: ['a'] });
    const before = first.getState();
    await first.dispatch({ type: 'leave' });
    await first.dispatch({ type: 'reopen' });
    expect(first.getState().phase).toEqual(before.phase);
    expect(first.getState().items).toEqual(before.items);
    expect(second.getState().items[id].response).toEqual(['a']);
  });

  it('restores a saved attempt with marks and refuses one whose marks are out of order or unknown', async () => {
    const { start, exam } = fixture('fx-bc-frq');
    const session = start();
    await session.ready;
    await session.dispatch({ type: 'begin' });
    await session.dispatch({ type: 'respond', id, value: ['a', 'd'] });
    const { saveFailed: _saveFailed, ...state } = session.getState();
    const snapshot = { version: 2, id: 'first', examId: planIdentity(exam), examHash: exam.manifest.plan_hash,
      options: { timing: 'standard', allowEarlyEnd: true, clockOnExit: 'runs' }, state };
    expect(validPlanSnapshot(snapshot, exam)).toBe(true);
    for (const response of [['d', 'a'], ['a', 'e'], true, 'a'])
      expect(validPlanSnapshot({ ...snapshot, state: { ...state, items: { ...state.items, [id]: { ...state.items[id], response } } } }, exam))
        .toBe(false);
  });
});

describe('plan clocks and locks', () => {
  it.each([
    ['standard', 62, false],
    ['extended', 93, false],
    ['untimed', null, true],
    ['standard', 62, true]
  ] as const)('%s with early finish %s (%s) uses the active allowance', async (timing, minutes, allowEarlyEnd) => {
    const { start, setTime } = fixture('fx-paper4', { timing, allowEarlyEnd });
    const session = start();
    await session.ready;
    expect(session.policy()?.minutes).toBe(minutes);
    expect(await session.dispatch({ type: 'begin' })).toBe(true);
    expect(await session.dispatch({ type: 'begin' })).toBe(false);
    expect(await session.dispatch({ type: 'finish', confirmed: true })).toBe(false);
    await session.dispatch({ type: 'review' });
    expect(await session.dispatch({ type: 'finish', confirmed: false })).toBe(false);
    expect(await session.dispatch({ type: 'finish', confirmed: true })).toBe(allowEarlyEnd);
    if (!allowEarlyEnd) {
      setTime(minutes! * minute);
      await session.dispatch({ type: 'tick' });
    }
    expect(session.getState().locked).toEqual(['m1']);
    expect(session.getState().phase).toEqual({ kind: 'intro', module: 'm2' });
  });

  it('publishes an expired clock and route lock atomically to a reentrant tick', async () => {
    const { start, exam, setTime } = fixture('fx-branch');
    const session = start();
    await session.ready;
    await session.dispatch({ type: 'begin' });
    let observed = false;
    session.subscribe(() => {
      if (observed || session.getState().now < 12 * minute) return;
      observed = true;
      void session.dispatch({ type: 'tick' });
    });
    setTime(12 * minute);
    expect(await session.dispatch({ type: 'tick' })).toBe(true);
    expect(observed).toBe(true);
    expect(session.getState().locked).toEqual(['r1']);
    expect(session.getState().phase).toEqual({ kind: 'intro', module: 'r2-lower' });
    expect(vi.mocked(exam.questions).mock.calls).toEqual([['r1'], ['r2-lower']]);
    expect(exam.routeKeys).toHaveBeenCalledExactlyOnceWith('r1');
  });

  it.each(['expiry', 'a confirmed finish'] as const)('withdraws the reference sheet with the calculator at %s, before the part moves on (#377)', async end => {
    const { start, setTime } = fixture('fx-sat-routing');
    const session = start();
    await session.ready;
    for (const _module of ['r1', 'r2']) {
      await session.dispatch({ type: 'begin' });
      await finish(session);
    }
    await session.dispatch({ type: 'skipBreak' });
    await session.dispatch({ type: 'begin' });
    expect(session.policy()?.tools).toEqual({ calculator: { mode: 'switchable', onEnter: 'clear' }, reference: true });
    // Every policy m1 publishes from here until it closes; the next module's own follow.
    const seen: unknown[] = [];
    session.subscribe(() => { const tools = session.policy()?.tools; if (tools && session.getState().active === 'm1') seen.push(tools); });
    if (end === 'expiry') {
      setTime(session.getState().deadline!);
      await session.dispatch({ type: 'tick' });
    } else {
      await session.dispatch({ type: 'review' });
      seen.length = 0;
      expect(await session.dispatch({ type: 'finish', confirmed: true })).toBe(true);
    }
    expect(seen.length).toBeGreaterThan(0);
    expect(seen).toEqual(seen.map(() => ({ calculator: { mode: 'off', onEnter: 'clear' }, reference: false })));
    expect(session.getState().phase).toEqual({ kind: 'intro', module: expect.stringMatching(/^m2-/) });
  });

  it('skips the scheduled break exactly once and starts the next clock on Begin', async () => {
    const { start, exam } = fixture();
    const session = start();
    await session.ready;
    await session.dispatch({ type: 'begin' });
    await finish(session);
    await session.dispatch({ type: 'begin' });
    await finish(session);
    expect(session.remaining()).toBe(600);
    const skip = session.dispatch({ type: 'skipBreak' });
    expect(await session.dispatch({ type: 'skipBreak' })).toBe(false);
    expect(await skip).toBe(true);
    expect(session.getState().phase).toEqual({ kind: 'intro', module: 'm3' });
    expect(session.remaining()).toBeNull();
    await session.dispatch({ type: 'begin' });
    expect(session.remaining()).toBe(1800);
    expect(vi.mocked(exam.questions).mock.calls).toEqual([['m1'], ['m2'], ['m3']]);
  });

  it('returns from an unscheduled break and consumes an expired scheduled break after sleep', async () => {
    const { start, setTime } = fixture();
    const session = start();
    await session.ready;
    await session.dispatch({ type: 'begin' });
    await finish(session);
    await session.dispatch({ type: 'begin' });
    await session.dispatch({ type: 'review' });
    await session.dispatch({ type: 'pause' });
    expect(await session.dispatch({ type: 'review' })).toBe(false);
    setTime(minute);
    expect(session.remaining()).toBe(2280);
    await session.dispatch({ type: 'continue' });
    expect(session.getState().phase.kind).toBe('review');
    expect(session.remaining()).toBe(2220);
    await session.dispatch({ type: 'pause' });
    await session.dispatch({ type: 'leave' });
    setTime(100 * minute);
    await session.dispatch({ type: 'reopen' });
    expect(session.getState().phase).toEqual({ kind: 'break', deadline: 48 * minute });
    expect(session.remaining()).toBe(0);
    await session.dispatch({ type: 'tick' });
    expect(session.getState().locked).toEqual(['m1', 'm2']);
    await session.dispatch({ type: 'continue' });
    expect(session.getState().phase).toEqual({ kind: 'intro', module: 'm3' });
  });

  it.each(['module', 'all'] as const)('keeps Review Back within the %s scope and includes read-only', async review => {
    const { start, exam } = fixture();
    exam.manifest.plan.modules.find(module => module.id === 'm4')!.review = review;
    const session = start();
    const earlier = 'fx-paper4-m1-q01';
    await session.ready;
    await session.dispatch({ type: 'begin' });
    await session.dispatch({ type: 'review' });
    expect(await session.dispatch({ type: 'go', id: earlier })).toBe(true);
    expect(await session.dispatch({ type: 'respond', id: earlier, value: true })).toBe(true);
    await finish(session);

    await session.dispatch({ type: 'begin' });
    expect(session.policy()?.tools.calculator.mode).toBe('graphing');
    expect(await session.dispatch({ type: 'go', id: earlier })).toBe(false);
    expect(session.question(earlier)).toBeUndefined();
    await finish(session);
    await session.dispatch({ type: 'skipBreak' });
    await session.dispatch({ type: 'begin' });
    await finish(session);
    await session.dispatch({ type: 'begin' });
    expect(session.policy()?.tools.calculator.mode).toBe('off');
    const permitted = review === 'all' ? ['m4', 'm1', 'm2'] : ['m4'];
    expect(session.policy()?.review?.map(item => item.module)).toEqual(permitted);
    await session.dispatch({ type: 'review' });
    expect(await session.dispatch({ type: 'go', id: earlier })).toBe(review === 'all');
    if (review === 'all') await session.dispatch({ type: 'review' });
    expect(await session.dispatch({ type: 'back' })).toBe(true);
    expect(session.policy()?.current?.module).toBe(permitted[permitted.length - 1]);
    expect(await session.dispatch({ type: 'go', id: earlier })).toBe(true);
    expect(session.question(earlier)?.id).toBe(earlier);
    expect(session.remaining()).toBe(3600);
    expect(await session.dispatch({ type: 'respond', id: earlier, value: false })).toBe(false);
    expect(session.getState().items[earlier].response).toBe(true);
  });

  it('offers no review and allows ending the last prompt under the none policy', async () => {
    const { start, exam } = fixture();
    exam.manifest.plan.modules[0].review = 'none';
    const session = start();
    await session.ready;
    await session.dispatch({ type: 'begin' });
    expect(session.policy()?.review).toBeNull();
    expect(await session.dispatch({ type: 'review' })).toBe(false);
    expect(await session.dispatch({ type: 'next' })).toBe(false);
    expect(await session.dispatch({ type: 'finish', confirmed: true })).toBe(true);
    expect(session.getState().phase).toEqual({ kind: 'intro', module: 'm2' });
  });

  it('reopens the same screen and isolates two attempts', async () => {
    const { start, setTime } = fixture('fx-paper4', { clockOnExit: 'freezes' });
    const first = start(), second = start('second');
    await Promise.all([first.ready, second.ready]);
    await first.dispatch({ type: 'begin' });
    await second.dispatch({ type: 'begin' });
    const id = 'fx-paper4-m1-q01';
    await first.dispatch({ type: 'respond', id, value: true });
    const before = first.getState();
    const other = second.getState();
    await first.dispatch({ type: 'leave' });
    setTime(100 * minute);
    await first.dispatch({ type: 'reopen' });
    expect(first.getState().phase).toEqual(before.phase);
    expect(first.getState().items).toEqual(before.items);
    expect(first.remaining()).toBe(62 * 60);
    expect(second.getState()).toBe(other);
  });

  it('keeps all four BC windows and calculator modes attached to the active part', async () => {
    const { start, setTime } = fixture('fx-bc-timed', { allowEarlyEnd: false });
    const session = start();
    await session.ready;
    const expected = [
      ['mcq-a', 62, 'off', 29], ['mcq-b', 38, 'graphing', 13],
      ['frq-a', 30, 'graphing', 2], ['frq-b', 60, 'off', 4]
    ] as const;
    for (const [index, [module, minutes, calculator, count]] of expected.entries()) {
      expect(session.getState().phase).toEqual({ kind: 'intro', module });
      expect(session.policy()).toMatchObject({ minutes, tools: { calculator: { mode: calculator, onEnter: 'clear' } } });
      expect(session.policy()?.items).toHaveLength(count + (module === 'frq-b' ? 2 : 0));
      await session.dispatch({ type: 'begin' });
      setTime(session.getState().now + minutes * minute);
      await session.dispatch({ type: 'tick' });
      if (index === 1) {
        expect(session.getState().phase.kind).toBe('break');
        await session.dispatch({ type: 'skipBreak' });
      }
    }
    expect(session.getState().phase).toEqual({ kind: 'finished' });
  });
});

describe('the calculator kept between parts (#350)', () => {
  const graphing: CalculatorState = {
    v: 1, angle: 'radians', mode: 'graphing', expressions: [{ id: 'row', text: 'x^2', visible: true }],
    viewport: { x: [-1, 1], y: [-2, 2] }, tables: []
  };

  it('leaves the saved calculator untouched in a part that is off, even one that clears, for a later part that keeps it', async () => {
    const hooks = { cancel: vi.fn(), reset: vi.fn() };
    const { start, exam } = fixture('fx-paper4', {}, undefined, hooks);
    const tools = (module: string) => exam.manifest.plan.modules.find(item => item.id === module)!.tools;
    tools('m3').calculator = { mode: 'off', onEnter: 'clear' };
    tools('m4').calculator = { mode: 'graphing', onEnter: 'keep' };
    const session = start();
    await session.ready;
    await session.dispatch({ type: 'begin' });
    await finish(session);
    await session.dispatch({ type: 'begin' });
    expect(await session.dispatch({ type: 'calculator', value: graphing })).toBe(true);
    await finish(session);
    await session.dispatch({ type: 'skipBreak' });

    // m3 offers none and says `clear`: the state waits as it was, and no edit reaches it.
    expect(session.getState().phase).toEqual({ kind: 'intro', module: 'm3' });
    expect(session.getState().tools.calculator).toEqual(graphing);
    expect(hooks.reset).not.toHaveBeenCalled();
    expect(hooks.cancel).toHaveBeenCalled();
    await session.dispatch({ type: 'begin' });
    expect(session.policy()?.tools.calculator.mode).toBe('off');
    expect(await session.dispatch({ type: 'calculator', value: { ...graphing, expressions: [] } })).toBe(false);
    await finish(session);

    // m4 keeps it: the state saved in m2 is the one it opens with.
    expect(session.getState().phase).toEqual({ kind: 'intro', module: 'm4' });
    expect(session.getState().tools.calculator).toEqual(graphing);
    await session.dispatch({ type: 'begin' });
    expect(session.policy()?.tools.calculator.mode).toBe('graphing');
    expect(session.getState().tools.calculator).toEqual(graphing);
    expect(hooks.reset).not.toHaveBeenCalled();
  });

  it('still empties it on entering a part that offers a calculator and clears, after an off one', async () => {
    const hooks = { cancel: vi.fn(), reset: vi.fn() };
    const { start, exam } = fixture('fx-paper4', {}, undefined, hooks);
    const tools = (module: string) => exam.manifest.plan.modules.find(item => item.id === module)!.tools;
    tools('m3').calculator = { mode: 'off', onEnter: 'clear' };
    tools('m4').calculator = { mode: 'graphing', onEnter: 'clear' };
    const session = start();
    await session.ready;
    for (const part of ['m1', 'm2', 'm3']) {
      await session.dispatch({ type: 'begin' });
      if (part === 'm2') expect(await session.dispatch({ type: 'calculator', value: graphing })).toBe(true);
      await finish(session);
      if (part === 'm2') await session.dispatch({ type: 'skipBreak' });
    }
    expect(session.getState().phase).toEqual({ kind: 'intro', module: 'm4' });
    expect(session.getState().tools).toEqual({});
    expect(hooks.reset).toHaveBeenCalledTimes(1);
  });

  it('keeps the BC free-response calculator through the part that is off (fx-bc-frq)', async () => {
    const { start } = fixture('fx-bc-frq');
    const session = start();
    await session.ready;
    await session.dispatch({ type: 'begin' });
    expect(await session.dispatch({ type: 'calculator', value: graphing })).toBe(true);
    await finish(session);
    expect(session.getState().phase).toEqual({ kind: 'intro', module: 'frq-b' });
    expect(session.policy()?.tools.calculator).toEqual({ mode: 'off', onEnter: 'clear' });
    expect(session.getState().tools.calculator).toEqual(graphing);
  });
});

describe('route transactions', () => {
  it.each([
    [['A', 'B'], 'upper', 'upper'], [['A', 'B'], 'upper', 'lower'],
    [['A'], 'lower', 'upper'], [[], 'lower', 'lower']
  ] as const)(
    'routes %j through %s and %s with exact asset access', async (values, branch, second) => {
      const { start, exam, checkpoint } = fixture('fx-branch');
      const session = start();
      await session.ready;
      await session.dispatch({ type: 'begin' });
      for (const [index, value] of values.entries()) {
        const id = `fx-branch-r1-q0${index + 1}`;
        await session.dispatch({ type: 'go', id });
        await session.dispatch({ type: 'respond', id, value });
      }
      await session.dispatch({ type: 'go', id: 'fx-branch-r1-q04' });
      await session.dispatch({ type: 'respond', id: 'fx-branch-r1-q04', value: 'B' });
      await session.dispatch({ type: 'review' });
      const end = session.dispatch({ type: 'finish', confirmed: true });
      expect(session.getState().phase).toEqual({ kind: 'routePending', source: 'r1' });
      expect(session.getState().locked).toEqual(['r1']);
      expect(await session.dispatch({ type: 'finish', confirmed: true })).toBe(false);
      await end;
      expect(session.getState().active).toBe(`r2-${branch}`);
      expect(exam.routeKeys).toHaveBeenCalledExactlyOnceWith('r1');
      expect(vi.mocked(checkpoint.write).mock.invocationCallOrder[0]).toBeLessThan(vi.mocked(exam.routeKeys).mock.invocationCallOrder[0]);
      expect(vi.mocked(checkpoint.write).mock.invocationCallOrder[1]).toBeLessThan(vi.mocked(exam.questions).mock.invocationCallOrder[1]);
      expect(await session.results()).toBeNull();
      await session.dispatch({ type: 'begin' });
      await finish(session);
      await session.dispatch({ type: 'skipBreak' });
      await session.dispatch({ type: 'begin' });
      if (second === 'upper') {
        await session.dispatch({ type: 'respond', id: 'fx-branch-m1-q01', value: 'A' });
        await session.dispatch({ type: 'next' });
        await session.dispatch({ type: 'respond', id: 'fx-branch-m1-q02', value: 'B' });
      }
      await finish(session);
      expect(session.getState().active).toBe(`m2-${second}`);
      const visited = ['r1', `r2-${branch}`, 'm1', `m2-${second}`];
      expect(vi.mocked(exam.questions).mock.calls).toEqual(visited.map(mid => [mid]));
      expect(vi.mocked(exam.routeKeys).mock.calls).toEqual([['r1'], ['m1']]);
      const expectedIds = visited.flatMap(mid => exam.manifest.plan.modules.find(module => module.id === mid)!.items.map(item => item.id));
      expect(Object.keys(session.getState().items)).toEqual(expectedIds);
      await session.dispatch({ type: 'begin' });
      expect(await session.results()).toBeNull();
      await finish(session);
      expect(exam.answers).not.toHaveBeenCalled();
      expect((await session.results())?.map(([mid]) => mid)).toEqual(visited);
      expect(vi.mocked(exam.answers).mock.calls).toEqual(visited.map(mid => [mid]));
    }
  );

  it.each([['2', 'upper'], ['2.00', 'upper'], ['4/2', 'upper'], ['  2.0  ', 'lower'], ['2.1', 'lower'], ['   ', 'lower']] as const)(
    'stores numeric response %j verbatim and routes to %s by the shared response grader', async (value, branch) => {
      const { start, exam, checkpoint } = fixture('fx-branch');
      const source = exam.manifest.plan.modules[0], numeric = source.items[0].id;
      source.items[0].kind = 'numeric';
      const keys = await exam.routeKeys('r1');
      vi.mocked(exam.routeKeys).mockReset().mockResolvedValue({
        ...keys, keys: { ...keys.keys, [numeric]: '2.0' }
      });
      const session = start();
      await session.ready;
      await session.dispatch({ type: 'begin' });
      expect(await session.dispatch({ type: 'respond', id: numeric, value })).toBe(true);
      await session.dispatch({ type: 'next' });
      await session.dispatch({ type: 'respond', id: source.items[1].id, value: 'B' });
      await finish(session);
      expect(session.getState().items[numeric].response).toBe(value);
      expect(vi.mocked(checkpoint.write).mock.calls[0][2]).toMatchObject({ responses: { [numeric]: value } });
      expect(session.getState().routes.r1.branch).toBe(branch);
    }
  );

  it('commits and opens a route whose source ID is constructor', async () => {
    const { start, exam } = fixture('fx-branch');
    const { modules, slots } = exam.manifest.plan;
    modules[0].id = 'constructor';
    if (slots[0].type === 'module') slots[0].module = 'constructor';
    if (slots[1].type === 'route') slots[1].source = 'constructor';
    const keys = await exam.routeKeys('r1');
    vi.mocked(exam.routeKeys).mockReset().mockResolvedValue(keys);
    const session = start();
    await session.ready;
    await session.dispatch({ type: 'begin' });
    await finish(session);
    expect(Object.prototype.hasOwnProperty.call(session.getState().routes, 'constructor')).toBe(true);
    expect(exam.routeKeys).toHaveBeenCalledExactlyOnceWith('constructor');
    expect(session.getState().active).toBe('r2-lower');
  });

  it('retries a failed key fetch with the source locked and never rescores after commitment', async () => {
    const { start, exam, checkpoint } = fixture('fx-branch');
    vi.mocked(exam.routeKeys).mockRejectedValueOnce(new Error('offline asset unavailable'));
    vi.mocked(exam.questions).mockReset();
    const plan = readRepoJson('exams/fixtures/fx-branch/plan.json');
    vi.mocked(exam.questions)
      .mockResolvedValueOnce({ items: plan.modules[0].items })
      .mockRejectedValueOnce(new Error('module unavailable'))
      .mockResolvedValueOnce({ items: plan.modules.find((module: { id: string }) => module.id === 'r2-lower').items });
    const session = start();
    await session.ready;
    await session.dispatch({ type: 'begin' });
    await session.dispatch({ type: 'review' });
    expect(await session.dispatch({ type: 'finish', confirmed: true })).toBe(false);
    expect(await session.dispatch({ type: 'skipBreak' })).toBe(false);
    expect(session.getState().routes).toEqual({});
    expect(await session.dispatch({ type: 'retry' })).toBe(false);
    expect(session.getState().routes.r1.branch).toBe('lower');
    expect(await session.dispatch({ type: 'retry' })).toBe(true);
    expect(exam.routeKeys).toHaveBeenCalledTimes(2);
    expect(checkpoint.write).toHaveBeenCalledTimes(2);
  });

  it('cannot skip a required route with a missing or invalid decision', async () => {
    const { start, exam } = fixture('fx-branch', {}, { read: () => ({ branch: 'upper', rule: { v: 2 } }), write: vi.fn() });
    const slots = exam.manifest.plan.slots;
    expect(partAt(slots, 1).kind).toBe('routePending');
    expect(partAt(slots, 1, { branch: 'upper', rule: { v: 2 } }).kind).toBe('routePending');
    const session = start();
    expect(await session.ready).toBe(false);
    expect(await session.dispatch({ type: 'retry' })).toBe(false);
    for (const type of ['continue', 'skipBreak', 'begin', 'next'] as const)
      expect(await session.dispatch({ type })).toBe(false);
    expect(session.getState().visited).toEqual(['r1']);
    expect(exam.routeKeys).not.toHaveBeenCalled();
    expect(exam.questions).toHaveBeenCalledExactlyOnceWith('r1');
  });
});

it('locks a recreated source before recovering pending responses and reuses the committed decision', async () => {
  let saved: unknown = null;
  let unavailable = true;
  const { start, exam, checkpoint } = fixture('fx-branch', {}, {
    read: () => saved,
    write(_key, expected, next) {
      expect(expected).toEqual(saved);
      if (!('routePending' in next) && unavailable) throw new Error('Storage failed');
      saved = structuredClone(next);
    }
  });
  const session = start();
  const id = 'fx-branch-r1-q01';
  const second = 'fx-branch-r1-q02';
  await session.ready;
  await session.dispatch({ type: 'begin' });
  await session.dispatch({ type: 'respond', id, value: 'A' });
  await session.dispatch({ type: 'next' });
  await session.dispatch({ type: 'respond', id: second, value: 'B' });
  await session.dispatch({ type: 'review' });
  expect(await session.dispatch({ type: 'finish', confirmed: true })).toBe(false);
  expect(saved).toEqual({ routePending: true, responses: { [id]: 'A', [second]: 'B' } });
  expect(session.getState().phase).toEqual({ kind: 'routePending', source: 'r1' });
  expect(exam.questions).toHaveBeenCalledExactlyOnceWith('r1');

  const recreated = start();
  expect(await recreated.ready).toBe(false);
  expect(recreated.getState().phase).toEqual({ kind: 'routePending', source: 'r1' });
  expect(recreated.getState().locked).toEqual(['r1']);
  expect(await recreated.dispatch({ type: 'begin' })).toBe(false);
  expect(await recreated.dispatch({ type: 'respond', id, value: 'D' })).toBe(false);
  expect(recreated.getState().items[id].response).toBe('A');
  unavailable = false;
  const identity = { attempt: 'first', examHash: 'fx-branch', source: 'r1' };
  expect(await recoverPlanRoute(exam, checkpoint, identity, recreated.getState().numericGrader!)).toEqual({
    branch: 'upper', rule: { kind: 'min-correct', v: 1, threshold: 2 }
  });
  vi.mocked(exam.routeKeys).mockClear();
  expect(await recreated.dispatch({ type: 'retry' })).toBe(true);
  expect(recreated.getState().active).toBe('r2-upper');
  const committed = start();
  expect(await committed.ready).toBe(true);
  expect(committed.getState().locked).toEqual(['r1']);
  expect(committed.getState().active).toBe('r2-upper');
  expect(await committed.dispatch({ type: 'respond', id, value: 'D' })).toBe(false);
  expect(exam.routeKeys).not.toHaveBeenCalled();
});

describe('the section timer the frame draws (#435)', () => {
  it('hides and shows for the part on the clock, cannot hide from 5:00, and opens each part shown', async () => {
    const { start, setTime } = fixture('fx-paper4', { timing: 'standard' });
    const session = start();
    await session.ready;
    // No part clock runs on the intro.
    expect(session.timer()).toBeNull();
    expect(session.setTimerHidden(true)).toBe(false);
    await session.dispatch({ type: 'begin' });
    expect(session.timer()).toEqual({ remainingSeconds: 62 * 60, hidden: false, warning: false, noticeOpen: false });
    const published = vi.fn();
    session.subscribe(published);
    expect(session.setTimerHidden(true)).toBe(true);
    expect(published).toHaveBeenCalled();
    expect(session.timer()).toMatchObject({ hidden: true, warning: false });
    expect(session.dismissFiveMinuteNotice()).toBe(false);

    // At 5:00 the digits show in red with the notice, and hiding is refused.
    setTime((62 - 5) * minute);
    await session.dispatch({ type: 'tick' });
    expect(session.timer()).toEqual({ remainingSeconds: 300, hidden: false, warning: true, noticeOpen: true });
    expect(session.setTimerHidden(true)).toBe(false);
    expect(session.dismissFiveMinuteNotice()).toBe(true);
    expect(session.timer()).toEqual({ remainingSeconds: 300, hidden: false, warning: true, noticeOpen: false });
    expect(session.dismissFiveMinuteNotice()).toBe(false);

    // The view is this window's, not the attempt's: the saved state carries none of it.
    expect(JSON.stringify(session.getState())).not.toMatch(/hidden|dismissed|notice/);

    // The next part opens shown, with its own notice still to come.
    await session.dispatch({ type: 'review' });
    await session.dispatch({ type: 'finish', confirmed: true });
    await session.dispatch({ type: 'begin' });
    expect(session.timer()).toMatchObject({ hidden: false, warning: false, noticeOpen: false });
  });

  it('draws no timer for an untimed sitting', async () => {
    const { start } = fixture('fx-paper4', { timing: 'untimed' });
    const session = start();
    await session.ready;
    await session.dispatch({ type: 'begin' });
    expect(session.timer()).toBeNull();
    expect(session.setTimerHidden(true)).toBe(false);
  });
});

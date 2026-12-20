import { describe, expect, it, vi } from 'vitest';
import { readFileSync } from 'node:fs';

function readRepoJson(path: string) {
  return JSON.parse(readFileSync(new URL(`../../../${path}`, import.meta.url), 'utf8'));
}
import { createPlanSession, recoverPlanRoute, type PlanOptions, type RouteCheckpointPort } from './plan-session';
import { partAt, type OpenVersionedExam } from './plan';
import { minute } from './time';

function fixture(form = 'fx-paper4', options: Partial<PlanOptions> = {}, port?: RouteCheckpointPort, calculator?: { cancel: () => void }) {
  const data = readRepoJson(`exams/fixtures/${form}/plan.json`);
  let now = 0;
  const routes = new Map<string, unknown>();
  const backing: RouteCheckpointPort = port ?? {
    read: key => routes.get(JSON.stringify(key)) ?? null,
    write(key, expected, next) {
      if (JSON.stringify(backing.read(key)) !== JSON.stringify(expected)) throw new Error('Checkpoint changed');
      routes.set(JSON.stringify(key), structuredClone(next));
    }
  };
  const checkpoint: RouteCheckpointPort = { read: vi.fn(backing.read), write: vi.fn(backing.write) };
  const exam: OpenVersionedExam = {
    manifest: { plan: data, plan_hash: form, profile: { option_count: 4 } } as OpenVersionedExam['manifest'],
    questions: vi.fn(async mid => ({ items: data.modules.find((module: { id: string }) => module.id === mid).items })),
    answers: vi.fn(async mid => ({ items: readRepoJson(`exams/fixtures/${form}/keys/${mid}.json`) })),
    routeKeys: vi.fn(async mid => ({
      rule: { kind: 'min-correct', v: 1, threshold: 2 } as const,
      keys: Object.fromEntries(Object.entries(readRepoJson(`exams/fixtures/${form}/keys/${mid}.json`) as Record<string, { key?: string }>)
        .filter(([, answer]) => answer.key).map(([id, answer]) => [id, answer.key!]))
    }))
  };
  const start = (id = 'first') => createPlanSession({
    exam, id, clock: { now: () => now }, checkpoint,
    calculator,
    options: { timing: 'standard', allowEarlyEnd: true, clockOnExit: 'runs', ...options }
  });
  return { exam, start, checkpoint, setTime: (value: number) => { now = value; } };
}

type Session = ReturnType<typeof createPlanSession>;

async function finish(session: Session) {
  expect(await session.dispatch({ type: 'review' })).toBe(true);
  expect(await session.dispatch({ type: 'finish', confirmed: true })).toBe(true);
}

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

  it('cancels calculator work on off-part entry, expiry and resume without navigation restoring access', async () => {
    const cancel = vi.fn();
    const { start, setTime } = fixture('fx-bc-timed', { allowEarlyEnd: false }, undefined, { cancel });
    const session = start();
    await session.ready;
    expect(cancel).toHaveBeenCalled();
    await session.dispatch({ type: 'begin' });
    setTime(62 * minute);
    await session.dispatch({ type: 'tick' });
    await session.dispatch({ type: 'begin' });
    await session.dispatch({ type: 'next' });
    await session.dispatch({ type: 'leave' });
    await session.dispatch({ type: 'reopen' });
    expect(session.policy()?.tools.calculator.mode).toBe('graphing');
    setTime(session.getState().now + 38 * minute);
    await session.dispatch({ type: 'tick' });
    await session.dispatch({ type: 'skipBreak' });
    expect(session.policy()?.tools.calculator.mode).toBe('graphing');
    await session.dispatch({ type: 'begin' });
    await session.dispatch({ type: 'next' });
    expect(await session.dispatch({ type: 'go', id: 'fx-bc-timed-frq-a-q01' })).toBe(true);
    setTime(session.getState().now + 30 * minute);
    await session.dispatch({ type: 'tick' });
    await session.dispatch({ type: 'begin' });
    expect(session.policy()?.tools.calculator.mode).toBe('off');
    expect(await session.dispatch({ type: 'go', id: 'fx-bc-timed-frq-a-q01' })).toBe(true);
    expect(session.policy()?.tools.calculator.mode).toBe('off');
    expect(session.policy()?.current?.writable).toBe(false);
    expect(await session.dispatch({ type: 'back' })).toBe(true);
    expect(session.policy()?.tools.calculator.mode).toBe('off');
    expect(cancel.mock.calls.length).toBeGreaterThanOrEqual(3);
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

  it.each([['  2.0  ', 'upper'], ['2', 'lower'], ['   ', 'lower']] as const)(
    'stores numeric response %j verbatim and routes to %s with outer whitespace trimmed', async (value, branch) => {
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
  expect(await recoverPlanRoute(exam, checkpoint, identity)).toEqual({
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

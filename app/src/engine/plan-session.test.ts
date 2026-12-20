import { describe, expect, it, vi } from 'vitest';
import { readFileSync } from 'node:fs';

function readRepoJson(path: string) {
  return JSON.parse(readFileSync(new URL(`../../../${path}`, import.meta.url), 'utf8'));
}
import { createPlanSession, type PlanOptions, type RouteCheckpointPort } from './plan-session';
import { partAt, type OpenVersionedExam } from './plan';
import { minute } from './time';

function fixture(form = 'fx-paper4', options: Partial<PlanOptions> = {}, port?: RouteCheckpointPort) {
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

  it('allows review revisit, denies a locked module, and opens included prompts read-only under the new clock and tools', async () => {
    const { start } = fixture();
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
    expect(session.policy()?.review?.map(item => item.module)).toEqual(['m4']);
    expect(await session.dispatch({ type: 'go', id: earlier })).toBe(true);
    expect(session.question(earlier)?.id).toBe(earlier);
    expect(session.remaining()).toBe(3600);
    expect(await session.dispatch({ type: 'respond', id: earlier, value: false })).toBe(false);
    expect(session.getState().items[earlier].response).toBe(true);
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
});

describe('route transactions', () => {
  it.each([[['A', 'B'], 'upper'], [['A'], 'lower'], [[], 'lower']] as const)(
    'routes %j to %s once, with blanks wrong and no unselected assets', async (values, branch) => {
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
      await finish(session);
      expect(session.getState().active).toBe('m2-lower');
      await session.dispatch({ type: 'begin' });
      await finish(session);
      expect((await session.results())?.map(([mid]) => mid)).toEqual(['r1', `r2-${branch}`, 'm1', 'm2-lower']);
      expect(Object.keys(session.getState().items).filter(id => id.includes('r2-')).every(id => id.includes(`r2-${branch}`))).toBe(true);
    }
  );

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
    await session.ready;
    await session.dispatch({ type: 'begin' });
    await session.dispatch({ type: 'review' });
    expect(await session.dispatch({ type: 'finish', confirmed: true })).toBe(false);
    expect(await session.dispatch({ type: 'retry' })).toBe(false);
    for (const type of ['continue', 'skipBreak', 'begin', 'next'] as const)
      expect(await session.dispatch({ type })).toBe(false);
    expect(session.getState().visited).toEqual(['r1']);
    expect(exam.routeKeys).not.toHaveBeenCalled();
    expect(exam.questions).toHaveBeenCalledExactlyOnceWith('r1');
  });
});

it('keeps a route pending until a durable commit and reuses a saved decision without fetching its keys', async () => {
  let saved: unknown = null;
  let unavailable = true;
  const { start, exam } = fixture('fx-branch', {}, {
    read: () => saved,
    write(_key, _expected, next) {
      if (!('routePending' in next) && unavailable) throw new Error('Storage failed');
      saved = structuredClone(next);
    }
  });
  const session = start();
  await session.ready;
  await session.dispatch({ type: 'begin' });
  await session.dispatch({ type: 'review' });
  expect(await session.dispatch({ type: 'finish', confirmed: true })).toBe(false);
  expect(saved).toEqual({ routePending: true, responses: {} });
  expect(session.getState().phase).toEqual({ kind: 'routePending', source: 'r1' });
  expect(exam.questions).toHaveBeenCalledExactlyOnceWith('r1');
  unavailable = false;
  expect(await session.dispatch({ type: 'retry' })).toBe(true);
  expect(saved).toEqual({ branch: 'lower', rule: { kind: 'min-correct', v: 1, threshold: 2 } });

  const reopened = start();
  await reopened.ready;
  await reopened.dispatch({ type: 'begin' });
  vi.mocked(exam.routeKeys).mockClear();
  await finish(reopened);
  expect(reopened.getState().active).toBe('r2-lower');
  expect(exam.routeKeys).not.toHaveBeenCalled();
});

import { expect, vi } from 'vitest';
import { createPlanSession, type PlanOptions, type RouteCheckpointPort } from '../engine/plan-session';
import type { OpenVersionedExam, Route } from '../engine/plan';
import { EXAM_PROFILES } from '../content/generated/profiles';
import { planSubject, type SubjectView } from '../content/subject';
import { readRepoJson } from '../content/test-support';
export { readRepoJson } from '../content/test-support';

type Json = Record<string, any>;
type PlanOf = Parameters<typeof planSubject>[0]['plan'];

/** A committed v2 fixture's authored plan (exams/fixtures/<form>/plan.json), as JSON a test may change. */
export const fixturePlan = (form: string): Json => readRepoJson(`exams/fixtures/${form}/plan.json`);

/** Build the authored plan through the subject view; item summaries also supply display numbers. */
export function fixtureSubject(plan: Json | string): SubjectView {
  const authored = typeof plan === 'string' ? fixturePlan(plan) : plan;
  const questions = (authored.modules as Json[]).flatMap(module => module.items as { id: string; number: number }[]);
  return planSubject({ plan: authored as PlanOf, profile: EXAM_PROFILES[authored.profile] }, questions);
}

export function planFixture(
  form = 'fx-paper4',
  options: Partial<PlanOptions> = {},
  port?: RouteCheckpointPort,
  calculator?: Parameters<typeof createPlanSession>[0]['calculator']
) {
  const data = readRepoJson(`exams/fixtures/${form}/plan.json`);
  const rules = new Map<string, Route['rule']>(data.slots.filter((slot: { type: string }) => slot.type === 'route')
    .map((slot: { source: string; rule: Route['rule'] }) => [slot.source, slot.rule]));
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
  // The manifest names a handwritten item's written parts by letter (#360); its question asset holds their stems. A
  // form without parts keeps the one plan object, which some tests change in place.
  type Authored = { items: { parts?: { part: string }[] }[] };
  const parted = (data.modules as Authored[]).some(module => module.items.some(item => item.parts));
  const summary = !parted ? data : {
    ...data, modules: (data.modules as Authored[]).map(module => ({
      ...module, items: module.items.map(item => item.parts ? { ...item, parts: item.parts.map(part => part.part) } : item)
    }))
  };
  const exam: OpenVersionedExam = {
    manifest: { plan: summary, plan_hash: form, profile: { option_count: 4 } } as OpenVersionedExam['manifest'],
    questions: vi.fn(async mid => ({ items: data.modules.find((module: { id: string }) => module.id === mid).items })),
    answers: vi.fn(async mid => ({ items: readRepoJson(`exams/fixtures/${form}/keys/${mid}.json`) })),
    routeKeys: vi.fn(async mid => ({
      rule: rules.get(mid)!,
      keys: Object.fromEntries(Object.entries(readRepoJson(`exams/fixtures/${form}/keys/${mid}.json`) as Record<string, { key?: string | [string, ...string[]] }>)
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

export async function finishPart(session: Session) {
  expect(await session.dispatch({ type: 'review' })).toBe(true);
  expect(await session.dispatch({ type: 'finish', confirmed: true })).toBe(true);
}

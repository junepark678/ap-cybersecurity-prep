import { EXAM_PROFILES } from '../content/generated/profiles';
import { planSubject, type SubjectView } from '../content/subject';
import { readRepoJson } from '../content/test-support';

type Json = Record<string, any>;
type PlanOf = Parameters<typeof planSubject>[0]['plan'];

/** A committed v2 fixture's authored plan (exams/fixtures/<form>/plan.json), as JSON a test may change. */
export const fixturePlan = (form: string): Json => readRepoJson(`exams/fixtures/${form}/plan.json`);

/**
 * An authored plan through the subject view. The authored plan carries each item's question beside its summary, so
 * the items are also the question assets the display numbers come from.
 */
export function fixtureSubject(plan: Json | string): SubjectView {
  const authored = typeof plan === 'string' ? fixturePlan(plan) : plan;
  const questions = (authored.modules as Json[]).flatMap(module => module.items as { id: string; number: number }[]);
  return planSubject({ plan: authored as PlanOf, profile: EXAM_PROFILES[authored.profile] }, questions);
}

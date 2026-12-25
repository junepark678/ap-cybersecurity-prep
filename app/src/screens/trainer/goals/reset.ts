import { fill } from '../../../text/trainer';
import { goalsText } from '../../../text/trainer-goals';
import type { Line, NewEvent } from '../../../trainer/types';
import type { Answered, History } from '../skills/history';

/** Answers given here and questions taken from mock exams. */
export interface Standing { answers: number; mocks: number }

/**
 * What a reset would stop counting, by skill. It also holds skills that this copy of the app does not know: the other
 * devices may, and a reset of everything reaches them there.
 */
export function standing({ answers }: History): Map<string, Standing> {
  const found = new Map<string, Standing>();
  for (const { skill, answer, reset, voided, repeated } of answers as readonly Answered[]) {
    if (reset || voided || repeated) continue;
    const at = found.get(skill) ?? { answers: 0, mocks: 0 };
    found.set(skill, at);
    if (answer) at.answers++; else at.mocks++;
  }
  return found;
}

export const total = (parts: Iterable<Standing>): Standing =>
  [...parts].reduce((sum, { answers, mocks }) => ({ answers: sum.answers + answers, mocks: sum.mocks + mocks }), { answers: 0, mocks: 0 });

export function standingWords({ answers, mocks }: Standing): string {
  const own = answers === 1 ? goalsText.answer : fill(goalsText.answers, { count: answers });
  const mock = mocks === 1 ? goalsText.mockQuestion : fill(goalsText.mockQuestions, { count: mocks });
  return !mocks ? own : !answers ? mock : fill(goalsText.and, { one: own, other: mock });
}

/** The record of a reset: it covers all that this device holds now, from every device. */
export function resetEvent(scope: string, stored: readonly Line[]): NewEvent {
  const upto: Record<string, number> = {};
  for (const { dev, seq } of stored) upto[dev] = Math.max(seq, upto[dev] ?? 0);
  return { type: 'reset', scope, upto };
}

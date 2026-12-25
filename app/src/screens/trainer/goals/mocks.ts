import type { Line, NewEvent, Program, TrainerIndex } from '../../../trainer/types';

/** The programs whose mock exams say which skill each question is about. */
export const MOCK_PROGRAMS: readonly Program[] = ['cy', 'sat-rw', 'sat-math'];

type Evidence = Extract<NewEvent, { type: 'evidence' }>;
/** A finished mock exam as the Trainer may know it: when it was finished, null when the attempt does not say, and right and wrong by skill, and no word of a question. */
export interface FinishedMock { attempt: string; title: string; taken: number | null; evidence: Evidence[] }
/** What the exam app hands to the Trainer beside it (`shell/trainer-mocks.ts`). The Trainer alone has none of it. */
export interface FinishedMocks {
  /** The ids of the finished attempts that could hold something about these programs. It opens no exam. */
  finished(programs: readonly Program[]): string[];
  /** The finished attempts with an answer on a skill of these programs, oldest first, and how many could not be read. */
  read(index: TrainerIndex, programs: readonly Program[]): Promise<{ mocks: FinishedMock[]; unread: number }>;
}

/** The mock exams of which something is in the log, whichever device put it there. */
export function usedMocks(lines: readonly Line[]): Set<string> {
  return new Set(lines.filter(({ type, v }) => type === 'evidence' && v === 1).map(({ raw }) => (JSON.parse(raw) as Evidence).attempt));
}

/** What of `mock` is not in the log yet: all of it, or the rest after a save that failed half way. */
export function unusedEvidence({ evidence }: FinishedMock, lines: readonly Line[]): Evidence[] {
  const held = new Set(lines.map(({ id }) => id));
  return evidence.filter(({ id }) => !held.has(id));
}

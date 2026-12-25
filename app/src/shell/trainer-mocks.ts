import { formIdentity, qualifiedFormTitle } from '../content/exam-catalogue';
import type { ExamDataLoader } from '../content/loader';
import type { PlanCatalogueEntry } from '../content/plan-catalogue';
import { LEGACY_PROGRAM } from '../content/subject';
import type { CatalogueEntry } from '../content/types';
import type { createVersionedDataLoader } from '../content/versioned';
import type { AttemptSnapshot } from '../engine';
import { routeKeyMatches } from '../engine/plan';
import { numericGraderOf } from '../engine/plan-session';
import { inspectPlanSnapshot, type PlanSnapshot } from '../engine/plan-snapshot';
import { validAttemptSnapshot } from '../engine/validation';
import type { FinishedMock, FinishedMocks } from '../screens/trainer';
import { migrate } from '../storage/snapshot';
import { t } from '../text/catalogue';
import type { Program, TrainerIndex } from '../trainer/types';

type Evidence = FinishedMock['evidence'][number];
/** An answered question of a mock exam, and nothing of what it said. */
interface Answered { question: string; skill: string; d: Evidence['d']; ok: boolean }
interface Finished { attempt: string; program: 'cy' | 'sat'; title: string; t: number; read(): Promise<Answered[]> }

export interface MockSources {
  exams: readonly CatalogueEntry[];
  /** The window's own loaders. A second one would find each file registered already. */
  examLoader: Pick<ExamDataLoader, 'questions' | 'answers' | 'releaseAnswers'>;
  plans: readonly PlanCatalogueEntry[];
  planLoader: Pick<ReturnType<typeof createVersionedDataLoader>, 'open'> | null;
  /** It has no way to write here: the stores of the exam app save as they open an attempt. */
  storage(): Pick<Storage, 'length' | 'key' | 'getItem'>;
}

const V1 = 'apcy:v1:attempt:', V2 = 'apcy:v2:attempt:';
const SAT_PROFILE = 'sat/1';
const DIFFICULTY = { easy: 'e', medium: 'm', hard: 'h' } as const;

/** The identity of ADR 0010 section 3.3: the same question of the same attempt has it on every device and every time. */
export async function evidenceId(attempt: string, question: string): Promise<string> {
  const hash = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(`mock|${attempt}|${question}`));
  return [...new Uint8Array(hash)].slice(0, 16).map(byte => byte.toString(16).padStart(2, '0')).join('');
}

/** The finished mock exams of this window as starting evidence for the Trainer (#534). It only reads. */
export function createTrainerMocks({ exams, examLoader, plans, planLoader, storage }: MockSources): FinishedMocks {
  function cyber(attempt: string, record: { snapshot?: unknown }): Finished | null {
    const snapshot = migrate('snapshot' in record ? record.snapshot : record) as AttemptSnapshot | undefined;
    if (snapshot?.phase.kind !== 'finished' || snapshot.attempt.id !== attempt) return null;
    const { examId, examHash, lastObservedNow } = snapshot.attempt;
    const exam = exams.find(({ id, hash }) => id === examId && hash === examHash);
    if (!exam || formIdentity(exam).program !== LEGACY_PROGRAM) return null;
    return {
      attempt, program: 'cy', title: qualifiedFormTitle(exam, exams), t: lastObservedNow,
      async read() {
        const pack = await examLoader.questions(exam);
        if (!validAttemptSnapshot(snapshot, pack)) throw new Error('unreadable attempt');
        try {
          const { alignment, keys } = await examLoader.answers(exam);
          const right = new Map(keys.map(({ number, key }) => [number, key]));
          return alignment.flatMap(({ number, topic, difficulty }) => {
            const { selected } = snapshot.attempt.questions[number];
            return selected === null ? [] : [{
              question: `q${String(number).padStart(2, '0')}`, skill: `cy-${topic.replace('.', '-')}`, d: DIFFICULTY[difficulty], ok: selected === right.get(number),
            }];
          });
        } finally { examLoader.releaseAnswers(exam); }
      },
    };
  }

  function sat(attempt: string, record: { snapshot?: PlanSnapshot }): Finished | null {
    const saved = record.snapshot;
    if (saved?.state.phase.kind !== 'finished' || saved.id !== attempt) return null;
    const form = plans.find(({ id, hash, profile }) => id === saved.examId && hash === saved.examHash && profile === SAT_PROFILE);
    if (!form || !planLoader) return null;
    return {
      attempt, program: 'sat', title: form.program_title ? t('qualifiedForm', { program: form.program_title, form: form.title }) : form.title, t: saved.state.now,
      async read() {
        const exam = await planLoader.open(form);
        const { state } = inspectPlanSnapshot(exam, saved).snapshot;
        const answered: Answered[] = [];
        for (const { id: mid, items } of exam.manifest.plan.modules) {
          if (!state.visited.includes(mid)) continue;
          const answers = await exam.answers(mid);
          for (const { id, kind, pretest, skill } of items) {
            const response = state.items[id]?.response, key = answers.items[id]?.key;
            if (pretest || !skill || key === undefined || typeof response !== 'string' || !response.trim()) continue;
            answered.push({
              question: id, skill: `sat-${skill.toLowerCase()}`,
              // The compiled form gives no difficulty.
              d: 'm', ok: routeKeyMatches(kind, key, response, numericGraderOf(state)),
            });
          }
        }
        return answered;
      },
    };
  }

  /** Another record, or one the exam app cannot read either, is not a finished attempt. */
  function finished(programs: readonly Program[]): Finished[] {
    let held: ReturnType<MockSources['storage']>;
    try { held = storage(); } catch { return []; }
    const wanted = new Set(programs.map(program => program.startsWith('sat-') ? 'sat' : program));
    return Array.from({ length: held.length }, (_, at) => held.key(at) ?? '').flatMap(key => {
      const kind = [V1, V2].find(prefix => key.startsWith(prefix));
      if (!kind) return [];
      try {
        const record = JSON.parse(held.getItem(key) ?? 'null');
        const found = (kind === V1 ? cyber : sat)(key.slice(kind.length), record);
        return found && wanted.has(found.program) ? [found] : [];
      } catch { return []; }
    }).sort((a, b) => a.t - b.t || (a.attempt < b.attempt ? -1 : 1));
  }

  return {
    finished: programs => finished(programs).map(({ attempt }) => attempt),
    async read(index: TrainerIndex, programs) {
      const skills = new Set(index.skills.filter(({ program }) => programs.includes(program)).map(({ id }) => id));
      const mocks: FinishedMock[] = [];
      let unread = 0;
      for (const { attempt, title, t: taken, read } of finished(programs)) {
        try {
          const evidence = await Promise.all((await read()).filter(({ skill }) => skills.has(skill))
            .map(async (answer): Promise<Evidence> => ({ type: 'evidence', id: await evidenceId(attempt, answer.question), attempt, ...answer })));
          if (evidence.length) mocks.push({ attempt, title, t: taken, evidence });
        } catch { unread++; }
      }
      return { mocks, unread };
    },
  };
}

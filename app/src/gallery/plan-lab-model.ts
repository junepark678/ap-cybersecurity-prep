import { EXAM_PROFILES } from '../content/generated/profiles';
import type { VersionedManifest } from '../content/generated/versioned-manifest';
import type { VersionedQuestions } from '../content/generated/versioned-questions';
import { planSubject, type SubjectView } from '../content/subject';
import { checkVersionedPlan } from '../content/versioned';
import { defaultPath, type PlanItemResult, type PlanScoreInput } from '../screens/results';

/**
 * The plan lab's data (development builds only): the v2 fixture plans and keys as authored, read through the same
 * plan checks and subject view a compiled package gets. The lab keeps its own work per form; nothing here is an attempt
 * record, and nothing is sat through the engine until #339 and #340 land.
 */

export type LabItem = VersionedQuestions['items'][number];
type Key = { key?: string; scoring?: { points: number; criteria: { id: string; points: number }[] } };
export type Keys = Record<string, Key>;

export interface LabSource { plan: unknown; keys: Keys }

/** The fixture forms the development build writes to gallery-plan-data.js: each authored plan with its merged keys. */
export function labSources(): Record<string, LabSource> {
  return (globalThis as { APCY_PLAN_LAB?: Record<string, LabSource> }).APCY_PLAN_LAB ?? {};
}

export interface LabForm {
  id: string;
  title: string;
  subject: SubjectView;
  items: ReadonlyMap<string, LabItem>;
  keys: Keys;
}

/** A fixture form, checked like an authored plan, or the codes of the checks it fails. */
export function labForm(id: string, sources = labSources()): LabForm | { problems: string[] } | null {
  const source = Object.prototype.hasOwnProperty.call(sources, id) ? sources[id] : undefined;
  if (!source) return null;
  const problems = checkVersionedPlan(source.plan);
  if (problems.length) return { problems: problems.map(problem => problem.code) };
  const plan = source.plan as VersionedManifest['plan'] & { title: string };
  const subject = planSubject({ plan, profile: EXAM_PROFILES[plan.profile] });
  // The authored plan carries each item's stem and options beside the summary the manifest keeps.
  const authored = (source.plan as { modules: { items: LabItem[] }[] }).modules;
  const items = new Map(authored.flatMap(module => module.items.map(item => [item.id, item] as const)));
  return { id, title: plan.title, subject, items, keys: source.keys };
}

/** The lab's own record of the work on one form. */
export interface LabWork {
  part: string;
  index: number;
  review: boolean;
  choices: Record<string, string>;
  numeric: Record<string, string>;
  paper: Record<string, boolean>;
  marks: Record<string, boolean>;
}

export const emptyWork = (subject: SubjectView): LabWork => ({
  part: [...subject.parts.keys()][0], index: 0, review: false, choices: {}, numeric: {}, paper: {}, marks: {},
});

export const STORAGE_PREFIX = 'apcy-plan-lab:';

/** Whether an item holds work: a choice, a non-blank numeric answer, or a paper item marked done. */
export function answered(work: LabWork, id: string, kind: LabItem['kind']): boolean {
  if (kind === 'choice') return id in work.choices;
  if (kind === 'numeric') return /\S/.test(work.numeric[id] ?? '');
  if (kind === 'paper') return work.paper[id] === true;
  return false;
}

/**
 * The parts sat on the lab's path: every module slot, and the first alternative of each route (the lab does not
 * route; #339 owns routing).
 */
export const labPath = defaultPath;

/**
 * The provider input for the lab's work. Choices are compared with their key; a numeric answer is compared as typed,
 * trimmed, with its key (a placeholder: #372 owns the numeric grammar). Rubric criteria are all judged earned when
 * `judged` is set, and none are judged otherwise, so both of the rubric's states can be shown.
 */
export function labScoreInput(form: LabForm, work: LabWork, judged: boolean): PlanScoreInput {
  const results = new Map<string, PlanItemResult>();
  for (const id of labPath(form.subject)) {
    for (const item of form.subject.parts.get(id)!.items) {
      const key = form.keys[item.id];
      const keyed = item.kind === 'choice' || item.kind === 'numeric';
      const given = item.kind === 'choice' ? work.choices[item.id] : (work.numeric[item.id] ?? '').trim();
      const outcome = !keyed ? null : !given ? 'blank' : given === key?.key ? 'correct' : 'incorrect';
      const criteria = key?.scoring?.criteria ?? [];
      const rubric = keyed || !criteria.length ? null : {
        criteria: criteria.length, decided: judged ? criteria.length : 0,
        points: judged ? criteria.reduce((sum, criterion) => sum + criterion.points, 0) : 0,
        possible: criteria.reduce((sum, criterion) => sum + criterion.points, 0),
      };
      results.set(item.id, { item, outcome, rubric });
    }
  }
  return { subject: form.subject, path: labPath(form.subject), results };
}

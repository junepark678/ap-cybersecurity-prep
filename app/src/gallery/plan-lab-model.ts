import { EXAM_PROFILES } from '../content/generated/profiles';
import type { VersionedManifest } from '../content/generated/versioned-manifest';
import type { VersionedQuestions } from '../content/generated/versioned-questions';
import { planSubject, type Profile, type SubjectView } from '../content/subject';
import { checkVersionedPlan } from '../content/versioned';
import { readEntry } from '../contracts/numeric-entry';
import { modulePolicy, NUMERIC_GRADER, routeKeyMatches, type Module } from '../engine/plan';
import { defaultPath, type PlanItemResult, type PlanScoreInput } from '../screens/results';

/**
 * The plan lab's data (development builds only): the v2 fixture plans and keys as authored, read through the same
 * plan checks and subject view a compiled package gets. The lab keeps its own work per form; nothing here is an attempt
 * record, and the lab does not run the plan session (#339).
 */

export type LabItem = VersionedQuestions['items'][number];
type Key = { key?: string | string[]; scoring?: { points: number; criteria: { id: string; points: number }[] } };
export type Keys = Record<string, Key>;

/**
 * One lab form's data. `profile` is for test data only: a profile the committed set does not have (five options, say),
 * which the plan is then checked against. The build never writes one.
 */
export interface LabSource { plan: unknown; keys: Keys; profile?: Profile }

/** The fixture forms the development build writes to gallery-plan-data.js: each authored plan with its merged keys. */
export function labSources(): Record<string, LabSource> {
  return (globalThis as { APCY_PLAN_LAB?: Record<string, LabSource> }).APCY_PLAN_LAB ?? {};
}

export interface LabForm {
  id: string;
  title: string;
  subject: SubjectView;
  /** The plan's modules, for #339's `modulePolicy`. */
  modules: ReadonlyMap<string, Module>;
  items: ReadonlyMap<string, LabItem>;
  keys: Keys;
}

/** A fixture form, checked like an authored plan, or the codes of the checks it fails. */
export function labForm(id: string, sources = labSources()): LabForm | { problems: string[] } | null {
  const source = Object.prototype.hasOwnProperty.call(sources, id) ? sources[id] : undefined;
  if (!source) return null;
  const profiles = source.profile ? { ...EXAM_PROFILES, [source.profile.id]: source.profile } : EXAM_PROFILES;
  const problems = checkVersionedPlan(source.plan, profiles);
  if (problems.length) return { problems: problems.map(problem => problem.code) };
  const plan = source.plan as VersionedManifest['plan'] & { title: string };
  // The authored plan carries each item's question (stem, options and display number) beside the manifest's summary.
  const authored = (source.plan as { modules: { items: LabItem[] }[] }).modules.flatMap(module => module.items);
  const subject = planSubject({ plan, profile: profiles[plan.profile] }, authored);
  const items = new Map(authored.map(item => [item.id, item] as const));
  return { id, title: plan.title, subject, modules: new Map(plan.modules.map(module => [module.id, module])), items, keys: source.keys };
}

/** The lab's own record of the work on one form. */
export interface LabWork {
  part: string;
  /** The open prompt's place among those the part's policy makes visible: its own items, then included ones. */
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
  if (kind === 'numeric') return readEntry(work.numeric[id] ?? '').status !== 'blank';
  if (kind === 'paper') return work.paper[id] === true;
  return false;
}

/**
 * The parts sat on the lab's path: every module slot, and the first alternative of each route (the lab does not
 * route; #339 owns routing).
 */
export const labPath = defaultPath;

/** The lab sits every part untimed, so a policy's minutes and early finish never limit it. */
const LAB_OPTIONS = { timing: 'untimed', allowEarlyEnd: true } as const;

/**
 * Where the lab stands in a part, by #339's `modulePolicy`: the prompts the part makes visible (its own, then those of
 * the parts it includes, read only), whether it has a review page and what it lists, and the moves from here. A
 * saved review position in a part with review "none" opens the prompt instead.
 */
export function labAccess(form: LabForm, part: string, work: Pick<LabWork, 'index' | 'review'>) {
  const module = form.modules.get(part)!;
  const { items, review } = modulePolicy(module, form.modules, LAB_OPTIONS, null);
  const index = Math.min(Math.max(0, work.index), items.length - 1);
  const onReview = work.review && review !== null;
  const access = modulePolicy(module, form.modules, LAB_OPTIONS, onReview ? { kind: 'review' } : { kind: 'item', id: items[index].id });
  return { ...access, index, onReview };
}

/**
 * The provider input for the lab's work, by the comparison routing and results use (`routeKeyMatches`): a choice is its
 * letter, and a numeric answer is graded as typed by the shared response grader (#372). Rubric criteria are all judged
 * earned when `judged` is set, and none are judged otherwise, so both of the rubric's states can be shown.
 */
export function labScoreInput(form: LabForm, work: LabWork, judged: boolean): PlanScoreInput {
  const results = new Map<string, PlanItemResult>();
  for (const id of labPath(form.subject)) {
    for (const item of form.subject.parts.get(id)!.items) {
      const key = form.keys[item.id];
      const keyed = item.kind === 'choice' || item.kind === 'numeric';
      const given = item.kind === 'choice' ? work.choices[item.id] : work.numeric[item.id];
      const outcome = !keyed ? null : !given?.trim() ? 'blank'
        : key?.key !== undefined && routeKeyMatches(item.kind, key.key, given, NUMERIC_GRADER) ? 'correct' : 'incorrect';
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

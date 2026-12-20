import type { VersionedAnswers, VersionedManifest, VersionedQuestions } from '../../content/types';
import { planSubject, type SubjectItem } from '../../content/subject';
import { routeKeyMatches, type NumericGrader } from '../../engine/plan';
import { usableRubric } from '../../engine/rubric';
import type { PlanDecisions, PlanItemState } from '../../engine/plan-session';
import type { PlanItemResult, PlanScoreInput } from './breakdown';
import type { Outcome } from './model';

/**
 * A finished plan sitting's results (#361), as data: every item's keyed outcome or rubric progress for the score
 * provider, and each written question's criteria beside the student's judgments for the self-marking view. Nothing
 * here draws; nothing is kept. The answers come from the session's own load at results, and a sitting that contradicts
 * them (a judgment on a criterion the rubric does not have, a keyed item with no key) is refused, never read around.
 */

type Plan = VersionedManifest['plan'];

export interface FrqCriterion {
  id: string;
  text: string;
  points: number;
  /** 1 earned, 0 not earned, null not judged yet. An unjudged criterion is not zero. */
  decision: 0 | 1 | null;
}

/** One written question: its rubric, the student's judgments and what to show beside them. */
export interface FrqView {
  item: SubjectItem;
  /** The part's label on the sitting's path: the question's number can repeat across parts. */
  part: string;
  module: string;
  /** Null when the question has no usable rubric: nothing can be judged, and its points are left out of every total. */
  criteria: FrqCriterion[] | null;
  possible: number;
  earned: number;
  decided: number;
  complete: boolean;
  /** The worked answer the answers carry for the question, if any. */
  worked: string | null;
  response: PlanItemState['response'];
}

export interface PlanResultsModel { input: PlanScoreInput; frqs: FrqView[] }

export interface PlanResultsData {
  manifest: Pick<VersionedManifest, 'plan' | 'profile'>;
  questions: ReadonlyMap<string, VersionedQuestions>;
  answers: ReadonlyMap<string, VersionedAnswers>;
  /** The sitting's own state: what it visited, the routes it took, each response and every judgment. */
  visited: readonly string[];
  routes: Readonly<Record<string, { branch: 'lower' | 'upper' }>>;
  items: Readonly<Record<string, PlanItemState>>;
  decisions: PlanDecisions;
  /** The attempt's numeric grader (`numericGraderOf`), the one its routes were counted with. */
  numericGrader: NumericGrader;
}

/** The plan with each route replaced by the module the sitting took, so the subject view holds only what it sat. */
function sat(plan: Plan, routes: PlanResultsData['routes']): Plan {
  const slots = plan.slots.map(slot => {
    if (slot.type !== 'route') return slot;
    const route = routes[slot.source];
    if (!route) throw new RangeError(`The sitting has no decision for route ${slot.source}`);
    return { type: 'module' as const, module: slot[route.branch] };
  });
  return { ...plan, slots: slots as Plan['slots'] };
}

function outcome(
  item: SubjectItem, response: PlanItemState['response'], key: string | string[] | undefined, grader: NumericGrader
): Outcome {
  if (key === undefined || (typeof key === 'string' && !key.trim()) || (Array.isArray(key) && !key.length)) throw new RangeError(`No key for item ${item.id}`);
  const given = typeof response === 'string' ? response : '';
  // Nothing but white space is no answer, as the route decision counts it (`validRouteDecision`).
  if (!given.trim()) return 'blank';
  // The response as typed, through the route rule's own comparison under the attempt's grader: a choice is its letter,
  // and a numeric response is graded by the shared response grader (#372), or by routing v1 in an attempt created
  // before it. A response the grader finds invalid is wrong, not blank.
  return routeKeyMatches(item.kind, key, given, grader) ? 'correct' : 'incorrect';
}

export function planResultsModel(data: PlanResultsData): PlanResultsModel {
  const { plan, profile } = data.manifest;
  const path = data.visited;
  const subject = planSubject({ plan: sat(plan, data.routes), profile } as Pick<VersionedManifest, 'plan' | 'profile'>,
    [...data.questions.values()].flatMap(questions => questions.items.map(({ id, number }) => ({ id, number }))));
  const moduleOf = new Map(plan.modules.flatMap(module => module.items.map(item => [item.id, module.id] as const)));
  const answerOf = (id: string) => data.answers.get(moduleOf.get(id) ?? '')?.items[id];
  const results = new Map<string, PlanItemResult>();
  const frqs: FrqView[] = [];
  const known = new Map<string, ReadonlySet<string>>();

  for (const id of path) {
    const part = subject.parts.get(id);
    if (!part) throw new RangeError(`The sitting visited ${id}, which its plan does not have`);
    for (const item of part.items) {
      const response = data.items[item.id]?.response ?? null;
      // A pretest item is not scored and has no key (the loader forbids one): it stays in the map, unscored, so a provider can say so.
      if (item.pretest) {
        results.set(item.id, { item, outcome: null, rubric: null });
        continue;
      }
      if (item.kind === 'choice' || item.kind === 'numeric') {
        results.set(item.id, { item, outcome: outcome(item, response, answerOf(item.id)?.key, data.numericGrader), rubric: null });
        continue;
      }
      const criteria = usableRubric(answerOf(item.id));
      const judged = data.decisions[item.id] ?? {};
      const views = criteria?.map<FrqCriterion>(criterion => ({
        id: criterion.id, text: criterion.text, points: criterion.points,
        decision: Object.prototype.hasOwnProperty.call(judged, criterion.id) ? judged[criterion.id] : null
      })) ?? null;
      if (views) known.set(item.id, new Set(views.map(criterion => criterion.id)));
      const decided = views?.filter(criterion => criterion.decision !== null).length ?? 0;
      const possible = views?.reduce((sum, criterion) => sum + criterion.points, 0) ?? 0;
      const earned = views?.reduce((sum, criterion) => sum + (criterion.decision === 1 ? criterion.points : 0), 0) ?? 0;
      results.set(item.id, {
        item, outcome: null,
        rubric: views ? { criteria: views.length, decided, points: earned, possible } : null
      });
      frqs.push({
        item, part: part.label, module: id, criteria: views, possible, earned, decided,
        complete: !!views && decided === views.length, worked: answerOf(item.id)?.rationale ?? null, response
      });
    }
  }
  for (const [id, judged] of Object.entries(data.decisions)) {
    const criteria = known.get(id);
    if (!criteria || Object.keys(judged).some(criterion => !criteria.has(criterion)))
      throw new RangeError(`A judgment names a criterion that item ${id} does not have`);
  }
  return { input: { subject, path, results }, frqs };
}

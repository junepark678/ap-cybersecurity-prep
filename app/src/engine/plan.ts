import { gradeEntry } from '../contracts/numeric-entry';
import { legacyNumericMatch } from './legacy-numeric';
import type { VersionedAnswers, VersionedManifest, VersionedQuestions, VersionedRouteKeys } from '../content/types';
import type { SectionId } from './types';
import { fields } from './validation';

type Plan = VersionedManifest['plan'];
export type Module = Plan['modules'][number];
export type Slot<M extends string = string> = { type: 'module'; module: M } |
  Extract<Plan['slots'][number], { type: 'break' | 'route' }>;
export type Route = Extract<Slot, { type: 'route' }>;
export type RouteDecision = { branch: 'lower' | 'upper'; rule: Route['rule']; counts?: { correct: number; scorable: number } };

export type Part<M extends string = string> = { kind: 'module'; module: M } |
  { kind: 'break'; minutes: number } | { kind: 'routePending'; route: Route } | { kind: 'finished' };

export function sameRule(rule: unknown, expected: Route['rule']): boolean {
  if (!rule || typeof rule !== 'object') return false;
  const { kind, v, threshold } = rule as Partial<Route['rule']>;
  return kind === expected.kind && v === expected.v && threshold === expected.threshold;
}

export function isRouteScorable(item: Module['items'][number]): boolean {
  return (item.kind === 'choice' || item.kind === 'numeric') && !item.pretest;
}

export function validRouteDecision(
  profile: Plan['profile'], route: Route, source: Module, value: unknown,
  responseFor?: (id: string) => unknown
): value is RouteDecision {
  const sat = profile === 'sat/1';
  if (!(sat ? fields(value, 'branch', 'rule', 'counts') : fields(value, 'branch', 'rule'))) return false;
  const { branch, rule, counts } = value as RouteDecision;
  if ((branch !== 'lower' && branch !== 'upper') ||
      !fields(rule, 'kind', 'v', 'threshold') || !sameRule(rule, route.rule)) return false;
  if (!sat) return true;

  const scored = source.items.filter(isRouteScorable);
  if (!counts || !fields(counts, 'correct', 'scorable') || counts.scorable !== scored.length ||
      !Number.isInteger(counts.correct) || counts.correct < 0 || counts.correct > counts.scorable ||
      (branch === 'upper') !== (counts.correct >= route.rule.threshold)) return false;
  if (!responseFor) return true;
  const answered = scored.filter(({ id }) => {
    const response = responseFor(id);
    return typeof response === 'string' && !!response.trim();
  }).length;
  return counts.correct <= answered;
}

/**
 * The numeric grading an attempt was created under, saved with it as `PlanState.numericGrader` and fixed for its life
 * (ADR 0003: a branch decision is durable). 2 is the shared response grader (#372), which every new attempt uses. 1 is
 * routing v1's comparison (`legacyNumericMatch`), for an attempt saved before #372, which carries no version at all.
 */
export type NumericGrader = 1 | 2;
export const NUMERIC_GRADER: NumericGrader = 2;
export const LEGACY_NUMERIC_GRADER: NumericGrader = 1;

/**
 * Whether a response earns its key, for routing and for results alike, under the attempt's numeric grader. A choice is
 * its letter exactly. A numeric response is graded as typed by the shared response grader (#372), or, in an attempt
 * created before it, by routing v1's comparison, so that its saved route and its results still agree.
 */
export function routeKeyMatches(kind: string, key: string | string[], response: string | undefined, grader: NumericGrader): boolean {
  if (kind === 'choice') return typeof key === 'string' && response === key;
  if (grader === LEGACY_NUMERIC_GRADER) return legacyNumericMatch(key, response);
  return gradeEntry(response, key) === 'correct';
}

export function partAt(slots: readonly Slot[], index: number, decision?: unknown): Part {
  const slot = slots[index];
  if (!slot && index === slots.length) return { kind: 'finished' };
  switch (slot?.type) {
    case 'module': return { kind: 'module', module: slot.module };
    case 'break': return { kind: 'break', minutes: slot.minutes };
    case 'route': {
      const value = decision as Partial<RouteDecision> | null | undefined;
      if ((value?.branch === 'lower' || value?.branch === 'upper') && sameRule(value.rule, slot.rule))
        return { kind: 'module', module: slot[value.branch] };
      return { kind: 'routePending', route: slot };
    }
    default: throw new RangeError('Invalid exam slot');
  }
}

function legacySlots(minutes: number): Slot<SectionId>[] {
  return [
    { type: 'module', module: 'I' },
    { type: 'break', minutes, skippable: true },
    { type: 'module', module: 'II' }
  ];
}

export function legacyPart(minutes: number, after?: SectionId | 'break') {
  const slots = legacySlots(minutes);
  const previous = slots.findIndex(slot => slot.type === 'module' ? slot.module === after : slot.type === after);
  // The fixed legacy lens contains only I, a break and II.
  return partAt(slots, previous + 1) as Exclude<Part<SectionId>, { kind: 'routePending' }>;
}

export function canFinishEarly(options: { timing: string; allowEarlyEnd: boolean }) {
  return options.timing === 'untimed' || options.allowEarlyEnd;
}

export interface VisibleItem {
  id: string;
  module: string;
  kind: Module['items'][number]['kind'];
  writable: boolean;
}

/** Policy for the part supplying the current clock, including when an older prompt is open. */
export function modulePolicy(
  module: Module, modules: ReadonlyMap<string, Module>,
  options: { timing: 'standard' | 'extended' | 'untimed'; allowEarlyEnd: boolean },
  position: { kind: 'item'; id: string } | { kind: 'review' } | null
) {
  const own = module.items.map(({ id, kind }) => ({ id, kind, module: module.id, writable: true }));
  const included = module.includes.flatMap(mid =>
    (modules.get(mid)?.items ?? []).map(({ id, kind }) => ({ id, kind, module: mid, writable: false })));
  const items: VisibleItem[] = [...own, ...included];
  // "All" lists every visible prompt. Earlier modules still require explicit inclusion.
  const review = module.review === 'none' ? null : module.review === 'all' ? items : own;
  const index = position?.kind === 'item' ? items.findIndex(item => item.id === position.id) : -1;
  const current = position?.kind === 'item' ? items[index] : undefined;
  const next = current ? items[index + 1] : undefined;
  const nextReview = !!current && !next && !!review;
  const previous = position?.kind === 'review' ? review?.[review.length - 1] : items[index - 1];
  return {
    items, review, current, next, nextReview, previous,
    jumps: position?.kind === 'review' ? review ?? [] : current ? items : [],
    directions: module.directions, tools: module.tools,
    minutes: options.timing === 'untimed' ? null :
      options.timing === 'extended' ? Math.ceil(module.minutes * 1.5) : module.minutes,
    finish: canFinishEarly(options) && (position?.kind === 'review' || (!!current && !review && !next))
  };
}

export interface OpenVersionedExam {
  manifest: VersionedManifest;
  questions(module: string): Promise<VersionedQuestions>;
  answers(module: string): Promise<VersionedAnswers>;
  routeKeys(source: string): Promise<VersionedRouteKeys>;
}

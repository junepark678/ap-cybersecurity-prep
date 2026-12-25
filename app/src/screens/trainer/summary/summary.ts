import { foldLearner } from '../../../trainer/model';
import type { Band, Line, TrainerIndex } from '../../../trainer/types';
import type { Answered, History } from '../skills/history';

/** What a set did to a skill. `up` is null when the skill was New before it, so there is no strength to compare. */
export interface Move { skill: string; band: Band; changed: boolean; up: boolean | null }
export interface SetSummary {
  /** One answer to each question, in the order asked. */
  answers: Answered[];
  moves: Move[];
  /** A skill of the set is New after it. */
  stillNew: boolean;
}

/** Below this a strength has not moved, whatever the last digits say. */
const LEAST = 1e-9;

/**
 * What a set changed: the learner as of its last answer, with and without its answers. What came later, and what other
 * devices add, is on both sides or on neither.
 */
export function summarise(lines: readonly Line[], index: TrainerIndex, { answers: all }: History, set: string): SetSummary {
  const answers = all.filter(({ answer, repeated }) => answer?.set === set && !repeated).sort((a, b) => a.answer!.n - b.answer!.n);
  if (!answers.length) return { answers, moves: [], stillNew: false };
  const own = new Set(all.filter(({ answer }) => answer?.set === set).map(({ id }) => id));
  // Only an answer to a withdrawn question counts for nothing.
  const gave = new Set(answers.filter(({ voided }) => !voided).map(({ skill, ok }) => `${skill} ${ok}`));
  const until = lines.filter(({ t }) => t <= Math.max(...answers.map(answer => answer.t)));
  const after = foldLearner(until, index).skills;
  const before = foldLearner(until.filter(({ id }) => !own.has(id)), index).skills;

  const moves: Move[] = [];
  let stillNew = false;
  for (const skill of new Set(answers.map(answer => answer.skill))) {
    const now = after.get(skill), was = before.get(skill);
    if (!now || !was) continue;
    if (now.band === 'new') { stillNew = true; continue; }
    const by = now.strength - was.strength;
    if (was.band !== 'new' && Math.abs(by) < LEAST) continue;
    // The group's rate moves a strength too, and may take it the other way from all the learner did in the set.
    if (now.band === was.band && !gave.has(`${skill} ${by > 0}`)) continue;
    moves.push({ skill, band: now.band, changed: now.band !== was.band, up: was.band === 'new' ? null : by > 0 });
  }
  // A new word says more than a shift under the old one.
  return { answers, moves: moves.sort((a, b) => Number(b.changed) - Number(a.changed)), stillNew };
}

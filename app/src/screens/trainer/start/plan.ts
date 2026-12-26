import { placementLength } from '../welcome/placement';
import type { LearnerState, Line, OpenSet, PoolEntry, Program, Skill, SkillState, TrainerIndex } from '../../../trainer/types';
import { programsWithQuestions } from '../../../trainer/picker';
import { namesProgram } from '../../../trainer/prefs';
import { fill, programNames } from '../../../text/trainer';
import { goalsText } from '../../../text/trainer-goals';
import { startText } from '../../../text/trainer-start';
import { EVERYTHING, type Choice } from './choice';

/*
 * `overdue` and `outlook` repeat how the picker groups the skills. The picker (#530) owns that rule: once it exports the
 * grouping, this file takes it from there and keeps only the words.
 */

/** What a quick set can draw on now. Each skill is in one group only, by the first of these that fits (ADR 0010 section 3.9). */
export interface Outlook {
  /** Most overdue for its interval first. */
  due: Skill[];
  /** Three answers or more and not solid, lowest strength first. */
  weak: Skill[];
  /** Fewer than three answers. */
  fresh: Skill[];
  /** Solid. */
  stretch: Skill[];
  /** No skill of the programs in use has a counted answer. */
  untouched: boolean;
  /** When the next skill that is not due yet becomes due. */
  nextDue: number | null;
}

export const SET_MINUTES = [2, 5, 10, 20] as const;
const DAY = 86_400_000;
/** The ladder of section 3.8, in days. */
const LADDER = [0, 1, 3, 7, 14, 30, 60] as const;

/** How many intervals overdue the skill is, or null while it is not due. One stamped far in the future is due, but last. */
function overdue({ dueAt, step }: SkillState, now: number): number | null {
  if (dueAt === null) return null;
  const interval = LADDER[step] * DAY;
  if (dueAt - interval > now + DAY) return -1;
  return dueAt <= now ? (now - dueAt) / Math.max(interval, DAY) : null;
}

/** `choice` leaves out every other skill, as a set of it does. */
export function outlook(state: LearnerState, index: TrainerIndex, now: number, choice: Choice = EVERYTHING): Outlook {
  const voided = new Map(index.voids.map(({ id, revs }) => [id, revs]));
  const usable = (id: string, rev: number) => {
    const revs = voided.get(id);
    return !state.flagged.has(id) && !(revs === 'all' || revs?.includes(rev));
  };
  const pickable = ({ id, rev, n }: PoolEntry): boolean => n === undefined ? usable(id, rev)
    : Array.from({ length: n }, (_, k) => `${id}-${String(k + 1).padStart(3, '0')}`).some(variant => usable(variant, rev));

  const due: [Skill, number][] = [], weak: [Skill, number][] = [], fresh: Skill[] = [], stretch: Skill[] = [];
  let untouched = true;
  let nextDue: number | null = null;
  for (const skill of index.skills) {
    const known = state.skills.get(skill.id);
    if (choice.skills.length ? !choice.skills.includes(skill.id) : choice.program && skill.program !== choice.program) continue;
    if (!known || !state.prefs.programs[skill.program as Program].on || !(index.pools[skill.id] ?? []).some(pickable)) continue;
    if (known.n) untouched = false;
    const late = overdue(known, now);
    if (late === null && known.dueAt !== null) nextDue = Math.min(known.dueAt, nextDue ?? Infinity);
    if (late !== null) due.push([skill, -late]);
    else if (known.n < 3) fresh.push(skill);
    else if (known.band === 'solid') stretch.push(skill);
    else weak.push([skill, known.strength]);
  }
  const ranked = (rows: [Skill, number][]) => rows.sort((a, b) => a[1] - b[1]).map(([skill]) => skill);
  return { due: ranked(due), weak: ranked(weak), fresh, stretch, untouched, nextDue };
}

/** The two lines of a set button, and the whole of it as one name for assistive technology. */
export interface ActionWords { action: string; holds: string; name: string }

/**
 * What the Start button says. Null when no question could be asked. The counts are the skills that wait, which can be
 * more than a set of this length holds.
 */
export function startWords({ due, weak, fresh, stretch }: Outlook, minutes: number): ActionWords | null {
  const counts = [due.length ? fill(startText.due, { count: due.length }) : '', weak.length ? fill(startText.weak, { count: weak.length }) : '']
    .filter(Boolean).join(', ');
  const holds = counts || (fresh.length ? startText.fresh : stretch.length ? startText.stretch : null);
  if (holds === null) return null;
  const action = fill(startText.start, { minutes });
  return { action, holds, name: `${action}: ${holds}` };
}

export function resumeWords({ done, plan }: OpenSet, index: TrainerIndex): ActionWords {
  if (plan.mode === 'placement' && plan.program) {
    const holds = fill(goalsText.placementProgress, { count: done.length, of: placementLength(index, plan.program) });
    return { action: goalsText.placementResume, holds, name: `${goalsText.placementResume}, ${holds}` };
  }
  const holds = done.length ? fill(startText.done, { count: done.length }) : startText.noneDone;
  return { action: startText.resume, holds, name: `${startText.resume}, ${holds}` };
}

/** The program that releases came to hold after the other three. */
export const ADDED_PROGRAM: Program = 'bc';

/**
 * Whether a learner who has begun is to be told that the added program is in their sets. A program is on until a record
 * of the goals says otherwise (ADR 0010 section 3.6), so one who began without it has it on unasked. A record that
 * names it, or an answered question of it, ends this.
 */
export const addedUnasked = ({ seen }: LearnerState, index: TrainerIndex, lines: readonly Line[]): boolean =>
  programsWithQuestions(index).includes(ADDED_PROGRAM) && !namesProgram(lines, ADDED_PROGRAM)
  && ![...seen.keys()].some(item => item.startsWith(`${ADDED_PROGRAM}-`));

/** What is said in place of the Start button's words when there is nothing to ask. */
export const emptyWords = ({ prefs }: LearnerState, index: TrainerIndex): string =>
  programsWithQuestions(index).some(id => prefs.programs[id].on) ? startText.nothingToAsk : startText.noProgram;

/**
 * What is said when nothing is due, or nothing has been answered. Null when skills are due: the list says it. With the
 * `choice` that `outlook` was asked for it says of what, since other skills may be due.
 */
export function leadWords({ due, weak, untouched, nextDue }: Outlook, now: number, { program, skills }: Choice = EVERYTHING): string | null {
  if (due.length) return null;
  if (untouched) return program ? fill(startText.firstSetIn, { program: programNames[program] }) : skills.length ? startText.firstSetChosen : startText.firstSet;
  const of = program ? programNames[program] : skills.length ? startText.chosenSkills : null;
  const opening = of ? fill(weak.length ? startText.nothingDueIn : startText.nothingDueOrWeakIn, { of }) : weak.length ? startText.nothingDue : startText.nothingDueOrWeak;
  return nextDue === null ? opening : `${opening} ${nextReview(nextDue, now)}`;
}

function nextReview(dueAt: number, now: number): string {
  const midnight = (t: number) => new Date(t).setHours(0, 0, 0, 0);
  const days = Math.round((midnight(dueAt) - midnight(now)) / DAY);
  return days < 1 ? startText.nextLater : days === 1 ? startText.nextTomorrow : fill(startText.nextDays, { days });
}

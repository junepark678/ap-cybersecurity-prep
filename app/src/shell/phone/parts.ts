// What each native page shows, made from the learner's state (#706). One function a part of `contract.ts`, each over
// the model that the desktop's pages read too: nothing about strengths, due dates or numbers is decided here. `host.tsx`
// calls them and sends what changed. What Settings is told is in `settings.tsx`.
import { programNames, programShortNames } from '../../text/trainer';
import { unitNames } from '../../text/trainer-choose';
import {
  choosable, chosenSkills, hasQuestions, midnight, outlook, readHistory, shiftDay,
  type Choice,
} from '../../screens/trainer';
import { FOCUS_MINUTES } from '../../trainer/focus';
import { dueReason } from '../../trainer/model';
import { programsWithQuestions } from '../../trainer/picker';
import { dueDates } from './outside';
import type { AnswerEvent, LearnerState, Line, Pick, Program, TrainerIndex } from '../../trainer/types';
import type {
  Length, PracticePart, ProgramRef, QuestionPart, SkillPart, SkillRef, SkillsPart
} from './contract';

/** The learner as the parts read them: the questions, the log's lines folded, and the time. */
export interface Learner { index: TrainerIndex; state: LearnerState; lines: readonly Line[]; now: number }

export const programRef = (id: Program): ProgramRef => ({ id, title: programNames[id] });
/** The order of the programs on the phone, wherever they stand in a row: every part is made with it. */
const ORDER: readonly Program[] = ['sat-rw', 'sat-math', 'bc', 'cy'];
/** The programs of this copy of the app that have questions, in the phone's order. */
export function programsHere(index: TrainerIndex): Program[] {
  const here = programsWithQuestions(index);
  return [...ORDER.filter(id => here.includes(id)), ...here.filter(id => !ORDER.includes(id))];
}
/** The programs that have questions and are switched on. */
export const programsInUse = ({ index, state }: Learner): Program[] => programsHere(index).filter(id => state.prefs.programs[id].on);

export function skillRef({ index, state }: Learner, id: string): SkillRef {
  return { id, title: index.skills.find(skill => skill.id === id)?.title ?? id, band: state.skills.get(id)?.band ?? 'new' };
}

export const WEEK_DAYS = 7;
/** The Monday of the week of `t`, at midnight. */
export const monday = (t: number): number => shiftDay(midnight(t), -((new Date(t).getDay() + 6) % WEEK_DAYS));

/** The answers of every device, each with its time and whether it was right. */
function answersOf(lines: readonly Line[], from: number): { t: number; ok: boolean }[] {
  return lines.flatMap(({ type, t, raw }) => type === 'answer' && t >= from ? [{ t, ok: (JSON.parse(raw) as AnswerEvent).ok }] : []);
}

/** `next`: the skill of what Start begins with, the question that waits or the first of a set. */
export function practicePart(learner: Learner, { next, open, length, choice }: { next: string | null; open: boolean; length: Length; choice: Choice }): PracticePart {
  const { index, state, lines, now } = learner;
  const from = monday(now), today = midnight(now), week = answersOf(lines, from);
  const days = Array.from({ length: WEEK_DAYS }, (_, day) => shiftDay(from, day));
  const of = next && index.skills.find(({ id }) => id === next);
  const todays = week.filter(({ t }) => midnight(t) === today);
  return {
    next: next && of ? { ...skillRef(learner, next), program: programRef(of.program) } : null,
    open, length,
    choice: choice.skills.length ? { program: null, skills: choice.skills.length } : choice.program ? { program: programRef(choice.program), skills: 0 } : null,
    today: { answers: todays.length, right: todays.filter(({ ok }) => ok).length },
    week: days.map(day => week.some(({ t }) => midnight(t) === day)),
    weekday: days.indexOf(today),
    programs: programsInUse(learner).map(id => ({ ...programRef(id), short: programShortNames[id], due: outlook(state, index, now, { program: id, skills: [] }).due.length })),
    dates: dueDates(learner),
  };
}

export function questionPart(learner: Learner, { pick, canPass, canFlag, unsaved, own = false, count = null, trap = null, clock = null, strikeout = null, layers = 0 }: {
  pick: Pick; canPass: boolean; canFlag: boolean; unsaved: boolean; own?: boolean; count?: QuestionPart['count']; trap?: string | null; clock?: QuestionPart['clock'];
  strikeout?: boolean | null; layers?: number;
}): QuestionPart {
  const { index, state } = learner;
  return {
    skill: skillRef(learner, pick.skill), canPass, canFlag, flagged: state.flagged.has(pick.item),
    sheet: index.sheets.some(sheet => sheet.skill === pick.skill), unsaved, own, count, trap, clock, strikeout, layers,
  };
}

/** "Unit 6: Integration and accumulation", where the bank has only the number. */
const unitTitle = ({ group, group_title: title }: { group: string; group_title: string }): string => unitNames[group] ? `${title}: ${unitNames[group]}` : title;
const isDue = ({ state, now }: Learner, id: string): boolean => { const known = state.skills.get(id); return !!known && !!dueReason(known, now); };

export function skillsPart(learner: Learner, choice: Choice): SkillsPart {
  const { index, state } = learner, used = programsInUse(learner), stars = new Set(state.prefs.stars);
  const units = new Map<string, SkillsPart['units'][number]>();
  for (const skill of index.skills) {
    const { id, group, program } = skill;
    if (!used.includes(program)) continue;
    const unit = units.get(group) ?? { id: group, title: unitTitle(skill), program, skills: [] };
    units.set(group, unit);
    unit.skills.push({ ...skillRef(learner, id), due: isDue(learner, id), star: stars.has(id), askable: hasQuestions(index, state, id) });
  }
  // Everything is no list: a skill that is added later is then part of it.
  const chosen = choice.program || choice.skills.length ? [...chosenSkills(choice, choosable(state, index))] : [];
  // The units of a program stay in the order of its curriculum.
  return { programs: used.map(programRef), units: used.flatMap(id => [...units.values()].filter(({ program }) => program === id)), chosen };
}

const LAST = 10;

/** Null for a skill that this copy of the app does not know. */
export function skillPart(learner: Learner, id: string, open = false): SkillPart | null {
  const { index, state, lines } = learner, skill = index.skills.find(known => known.id === id), known = state.skills.get(id);
  if (!skill || !known) return null;
  const counted = readHistory(lines, index, id).answers.filter(answer => answer.skill === id && answer.counts);
  return {
    ...skillRef(learner, id), program: programRef(skill.program), answers: known.n, right: known.n - known.misses,
    last: counted.slice(-LAST).map(({ ok }) => ok), dueAt: known.dueAt,
    sheet: index.sheets.some(sheet => sheet.skill === id), askable: hasQuestions(index, state, id),
    unit: unitTitle(skill), due: isDue(learner, id), star: state.prefs.stars.includes(id),
    // As the desktop proposes a skill for a session: one with a sheet and questions.
    focus: index.sheets.some(sheet => sheet.skill === id) && index.pools[id]?.length ? [...FOCUS_MINUTES] : [], open,
  };
}

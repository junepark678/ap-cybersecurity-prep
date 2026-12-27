// What is practised: everything that is on, one program, or the skills chosen on the grid (#675). It is remembered from
// the log, so it reaches the other devices, and needs no record of its own.
import { chooseText } from '../../../text/trainer-choose';
import { fill, programNames } from '../../../text/trainer';
import type { LearnerState, Line, Program, SetPlan, Skill, TrainerEvent, TrainerIndex } from '../../../trainer/types';
import { hasQuestions, titleOf } from '../skills/model';

/**
 * Neither a program nor skills: every program that is on. A program without skills: that program. Skills: exactly
 * those, and `program` is null.
 */
export interface Choice { program: Program | null; skills: string[] }
export const EVERYTHING: Choice = { program: null, skills: [] };

/** One short text that this device keeps over a restart and shares with no other. */
export interface Note { read(): string | null; write(text: string): void }

const NOTE = 'apcy:trainer-choice';
/** The note in this device's own storage. Where nothing can be kept, it holds for as long as the app is open. */
export function choiceNote(storage: () => Pick<Storage, 'getItem' | 'setItem'> = () => localStorage): Note {
  let held: string | null = null;
  return {
    read() { try { return held ?? storage().getItem(NOTE); } catch { return held; } },
    write(text) {
      held = text;
      try { storage().setItem(NOTE, text); } catch { /* see above */ }
    }
  };
}

interface Dated { choice: Choice; t: number }

/**
 * What the latest `quick` set practised, on whichever device. Start and Next up begin sets of that mode and nothing else
 * does: a skill's page and a sheet write `skill`, a focus session `focus` and a placement `placement`.
 */
function begun(lines: readonly Line[]): Dated | null {
  for (let at = lines.length - 1; at >= 0; at -= 1) {
    const { type, v, t, raw } = lines[at];
    if (type !== 'set_start' || v !== 1) continue;
    const { mode, program, skills } = JSON.parse(raw) as Extract<TrainerEvent, { type: 'set_start' }>;
    if (mode === 'quick') return { choice: skills.length ? { program: null, skills } : { program, skills }, t };
  }
  return null;
}

const PROGRAMS = Object.keys(programNames) as Program[];

/** What was chosen on this device, with or without a set begun since. */
function noted(note: Note): Dated | null {
  try {
    const { program, skills, t } = JSON.parse(note.read() ?? 'null') as Partial<Choice & Dated>;
    if ((program === null || PROGRAMS.includes(program!)) && Array.isArray(skills) && skills.every(id => typeof id === 'string') && Number.isFinite(t))
      return { choice: { program: skills.length ? null : program!, skills }, t: t! };
  } catch { /* Nothing was kept, or not as this version keeps it. */ }
  return null;
}

/** When something was last chosen on this device. Null: never, or not as this version keeps it. */
export const chosenAt = (note: Note): number | null => noted(note)?.t ?? null;

/** The skills that can be chosen, in the order of the curriculum: of a program that is on, and with a question to ask. */
export const choosable = (state: LearnerState, index: TrainerIndex): Skill[] =>
  index.skills.filter(({ id, program }) => state.prefs.programs[program].on && hasQuestions(index, state, id));

/**
 * What is practised now: the later of what was chosen here and what a set was last begun with. What has been switched
 * off since, or has no question left, is not part of it, and with nothing left it is everything that is on.
 */
export function currentChoice(lines: readonly Line[], note: Note, state: LearnerState, index: TrainerIndex): Choice {
  const { program, skills } = latest(lines, note);
  const open = choosable(state, index);
  if (program) return open.some(skill => skill.program === program) ? { program, skills: [] } : EVERYTHING;
  return { program: null, skills: open.filter(({ id }) => skills.includes(id)).map(({ id }) => id) };
}

/** What was chosen last, as it was chosen: also what is switched off now. */
function latest(lines: readonly Line[], note: Note): Choice {
  const last = begun(lines), here = noted(note);
  return (here && (!last || here.t >= last.t) ? here : last)?.choice ?? EVERYTHING;
}

/**
 * Says once more what is practised, as of `now`: a set that was left open before, and that practises nothing that is
 * chosen, gives way to it as it does to a new choice.
 */
export function chooseAgain(note: Note, lines: readonly Line[], now: number): void {
  keepChoice(note, lines, now, latest(lines, note));
}

/** Keeps a choice before any set has begun with it. It holds until a later set, here or elsewhere, was begun with another. */
export function keepChoice(note: Note, lines: readonly Line[], now: number, { program, skills }: Choice): void {
  // Not before the latest set even where that came from a device whose clock is ahead.
  note.write(JSON.stringify({ program, skills, t: Math.max(now, begun(lines)?.t ?? 0) }));
}

/** The set that practises a choice. Its mode is what tells the log that this was chosen, so nothing else may begin with it. */
export const choicePlan = ({ program, skills }: Choice, minutes: number): Omit<SetPlan, 'set'> => ({ mode: 'quick', minutes, program, skills });

/** The skills that a choice names one by one or by their program. None for everything. */
export const chosenSkills = ({ program, skills }: Choice, open: readonly Skill[]): Set<string> =>
  new Set(open.filter(skill => program ? skill.program === program : skills.includes(skill.id)).map(({ id }) => id));

/** The choice of these skills. All of them, or all of one program, is that and not a list, so that a skill that is added later is in it. */
export function choiceOf(ids: ReadonlySet<string>, open: readonly Skill[]): Choice {
  const picked = open.filter(({ id }) => ids.has(id));
  if (!picked.length || picked.length === open.length) return EVERYTHING;
  const [{ program }] = picked;
  return picked.every(skill => skill.program === program) && picked.length === open.filter(skill => skill.program === program).length
    ? { program, skills: [] } : { program: null, skills: picked.map(({ id }) => id) };
}

/** "All skills", "Reading and Writing", "Boundaries" or "3 skills". */
export function choiceWords({ program, skills }: Choice, index: TrainerIndex): string {
  if (program) return programNames[program];
  if (!skills.length) return chooseText.all;
  return skills.length === 1 ? titleOf(index, skills[0]) : fill(chooseText.many, { count: skills.length });
}

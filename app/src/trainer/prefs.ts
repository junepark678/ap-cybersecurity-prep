// The learner's goals (ADR 0010 section 3.6, C34): which programs are on, their exam dates, the length of a set and the
// starred skills. A `prefs` record holds what one action changed, and the goals are all of them applied in `(t, id)` order.
import type { PrefsEvent, Program } from '../content/generated/trainer-event';
import type { Line, NewEvent, Prefs } from './types';

/** What a `prefs` record says, without its envelope. */
export type PrefsChange = Pick<PrefsEvent, 'programs' | 'minutes' | 'stars'>;
export type NewPrefs = Extract<NewEvent, { type: 'prefs' }>;

const PROGRAMS: readonly Program[] = ['cy', 'bc', 'sat-rw', 'sat-math'];

/** The goals of a learner who has set none. */
export function defaultPrefs(): Prefs {
  const on = () => ({ on: true, exam: null });
  return { programs: { cy: on(), bc: on(), 'sat-rw': on(), 'sat-math': on() }, minutes: 5, stars: [] };
}

/** The goals after a change: each field it names replaces that field, and nothing else moves. */
export function applyPrefs(prefs: Prefs, { programs = {}, minutes = prefs.minutes, stars = {} }: PrefsChange): Prefs {
  const of = (program: Program) => ({ ...prefs.programs[program], ...programs[program] });
  const starred = new Set(prefs.stars);
  for (const [skill, on] of Object.entries(stars)) if (on) starred.add(skill); else starred.delete(skill);
  return { programs: { cy: of('cy'), bc: of('bc'), 'sat-rw': of('sat-rw'), 'sat-math': of('sat-math') }, minutes, stars: [...starred] };
}

const isPrefs = ({ type, v }: Line): boolean => type === 'prefs' && v === 1;
/** The goals as `EventLog.lines()` gives them, which needs no question index. */
export const latestPrefs = (lines: readonly Line[]): Prefs =>
  lines.filter(isPrefs).reduce((prefs, { raw }) => applyPrefs(prefs, JSON.parse(raw) as PrefsEvent), defaultPrefs());
/** Whether the learner has set goals, here or on a device whose records have arrived. */
export const hasPrefs = (lines: readonly Line[]): boolean => lines.some(isPrefs);
/** Whether any record of the goals says something of `program`: on or off, or its exam date. */
export const namesProgram = (lines: readonly Line[], program: Program): boolean =>
  lines.filter(isPrefs).some(({ raw }) => (JSON.parse(raw) as PrefsEvent).programs?.[program] !== undefined);

/** The record that leads from one state of the goals to another, or null when nothing changed. */
export function prefsChange(before: Prefs, after: Prefs): NewPrefs | null {
  const programs: NonNullable<PrefsChange['programs']> = {};
  for (const program of PROGRAMS) {
    const was = before.programs[program], is = after.programs[program];
    if (was.on !== is.on) programs[program] = { on: is.on };
    if (was.exam !== is.exam) programs[program] = { ...programs[program], exam: is.exam };
  }
  const had = new Set(before.stars), has = new Set(after.stars);
  const stars = Object.fromEntries([...new Set([...had, ...has])].filter(skill => had.has(skill) !== has.has(skill)).map(skill => [skill, has.has(skill)]));
  const change: NewPrefs = {
    type: 'prefs',
    ...(Object.keys(programs).length ? { programs } : {}),
    ...(before.minutes !== after.minutes ? { minutes: after.minutes } : {}),
    ...(Object.keys(stars).length ? { stars } : {})
  };
  return Object.keys(change).length > 1 ? change : null;
}

/** What is left of a change once the fields that `named` names are taken out. */
export function withoutPrefs({ programs = {}, minutes, stars = {} }: PrefsChange, named: PrefsChange): NewPrefs {
  const left: NonNullable<PrefsChange['programs']> = {};
  for (const program of PROGRAMS) {
    const { on, exam } = programs[program] ?? {}, { on: laterOn, exam: laterExam } = named.programs?.[program] ?? {};
    if (on !== undefined && laterOn === undefined) left[program] = { on };
    if (exam !== undefined && laterExam === undefined) left[program] = { ...left[program], exam };
  }
  const starred = Object.fromEntries(Object.entries(stars).filter(([skill]) => named.stars?.[skill] === undefined));
  return {
    type: 'prefs',
    ...(Object.keys(left).length ? { programs: left } : {}),
    ...(minutes !== undefined && named.minutes === undefined ? { minutes } : {}),
    ...(Object.keys(starred).length ? { stars: starred } : {})
  };
}

/** One change that does what `first` and then `second` would. */
export function joinPrefs(first: PrefsChange, second: PrefsChange): NewPrefs {
  const programs: NonNullable<PrefsChange['programs']> = {};
  for (const program of PROGRAMS)
    if (first.programs?.[program] || second.programs?.[program]) programs[program] = { ...first.programs?.[program], ...second.programs?.[program] };
  const minutes = second.minutes ?? first.minutes;
  return {
    type: 'prefs',
    ...(first.programs || second.programs ? { programs } : {}),
    ...(minutes === undefined ? {} : { minutes }),
    ...(first.stars || second.stars ? { stars: { ...first.stars, ...second.stars } } : {})
  };
}

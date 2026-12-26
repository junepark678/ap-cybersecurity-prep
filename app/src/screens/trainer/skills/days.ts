// Days as the learner's own clock and calendar have them. A day is told by its midnight, so one of 23 or 25 hours is one day.
import { fill } from '../../../text/trainer';
import { skillsText } from '../../../text/trainer-skills';

const DAY = 86_400_000;
const WEEKDAYS = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];

export const midnight = (t: number): number => new Date(t).setHours(0, 0, 0, 0);
/** The midnight `days` calendar days after the one of `t`. */
export function shiftDay(t: number, days: number): number {
  const date = new Date(midnight(t));
  return date.setDate(date.getDate() + days);
}
/** Calendar days from `from` to `to`: 1 is tomorrow. */
export const daysBetween = (from: number, to: number): number => Math.round((midnight(to) - midnight(from)) / DAY);

/** The day as a file name has it: 2026-12-25. */
export function isoDay(t: number): string {
  const date = new Date(t);
  return [date.getFullYear(), date.getMonth() + 1, date.getDate()].map(part => String(part).padStart(2, '0')).join('-');
}

/** The name of a past day. */
export function dayName(t: number, now: number): string {
  const ago = daysBetween(t, now);
  if (ago === 0) return skillsText.today;
  if (ago === 1) return skillsText.yesterday;
  // Named here: engines differ in the comma they set, and making a formatter is slow (messages.ts).
  const date = new Date(t), day = `${date.getDate()} ${MONTHS[date.getMonth()]}`;
  return Math.abs(ago) < 300 ? `${WEEKDAYS[date.getDay()]} ${day}` : `${day} ${date.getFullYear()}`;
}

export const countDays = (count: number): string => count === 1 ? skillsText.oneDay : fill(skillsText.days, { count });

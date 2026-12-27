import { skillsText } from '../../../text/trainer-skills';
import { fill } from '../../../text/trainer';
import { dayName, midnight, shiftDay } from '../skills/days';
import type { History } from '../skills/history';

export const WEEKS = 4;

export interface ActivityDay { day: number; name: string; questions: number; minutes: number }
export interface ActivityWeek { start: number; name: string; days: ActivityDay[] }

/**
 * The days of this week and the ones before it, latest first, as the learner's own calendar has them. Weeks begin on
 * Monday. The minutes are those spent on questions and sheets.
 */
export function activityWeeks({ answers, sheets }: History, now: number, weeks = WEEKS): ActivityWeek[] {
  const days = new Map<number, { questions: number; ms: number }>();
  const add = (t: number, questions: number, ms: number) => {
    const day = midnight(t), sum = days.get(day) ?? { questions: 0, ms: 0 };
    days.set(day, { questions: sum.questions + questions, ms: sum.ms + ms });
  };
  for (const { t, answer, repeated } of answers) if (answer && !repeated) add(t, 1, answer.ms);
  for (const { t, ms } of sheets) add(t, 0, ms);

  const today = midnight(now);
  const monday = shiftDay(today, -((new Date(today).getDay() + 6) % 7));
  return Array.from({ length: weeks }, (_, ago) => {
    const start = shiftDay(monday, -7 * ago);
    const week: ActivityDay[] = [];
    for (let at = 6; at >= 0; at -= 1) {
      const day = shiftDay(start, at);
      if (day > today) continue;
      const { questions, ms } = days.get(day) ?? { questions: 0, ms: 0 };
      week.push({ day, name: dayName(day, now), questions, minutes: ms ? Math.max(1, Math.round(ms / 60_000)) : 0 });
    }
    return { start, days: week, name: ago === 0 ? skillsText.thisWeek : ago === 1 ? skillsText.lastWeek : fill(skillsText.weekOf, { day: dayName(start, now) }) };
  });
}

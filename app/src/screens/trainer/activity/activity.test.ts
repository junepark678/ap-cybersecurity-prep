import { afterEach, describe, expect, it } from 'vitest';
import type { AnswerEvent } from '../../../trainer/types';
import type { Answered } from '../skills/history';
import { dayName, daysBetween, midnight, shiftDay } from '../skills/days';
import { activityWeeks } from './activity';

const home = process.env.TZ;
afterEach(() => { if (home === undefined) delete process.env.TZ; else process.env.TZ = home; });

const at = (iso: string) => Date.parse(iso);
const answer = (iso: string, ms = 60_000, more: Partial<Answered> = {}) => ({ id: iso, t: at(iso), skill: 's', d: 'm', ok: true, answer: { ms } as AnswerEvent, voided: false, repeated: false, counts: true, first: true, ...more }) as Answered;
const weeks = (answers: Answered[], now: string, sheets: { t: number; ms: number }[] = []) => activityWeeks({ answers, sheets, sets: new Map(), before: new Map(), older: new Set() }, at(now));

describe('the days', () => {
  it.each([['UTC', 'Sat 19 Dec'], ['America/Los_Angeles', 'Sat 19 Dec'], ['Asia/Seoul', 'Sun 20 Dec']])('puts an answer on the day of the learner in %s', (zone, name) => {
    process.env.TZ = zone;
    const days = weeks([answer('2026-12-19T22:30:00Z')], '2026-12-25T09:00:00Z').flatMap(week => week.days);
    expect(days.filter(({ questions }) => questions).map(day => day.name)).toEqual([name]);
  });

  it('lists the weeks from Monday up to today, latest first, with empty days among them', () => {
    process.env.TZ = 'UTC';
    const list = weeks([answer('2026-12-23T10:00:00Z', 100_000), answer('2026-12-23T10:05:00Z', 100_000), answer('2026-12-23T10:06:00Z', 100_000, { repeated: true }), answer('2026-12-22T10:00:00Z', 5_000), answer('2026-11-29T10:00:00Z')],
      '2026-12-25T09:00:00Z', [{ t: at('2026-12-21T08:00:00Z'), ms: 240_000 }]);
    expect(list.map(({ name }) => name)).toEqual(['This week', 'Last week', 'Week of Mon 7 Dec', 'Week of Mon 30 Nov']);
    expect(list[0].days.map(({ name, questions, minutes }) => [name, questions, minutes])).toEqual([
      ['Today', 0, 0], ['Yesterday', 0, 0], ['Wed 23 Dec', 2, 3], ['Tue 22 Dec', 1, 1], ['Mon 21 Dec', 0, 4]]);
    expect(list.slice(1).every(({ days }) => days.length === 7 && days.every(({ questions }) => !questions))).toBe(true);
  });

  it('counts a day of 23 or 25 hours as one', () => {
    process.env.TZ = 'America/New_York';
    for (const noon of ['2026-03-08T16:00:00Z', '2026-11-01T17:00:00Z']) {
      const day = midnight(at(noon));
      expect(daysBetween(shiftDay(day, -1), shiftDay(day, 1))).toBe(2);
      expect(dayName(shiftDay(day, -1), day)).toBe('Yesterday');
    }
  });
});

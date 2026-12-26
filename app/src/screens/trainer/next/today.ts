import { fill } from '../../../text/trainer';
import { nextText } from '../../../text/trainer-next';
import type { AnswerEvent, Line } from '../../../trainer/types';
import { midnight } from '../skills/days';

/** "12 today, 9 right", of every device. Without a right answer it only counts. */
export function todayWords(lines: readonly Line[], now: number): string {
  const from = midnight(now), today = lines.filter(({ type, t }) => type === 'answer' && t >= from && midnight(t) === from);
  const right = today.filter(({ raw }) => (JSON.parse(raw) as AnswerEvent).ok).length;
  return fill(right ? nextText.today : nextText.todayCount, { count: today.length, right });
}

// What a set came to, for the page that ends it (#706): how many answers were right, and each skill that was asked with
// its strength before the set and after it, and how many of its own answers were right. The desktop's summary says more
// (`screens/trainer/summary`): the phone shows the numbers and the marks.
import type { SetView } from '../../trainer/set';
import type { AnswerEvent, FoldLearner } from '../../trainer/types';
import type { SummaryPart } from './contract';
import { skillRef, type Learner } from './parts';

export function summaryPart(learner: Learner, fold: FoldLearner, { plan, answers }: Extract<SetView, { phase: 'ended' }>): SummaryPart {
  const { index, lines } = learner;
  // The learner without the answers of this set. What other devices added meanwhile is on both sides.
  const before = fold(lines.filter(({ type, raw }) => !(type === 'answer' && raw.includes(plan.set) && (JSON.parse(raw) as AnswerEvent).set === plan.set)), index).skills;
  return {
    answers: answers.length, right: answers.filter(({ ok }) => ok).length,
    skills: [...new Set(answers.map(({ skill }) => skill))].map(skill => {
      const own = answers.filter(answer => answer.skill === skill);
      return { ...skillRef(learner, skill), before: before.get(skill)?.band ?? 'new', answers: own.length, right: own.filter(({ ok }) => ok).length };
    }),
  };
}

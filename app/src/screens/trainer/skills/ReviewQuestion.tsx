import { Icon } from '../../../components';
import { Blocks, PlanBlocks, type BlocksProps, type PlanBlock } from '../../../render';
import { classes } from '../../../components/state';
import { skillsText } from '../../../text/trainer-skills';
import { gradeAnswer } from '../../../trainer/grade';
import type { AnswerEvent, TrainerItem } from '../../../trainer/types';

/** Cybersecurity has the exam package's blocks; the other programs have the blocks with formulas (ADR 0010 section 3.5). */
function content(item: TrainerItem, part: string, blocks: TrainerItem['stem']) {
  const scope = `review-${part}`;
  return item.skill.startsWith('cy-') ? <Blocks blocks={blocks as BlocksProps['blocks']} scope={scope} exam="" />
    : <PlanBlocks blocks={blocks as readonly PlanBlock[]} scope={scope} />;
}

const Mark = ({ right, words }: { right: boolean; words: string }) => <span class="OldOption__mark"><Icon icon={right ? 'check' : 'close'} />{words}</span>;

/**
 * A question that was answered before, to read: what was asked, the learner's answer, the right one, the feedback and
 * the explanation. A plain stand-in with the props it needs; the feedback view of the question screen (#532) is to be
 * drawn here instead.
 */
export function ReviewQuestion({ item, answer }: { item: TrainerItem; answer: AnswerEvent }) {
  const { answer: key } = item, { given, ok } = answer;
  // What was given may be no answer to the question as it now is: of another kind, or an option that is gone.
  const kept = key.kind === answer.kind && (key.kind !== 'choice' || given === null || key.options.some(({ id }) => id === given));
  const grade = kept ? gradeAnswer(key, given) : null;
  // The question may have changed since. Feedback that goes with the other verdict is not about this answer.
  const feedback = grade && grade.status === (ok ? 'right' : 'wrong') ? grade.feedback : null;
  const unit = key.kind === 'numeric' && key.unit ? ` ${key.unit}` : '';
  return <article class="OldQuestion">
    {item.passage ? <div class="OldQuestion__passage">{content(item, 'passage', item.passage)}</div> : null}
    {content(item, 'stem', item.stem)}
    {key.kind === 'choice' ? <ul class="OldOptions">{key.options.map(({ id, correct, content: blocks }) => {
      const chosen = kept && given === id;
      const words = chosen && correct ? skillsText.youChoseRight : chosen ? skillsText.youAnswered : correct ? skillsText.rightAnswer : null;
      return <li key={id} class={classes('OldOption', correct && 'OldOption--right', chosen && !correct && 'OldOption--wrong')}>
        {content(item, id, blocks)}
        {words ? <Mark right={correct} words={words} /> : null}
      </li>;
    })}</ul> : null}
    {key.kind !== 'choice' || !kept || given === null ? <dl class="OldAnswers">
      <div class={ok ? 'OldOption OldOption--right' : 'OldOption OldOption--wrong'}>
        <dt><Mark right={ok} words={ok ? skillsText.youChoseRight : skillsText.youAnswered} /></dt><dd>{given === null ? skillsText.dontKnow : `${given}${unit}`}</dd>
      </div>
      {key.kind !== 'choice' && !ok ? <div class="OldOption OldOption--right"><dt><Mark right words={skillsText.rightAnswer} /></dt><dd>{key.accept[0]}{unit}</dd></div> : null}
    </dl> : null}
    {feedback ? content(item, 'feedback', [{ type: 'paragraph', text: feedback }]) : null}
    <section aria-labelledby="review-explanation">
      <h2 id="review-explanation">{skillsText.explanation}</h2>
      {content(item, 'explanation', item.explanation)}
    </section>
  </article>;
}

import { useRef } from 'preact/hooks';
import { fill } from '../../../text/trainer';
import { setText } from '../../../text/trainer-set';
import { skillsText } from '../../../text/trainer-skills';
import type { AnswerEvent, TrainerItem } from '../../../trainer/types';
import { Choices, Entry, Verdict } from '../set/Answer';
import { Content } from '../set/Content';
import { useScrollStop } from '../set/hooks';
import { optionOrder } from '../set/question';
import '../set/Set.css';

const nothing = () => {};

/**
 * A question that was answered before, to read: as the question screen left it after Check, with the options in the
 * order they had in that set. Nothing is announced and nothing can be changed.
 */
export function ReviewQuestion({ item, answer }: { item: TrainerItem; answer: AnswerEvent }) {
  const passage = useRef<HTMLElement>(null);
  useScrollStop(passage, item);
  const { answer: key } = item, { given, ok } = answer;
  // What was given may be no answer to the question as it now is: an option that is gone, or an answer of another kind.
  const kept = given === null || (key.kind === answer.kind && (key.kind !== 'choice' || key.options.some(({ id }) => id === given)));
  const verdict = { given, ok, id: `${item.id}-verdict`, boxRef: null };
  return <>
    {item.passage ? <section class="TrainerPassage" ref={passage} aria-label={setText.passage}><Content item={item} id="passage" blocks={item.passage} /></section> : null}
    <div class="TrainerQuestion">
      <Content item={item} id="stem" blocks={item.stem} />
      {kept ? null : <p class="AnswerPage__lost">{answer.kind === 'choice' ? skillsText.optionGone : fill(skillsText.typed, { answer: given! })}</p>}
      {key.kind === 'choice'
        ? <Choices item={item} order={optionOrder(answer.set, item)} selected={kept ? given : null} locked verdict={verdict} onChoose={nothing} />
        : kept && given !== null ? <Entry item={item} answer={key} value={given} locked problem={null} fieldRef={null} onType={nothing} onEnter={nothing} /> : null}
      {kept && (key.kind !== 'choice' || given === null) ? <Verdict item={item} {...verdict} /> : null}
      <section class="TrainerExplanation" aria-labelledby="review-explanation">
        <h2 id="review-explanation">{setText.explanation}</h2>
        <Content item={item} id="explanation" blocks={item.explanation} />
      </section>
    </div>
  </>;
}

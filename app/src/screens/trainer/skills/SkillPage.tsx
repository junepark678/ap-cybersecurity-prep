import type { ComponentChildren } from 'preact';
import { useState } from 'preact/hooks';
import { Icon } from '../../../components';
import { fill, programNames } from '../../../text/trainer';
import { bandNames, levelNames, skillsText } from '../../../text/trainer-skills';
import { explain } from '../../../trainer/explain';
import type { FoldedState } from '../../../trainer/model';
import type { TrainerIndex } from '../../../trainer/types';
import { Button } from '../layout';
import { BandMark } from './BandMark';
import { dayName } from './days';
import type { History } from './history';
import { hasQuestions, pullingGroup, whyWords } from './model';
import { SubPage } from './SubPage';
import { Verdict } from './Verdict';
import { useWide } from './view';

const LISTED = 10;

export interface SkillPageProps {
  skill: string;
  state: FoldedState;
  index: TrainerIndex;
  history: History;
  now: number;
  notice?: ComponentChildren;
  onBack(): void;
  onStar(on: boolean): void;
  onPractise(): void;
  onAnswer(id: string): void;
  /** Opens the focus sheet. The link is shown once the sheets (#533) give this. */
  onSheet?: () => void;
}

/** One skill: how strong it is and why, what to do about it, and the answers behind it. */
export function SkillPage({ skill, state, index, history, now, notice, onBack, onStar, onPractise, onAnswer, onSheet }: SkillPageProps) {
  const { title, program, group_title: group } = index.skills.find(({ id }) => id === skill)!;
  const why = explain(state, skill, now);
  const answers = history.answers.filter(entry => entry.skill === skill && (entry.counts || entry.voided)).reverse();
  // Answers that arrive while the page is open push none of those already on it off its end.
  const [oldest] = useState(() => answers[Math.min(answers.length, LISTED) - 1]?.id);
  const listed = answers.slice(0, Math.max(LISTED, answers.findIndex(({ id }) => id === oldest) + 1));
  const practise = hasQuestions(index, state, skill) ? <Button variant="primary" onClick={onPractise}>{skillsText.practise}</Button> : null;
  const wide = useWide();
  const starred = state.prefs.stars.includes(skill);

  return <SubPage title={title} class="SkillPage" onBack={onBack} notice={notice}
    trailing={<button type="button" class="TrainerCorner TrainerCorner--here StarButton" aria-label={skillsText.star} aria-pressed={starred} onClick={() => onStar(!starred)}>
      <Icon icon="star" filled={starred} />
    </button>}
    action={wide ? null : practise}>
    <section class="SkillPage__state">
      <p class="SkillPage__place">{fill(skillsText.place, { group, program: programNames[program] })}</p>
      <p class="SkillPage__band"><BandMark band={why.band} />{bandNames[why.band]}</p>
      <p>{whyWords(why, now, pullingGroup(index, state, why)).join(' ')}</p>
      {practise ? null : <p>{skillsText.noQuestions}</p>}
      {onSheet && index.sheets.some(sheet => sheet.skill === skill) ? <Button onClick={onSheet}>{skillsText.sheet}</Button> : null}
    </section>
    {wide && practise ? <div class="TrainerPage__action">{practise}</div> : null}
    {listed.length ? <section class="SkillPage__answers" aria-labelledby="skill-answers">
      <h2 id="skill-answers">{skillsText.lastAnswers}</h2>
      <ul class="TrainerList">{listed.map(({ id, ok, t, answer, voided }) => {
        const row = <>
          <Verdict ok={ok} />
          <span class="AnswerRow__about">{voided ? skillsText.withdrawn : answer ? levelNames[answer.d] : skillsText.mock}</span>
          <span class="AnswerRow__day">{dayName(t, now)}</span>
        </>;
        return <li key={id}>{answer ? <button type="button" class="AnswerRow" onClick={() => onAnswer(id)}>{row}</button> : <div class="AnswerRow">{row}</div>}</li>;
      })}</ul>
      {answers.length > listed.length ? <p class="SkillPage__earlier">{fill(skillsText.earlier, { count: answers.length - listed.length })}</p> : null}
    </section> : null}
  </SubPage>;
}

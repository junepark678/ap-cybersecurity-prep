import type { ComponentChildren } from 'preact';
import { useMemo, useState } from 'preact/hooks';
import { Icon } from '../../../components';
import { fill, programNames } from '../../../text/trainer';
import { numbersText } from '../../../text/trainer-progress';
import { bandNames, levelNames, skillsText } from '../../../text/trainer-skills';
import { explain } from '../../../trainer/explain';
import type { FoldedState } from '../../../trainer/model';
import type { TrainerIndex, TrainerPack } from '../../../trainer/types';
import { changeWords, Levels, Mistakes, periodWords, Time, useTraps } from '../activity/Parts';
import { numbersOf, windowStart } from '../activity/numbers';
import { Button } from '../layout';
import { BandMark } from './BandMark';
import { dayName, midnight } from './days';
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
  pack: (skill: string) => Promise<TrainerPack>;
  onBack(): void;
  onStar(on: boolean): void;
  onPractise(): void;
  onAnswer(id: string): void;
  /** Opens the focus sheet. The link is shown once the sheets (#533) give this. */
  onSheet?: () => void;
}

/** One skill: how strong it is and why, what to do about it, its numbers, and the answers behind it. */
export function SkillPage({ skill, state, index, history, now, notice, pack, onBack, onStar, onPractise, onAnswer, onSheet }: SkillPageProps) {
  const { title, program, group_title: group } = index.skills.find(({ id }) => id === skill)!;
  const why = explain(state, skill, now);
  const answers = history.answers.filter(entry => entry.skill === skill && (entry.counts || entry.voided)).reverse();
  // Answers that arrive while the page is open push none of those already on it off its end.
  const [oldest] = useState(() => answers[Math.min(answers.length, LISTED) - 1]?.id);
  const listed = answers.slice(0, Math.max(LISTED, answers.findIndex(({ id }) => id === oldest) + 1));
  const practise = hasQuestions(index, state, skill) ? <Button variant="primary" onClick={onPractise}>{skillsText.practise}</Button> : null;
  const wide = useWide();
  const today = midnight(now);
  const numbers = useMemo(() => numbersOf(history, index, id => id === skill, today), [history, index, skill, today]);
  const traps = useTraps(history.answers, skill, entry => entry.skill === skill && entry.t >= windowStart(today), index, pack);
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
    {numbers ? <section class="SkillPage__numbers" aria-labelledby="skill-numbers">
      <h2 id="skill-numbers">{numbersText.title}</h2>
      <Levels levels={numbers.levels} compared={numbers.periods.before !== null} />
      <p><b>{numbersText[numbers.change.verdict]}</b>{'. '}{changeWords(numbers, numbersText.likeSkill)}</p>
      <p class="Quiet">{periodWords(numbers.periods, now)}</p>
      {numbers.times.map(time => <Time key={time.program} {...time} name={numbersText.time} />)}
      <h3>{numbersText.mistake}</h3>
      <Mistakes result={traps} most={1} index={index} now={now} />
    </section> : null}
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

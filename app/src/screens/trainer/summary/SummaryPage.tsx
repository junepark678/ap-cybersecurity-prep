import type { ComponentChildren } from 'preact';
import { useMemo } from 'preact/hooks';
import { Icon } from '../../../components';
import { classes } from '../../../components/state';
import { fill } from '../../../text/trainer';
import { goalsText } from '../../../text/trainer-goals';
import { bandNames, skillsText } from '../../../text/trainer-skills';
import { startText } from '../../../text/trainer-start';
import type { Line, SetPlan, TrainerIndex } from '../../../trainer/types';
import { Button, Page } from '../layout';
import { BandMark } from '../skills/BandMark';
import type { History } from '../skills/history';
import { titleOf } from '../skills/model';
import { useWide } from '../skills/view';
import { unitsOf } from '../welcome/placement';
import { Units } from '../welcome/Units';
import { summarise, type Move } from './summary';
import './Summary.css';

export interface SummaryPageProps {
  set: string;
  lines: readonly Line[];
  index: TrainerIndex;
  history: History;
  notice?: ComponentChildren;
  onSkill(skill: string): void;
  onAnswer(id: string): void;
  onDone(): void;
  onAgain(plan: SetPlan): void;
}

function moveWords({ band, changed, up }: Move): string {
  const words = up === null ? skillsText.now : changed ? up ? skillsText.upTo : skillsText.downTo : up ? skillsText.stillUp : skillsText.stillDown;
  return fill(words, { band: bandNames[band] });
}

/** The end of a set: how it went, which skills moved, and the missed questions. */
export function SummaryPage({ set, lines, index, history, notice, onSkill, onAnswer, onDone, onAgain }: SummaryPageProps) {
  const { answers, moves, stillNew } = useMemo(() => summarise(lines, index, history, set), [lines, index, history, set]);
  const plan = history.sets.get(set);
  const missed = answers.filter(({ ok }) => !ok);
  // A placement tells of units, not of how many were right in all, and what follows it is a set like any other.
  const units = plan?.mode === 'placement' && plan.program && answers.length ? unitsOf(index, plan.program, answers) : null;
  const early = useMemo(() => lines.some(({ type, raw }) => type === 'set_end' && raw.includes(set) && (JSON.parse(raw) as { reason?: string }).reason === 'left'), [lines, set]);
  const next: SetPlan | undefined = plan?.mode === 'placement' ? { ...plan, mode: 'quick', program: null } : plan;
  const title = units ? early ? goalsText.placementLeft : goalsText.placementDone : answers.length ? fill(skillsText.result, { right: answers.length - missed.length, count: answers.length }) : skillsText.noResult;
  const first = useWide() && answers.length > 0;
  const action = <>
    <Button variant="primary" onClick={onDone}>{skillsText.done}</Button>
    {next ? <Button onClick={() => onAgain(next)}>{fill(units ? startText.start : skillsText.again, { minutes: next.minutes })}</Button> : null}
  </>;
  return <Page title={title} class={classes('SummaryPage', answers.length > 0 && 'SummaryPage--answers')} notice={notice} action={first ? null : action}>
    {first ? <div class="TrainerPage__action">{action}</div> : null}
    {answers.length ? null : <p>{skillsText.noneAnswered}</p>}
    <div class="SummaryPage__about">
      {units ? <Units units={units} missed={missed.length > 0} /> : moves.length ? <section aria-labelledby="summary-moved">
        <h2 id="summary-moved">{skillsText.moved}</h2>
        <ul class="TrainerList">{moves.map(move => <li key={move.skill}><button type="button" class="SummaryRow" onClick={() => onSkill(move.skill)}>
          <BandMark band={move.band} />
          <span class="SummaryRow__title">{titleOf(index, move.skill)}</span>
          <span class="TrainerList__state">{move.up === null ? null : <Icon icon={move.up ? 'chevron-up' : 'chevron-down'} />}{moveWords(move)}</span>
        </button></li>)}</ul>
      </section> : null}
      {stillNew && !units ? <p class="SummaryPage__new">{skillsText.stillNew}</p> : null}
      {missed.length ? <section aria-labelledby="summary-missed">
        <h2 id="summary-missed">{skillsText.missed}</h2>
        <ul class="TrainerList">{missed.map(({ id, skill, answer }) => <li key={id}><button type="button" class="SummaryRow" onClick={() => onAnswer(id)}>
          <span class="SummaryRow__title">{titleOf(index, skill)}</span>
          <span class="TrainerList__state">{fill(skillsText.question, { n: answer!.n })}</span>
        </button></li>)}</ul>
      </section> : null}
    </div>
  </Page>;
}

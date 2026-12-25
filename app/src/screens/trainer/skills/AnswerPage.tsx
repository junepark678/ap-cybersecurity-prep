import { useEffect, useState } from 'preact/hooks';
import { trainerText } from '../../../text/trainer';
import { skillsText } from '../../../text/trainer-skills';
import type { TrainerIndex, TrainerItem } from '../../../trainer/types';
import { Notice } from '../layout';
import { dayName } from './days';
import type { Answered } from './history';
import { titleOf } from './model';
import { ReviewQuestion } from './ReviewQuestion';
import { SubPage } from './SubPage';
import { Verdict } from './Verdict';

/** Gives a question of the content on this device, or null when it has none by that id. Rejects when it cannot be read. */
export type OpenItem = (skill: string, item: string) => Promise<TrainerItem | null>;

/** One answered question, to look at again. */
export function AnswerPage({ entry, index, now, openItem, onBack }: {
  entry: Answered; index: TrainerIndex; now: number; openItem: OpenItem; onBack: () => void;
}) {
  const answer = entry.answer!;
  const [item, setItem] = useState<TrainerItem | null | 'opening' | 'failed'>('opening');
  const attempt = () => {
    let open = true;
    setItem('opening');
    openItem(entry.skill, answer.item).then(found => { if (open) setItem(found); }, () => { if (open) setItem('failed'); });
    return () => { open = false; };
  };
  useEffect(() => entry.voided ? undefined : attempt(), [entry.id, entry.voided]);

  const failed = !entry.voided && item === 'failed';
  return <SubPage title={titleOf(index, entry.skill)} class="AnswerPage" onBack={onBack}
    notice={failed ? <Notice action={trainerText.tryAgain} onAction={attempt}>{skillsText.openFailed}</Notice> : null}>
    <p class="AnswerPage__verdict"><Verdict ok={entry.ok} /><span>{dayName(entry.t, now)}</span></p>
    {entry.voided || item === null ? <p>{entry.voided ? skillsText.voided : skillsText.gone}</p>
      : failed ? null : typeof item === 'string' ? <p>{skillsText.opening}</p> : <>
      {item.rev !== answer.rev ? <p>{skillsText.changed}</p> : null}
      <ReviewQuestion item={item} answer={answer} />
    </>}
  </SubPage>;
}

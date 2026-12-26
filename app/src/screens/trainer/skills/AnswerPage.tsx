import { useEffect, useState } from 'preact/hooks';
import { classes } from '../../../components/state';
import { trainerText } from '../../../text/trainer';
import { packsText } from '../../../text/trainer-packs';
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
  const passage = !entry.voided && typeof item === 'object' && item?.passage;
  return <SubPage title={titleOf(index, entry.skill)} class={classes('TrainerSet AnswerPage', passage && 'TrainerSet--split')} onBack={onBack}
    notice={failed ? <Notice action={trainerText.tryAgain} onAction={attempt}>{skillsText.openFailed}</Notice> : null}>
    <div class="AnswerPage__about">
      <p class="AnswerPage__verdict"><Verdict ok={entry.ok} /><span>{dayName(entry.t, now)}</span></p>
      {answer.item.startsWith('x-') ? <p class="TrainerSet__extra">{packsText.extra}</p> : null}
      {entry.voided || item === null ? <p>{entry.voided ? skillsText.voided : entry.counts ? `${skillsText.gone} ${skillsText.stillCounts}` : skillsText.gone}</p>
        : failed ? null : typeof item === 'string' ? <p>{skillsText.opening}</p>
        : item.rev !== answer.rev ? <p>{skillsText.changed}</p> : null}
    </div>
    {!entry.voided && item && typeof item === 'object' ? <ReviewQuestion item={item} answer={answer} /> : null}
  </SubPage>;
}

import type { ComponentChildren } from 'preact';
import { useLayoutEffect, useRef, useState } from 'preact/hooks';
import { fill, trainerText } from '../../../text/trainer';
import { chooseText } from '../../../text/trainer-choose';
import { nextText } from '../../../text/trainer-next';
import { setText } from '../../../text/trainer-set';
import { startText } from '../../../text/trainer-start';
import type { NextUp, SetChoice } from '../../../trainer/next-up';
import type { OpenSet, TrainerIndex } from '../../../trainer/types';
import { Button, Notice, Page } from '../layout';
import { useLate, useSetView } from '../set/hooks';
import { SetScreen, type SetScreenProps } from '../set/SetScreen';
import { isEverything } from '../start/next';
import { ChoiceButton, NextSwitch } from './NextBar';
import { PiecePage } from './PiecePage';

export interface NextUpPageProps {
  nextUp: NextUp;
  index: TrainerIndex;
  pack: SetScreenProps['pack'];
  items: SetScreenProps['items'];
  /** What is asked, as a set of it, and its words. */
  choice: SetChoice;
  words: string;
  notice?: ComponentChildren;
  /** What needs no attention. It stands over the first question of a visit only. */
  news?: ComponentChildren;
  /** "12 today, 9 right". */
  today: () => string;
  /** Said when there is nothing to ask. */
  empty: string;
  /** The switch was moved just now, so it keeps the focus that it had. */
  switched: boolean;
  /** The app opened here by itself. */
  quiet: boolean;
  onFlag: SetScreenProps['onFlag'];
  onTrap: SetScreenProps['onTrap'];
  onChoose?: () => void;
  onSwitchOff: () => void;
  /** Goes on with the set that was begun elsewhere. */
  onOther: () => void;
  onSettings: () => void;
}

const otherWords = ({ plan }: OpenSet, index: TrainerIndex): string => plan.mode === 'focus' ? nextText.other.focus
  : plan.mode === 'placement' ? nextText.other.placement
  // "Practise these 4" on Progress: no one skill names it.
  : plan.skills.length > 1 ? fill(nextText.other.skills, { count: plan.skills.length })
  : fill(nextText.other.skill, { skill: index.skills.find(({ id }) => id === plan.skills[0])?.title ?? '' });

/** Start with Next up on: the next question itself, and after each answer the one after it. */
export function NextUpPage({ nextUp, index, pack, items, choice: given, words: name, notice, news, today, empty, switched, quiet, onFlag, onTrap, onChoose, onSwitchOff, onOther, onSettings }: NextUpPageProps) {
  // As it was when the page opened: what sync brings changes nothing under the learner's finger.
  const [{ choice, words }] = useState({ choice: given, words: name });
  const [ready, setReady] = useState(false);
  useLayoutEffect(() => {
    let here = true;
    void nextUp.open(choice).finally(() => { if (here) setReady(true); });
    return () => { here = false; };
  }, [nextUp]);
  const view = useSetView(nextUp.sets);
  const asks = view.phase === 'question' || view.phase === 'checked', piece = view.phase === 'reading' ? nextUp.piece() : null;
  const loading = useLate(!ready && !asks && !piece);
  const question = asks ? `${view.plan.set} ${view.n} ${view.pick.item}` : null, opened = useRef<string | null>(null);
  opened.current ??= question;
  const other = ready ? nextUp.other() : null;

  const move = useRef<HTMLInputElement>(null), moved = useRef(switched);
  useLayoutEffect(() => {
    if (!moved.current || !(asks || piece || ready)) return;
    moved.current = false;
    move.current?.focus({ preventScroll: true });
  }, [asks, ready]);

  const bar = <>
    {onChoose ? <ChoiceButton words={words} onOpen={onChoose} /> : null}
    <NextSwitch on switchRef={move} onChange={onSwitchOff} />
  </>;
  const said = <>
    {notice}
    {question === opened.current ? news : null}
    {other ? <Notice icon="check" action={startText.resume} onAction={onOther}>{otherWords(other, index)}</Notice> : null}
  </>;
  if (piece) return <PiecePage key={piece.skill} nextUp={nextUp} piece={piece} index={index} pack={pack} quiet={quiet && opened.current === null} bar={bar} notice={said} />;
  // The choice ran dry, and not the bank: the way out is another choice.
  const dry = !!onChoose && !isEverything(choice);
  if (!asks) return <Page title={trainerText.area} bar={bar} class="TrainerNext" notice={said}
    action={ready ? <Button variant="primary" onClick={dry ? onChoose : onSettings}>{dry ? chooseText.title : startText.openSettings}</Button> : null}>
    {ready ? <p>{dry ? nextText.noneLeft : empty}</p> : loading ? <p>{setText.loading}</p> : null}
  </Page>;
  return <SetScreen sets={nextUp.sets} index={index} pack={pack} items={items} onFlag={onFlag} onTrap={onTrap} onEnd={() => {}} onLeave={() => {}} intercept={() => () => {}}
    flow={{ quiet: quiet && question === opened.current, bar, notice: said, coming: nextUp.coming, reads: () => nextUp.piece() !== null, today, onPass: () => { void nextUp.pass(); } }} />;
}

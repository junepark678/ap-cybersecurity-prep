import type { RefObject } from 'preact';
import { useLayoutEffect, useRef, useState } from 'preact/hooks';
import { Icon } from '../../../components';
import { fill } from '../../../text/trainer';
import { sheetText } from '../../../text/trainer-sheets';
import { levelNames } from '../../../text/trainer-skills';
import type { TrainerSheet } from '../../../trainer/types';
import type { Owner } from '../set/Content';
import { reveal } from '../set/hooks';
import type { OpenSheet } from './memory';
import { Steps } from './Steps';

type Example = NonNullable<TrainerSheet['more']>[number];
const LEVELS = { easy: levelNames.e, medium: levelNames.m, hard: levelNames.h };

/** Brings what was just opened into view. What was open already stays where it is. */
function useOpened(box: RefObject<HTMLElement | null>, open: boolean) {
  const was = useRef(open);
  useLayoutEffect(() => {
    if (open && !was.current && box.current) reveal([box.current], box.current);
    was.current = open;
  }, [open]);
}

/** The examples of a sheet that go beyond it, closed until the learner wants them. Nothing where it has none. */
export function MoreExamples({ sheet, kept }: { sheet: TrainerSheet; kept: OpenSheet }) {
  const [open, setOpen] = useState(kept.more.open);
  const box = useRef<HTMLElement>(null);
  useOpened(box, open);
  if (!sheet.more?.length) return null;
  return <section class="Sheet__more" aria-labelledby="sheet-more" ref={box}>
    <h2><button id="sheet-more" type="button" class="SheetMore__open" aria-expanded={open} onClick={() => setOpen(kept.more.open = !open)}>
      <span>{sheetText.moreExamples}</span><Icon icon={open ? 'chevron-up' : 'chevron-down'} />
    </button></h2>
    {open ? <><p>{sheetText.moreAbout}</p><ExampleList sheet={sheet} kept={kept} /></> : null}
  </section>;
}

/** From easy to hard. Their numbers go on from those on the sheet. */
export function ExampleList({ sheet: { skill, worked, more = [] }, kept }: { sheet: { skill: string; worked: readonly unknown[]; more?: readonly Example[] }; kept: OpenSheet }) {
  const owner: Owner = { id: `sheet-${skill}`, skill };
  const sorted = Object.keys(LEVELS).flatMap(level => more.filter(example => example.level === level));
  return <ul class="TrainerList">{sorted.map((example, k) => <Row key={k} owner={owner} n={worked.length + k + 1} example={example} k={k} kept={kept} />)}</ul>;
}

/** Opening one closes no other: above the one that is pressed, that would move it away from under the finger. */
function Row({ owner, n, example, k, kept: { more: { examples } } }: { owner: Owner; n: number; example: Example; k: number; kept: OpenSheet }) {
  const [{ open, shown }, setState] = useState(examples[k] ?? { open: false, shown: 0 });
  const change = (part: { open: boolean } | { shown: number }) => setState(examples[k] = { open, shown, ...part });
  const box = useRef<HTMLLIElement>(null);
  useOpened(box, open);
  return <li class="SheetMore" ref={box}>
    <h3><button type="button" class="SheetMore__open" aria-expanded={open} onClick={() => change({ open: !open })}>
      <span>{fill(sheetText.exampleOf, { n })}</span>
      <span class="TrainerList__state">{LEVELS[example.level]}</span>
      <Icon icon={open ? 'chevron-up' : 'chevron-down'} />
    </button></h3>
    {open ? <Steps owner={owner} n={n} example={example} shown={shown} onShow={count => change({ shown: count })} canHide /> : null}
  </li>;
}

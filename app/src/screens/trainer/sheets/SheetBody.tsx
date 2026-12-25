import type { ComponentChildren, RefObject } from 'preact';
import { useEffect, useLayoutEffect, useRef, useState } from 'preact/hooks';
import { Icon } from '../../../components';
import { classes } from '../../../components/state';
import { fill, trainerText } from '../../../text/trainer';
import { sheetText } from '../../../text/trainer-sheets';
import type { TrainerSheet } from '../../../trainer/types';
import { Button } from '../layout';
import { Content, Sentence, type Owner } from '../set/Content';
import { reveal, useLate } from '../set/hooks';
import type { OpenSheet } from './memory';
import type { useSheet } from './view';

export interface SheetBodyProps {
  sheet: TrainerSheet;
  /** How it was last left, which this keeps up to date. */
  kept: OpenSheet;
  clock: () => number;
  /** The trap to show, when a wrong answer led here. */
  trap?: string;
  /** The sheet was read to the end, in that many milliseconds. Rejects when that could not be saved. */
  onRead?: (ms: number) => Promise<unknown>;
  /** What comes after the traps. */
  children?: ComponentChildren;
}

/** A focus sheet: the key idea, the worked examples step by step, and the traps. */
export function SheetBody({ sheet, kept, clock, trap, onRead, children }: SheetBodyProps) {
  const owner: Owner = { id: `sheet-${sheet.skill}`, skill: sheet.skill };
  const { worked } = sheet;
  const root = useRef<HTMLElement>(null);
  const end = useRef<HTMLSpanElement>(null);
  const [steps, setSteps] = useState(() => worked.map((_, k) => kept.steps[k] ?? 0));
  const show = (example: number, count: number) => {
    kept.steps = steps.map((shown, k) => k === example ? count : shown);
    setSteps(kept.steps);
  };
  useSheetScroll(root, kept, trap);
  useReading(end, kept, clock, worked.every(({ steps: { length } }, k) => steps[k] >= length), onRead);

  return <article class="Sheet" ref={root}>
    <section class="Sheet__idea" aria-labelledby="sheet-idea">
      <h2 id="sheet-idea">{sheetText.keyIdea}</h2>
      <Content item={owner} id="idea" blocks={sheet.key_idea} />
    </section>
    <div class="Sheet__examples">
      {worked.map((example, k) => <Example key={k} owner={owner} n={k + 1} title={worked.length > 1 ? fill(sheetText.exampleOf, { n: k + 1 }) : sheetText.example}
        example={example} shown={steps[k]} onShow={count => show(k, count)} />)}
    </div>
    <section class="Sheet__traps" aria-labelledby="sheet-traps">
      <h2 id="sheet-traps">{sheetText.traps}</h2>
      <ul>{sheet.traps.map(({ id, wrong, right }) => <li key={id} class={classes('SheetTrap', id === trap && 'SheetTrap--yours')} data-trap={id} tabIndex={id === trap ? -1 : undefined}>
        {id === trap ? <p class="SheetTrap__yours">{sheetText.yourTrap}</p> : null}
        <div class="SheetTrap__wrong"><Icon icon="close" /><span class="Sheet__word">{sheetText.trap}</span><Sentence item={owner} id={`${id}-wrong`} words={wrong} /></div>
        <div class="SheetTrap__right"><Icon icon="check" /><span class="Sheet__word">{sheetText.instead}</span><Sentence item={owner} id={`${id}-right`} words={right} /></div>
      </li>)}</ul>
      <span ref={end} class="Sheet__end" />
    </section>
    {children}
  </article>;
}

function Example({ owner, n, title, example, shown, onShow }: {
  owner: Owner; n: number; title: string; example: TrainerSheet['worked'][number]; shown: number; onShow: (count: number) => void;
}) {
  const { steps, answer, prompt } = example;
  const count = steps.length;
  const list = useRef<HTMLOListElement>(null);
  const foot = useRef<HTMLDivElement>(null);
  const before = useRef(shown);
  useLayoutEffect(() => {
    const first = list.current?.children[before.current] as HTMLElement | undefined;
    const one = shown === before.current + 1;
    before.current = shown;
    if (!first || !foot.current) return;
    // The buttons go with the last step, and focus with them. When all came at once, reading goes on where they were.
    if (shown === count) first.focus({ preventScroll: true });
    if (one) reveal([first], foot.current);
  }, [shown]);

  return <section class="SheetExample" aria-labelledby={`sheet-example-${n}`}>
    <h2 id={`sheet-example-${n}`}>{title}</h2>
    <div class="SheetExample__prompt"><Content item={owner} id={`example-${n}`} blocks={prompt} /></div>
    {shown ? null : <p class="SheetExample__try">{sheetText.tryFirst}</p>}
    <ol class="SheetSteps" ref={list} aria-live="polite">
      {steps.slice(0, shown).map((step, k) => <li key={k} tabIndex={-1}>
        <span class="SheetSteps__n" aria-hidden="true">{k + 1}</span>
        <div class="SheetSteps__do"><Content item={owner} id={`example-${n}-step-${k + 1}`} blocks={step.do} /></div>
        <div class="SheetSteps__why"><Sentence item={owner} id={`example-${n}-why-${k + 1}`} words={step.why} /></div>
      </li>)}
    </ol>
    <div class="SheetExample__foot" ref={foot}>
      {shown < count ? <div class="SheetExample__buttons">
        <Button onClick={() => onShow(shown + 1)}>{shown ? fill(sheetText.nextStep, { n: shown + 1, count }) : sheetText.firstStep}</Button>
        {shown < count - 1 ? <Button onClick={() => onShow(count)}>{sheetText.allSteps}</Button> : null}
      </div> : <div class="SheetExample__answer">
        <h3>{sheetText.answer}</h3>
        <Content item={owner} id={`example-${n}-answer`} blocks={answer} />
      </div>}
    </div>
  </section>;
}

/** Comes back to where the sheet was left, or to the trap that a question named. */
function useSheetScroll(root: RefObject<HTMLElement | null>, kept: OpenSheet, trap: string | undefined) {
  useLayoutEffect(() => {
    const page = root.current?.closest<HTMLElement>('.TrainerPage');
    if (!page) return undefined;
    if (trap !== undefined) {
      const row = page.querySelector<HTMLElement>(`[data-trap="${CSS.escape(trap)}"]`);
      row?.scrollIntoView({ block: 'center' });
      row?.focus({ preventScroll: true });
      return undefined;
    }
    page.scrollTop = kept.scroll;
    const keep = () => { kept.scroll = page.scrollTop; };
    page.addEventListener('scroll', keep, { passive: true });
    return () => page.removeEventListener('scroll', keep);
  }, []);
}

/** A sheet seen again within this time, as after its quick checks, was not read a second time. */
const SAME_READING_MS = 60 * 60 * 1000;

/** Counts the time the sheet is on screen, and says once that it was read: every step shown and the last trap seen. */
function useReading(end: RefObject<HTMLElement | null>, kept: OpenSheet, clock: () => number, open: boolean, onRead: SheetBodyProps['onRead']) {
  const [seen, setSeen] = useState(false);
  const since = useRef<number | null>(null);
  const count = () => {
    const now = clock();
    if (since.current !== null) kept.ms += Math.max(0, now - since.current);
    since.current = document.hidden ? null : now;
  };
  useEffect(() => {
    count();
    document.addEventListener('visibilitychange', count);
    const watch = new IntersectionObserver(entries => { if (entries.some(entry => entry.isIntersecting)) setSeen(true); });
    if (end.current) watch.observe(end.current);
    return () => { count(); since.current = null; document.removeEventListener('visibilitychange', count); watch.disconnect(); };
  }, []);
  useEffect(() => {
    if (!seen || !open || !onRead || (kept.readAt !== null && clock() - kept.readAt < SAME_READING_MS)) return;
    count();
    const { ms, readAt } = kept;
    kept.ms = 0;
    kept.readAt = clock();
    // Left unsaved it is no loss to the learner. The next visit says it again.
    onRead(Math.round(ms)).catch(() => { kept.readAt = readAt; kept.ms += ms; });
  }, [seen, open]);
}

/** What there is to say while there is no sheet to show. */
export function NoSheet({ sheet, failed, retry }: ReturnType<typeof useSheet>) {
  const waiting = useLate(sheet === undefined && !failed, 200);
  return <div role="status" class="Sheet__state">
    {failed ? <p>{sheetText.loadFailed}</p> : sheet === null ? <p>{sheetText.missing}</p> : waiting ? <p>{sheetText.loading}</p> : null}
    {failed ? <Button onClick={retry}>{trainerText.tryAgain}</Button> : null}
  </div>;
}

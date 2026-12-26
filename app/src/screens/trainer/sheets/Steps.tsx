import { useLayoutEffect, useRef } from 'preact/hooks';
import { fill } from '../../../text/trainer';
import { sheetText } from '../../../text/trainer-sheets';
import type { TrainerSheet } from '../../../trainer/types';
import { Button } from '../layout';
import { Content, Sentence, type Owner } from '../set/Content';
import { reveal } from '../set/hooks';

/** A worked example to try first: its prompt, the steps shown so far, and the answer after the last one. `n` is its number on the sheet. */
export function Steps({ owner, n, example: { prompt, steps, answer }, shown, onShow, canHide = false }: {
  owner: Owner; n: number; example: TrainerSheet['worked'][number]; shown: number; onShow: (count: number) => void;
  /** Offers to hide the steps again once all are shown. */
  canHide?: boolean;
}) {
  const count = steps.length;
  const list = useRef<HTMLOListElement>(null);
  const foot = useRef<HTMLDivElement>(null);
  const before = useRef(shown);
  useLayoutEffect(() => {
    const was = before.current;
    before.current = shown;
    if (shown === was || !foot.current) return;
    if (shown < was) {
      foot.current.querySelector('button')?.focus({ preventScroll: true });
      reveal([list.current!.parentElement!], foot.current);
      return;
    }
    const first = list.current!.children[was] as HTMLElement;
    // The buttons go with the last step, and focus with them. When all came at once, reading goes on where they were.
    if (shown === count) first.focus({ preventScroll: true });
    if (shown === was + 1) reveal([first], foot.current);
  }, [shown]);

  return <div>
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
      </div> : <>
        <div class="SheetExample__answer">
          <h3>{sheetText.answer}</h3>
          <Content item={owner} id={`example-${n}-answer`} blocks={answer} />
        </div>
        {canHide ? <Button onClick={() => onShow(0)}>{sheetText.hideSteps}</Button> : null}
      </>}
    </div>
  </div>;
}

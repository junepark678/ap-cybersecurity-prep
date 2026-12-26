import type { ComponentChildren } from 'preact';
import { useEffect, useLayoutEffect, useRef } from 'preact/hooks';
import { Icon } from '../../../components';
import { nextText } from '../../../text/trainer-next';
import { sheetText } from '../../../text/trainer-sheets';
import type { NextUp, Piece } from '../../../trainer/next-up';
import type { TrainerIndex } from '../../../trainer/types';
import { Button, Page } from '../layout';
import { Content, Sentence, type Owner } from '../set/Content';
import { useEarly, useSetClock } from '../set/hooks';
import type { SetScreenProps } from '../set/SetScreen';
import { NoSheet } from '../sheets/SheetBody';
import { useSheet } from '../sheets/view';
import { shortest } from './piece';

/** Something short to read between two questions, about the skill that was just missed. It asks nothing, and writes nothing. */
export function PiecePage({ nextUp, piece, index, pack, quiet, bar, notice }: {
  nextUp: NextUp; piece: Piece; index: TrainerIndex; pack: SetScreenProps['pack']; quiet: boolean; bar: ComponentChildren; notice: ComponentChildren;
}) {
  const { skill, kind } = piece, loaded = useSheet(index, pack, skill), { sheet } = loaded;
  const title = index.skills.find(({ id }) => id === skill)?.title ?? '';
  const body = useRef<HTMLDivElement>(null), early = useEarly(true);
  useSetClock(nextUp.sets);
  useLayoutEffect(() => { if (!quiet) body.current!.closest('main')!.querySelector('h1')!.focus({ preventScroll: true }); }, []);
  const goOn = () => { if (!early()) void nextUp.sets.next(); };
  useEffect(() => {
    const listen = (event: KeyboardEvent) => {
      if (event.key !== 'Enter' || event.defaultPrevented || event.repeat || event.altKey || event.ctrlKey || event.metaKey) return;
      if (event.target instanceof Element && event.target.closest('button, a, input')) return;
      event.preventDefault();
      goOn();
    };
    document.addEventListener('keydown', listen);
    return () => document.removeEventListener('keydown', listen);
  }, []);

  const owner: Owner = { id: `sheet-${skill}`, skill }, what = sheet && shortest(sheet, kind);
  return <Page title={title} bar={bar} notice={notice} class="TrainerSet TrainerSet--next" action={<div class="TrainerSet__buttons">
    <Button onClick={() => { if (!early()) void nextUp.pass(); }}>{nextText.skip}</Button>
    <button type="button" class="TrainerButton TrainerButton--primary" onClick={goOn}><span class="Coming"><span>{nextText.ask}</span>{' '}<span class="Coming__why">{nextText.onIt}</span></span></button>
  </div>}>
    <div ref={body} class="NextPiece">
      <p class="NextPiece__what"><Icon icon="sheets" />{nextText.toRead}</p>
      {!what ? <NoSheet {...loaded} /> : 'idea' in what ? <section aria-labelledby="piece">
        <h2 id="piece">{sheetText.keyIdea}</h2>
        <Content item={owner} id="idea" blocks={what.idea} />
      </section> : <section aria-labelledby="piece">
        <h2 id="piece">{sheetText.example}</h2>
        <Content item={owner} id="example" blocks={what.example.prompt} />
        <ol class="SheetSteps">{what.example.steps.map((step, k) => <li key={k}>
          <span class="SheetSteps__n" aria-hidden="true">{k + 1}</span>
          <div class="SheetSteps__do"><Content item={owner} id={`step-${k + 1}`} blocks={step.do} /></div>
          <div class="SheetSteps__why"><Sentence item={owner} id={`why-${k + 1}`} words={step.why} /></div>
        </li>)}</ol>
        <div class="SheetExample__answer NextPiece__answer"><h3>{sheetText.answer}</h3><Content item={owner} id="answer" blocks={what.example.answer} /></div>
      </section>}
    </div>
  </Page>;
}

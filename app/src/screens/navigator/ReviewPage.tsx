import type { ComponentChildren } from 'preact';
import { useLayoutEffect, useRef } from 'preact/hooks';
import type { QuestionPackage } from '../../engine';
import { beneathBreak, useEngineState } from '../../shell/hooks';
import { text } from '../../text/catalogue';
import { Legend, PARTS_REVIEW_LEGEND, REVIEW_LEGEND } from './Legend';
import { navigatorModel, sameNavigator, type GridCell, type NavigatorModel } from './model';
import { GridGroups, QuestionGrid } from './QuestionGrid';
import './navigator.css';

/**
 * The review pages, drawn in the frame's content band. Section I (S4; UI-REVIEW-01 to UI-REVIEW-05, DEC-44, DEC-45):
 * the centred title and our guidance, then a card with the section heading, the no-answer and marked legend and
 * the full grid. Section II (S9; DEC-60, DEC-61): the same title, DEC-44's part guidance and a card titled "Section II
 * Parts" with "No answer" as its only legend entry and the five letter buttons. Each cell opens its question or part
 * through the shell's `onChoose`. The footer (Back, and Next as the practice options allow) is the frame's (DEC-46,
 * DEC-25). The title takes focus when the page opens so the change of screen is announced.
 */
export function ReviewPage({ questions, onChoose }: { questions: QuestionPackage; onChoose: (index: number, cell: GridCell) => void }) {
  const model = useEngineState(state => navigatorModel(beneathBreak(state), questions), sameNavigator);
  if (!model) return null;
  return <ReviewCard model={model} onChoose={onChoose} />;
}

/**
 * The review page's content for any part's grid (#341): the same title, guidance, legend and cells whether the grid
 * comes from a legacy section or a plan part. The title takes focus when it mounts. `children` follow the card, as a
 * plan part's list of written parts does (#360).
 */
export function ReviewCard({ model, onChoose, children }: {
  model: NavigatorModel; onChoose: (index: number, cell: GridCell) => void; children?: ComponentChildren;
}) {
  const title = useRef<HTMLHeadingElement>(null);
  useLayoutEffect(() => { title.current?.focus({ preventScroll: true }); }, []);
  return <div class={model.parts ? 'ReviewPage ReviewPage--parts' : 'ReviewPage'}>
    <h2 class="ReviewPage__title" ref={title} tabIndex={-1}>{text.reviewTitle}</h2>
    <p class="ReviewPage__guidance">{model.parts ? text.reviewGuidanceParts : text.reviewGuidance}</p>
    <section class="ReviewCard" aria-labelledby="review-card-title">
      <div class="ReviewCard__head">
        <h3 class="ReviewCard__title" id="review-card-title">{model.title}</h3>
        <Legend entries={model.parts ? PARTS_REVIEW_LEGEND : REVIEW_LEGEND} parts={model.parts} />
      </div>
      <QuestionGrid cells={model.cells} label={model.title} showCurrent={false}
        onChoose={cell => onChoose(cell.index, cell)} />
      <GridGroups groups={model.groups} showCurrent={false} onChoose={cell => onChoose(cell.index, cell)} />
    </section>
    {children}
  </div>;
}

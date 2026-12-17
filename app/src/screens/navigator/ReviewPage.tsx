import { useLayoutEffect, useRef } from 'preact/hooks';
import type { QuestionPackage } from '../../engine';
import { useDispatch, useEngineState } from '../../shell/hooks';
import { text } from '../../text/catalogue';
import { Legend, REVIEW_LEGEND } from './Legend';
import { navigatorModel, sameNavigator } from './model';
import { QuestionGrid } from './QuestionGrid';
import './navigator.css';

/**
 * The Section I review page (S4; UI-REVIEW-01 to UI-REVIEW-05, DEC-44, DEC-45), drawn in the frame's content band:
 * the centred title and our guidance, then a card with the section heading, the no-answer and marked legend and
 * the full grid. Each cell opens its question through the engine. The footer (Back, and Next as the practice
 * options allow) is the frame's (DEC-46, DEC-25). The title takes focus when the page opens so the change of
 * screen is announced.
 */
export function ReviewPage({ questions }: { questions: QuestionPackage }) {
  const model = useEngineState(state => navigatorModel(state, questions), sameNavigator);
  const dispatch = useDispatch();
  const title = useRef<HTMLHeadingElement>(null);
  useLayoutEffect(() => { title.current?.focus({ preventScroll: true }); }, []);
  if (!model) return null;
  return <div class="ReviewPage">
    <h2 class="ReviewPage__title" ref={title} tabIndex={-1}>{text.reviewTitle}</h2>
    <p class="ReviewPage__guidance">{text.reviewGuidance}</p>
    <section class="ReviewCard" aria-labelledby="review-card-title">
      <div class="ReviewCard__head">
        <h3 class="ReviewCard__title" id="review-card-title">{model.title}</h3>
        <Legend entries={REVIEW_LEGEND} />
      </div>
      <QuestionGrid cells={model.cells} label={model.title} showCurrent={false}
        onChoose={cell => { dispatch({ type: 'goToQuestion', index: cell.index }); }} />
    </section>
  </div>;
}

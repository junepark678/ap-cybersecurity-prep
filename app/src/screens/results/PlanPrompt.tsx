import { annotationsFor, planScope, planSurface, type AnnotationStore } from '../../annotations';
import type { VersionedQuestions } from '../../content/types';
import { PlanBlocks, type FigureSource } from '../../render';
import { paragraphs } from '../../render/versioned-plan';
import { t, text } from '../../text/catalogue';
import { domId } from './model';
import type { FrqCriterion } from './plan-results';

/**
 * A written question's prompt, to read. Its saved highlights are painted where a store is given, and nothing reopens
 * them here (ADR 0007). A passage (#373) comes first, as in the review, with its figures (ADR 0008) and its own
 * surface's highlights. A written part's stem (#360) is drawn outside the stem surface, so it has none; the rubric and
 * the worked answer are not annotatable.
 */
export function PlanPrompt({ prompt, id, scope, figures, highlights }: {
  prompt: VersionedQuestions['items'][number]; id: string; scope: string; figures?: FigureSource; highlights?: AnnotationStore;
}) {
  const layer = (surface: string) => highlights ? { ...annotationsFor(highlights, planScope(id, surface)), reopen: false } : undefined;
  return <>
    {prompt.passage ? <div class="PlanMark__passage" data-passage={id}>
      <h5 class="PlanMark__partTitle">{text.planReviewPassage}</h5>
      <PlanBlocks blocks={prompt.passage} scope={domId(scope, 'passage', id)} figures={figures} annotations={layer(planSurface.passage)} />
    </div> : null}
    <PlanBlocks blocks={prompt.stem} scope={domId(scope, 'stem', id)} figures={figures} annotations={layer(planSurface.stem)} />
    {prompt.parts?.map(part => <div class="PlanMark__part" key={part.part} data-part={part.part}>
      <h5 class="PlanMark__partTitle">{t('paperPart', { part: part.part })}</h5>
      <PlanBlocks blocks={part.stem} scope={domId(scope, 'part', id, part.part)} figures={figures} />
    </div>)}
  </>;
}

/** A criterion's earning and non-earning example, each with its verdict. */
export function CriterionExamples({ feedback, scope }: { feedback: NonNullable<FrqCriterion['feedback']>; scope: string }) {
  const entries = [
    ['earning', text.planMarkEarningExample, feedback.examples.earning],
    ['not-earning', text.planMarkNonEarningExample, feedback.examples.not_earning],
  ] as const;
  return <dl class="PlanMark__examples">{entries.map(([id, label, { response, verdict }]) => <div key={id} data-example={id}>
    <dt>{label}</dt>
    <dd><PlanBlocks blocks={paragraphs([response, verdict])} scope={domId(scope, id)} /></dd>
  </div>)}</dl>;
}

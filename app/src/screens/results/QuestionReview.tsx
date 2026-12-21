import { useState } from 'preact/hooks';
import { annotationsFor, planScope, planSurface, type AnnotationStore } from '../../annotations';
import { Disclosure, Tabs, tabPanel } from '../../components';
import type { SubjectDomain } from '../../content/subject';
import type { VersionedQuestions } from '../../content/types';
import type { NumericGrader } from '../../engine/plan';
import { PlanBlocks, type FigureSource } from '../../render';
import { paragraphs } from '../../render/versioned-plan';
import { t, text } from '../../text/catalogue';
import { numericKeyText, shownEntry } from './numeric-review';
import type { ReviewItem, ReviewPart } from './plan-results';

/**
 * The question review of a finished raw-tallies sitting (#373): each question of each module on the path, how it went
 * (correct, incorrect, omitted, or unscored for a pretest question), its domain and skill, the answer given beside the
 * key, and on request the passage, the question with its choices and the worked explanation. Only the modules the
 * sitting took are listed. Nothing here can change the attempt: the passage and the stem paint the student's saved
 * highlights to read, and nothing reopens them (ADR 0007).
 */

const PARTS = 'plan-review';
const COMPACT = 'compact';
const data = (name: string, value: string) => ({ [`data-${name}`]: value });
const domId = (...parts: string[]) => parts.join('-');
type Question = VersionedQuestions['items'][number];

function outcomeText(entry: ReviewItem) {
  switch (entry.outcome) {
    case 'correct': return text.planReviewCorrect;
    case 'incorrect': return text.planReviewIncorrect;
    case 'blank': return text.planReviewOmitted;
    default: return text.planReviewUnscored;
  }
}

/** The item's domain and skill by their profile names, or that it names none. */
function categoryText(entry: ReviewItem, domains: readonly SubjectDomain[]) {
  const domain = domains.find(candidate => candidate.id === entry.item.domain);
  if (!domain) return text.summaryNoDomain;
  const skill = domain.skills.find(candidate => candidate.id === entry.item.skill);
  return skill ? t('planReviewCategory', { domain: domain.label, skill: skill.label }) : t('planReviewDomainOnly', { domain: domain.label });
}

/**
 * The answer as it was given. A numeric entry shows exactly what was typed: each white-space character is drawn as a
 * mark and read as "space", since the grader counts it, and an entry the grader refused says why in the field's words.
 */
function Response({ entry, grader }: { entry: ReviewItem; grader: NumericGrader }) {
  const { response } = entry;
  if (typeof response !== 'string' || !response.trim()) return <>{text.planReviewNoAnswer}</>;
  if (entry.item.kind !== 'numeric') return <>{response}</>;
  const { runs, problem } = shownEntry(response, grader);
  return <>
    <span class="PlanReview__entry">{runs.map(({ text: run, space }, index) => space
      ? [...run].map((_, at) => <span key={`${index}-${at}`} class="PlanReview__space"><span class="PlanReview__hidden">{text.planReviewSpace}</span></span>)
      : <span key={index}>{run}</span>)}</span>
    {problem ? <span class="PlanReview__problem" {...data('figure', 'review-problem')}>{problem}</span> : null}
  </>;
}

function Key({ entry, grader }: { entry: ReviewItem; grader: NumericGrader }) {
  const { key } = entry;
  if (key === null) return <>{text.planReviewNoKey}</>;
  if (entry.item.kind !== 'numeric') return <>{typeof key === 'string' ? key : key[0]}</>;
  const { accepts, rounding } = numericKeyText(key, grader);
  return <>
    {accepts}
    {rounding.map(note => <span key={note} class="PlanReview__keyNote" {...data('figure', 'review-key-rounding')}>{note}</span>)}
  </>;
}

function Entry({ entry, question, letters, domains, grader, figures, highlights }: {
  entry: ReviewItem; question: Question | undefined; letters: readonly string[]; domains: readonly SubjectDomain[];
  grader: NumericGrader; figures?: FigureSource; highlights: AnnotationStore;
}) {
  const [open, setOpen] = useState(false);
  const { id, number } = entry.item;
  const saved = (surface: string) => ({ ...annotationsFor(highlights, planScope(id, surface)), reopen: false });
  const detail = domId('review-detail', id);
  const titleId = domId('review-title', id);
  return <li class="PlanReview__item" {...data('review', id)} {...data('outcome', entry.outcome ?? 'unscored')} aria-labelledby={titleId}>
    <div class="PlanReview__head">
      <h4 class="PlanReview__title" id={titleId}>{t('planReviewQuestion', { number })}</h4>
      <span class="PlanReview__outcome" {...data('figure', 'review-outcome')}>{outcomeText(entry)}</span>
    </div>
    <p class="PlanReview__category" {...data('figure', 'review-category')}>{categoryText(entry, domains)}</p>
    <dl class="PlanReview__answers">
      <div><dt>{text.planReviewYourAnswer}</dt><dd {...data('figure', 'review-response')}><Response entry={entry} grader={grader} /></dd></div>
      <div><dt>{text.planReviewKey}</dt><dd {...data('figure', 'review-key')}><Key entry={entry} grader={grader} /></dd></div>
    </dl>
    <Disclosure open={open} onToggle={() => setOpen(!open)} controls={detail} label={t(open ? 'planReviewHideName' : 'planReviewShowName', { number })}>
      {open ? text.planReviewHide : text.planReviewShow}
    </Disclosure>
    <div id={detail} class="PlanReview__detail" hidden={!open} role="region" aria-label={t('planReviewDetail', { number })}>
      {open && question ? <>
        {question.passage ? <section class="PlanReview__block" aria-labelledby={domId('review-passage', id)}>
          <h5 id={domId('review-passage', id)}>{text.planReviewPassage}</h5>
          <PlanBlocks blocks={question.passage} scope={domId('review-passage-blocks', id)} figures={figures}
            annotations={saved(planSurface.passage)} />
        </section> : null}
        <section class="PlanReview__block" aria-labelledby={domId('review-question', id)}>
          <h5 id={domId('review-question', id)}>{text.planReviewQuestionHeading}</h5>
          <PlanBlocks blocks={question.stem} scope={domId('review-stem', id)} figures={figures} annotations={saved(planSurface.stem)} />
          {question.options ? <ol class="PlanReview__options">{question.options.map((option, index) => {
            const letter = letters[index];
            const chosen = entry.response === letter;
            const keyed = entry.key === letter;
            return <li key={letter} class="PlanReview__option" {...data('option', letter)} {...data('chosen', String(chosen))} {...data('keyed', String(keyed))}>
              <span class="PlanReview__letter">{letter}</span>
              <PlanBlocks blocks={paragraphs([option])} scope={domId('review-option', id, letter)} />
              {keyed ? <span class="PlanReview__mark">{text.planReviewKeyMark}</span> : null}
              {chosen ? <span class="PlanReview__mark">{text.planReviewChosenMark}</span> : null}
            </li>;
          })}</ol> : null}
        </section>
        <section class="PlanReview__block" aria-labelledby={domId('review-worked', id)}>
          <h5 id={domId('review-worked', id)}>{text.planReviewWorked}</h5>
          {entry.worked === null ? <p>{text.planReviewNoWorked}</p>
            : <PlanBlocks blocks={paragraphs([entry.worked])} scope={domId('review-worked-blocks', id)} class="PlanMark__answer" />}
        </section>
      </> : null}
    </div>
  </li>;
}

export function QuestionReview({ parts, questions, letters, domains, grader, figures, highlights }: {
  parts: readonly ReviewPart[]; questions: ReadonlyMap<string, VersionedQuestions>; letters: readonly string[];
  domains: readonly SubjectDomain[]; grader: NumericGrader;
  /** The package the prompts' figures come from (ADR 0008). */
  figures?: FigureSource;
  /** The attempt's highlights and notes, painted to read (ADR 0007). */
  highlights: AnnotationStore;
}) {
  // The tab opens on the first module each time; which module was open is not kept once the tab closes.
  const [selected, setSelected] = useState(parts[0]?.module ?? '');
  return <div class="PlanReview">
    <p class="PlanReview__intro">{text.planReviewIntro}</p>
    <Tabs label={text.planReviewModules} prefix={PARTS} size={COMPACT} selected={selected} onSelect={setSelected}
      tabs={parts.map(part => ({ id: part.module, label: t('sectionTitle', { label: part.label }) }))} />
    {parts.map(part => <div key={part.module} {...tabPanel(PARTS, part.module, selected)} {...data('section', part.label)}>
      {part.module === selected ? <ol class="PlanReview__list">{part.items.map(entry =>
        <Entry key={entry.item.id} entry={entry} letters={letters} domains={domains} grader={grader} figures={figures} highlights={highlights}
          question={questions.get(part.module)?.items.find(item => item.id === entry.item.id)} />)}</ol> : null}
    </div>)}
  </div>;
}

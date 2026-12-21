import { useCallback, useEffect, useMemo, useRef, useState } from 'preact/hooks';
import { annotationsFor, planAnnotationStore, planScope, planSurface, type AnnotationStore } from '../../annotations';
import { Disclosure, Segmented, Tabs, tabIds, tabPanel } from '../../components';
import type { VersionedAnswers, VersionedQuestions } from '../../content/types';
import { numericGraderOf, type PlanSession, type PlanState } from '../../engine/plan-session';
import { PlanBlocks, type FigureSource } from '../../render';
import { paragraphs } from '../../render/versioned-plan';
import { t, text } from '../../text/catalogue';
import { planBreakdown } from './breakdown';
import { planResultsModel, type FrqCriterion, type FrqView } from './plan-results';
import { QuestionReview } from './QuestionReview';
import { Summary } from './Summary';
import './PlanResults.css';

const VIEWS = 'plan-results';
const MARKS = 'plan-mark';
const COMPACT = 'compact';
const SUMMARY = 'summary';
const MARK = 'mark';
const REVIEW = 'review';
type Judgment = 'earned' | 'not' | 'unjudged';
const toJudgment = (decision: FrqCriterion['decision']): Judgment => decision === 1 ? 'earned' : decision === 0 ? 'not' : 'unjudged';
const toDecision = (judgment: Judgment): 0 | 1 | null => judgment === 'earned' ? 1 : judgment === 'not' ? 0 : null;
const CHOICES = [
  { value: 'earned', label: text.planMarkEarned, tone: 'positive' },
  { value: 'not', label: text.planMarkNotEarned, tone: 'negative' },
  { value: 'unjudged', label: text.planMarkUnjudged, tone: 'neutral' },
] as const;

/** Hooks for the browser tests: a figure's name, or a data attribute whose value is never shown. */
const data = (name: string, value: string) => ({ [`data-${name}`]: value });
const pendingKey = (id: string, criterion: string) => `${id}\u0000${criterion}`;
const domId = (...parts: string[]) => parts.join('-');

type Loaded = { answers: Map<string, VersionedAnswers>; questions: Map<string, VersionedQuestions> };
type Shown = (id: string, criterion: string, decision: FrqCriterion['decision']) => FrqCriterion['decision'];
type Judge = (id: string, criterion: string, value: 0 | 1 | null) => Promise<boolean>;

function Response({ frq }: { frq: FrqView }) {
  const { response } = frq;
  // A handwritten question in written parts (#360): each part's completion mark, in the question's order.
  if (frq.item.kind === 'paper' && frq.item.parts) {
    const done = Array.isArray(response) ? response as readonly string[] : [];
    return <ul class="PlanMark__parts">{frq.item.parts.map(part => <li key={part} data-part={part} data-done={done.includes(part) ? '' : undefined}>
      {t(done.includes(part) ? 'planMarkPartDone' : 'planMarkPartNot', { part })}
    </li>)}</ul>;
  }
  if (frq.item.kind === 'paper') return <p>{response === true ? text.planMarkPaperDone : text.planMarkPaperNot}</p>;
  const written = response && typeof response === 'object' && 'paragraphs' in response
    ? response.paragraphs.map(paragraph => paragraph.runs.map(run => run.text).join('')).join('\n') : typeof response === 'string' ? response : '';
  return written.trim() ? <p class="PlanMark__written">{written}</p> : <p>{text.planMarkNoResponse}</p>;
}

/** What the judgments so far add up to, from the accepted state: every criterion of every written question. */
function progressOf(frqs: readonly FrqView[]) {
  const total = frqs.reduce((sum, frq) => sum + (frq.criteria?.length ?? 0), 0);
  const decided = frqs.reduce((sum, frq) => sum + frq.decided, 0);
  return { decided, total, done: total > 0 && decided === total && frqs.every(frq => frq.criteria !== null) };
}

function CriterionExamples({ feedback, scope }: { feedback: NonNullable<FrqCriterion['feedback']>; scope: string }) {
  const entries = [
    ['earning', text.planMarkEarningExample, feedback.examples.earning],
    ['not-earning', text.planMarkNonEarningExample, feedback.examples.not_earning],
  ] as const;
  return <dl class="PlanMark__examples">{entries.map(([id, label, { response, verdict }]) => <div key={id} data-example={id}>
    <dt>{label}</dt>
    <dd><PlanBlocks blocks={paragraphs([response, verdict])} scope={domId(scope, id)} /></dd>
  </div>)}</dl>;
}

function Question({ frq, prompt, figures, onJudge, shown, saving, highlights }: {
  frq: FrqView; prompt: VersionedQuestions['items'][number] | undefined; figures?: FigureSource; onJudge: Judge; shown: Shown; saving: boolean;
  highlights: AnnotationStore;
}) {
  const [worked, setWorked] = useState(false);
  const part = t('planModule', { number: frq.part });
  const key = frq.item.id;
  const total = frq.criteria?.length ?? 0;
  return <div class="PlanMark" {...data('question', key)}>
    {frq.item.subject !== null ? <p class="PlanMark__subject">{t('planMarkSubject', { subject: frq.item.subject })}</p>
      : !frq.criteria?.[0]?.feedback ? <p class="PlanMark__subject">{text.planMarkNoSubject}</p> : null}
    <section class="PlanMark__block" aria-labelledby={domId('mark-prompt', key)}>
      <h4 id={domId('mark-prompt', key)}>{text.planMarkPrompt}</h4>
      {/* The prompt's saved highlights, painted to read: nothing reopens them here (ADR 0007). A passage (#373) comes
          first, as in the review, with its figures (ADR 0008) and its own surface's highlights. A written part's stem
          (#360) is drawn outside the stem surface, so it has none; the rubric and the worked answer are not annotatable. */}
      {prompt?.passage ? <div class="PlanMark__passage" data-passage={key}>
        <h5 class="PlanMark__partTitle">{text.planReviewPassage}</h5>
        <PlanBlocks blocks={prompt.passage} scope={domId('mark-passage', key)} figures={figures}
          annotations={{ ...annotationsFor(highlights, planScope(key, planSurface.passage)), reopen: false }} />
      </div> : null}
      {prompt ? <PlanBlocks blocks={prompt.stem} scope={domId('mark-stem', key)} figures={figures}
        annotations={{ ...annotationsFor(highlights, planScope(key, planSurface.stem)), reopen: false }} /> : null}
      {prompt?.parts?.map(part => <div class="PlanMark__part" key={part.part} data-part={part.part}>
        <h5 class="PlanMark__partTitle">{t('paperPart', { part: part.part })}</h5>
        <PlanBlocks blocks={part.stem} scope={domId('mark-part', key, part.part)} figures={figures} />
      </div>)}
    </section>
    <section class="PlanMark__block" aria-labelledby={domId('mark-response', key)}>
      <h4 id={domId('mark-response', key)}>{text.planMarkResponse}</h4>
      <Response frq={frq} />
    </section>
    <section class="PlanMark__block" aria-labelledby={domId('mark-criteria', key)}>
      <h4 id={domId('mark-criteria', key)}>{text.planMarkCriteria}</h4>
      {frq.criteria === null ? <p>{text.planMarkNoRubric}</p> : <>
        <ol class="PlanMark__criteria">{frq.criteria.map((criterion, index) => <li key={criterion.id} class="PlanMark__criterion"
          {...data('criterion', criterion.id)} {...data('judgment', toJudgment(criterion.decision))}>
          <div class="PlanMark__rule">
            <span class="PlanMark__number">{t('planMarkCriterion', { number: index + 1 })}</span>
            <span class="PlanMark__points">{criterion.points === 1 ? text.planMarkCriterionPointOne : t('planMarkCriterionPoints', { points: criterion.points })}</span>
            {criterion.feedback ? <p class="PlanMark__tags">
              <span>{t('paperPart', { part: criterion.feedback.part })}</span>
              <span>{t('rubricUnit', { unit: criterion.feedback.unit })}</span>
              <span>{t('planMarkSkillGroup', { group: criterion.feedback.skill_group })}</span>
            </p> : null}
            {/* The criterion is answer content: its formulas are drawn as MathML, as the prompt's are (ADR 0005). */}
            <PlanBlocks blocks={paragraphs([criterion.text])} scope={domId('mark-criterion', key, criterion.id)} class="PlanMark__text" />
            {criterion.feedback ? <CriterionExamples feedback={criterion.feedback} scope={domId('mark-examples', key, criterion.id)} /> : null}
          </div>
          <Segmented name={domId('judge', key, criterion.id)} size={COMPACT} hideLegend
            legend={criterion.feedback
              ? t('planMarkPartCriterionName', { number: index + 1, part, question: frq.item.number, writtenPart: criterion.feedback.part })
              : t('planMarkCriterionName', { number: index + 1, part, question: frq.item.number })}
            options={CHOICES} value={toJudgment(shown(key, criterion.id, criterion.decision))}
            onChange={judgment => { void onJudge(key, criterion.id, toDecision(judgment)); }} />
        </li>)}</ol>
        <p class="PlanMark__subtotal" {...data('figure', 'question-points')}>
          {saving ? text.planMarkSavingFigure : frq.complete ? t('planMarkQuestionPoints', { points: frq.earned, total: frq.possible })
            : t('planMarkQuestionProgress', { decided: frq.decided, total })}
        </p>
      </>}
    </section>
    <section class="PlanMark__block PlanMark__worked">
      <Disclosure open={worked} onToggle={() => setWorked(!worked)} controls={domId('worked', key)}>
        {worked ? text.planMarkWorkedHide : text.planMarkWorkedShow}
      </Disclosure>
      <div id={domId('worked', key)} hidden={!worked} aria-label={text.planMarkWorked} role="region">
        {worked ? frq.worked === null ? <p>{text.planMarkNoWorked}</p>
          : <PlanBlocks blocks={paragraphs([frq.worked])} scope={domId('mark-worked', key)} class="PlanMark__answer" /> : null}
      </div>
    </section>
  </div>;
}

function Marking({ frqs, questions, figures, state, selected, onSelect, onJudge, shown, saving, onSummary }: {
  frqs: FrqView[]; questions: Loaded['questions']; figures?: FigureSource; state: PlanState; selected: string; onSelect: (id: string) => void;
  onJudge: Judge; shown: Shown; saving: boolean; onSummary: () => void;
}) {
  const progress = progressOf(frqs);
  const { decided, total: criteria } = progress;
  // What is judged is what the session has accepted: while a save is outstanding none of it is claimed.
  const done = !saving && progress.done;
  const promptOf = (frq: FrqView) => questions.get(frq.module)?.items.find(item => item.id === frq.item.id);
  const highlights = useMemo(() => planAnnotationStore(state.items), [state.items]);
  const heading = useRef<HTMLHeadingElement>(null);
  const summaryLink = useCallback((link: HTMLAnchorElement | null) => {
    if (!link) return;
    // A judgment can remove the link while it has focus. The ref cleanup runs before the link leaves the DOM.
    return () => {
      if (link.ownerDocument.activeElement === link) heading.current?.focus();
    };
  }, []);
  return <div class="PlanMarking" data-judged={String(Object.keys(state.decisions).length)}>
    <div class="PlanMarking__progress">
      <h3 ref={heading} tabIndex={-1}>{text.planMarkQuestions}</h3>
      <p {...data('figure', 'mark-progress')}>
        {saving ? text.planMarkSavingFigure : t('planMarkProgress', { decided, total: criteria })}{done ? <span> {text.planMarkDone}</span> : null}
      </p>
      {done ? <a ref={summaryLink} href={`#${tabIds(VIEWS, SUMMARY).tab}`} onClick={event => { event.preventDefault(); onSummary(); }}>{text.planMarkSummary}</a> : null}
    </div>
    <Tabs label={text.planMarkQuestions} prefix={MARKS} size={COMPACT} selected={selected} onSelect={onSelect}
      tabs={frqs.map(frq => ({
        id: frq.item.id,
        name: saving ? t('planMarkTab', { part: t('planModule', { number: frq.part }), number: frq.item.number })
          : t('planMarkTabName', { part: t('planModule', { number: frq.part }), number: frq.item.number, decided: frq.decided, total: frq.criteria?.length ?? 0 }),
        label: <><span>{t('planMarkTab', { part: t('planModule', { number: frq.part }), number: frq.item.number })}</span>
          <span class="PlanMark__count" aria-hidden={saving ? 'true' : undefined}>{saving ? text.planMarkSavingCount : t('planMarkTabCount', { decided: frq.decided, total: frq.criteria?.length ?? 0 })}</span></>
      }))} />
    {frqs.map(frq => <div key={frq.item.id} {...tabPanel(MARKS, frq.item.id, selected)}>
      {frq.item.id === selected ? <Question frq={frq} prompt={promptOf(frq)} figures={figures} onJudge={onJudge} shown={shown} saving={saving}
        highlights={highlights} /> : null}
    </div>)}
  </div>;
}

/**
 * The results of a finished plan sitting (#361): the summary any profile's score provider draws, and a second view
 * for judging each written question criterion by criterion. A judgment is a `judge` command the session saves with
 * the attempt, so it survives leaving, restoring, export and import, and it belongs to this attempt alone. The
 * totals, the practice composite among them, stay withheld until every criterion is judged.
 */
export function PlanResults({ session, state, onJudge, figures }: { session: PlanSession; state: PlanState; onJudge: Judge; figures?: FigureSource }) {
  // A judgment is not part of the sitting until the session accepts it, and the save can take a while. Until every
  // outstanding one has settled the totals could be of a decision the student has already changed, so they are not
  // shown. The radio shows the choice meanwhile, so the control does not spring back; it follows the session once the
  // save settles, which is also how a refused one reverts.
  const [chosen, setChosen] = useState<Record<string, { value: 0 | 1 | null; count: number }>>({});
  const pending = Object.keys(chosen).length > 0;
  // When every outstanding judgment has been accepted the live region says where the marking stands, so completion is
  // announced to someone whose focus stays on the radio. A refusal or a failed save announces nothing: the sitting's own
  // messages say so, and no success is claimed for what was not kept.
  const [settled, setSettled] = useState(false);
  const episode = useRef({ outstanding: 0, refused: false });
  const judge: Judge = async (id, criterion, value) => {
    const key = pendingKey(id, criterion);
    const now = episode.current;
    now.outstanding++;
    setSettled(false);
    setChosen(current => ({ ...current, [key]: { value, count: (current[key]?.count ?? 0) + 1 } }));
    let accepted = false;
    try { return accepted = await onJudge(id, criterion, value); }
    finally {
      if (!accepted) now.refused = true;
      if (--now.outstanding === 0) {
        setSettled(!now.refused);
        now.refused = false;
      }
      setChosen(current => {
        const { [key]: entry, ...rest } = current;
        return entry && entry.count > 1 ? { ...current, [key]: { ...entry, count: entry.count - 1 } } : rest;
      });
    }
  };
  const shown = (id: string, criterion: string, decision: FrqCriterion['decision']) => {
    const entry = chosen[pendingKey(id, criterion)];
    return entry ? entry.value : decision;
  };
  const [loaded, setLoaded] = useState<Loaded | 'failed' | null>(null);
  const [view, setView] = useState(SUMMARY);
  // Which written question is open stays with the results, so going to the summary and back returns to it.
  const [question, setQuestion] = useState('');
  useEffect(() => {
    let current = true;
    void Promise.all([session.results(), session.reviewQuestions()]).then(([answers, questions]) => {
      if (current) setLoaded(answers && questions ? { answers: new Map(answers), questions: new Map(questions) } : 'failed');
    }, () => { if (current) setLoaded('failed'); });
    return () => { current = false; };
  }, [session]);

  const { visited, routes, items, decisions, times } = state;
  const numericGrader = numericGraderOf(state);
  const results = useMemo(() => {
    if (!loaded || loaded === 'failed') return loaded;
    try {
      const model = planResultsModel({
        manifest: session.manifest, ...loaded, visited, routes, items, decisions, numericGrader, options: session.options, times
      });
      return { model, breakdown: planBreakdown(model.input), questions: loaded.questions };
    } catch { return 'failed' as const; }
  }, [session, loaded, visited, routes, items, decisions, numericGrader, times]);
  const highlights = useMemo(() => planAnnotationStore(items), [items]);

  if (results === null) return <p role="status">{text.planResultsLoading}</p>;
  if (results === 'failed') return <p role="alert">{text.planResultsError}</p>;
  const { model, breakdown, questions } = results;
  // The question review (#373) belongs to raw-tallies forms, whose keyed questions are the whole result.
  const reviewing = breakdown.scoring === 'raw-tallies' && model.review.some(part => part.items.length > 0);
  const progress = progressOf(model.frqs);
  const announcement = `${t('planMarkProgress', { decided: progress.decided, total: progress.total })}.${progress.done ? ` ${text.planMarkDone}` : ''}`;
  const choose = (id: string) => {
    setView(id);
    document.getElementById(tabIds(VIEWS, id).tab)?.focus();
  };
  return <section class="PlanResults" aria-labelledby="plan-results-title" {...data('results', 'plan')}>
    <h2 id="plan-results-title">{text.planResultsTitle}</h2>
    {/* One live region for both views, always present so a change in it is announced wherever the student is. */}
    {/* The shell can repeat the save alert on Linux, where Orca misses the page's alert.
        In the browser only the existing alert speaks the error and offers Retry. */}
    <p class="PlanResults__saving" role="status" {...data('figure', 'saving')}
      data-save-error={state.saveFailed && !pending ? text.planSaveError : undefined}>
      {pending ? text.planResultsPending : settled && !state.saveFailed ? announcement : ''}
    </p>
    <Tabs label={text.resultsViews} prefix={VIEWS} selected={view} onSelect={setView}
      tabs={[{ id: SUMMARY, label: text.resultsTabSummary }, ...(model.frqs.length ? [{ id: MARK, label: text.planResultsTabMark }] : []),
        ...(reviewing ? [{ id: REVIEW, label: text.resultsTabReview }] : [])]} />
    <section {...tabPanel(VIEWS, SUMMARY, view)} class="PlanResults__panel">
      {pending ? <p {...data('figure', 'summary-pending')}>{text.planResultsPending}</p>
        : <Summary breakdown={breakdown} onScoring={() => { if (model.frqs.length) choose(MARK); }} />}
    </section>
    {model.frqs.length ? <section {...tabPanel(VIEWS, MARK, view)} class="PlanResults__panel">
      {view === MARK ? <Marking frqs={model.frqs} questions={questions} figures={figures} state={state} onJudge={judge} shown={shown} saving={pending} onSummary={() => choose(SUMMARY)}
        selected={model.frqs.some(frq => frq.item.id === question) ? question : model.frqs[0]?.item.id ?? ''} onSelect={setQuestion} /> : null}
    </section> : null}
    {reviewing ? <section {...tabPanel(VIEWS, REVIEW, view)} class="PlanResults__panel">
      {view === REVIEW ? <QuestionReview parts={model.review} questions={questions} letters={model.input.subject.letters}
        domains={model.input.subject.domains} grader={model.numericGrader} figures={figures} highlights={highlights} /> : null}
    </section> : null}
  </section>;
}

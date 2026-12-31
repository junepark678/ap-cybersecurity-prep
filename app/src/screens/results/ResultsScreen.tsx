import type { ComponentChildren } from 'preact';
import { useLayoutEffect, useMemo, useRef, useState } from 'preact/hooks';
import { Pill, Tabs, tabIds, tabPanel, useExportConfirmation, type ExportSource, type SaveState } from '../../components';
import type { ExamAnswers } from '../../content/types';
import type { Attempt, Decision, QuestionPackage, Results } from '../../engine';
import { useDispatch, useEngineState } from '../../shell/hooks';
import { t, text } from '../../text/catalogue';
import { NO_FILTERS, reviewItems, scoringModel, summaryModel, type ReviewFilters } from './model';
import { Review } from './Review';
import { SectionTwoCopy } from './GradingCopy';
import { useGradingPrint } from './grading-print';
import { Scoring } from './Scoring';
import { cyberBreakdown } from './breakdown';
import { Summary } from './Summary';
import './Results.css';

export type ResultsView = 'summary' | 'review' | 'scoring';
const VIEWS = 'results';

export interface ResultsScreenProps {
  questions: QuestionPackage;
  /** The validated answers the session loaded for this visit; released when Results is left. */
  answers: ExamAnswers;
  /** "Practice Exam N" (R14) or the package's own title. */
  form: string;
  /** The storage binding's status for this attempt (DEC-30): saved only once storage accepted the write. */
  saveStatus: SaveState;
  /** The attempt's export, offered with a save warning. */
  file?: ExportSource;
  onRetrySave: () => void;
  /** Return to Home: a save is requested and Home focuses this attempt's Results (DEC-31, B3.1). */
  onHome: () => void;
  onPrint?: () => void;
  /** The read-only notice of a superseded window. */
  notice?: ComponentChildren;
}

function SaveNotice({ status, file, onRetry }: { status: SaveState; file?: ExportSource; onRetry: () => void }) {
  const { trigger, dialog } = useExportConfirmation(file);
  const notice = status === 'failed' || status === 'unavailable'
    ? <div class="ResultsNotice ResultsNotice--warning" role="alert" data-save={status}>
      <p>{status === 'failed' ? text.resultsSaveFailed : text.resultsSaveUnavailable}</p>
      {status === 'failed' ? <Pill variant="secondary" size="nav" onClick={onRetry}>{text.saveRetry}</Pill> : null}
      {trigger}
    </div>
    : <p class="ResultsNotice ResultsNotice--quiet" role="status" data-save={status ?? undefined}>
      {status === 'saved' ? text.resultsSaved : status === 'pending' ? text.resultsSaving : null}
    </p>;
  return <>{notice}{dialog}</>;
}

/**
 * Results (B3.7; docs/decisions/practice-and-results.md): our own screen, opened from a finished attempt on Home. A
 * header names the form, the student and the attempt, with the two prints and Return to Home; three tabs hold the
 * summary, the read-only question review and Section II self-scoring. Every figure is the engine's, rebuilt from the
 * validated answers on each opening; judgments are `scoreCriterion` commands the storage binding saves with the
 * attempt. Print summary prints the summary alone, with the no-official-scale statement; Print Section II for grading
 * prints every response with its guidelines, for someone to score by hand (GradingCopy.tsx).
 */
export function ResultsScreen({ questions, answers, form, saveStatus, file, onRetrySave, onHome, onPrint, notice }: ResultsScreenProps) {
  const attempt = useEngineState(state => state.attempt, Object.is) as Attempt;
  const results = useEngineState(state => state.attempt?.results ?? null, Object.is) as Results;
  const readOnly = useEngineState(state => state.readOnly);
  const dispatch = useDispatch();
  const [view, setView] = useState<ResultsView>('summary');
  const [filters, setFilters] = useState<ReviewFilters>(NO_FILTERS);
  const [current, setCurrent] = useState<number | null>(null);
  const heading = useRef<HTMLHeadingElement>(null);
  useLayoutEffect(() => { heading.current?.focus(); }, []);

  const summary = useMemo(() => summaryModel(attempt, results, questions), [attempt, results, questions]);
  // The legacy lens's provider (#341): cyber-70-30 over the engine's own results.
  const breakdown = useMemo(() => cyberBreakdown(summary), [summary]);
  const items = useMemo(() => reviewItems(attempt, questions, answers), [attempt, questions, answers]);
  const parts = useMemo(() => scoringModel(attempt, results, questions, answers), [attempt, results, questions, answers]);
  const grading = useGradingPrint();
  const decide = (criterion: string, value: Decision) => { dispatch({ type: 'scoreCriterion', criterion, value }); };
  const openView = (id: ResultsView) => {
    setView(id);
    document.getElementById(tabIds(VIEWS, id).tab)?.focus();
  };
  const tabs = [
    { id: 'summary', label: text.resultsTabSummary },
    { id: 'review', label: text.resultsTabReview },
    { id: 'scoring', label: text.resultsTabScoring },
  ];
  return <main class="Results" data-view={view}>
    {notice}
    <header class="Results__header">
      <div class="Results__headerInner">
        <div class="Results__titles">
          <p class="Results__form">{form}</p>
          <h1 class="Results__title" ref={heading} tabIndex={-1}>{text.resultsTitle}</h1>
          <p class="Results__who">
            <span class="Results__name">{attempt.studentName}</span>
            <span class="Results__attempt">{t('resultsAttempt', { id: attempt.id })}</span>
          </p>
        </div>
        <div class="Results__actions" onKeyDown={event => {
          // Continue here can restore focus to Print or Home before Enter is released.
          if (event.key === 'Enter' && event.repeat) event.preventDefault();
        }}>
          <Pill variant="secondary" size="nav" onClick={() => { grading.clear(); (onPrint ?? (() => window.print()))(); }}>{text.resultsPrint}</Pill>
          <Pill variant="secondary" size="nav" onClick={() => {
            void grading.print(<SectionTwoCopy parts={parts} questions={questions} form={form} name={attempt.studentName} attempt={attempt.id} />);
          }}>{text.gradingPrint}</Pill>
          <Pill variant="primary" size="nav" onClick={onHome}>{text.resultsHome}</Pill>
        </div>
      </div>
      <div class="Results__tabs"><Tabs label={text.resultsViews} prefix={VIEWS} tabs={tabs} selected={view} onSelect={id => setView(id as ResultsView)} /></div>
    </header>
    <div class="Results__body">
      <SaveNotice status={saveStatus} file={file} onRetry={onRetrySave} />
      <section {...tabPanel(VIEWS, 'summary', view)} class="Results__panel Results__panel--summary">
        <Summary breakdown={breakdown} onScoring={() => openView('scoring')} />
      </section>
      <section {...tabPanel(VIEWS, 'review', view)} class="Results__panel Results__panel--review">
        {view === 'review' ? <Review items={items} store={attempt.annotations} filters={filters} onFilters={next => { setFilters(next); }}
          current={current} onCurrent={setCurrent} /> : null}
      </section>
      <section {...tabPanel(VIEWS, 'scoring', view)} class="Results__panel Results__panel--scoring">
        {view === 'scoring' ? <Scoring parts={parts} questions={questions} store={attempt.annotations} readOnly={readOnly}
          scored={summary.scored} total={summary.criteria} onDecide={decide}
          summaryLink={<a href={`#${tabIds(VIEWS, 'summary').tab}`} onClick={event => {
            event.preventDefault();
            openView('summary');
          }}>{text.scoringSummary}</a>} /> : null}
      </section>
    </div>
  </main>;
}

import type { ComponentChildren } from 'preact';
import { useState } from 'preact/hooks';
import { annotationScope, type AnnotationStore } from '../../annotations';
import { Disclosure, Segmented, Tabs, tabPanel } from '../../components';
import type { ContentBlock } from '../../content/types';
import type { Decision, QuestionPackage } from '../../engine';
import { ResponseView } from '../../editor';
import { Blocks } from '../../render';
import { t, text } from '../../text/catalogue';
import { annotationsFor } from '../../annotations';
import { blocksOf, data, domId, inlineBlocks, notesIn, type CriterionView, type PartScoring, type SubpartView } from './model';
import { Notes } from './Review';

const PARTS = 'scoring-part';
const SOURCES = 'scoring-sources';
const COMPACT = 'compact';
/** List tones: guidance, does not earn, earns. Fixed values, never shown. */
const TONE = { info: 'info', no: 'no', yes: 'yes' } as const;
/** Radio values for the three judgments; `scoreCriterion` takes 1, 0 or null (unscored, initial or cleared). */
type Choice = 'earned' | 'not' | 'unscored';
const toChoice = (decision: Decision): Choice => decision === 1 ? 'earned' : decision === 0 ? 'not' : 'unscored';
const toDecision = (choice: Choice): Decision => choice === 'earned' ? 1 : choice === 'not' ? 0 : null;
const CHOICES = [
  { value: 'earned', label: text.scoringEarned, tone: 'positive' },
  { value: 'not', label: text.scoringNotEarned, tone: 'negative' },
  { value: 'unscored', label: text.scoringUnscored, tone: 'neutral' },
] as const;

const subLabel = (sub: string | null) => sub ? t('subpartLabel', { sub }) : '';
const layer = (store: AnnotationStore, key: string) => ({ ...annotationsFor(store, key), reopen: false });

function InlineList({ title, items, scope, exam, tone }: { title: string; items: readonly unknown[]; scope: string; exam: string; tone: string }) {
  if (!items.length) return null;
  return <section class={`Guide__list Guide__list--${tone}`}>
    <h5 class="Guide__listTitle">{title}</h5>
    <ul>{items.map((item, index) => <li key={index}>
      <Blocks blocks={inlineBlocks(item as Parameters<typeof inlineBlocks>[0])} scope={domId(scope, index)} exam={exam} />
    </li>)}</ul>
  </section>;
}

function Criterion({ part, sub, criterion, exam, readOnly, onDecide }: {
  part: string; sub: string | null; criterion: CriterionView; exam: string; readOnly: boolean; onDecide: (id: string, value: Decision) => void;
}) {
  const name = t('scoringDecisionName', { part, sub: subLabel(sub), number: criterion.number });
  return <li class={`Criterion Criterion--${toChoice(criterion.decision)}`} data-criterion={criterion.id}>
    <div class="Criterion__rule">
      <span class="Criterion__number">{t('scoringCriterion', { number: criterion.number })}</span>
      <Blocks blocks={inlineBlocks(criterion.text)} scope={domId('criterion', criterion.id.replace(/\./g, '-'))} exam={exam} class="Criterion__text" />
    </div>
    <Segmented name={domId('criterion', criterion.id)} legend={name} hideLegend size={COMPACT} disabled={readOnly}
      options={CHOICES} value={toChoice(criterion.decision)} onChange={choice => onDecide(criterion.id, toDecision(choice))} />
  </li>;
}

function Guidelines({ letter, subpart, exam, readOnly, onDecide }: {
  letter: string; subpart: SubpartView; exam: string; readOnly: boolean; onDecide: (id: string, value: Decision) => void;
}) {
  const [model, setModel] = useState(false);
  const key = `${letter}${subpart.sub ? `-${subpart.sub}` : ''}`;
  return <section class="Guide" aria-labelledby={`guide-${key}`} data-subpart={key}>
    <header class="Guide__head">
      <h4 class="Guide__title" id={`guide-${key}`}>{t('scoringSubpartTitle', { part: letter, sub: subLabel(subpart.sub) })}</h4>
      <span class="Guide__points">{subpart.points === 1 ? text.scoringPointsOne : t('scoringPoints', { points: subpart.points })}</span>
      <span class="Guide__skill">{t('scoringSkill', { skill: subpart.skill, lo: subpart.lo.join(', ') })}</span>
    </header>
    <ol class="Guide__criteria">{subpart.criteria.map(criterion =>
      <Criterion key={criterion.id} part={letter} sub={subpart.sub} criterion={criterion} exam={exam} readOnly={readOnly} onDecide={onDecide} />)}</ol>
    <InlineList title={text.scoringGuidance} items={subpart.guidance} scope={domId('guide', key, 'guidance')} exam={exam} tone={TONE.info} />
    <InlineList title={text.scoringNoEarn} items={subpart.noEarn} scope={domId('guide', key, 'noearn')} exam={exam} tone={TONE.no} />
    <InlineList title={text.scoringEarnExamples} items={subpart.earnExamples} scope={domId('guide', key, 'earn-ex')} exam={exam} tone={TONE.yes} />
    <InlineList title={text.scoringNoEarnExamples} items={subpart.noEarnExamples} scope={domId('guide', key, 'noearn-ex')} exam={exam} tone={TONE.no} />
    {subpart.notes ? <section class="Guide__list Guide__list--info">
      <h5 class="Guide__listTitle">{text.scoringNotes}</h5><p class="Guide__note">{subpart.notes}</p>
    </section> : null}
    {subpart.evidence.length ? <section class="Guide__list Guide__list--info">
      <h5 class="Guide__listTitle">{text.scoringEvidence}</h5>
      <ul class="Guide__evidence">{subpart.evidence.map(row => <li key={`${row.source}-${row.row}`}>{t('scoringEvidenceRow', { source: row.source, row: row.row })}</li>)}</ul>
    </section> : null}
    <div class="Guide__model">
      <Disclosure open={model} onToggle={() => setModel(!model)} controls={domId('model', key)}>{model ? text.scoringModelHide : text.scoringModelShow}</Disclosure>
      <section class="Guide__modelBody" id={domId('model', key)} hidden={!model} aria-label={text.scoringModel}>
        {model ? <Blocks blocks={subpart.model} scope={domId('model', key, 'blocks')} exam={exam} /> : null}
      </section>
    </div>
  </section>;
}

function Sources({ questions, store }: { questions: QuestionPackage; store: AnnotationStore }) {
  const [open, setOpen] = useState(false);
  return <section class="ScoringSources">
    <Disclosure open={open} onToggle={() => setOpen(!open)} controls={SOURCES}>{open ? text.scoringSourcesHide : text.scoringSourcesShow}</Disclosure>
    <div id={SOURCES} hidden={!open} class="ScoringSources__body" aria-label={text.scoringSources}>
      {open ? questions.section2.sources.map((source, index) => {
        const scope = annotationScope.source(source.id);
        const blocks = blocksOf(source.blocks);
        return <section key={source.id} class="ScoringSources__source" aria-labelledby={`scoring-source-${source.id}`}>
          <h3 class="ScoringSources__title" id={`scoring-source-${source.id}`}>{t('sourceName', { number: index + 1, title: source.title })}</h3>
          <Blocks blocks={blocks} scope={domId('scoring-source', source.id, 'blocks')} exam={questions.exam}
            annotations={layer(store, scope)} />
          <Notes notes={notesIn(store, [[scope, blocks]])} nested />
        </section>;
      }) : null}
    </div>
  </section>;
}

/** One lettered part: each prompt and the locked, formatted response beside the guidelines of each of its subparts. */
function PartPanel({ part, questions, store, readOnly, onDecide }: {
  part: PartScoring; questions: QuestionPackage; store: AnnotationStore; readOnly: boolean; onDecide: (id: string, value: Decision) => void;
}) {
  const exam = questions.exam;
  const notes = notesIn(store, part.subparts.map(sub => [sub.promptKey, sub.prompt] as [string, readonly ContentBlock[]]));
  return <div class="PartScoring" data-part={part.letter}>
    <section class="PartScoring__work" tabIndex={0} aria-label={t('scoringWork', { part: part.letter })}>
      <section class="PartScoring__prompts" aria-labelledby={`prompt-${part.letter}`}>
        <h3 class="PartScoring__heading" id={`prompt-${part.letter}`}>{text.scoringPrompt}</h3>
        {part.subparts.map(sub => <div class="PartScoring__prompt" key={sub.sub ?? '-'}>
          {sub.sub ? <span class="PartScoring__sub">{subLabel(sub.sub)}</span> : null}
          <Blocks blocks={sub.prompt} scope={domId('scoring-prompt', part.letter, sub.sub)} exam={exam}
            annotations={layer(store, sub.promptKey)} />
        </div>)}
      </section>
      <section class="PartScoring__response" aria-labelledby={`response-${part.letter}`}>
        <h3 class="PartScoring__heading" id={`response-${part.letter}`}>{text.scoringResponse}</h3>
        {part.response ? <ResponseView doc={part.response} label={t('scoringResponseName', { part: part.letter })} />
          : <p class="PartScoring__empty">{text.scoringEmpty}</p>}
      </section>
      <Notes notes={notes} />
      <Sources questions={questions} store={store} />
    </section>
    <section class="PartScoring__guidelines" aria-labelledby={`guidelines-${part.letter}`}>
      <h3 class="PartScoring__heading" id={`guidelines-${part.letter}`}>{text.scoringGuidelines}</h3>
      {part.subparts.map(sub => <Guidelines key={sub.sub ?? '-'} letter={part.letter} subpart={sub} exam={exam} readOnly={readOnly} onDecide={onDecide} />)}
    </section>
  </div>;
}

/**
 * Section II self-scoring (practice-and-results, Results and self-scoring): one tab per lettered part, each with its
 * prompts and the locked response beside the earn and no-earn rules, examples, notes, evidence rows and a model
 * response to reveal. Every one-point earn rule has Earned, Not earned and Unscored; each change is one
 * `scoreCriterion`, saved with the attempt, and the progress line updates at once. A read-only window shows the
 * judgments but cannot change them until it takes the attempt back.
 */
export function Scoring({ parts, questions, store, readOnly, scored, total, onDecide, summaryLink }: {
  parts: PartScoring[]; questions: QuestionPackage; store: AnnotationStore; readOnly: boolean; scored: number; total: number;
  onDecide: (id: string, value: Decision) => void;
  summaryLink: ComponentChildren;
}) {
  const [selected, setSelected] = useState(parts[0]?.letter ?? '');
  const complete = total > 0 && scored === total;
  return <div class="Scoring">
    <div class="Scoring__progress">
      <h2 class="Scoring__part">{t('scoringPartTab', { part: selected })}</h2>
      <p class="Scoring__count" role="status" {...data('figure', 'scoring-progress')}>
        {t('scoringProgress', { scored, total })}{complete ? <span class="Scoring__done"> {text.scoringDone}</span> : null}
      </p>
      {readOnly ? <p class="Scoring__readOnly">{text.resultsReadOnly}</p> : null}
      {complete ? summaryLink : null}
    </div>
    <Tabs label={text.scoringPartList} prefix={PARTS} size={COMPACT} selected={selected} onSelect={setSelected}
      tabs={parts.map(part => ({
        id: part.letter, name: t('scoringPartName', { part: part.letter, scored: part.scored, total: part.criteria }),
        label: <><span class="Scoring__tabLetter">{t('scoringPartTab', { part: part.letter })}</span>
          <span class="Scoring__tabCount">
            {t('scoringPartCount', { scored: part.scored, total: part.criteria })}</span></>,
      }))} />
    {parts.map(part => <div key={part.letter} {...tabPanel(PARTS, part.letter, selected)} class="Scoring__panel">
      {part.letter === selected ? <PartPanel part={part} questions={questions} store={store} readOnly={readOnly} onDecide={onDecide} /> : null}
    </div>)}
  </div>;
}

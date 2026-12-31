import type { ComponentChildren } from 'preact';
import type { VersionedQuestions } from '../../content/types';
import type { QuestionPackage } from '../../engine';
import { ResponseView } from '../../editor';
import { Blocks, PlanBlocks, type FigureSource } from '../../render';
import { paragraphs } from '../../render/versioned-plan';
import { t, text } from '../../text/catalogue';
import { GuideNotes, pointsPossible, subLabel, subpartKey } from './Guide';
import { blocksOf, data, domId, inlineBlocks, type PartScoring, type SubpartView } from './model';
import { CriterionExamples, PlanPrompt } from './PlanPrompt';
import type { FrqView } from './plan-results';
import { NoScale } from './Summary';
import './GradingCopy.css';

/**
 * The grading copy: one printed document a person can score a sitting's written work from, with nothing else at hand.
 * A score sheet comes first. Each part or question then starts a page with its prompt, the written response and the
 * guidelines, every criterion with two boxes to tick. The sources the prompts refer to come last. The boxes are always
 * blank, whatever has been judged on screen, and the student's own highlights and notes are left out: the grader's
 * judgment is their own. `useGradingPrint` draws and prints it.
 */

const SCOPE = 'grading';
const COL = 'col';
const ROW = 'row';

/** One line of the score sheet: a part or question and what it is worth, or null where it has no rubric. */
interface SheetRow { id: string; label: string; points: number | null }

/** A rule to write on. */
const Blank = () => <span class="GradingBlank" aria-hidden="true" />;

function Sheet({ form, title, name, attempt, column, rows, note, children }: {
  form: string; title: string; name?: string; attempt: string; column: string; rows: SheetRow[]; note?: string; children: ComponentChildren;
}) {
  return <article class="GradingCopy">
    <header class="GradingSheet">
      <p class="GradingSheet__form">{form}</p>
      <h1 class="GradingSheet__title">{title}</h1>
      <dl class="GradingSheet__who">
        <div><dt>{text.gradingStudent}</dt><dd>{name ?? <Blank />}</dd></div>
        <div><dt>{text.gradingAttempt}</dt><dd>{attempt}</dd></div>
        <div><dt>{text.gradingGrader}</dt><dd><Blank /></dd></div>
        <div><dt>{text.gradingDate}</dt><dd><Blank /></dd></div>
      </dl>
      <p>{text.gradingHow}</p>
      {note ? <p>{note}</p> : null}
      <h2 class="GradingSheet__heading">{text.gradingSheet}</h2>
      <table class="GradingSheet__scores">
        <thead><tr><th scope={COL}>{column}</th><th scope={COL}>{text.gradingColumnPossible}</th><th scope={COL}>{text.gradingColumnEarned}</th></tr></thead>
        <tbody>{rows.map(row => <tr key={row.id} {...data('row', row.id)}>
          <th scope={ROW}>{row.label}</th><td>{row.points ?? text.summaryNoRubricShort}</td><td />
        </tr>)}</tbody>
        <tfoot><tr><th scope={ROW}>{text.gradingTotal}</th><td>{rows.reduce((sum, row) => sum + (row.points ?? 0), 0)}</td><td /></tr></tfoot>
      </table>
      <NoScale />
    </header>
    {children}
  </article>;
}

/** A part or question on a page of its own, headed so that a loose page still says whose work it is. */
function Page({ id, title, owner, children }: { id: string; title: string; owner: string; children: ComponentChildren }) {
  return <section class="GradingPage" {...data('page', id)}>
    <header class="GradingPage__head"><h2 class="GradingPage__title">{title}</h2><span>{owner}</span></header>
    {children}
  </section>;
}

/** `first` stays on the page of the heading. The rest may run on to the next. */
function Section({ title, first, children }: { title: string; first?: ComponentChildren; children?: ComponentChildren }) {
  const heading = <h3 class="GradingPage__heading">{title}</h3>;
  return <section class="GradingPage__section">{first ? <div class="GradingKeep">{heading}{first}</div> : heading}{children}</section>;
}

/** A criterion with its two boxes. */
function Criterion({ id, title, children, after }: { id: string; title: ComponentChildren; children: ComponentChildren; after?: ComponentChildren }) {
  return <div class="GradingCriterion" {...data('criterion', id)}>
    <div class="GradingCriterion__rule"><p class="GradingCriterion__title">{title}</p>{children}</div>
    <ul class="GradingCriterion__boxes">
      <li>{text.scoringEarned}</li>
      <li>{text.scoringNotEarned}</li>
    </ul>
    {after}
  </div>;
}

const Points = ({ points }: { points: number }) =>
  <p class="GradingPoints"><span>{text.gradingPoints}</span><Blank /><span>{t('gradingOutOf', { points })}</span></p>;

/** Room to write, under the response it is about. */
const Comments = () => <section class="GradingComments"><h3 class="GradingPage__heading">{text.gradingComments}</h3></section>;

/** One subpart's guidelines. The first of a part carries their heading, `title`. */
function Guidelines({ title, letter, subpart, exam }: { title?: string; letter: string; subpart: SubpartView; exam: string }) {
  const key = subpartKey(letter, subpart.sub);
  return <section class="GradingGuide" {...data('subpart', key)}>
    <div class="GradingKeep">
      {title ? <h3 class="GradingPage__heading">{title}</h3> : null}
      <header class="GradingGuide__head">
        <h4 class="GradingGuide__title">{t('scoringSubpartTitle', { part: letter, sub: subLabel(subpart.sub) })}</h4>
        <span>{pointsPossible(subpart.points)}</span>
        <span>{t('scoringSkill', { skill: subpart.skill, lo: subpart.lo.join(', ') })}</span>
      </header>
      {subpart.criteria.map(criterion =>
        <Criterion key={criterion.id} id={criterion.id} title={t('scoringCriterion', { number: criterion.number })}>
          <Blocks blocks={inlineBlocks(criterion.text)} scope={domId(SCOPE, 'criterion', criterion.id.replace(/\./g, '-'))} exam={exam} />
        </Criterion>)}
      <Points points={subpart.points} />
    </div>
    <GuideNotes subpart={subpart} scope={domId(SCOPE, 'guide', key)} exam={exam} />
    <section class="Guide__list">
      <h5 class="Guide__listTitle">{text.scoringModel}</h5>
      <Blocks blocks={subpart.model} scope={domId(SCOPE, 'model', key)} exam={exam} />
    </section>
  </section>;
}

/** Section II of a typed exam: parts A to E, each with its response, then the sources. */
export function SectionTwoCopy({ parts, questions, form, name, attempt }: {
  parts: readonly PartScoring[]; questions: QuestionPackage; form: string; name: string; attempt: string;
}) {
  const exam = questions.exam;
  const owner = t('gradingFor', { form, name });
  const rows = parts.flatMap(part => part.subparts.map(sub => ({
    id: subpartKey(part.letter, sub.sub), label: t('scoringSubpartTitle', { part: part.letter, sub: subLabel(sub.sub) }), points: sub.points,
  })));
  return <Sheet form={form} title={text.gradingTitle} name={name} attempt={attempt} column={text.gradingColumnPart} rows={rows}>
    {parts.map(part => <Page key={part.letter} id={part.letter} title={t('scoringPartTab', { part: part.letter })} owner={owner}>
      <Section title={text.scoringPrompt}>
        {part.subparts.map(sub => <div class="PartScoring__prompt" key={sub.sub ?? '-'}>
          {sub.sub ? <span class="PartScoring__sub">{subLabel(sub.sub)}</span> : null}
          <Blocks blocks={sub.prompt} scope={domId(SCOPE, 'prompt', part.letter, sub.sub)} exam={exam} />
        </div>)}
      </Section>
      <Section title={text.gradingResponse}>
        {part.response ? <ResponseView doc={part.response} /> : <p class="GradingPage__empty">{text.scoringEmpty}</p>}
      </Section>
      <Comments />
      {part.subparts.map((sub, index) => <Guidelines key={sub.sub ?? '-'} title={index ? undefined : text.scoringGuidelines} letter={part.letter} subpart={sub} exam={exam} />)}
    </Page>)}
    <Page id={SCOPE} title={text.scoringSources} owner={owner}>
      {questions.section2.sources.map((source, index) => <Section key={source.id} title={t('sourceName', { number: index + 1, title: source.title })}>
        <Blocks blocks={blocksOf(source.blocks)} scope={domId(SCOPE, 'source', source.id)} exam={exam} />
      </Section>)}
    </Page>
  </Sheet>;
}

function WrittenResponse({ frq }: { frq: FrqView }) {
  const { item, response } = frq;
  if (item.kind === 'paper' && item.parts) {
    const done = Array.isArray(response) ? response as readonly string[] : [];
    return <ul class="PlanMark__parts">{item.parts.map(part =>
      <li key={part}>{t(done.includes(part) ? 'gradingPaperPartDone' : 'gradingPaperPartNot', { part })}</li>)}</ul>;
  }
  if (item.kind === 'paper') return <p>{response === true ? text.gradingPaperDone : text.gradingPaperNot}</p>;
  if (response && typeof response === 'object' && 'paragraphs' in response && response.paragraphs.some(paragraph => paragraph.runs.some(run => run.text.trim())))
    return <ResponseView doc={response} />;
  return typeof response === 'string' && response.trim() ? <p class="PlanMark__written">{response}</p>
    : <p class="GradingPage__empty">{text.planMarkNoResponse}</p>;
}

/** The written questions of a plan sitting. It has no student name; work done on paper is graded beside this copy. */
export function WrittenQuestionsCopy({ frqs, questions, figures, form, attempt }: {
  frqs: readonly FrqView[]; questions: ReadonlyMap<string, VersionedQuestions>; figures?: FigureSource; form: string; attempt: string;
}) {
  const title = (frq: FrqView) => t('planMarkTab', { part: t('planModule', { number: frq.part }), number: frq.item.number });
  const rows = frqs.map(frq => ({ id: frq.item.id, label: title(frq), points: frq.criteria ? frq.possible : null }));
  return <Sheet form={form} title={text.gradingTitleQuestions} attempt={attempt} column={text.summaryColumnQuestion} rows={rows}
    note={frqs.some(frq => frq.item.kind === 'paper') ? text.gradingPaperPages : undefined}>
    {frqs.map(frq => {
      const id = frq.item.id;
      const prompt = questions.get(frq.module)?.items.find(item => item.id === id);
      const criteria = frq.criteria?.map((criterion, index) => <Criterion key={criterion.id} id={criterion.id}
        title={<>
          <span>{t('planMarkCriterion', { number: index + 1 })}</span>
          <span>{criterion.points === 1 ? text.planMarkCriterionPointOne : t('planMarkCriterionPoints', { points: criterion.points })}</span>
          {criterion.feedback ? <span>{t('paperPart', { part: criterion.feedback.part })}</span> : null}
        </>}
        after={criterion.feedback ? <CriterionExamples feedback={criterion.feedback} scope={domId(SCOPE, 'examples', id, criterion.id)} /> : null}>
        <PlanBlocks blocks={paragraphs([criterion.text])} scope={domId(SCOPE, 'criterion', id, criterion.id)} />
      </Criterion>);
      return <Page key={id} id={id} title={title(frq)} owner={form}>
        <Section title={text.planMarkPrompt}>{prompt ? <PlanPrompt prompt={prompt} id={id} scope={SCOPE} figures={figures} /> : null}</Section>
        <Section title={text.gradingResponse}><WrittenResponse frq={frq} /></Section>
        <Comments />
        <Section title={text.gradingRubric} first={criteria?.[0] ?? <p>{text.planMarkNoRubric}</p>}>
          {criteria?.slice(1)}
          {criteria ? <Points points={frq.possible} /> : null}
        </Section>
        {frq.worked === null ? null : <Section title={text.planMarkWorked}>
          <PlanBlocks blocks={paragraphs([frq.worked])} scope={domId(SCOPE, 'worked', id)} class="PlanMark__answer" />
        </Section>}
      </Page>;
    })}
  </Sheet>;
}

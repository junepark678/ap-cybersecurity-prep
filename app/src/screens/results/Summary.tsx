import { useState } from 'preact/hooks';
import { Disclosure, TextButton } from '../../components';
import { t, text } from '../../text/catalogue';
import { formatDuration, type CategoryRow, type SectionTime, type SummaryModel, type TallyRow } from './model';

/** Hooks for the browser tests and print: each shown figure says which rule produced it. */
const figure = (name: string) => ({ 'data-figure': name });
/** Data attributes and fixed attribute values, so the text-catalogue lint rule sees that none of them is shown. */
const data = (name: string, value: string) => ({ [`data-${name}`]: value });
const COL = 'col';
const ROW = 'row';
const UNIT = 'unit';
const CATEGORY = 'category';
const SKILL = 'skill';

/** The statement the ruling requires on the summary and in print, whatever else is shown. */
export function NoScale() {
  return <p class="Results__noScale" role="note">{text.resultsNoScale}</p>;
}

function TallyCell({ row, kind }: { row: TallyRow; kind: string }) {
  return <td class="Tally__value" {...figure(`${kind}-${row.id}`)}>{t('summaryTally', { correct: row.correct, total: row.total })}</td>;
}

function UnitTable({ units, correct, total }: { units: TallyRow[]; correct: number; total: number }) {
  return <section class="Summary__table" aria-labelledby="summary-units">
    <h2 class="Summary__heading" id="summary-units">{text.summaryByUnit}</h2>
    <table class="Tally" {...data('table', 'units')}>
      <thead><tr><th scope={COL}>{text.summaryColumnUnit}</th><th scope={COL} class="Tally__num">{text.summaryColumnCorrect}</th></tr></thead>
      <tbody>{units.map(row => <tr key={row.id} data-row={row.id}><th scope={ROW}>{row.label}</th><TallyCell row={row} kind={UNIT} /></tr>)}</tbody>
      <tfoot><tr><th scope={ROW}>{text.summaryAll}</th>
        <td class="Tally__value" {...figure('units-total')}>{t('summaryTally', { correct, total })}</td></tr></tfoot>
    </table>
  </section>;
}

function CategoryRows({ row }: { row: CategoryRow }) {
  const [open, setOpen] = useState(false);
  const rowId = (skill: string) => `summary-skill-${skill.replace('.', '-')}`;
  return <tbody class="Tally__group" data-row={row.id}>
    <tr class="Tally__category">
      <th scope={ROW}>
        <div class="Tally__categoryLabel">
          <span class="Tally__categoryName">{row.label}</span>
          {row.skills.length ? <Disclosure open={open} onToggle={() => setOpen(!open)} controls={row.skills.map(skill => rowId(skill.id)).join(' ')}
            label={t('summarySkillsName', { category: row.label })}>{text.summarySkills}</Disclosure> : null}
        </div>
      </th>
      <TallyCell row={row} kind={CATEGORY} />
    </tr>
    {row.skills.map(skill => <tr key={skill.id} class="Tally__skill" data-skill={skill.id} id={rowId(skill.id)}
      hidden={!open}><th scope={ROW}>{skill.label}</th><TallyCell row={skill} kind={SKILL} /></tr>)}
  </tbody>;
}

function CategoryTable({ categories, correct, total }: { categories: CategoryRow[]; correct: number; total: number }) {
  return <section class="Summary__table" aria-labelledby="summary-skills">
    <h2 class="Summary__heading" id="summary-skills">{text.summaryBySkill}</h2>
    <table class="Tally" {...data('table', 'categories')}>
      <thead><tr><th scope={COL}>{text.summaryColumnCategory}</th><th scope={COL} class="Tally__num">{text.summaryColumnCorrect}</th></tr></thead>
      {categories.map(row => <CategoryRows key={row.id} row={row} />)}
      <tfoot><tr><th scope={ROW}>{text.summaryAll}</th>
        <td class="Tally__value" {...figure('categories-total')}>{t('summaryTally', { correct, total })}</td></tr></tfoot>
    </table>
  </section>;
}

function TimeRow({ time }: { time: SectionTime }) {
  const how = time.endedBy === 'timeUp' ? text.summaryTimeUp : time.endedBy === 'student' ? text.summaryEndedEarly : null;
  return <div class="Summary__time" data-section={time.section}>
    <dt>{t('summarySectionShort', { section: time.section })}</dt>
    <dd {...figure(`time-${time.section}`)}>{time.used === null || time.allowed === null ? text.summaryTimeUntimed
      : t('summaryTimeUsed', { used: formatDuration(time.used), allowed: formatDuration(time.allowed) })}
      {how && time.used !== null ? <span class="Summary__timeHow">{how}</span> : null}</dd>
  </div>;
}

/**
 * The summary (practice-and-results, Results and self-scoring): Section I's C/60 correct, W incorrect selections and
 * B unanswered; Section II's D/14 scored, then F/14 points and the composite only once every criterion is decided;
 * time used per section; the unit and skill-category tables, whose top rows each sum to C and 60; and the statement
 * that no official scale exists. No 1–5 estimate, grade, cutoff or section percentage.
 */
export function Summary({ model, onScoring }: { model: SummaryModel; onScoring: () => void }) {
  const { mcq, scored, criteria, points, composite } = model;
  return <div class="Summary">
    <NoScale />
    <div class="Summary__cards">
      <section class="ScoreCard" aria-labelledby="score-section-1" {...data('card', 'section-1')}>
        <h2 class="ScoreCard__title" id="score-section-1">{text.summarySectionI}</h2>
        <p class="ScoreCard__figure" {...figure('mcq-correct')}>{t('summaryCorrect', { correct: mcq.correct, total: mcq.total })}</p>
        <ul class="ScoreCard__facts">
          <li {...figure('mcq-incorrect')}>{mcq.incorrect === 1 ? text.summaryIncorrectOne : t('summaryIncorrect', { count: mcq.incorrect })}</li>
          <li {...figure('mcq-blank')}>{t('summaryBlank', { count: mcq.blank })}</li>
        </ul>
      </section>
      <section class="ScoreCard" aria-labelledby="score-section-2" {...data('card', 'section-2')}>
        <h2 class="ScoreCard__title" id="score-section-2">{text.summarySectionII}</h2>
        {points === null ? <>
          <p class="ScoreCard__figure ScoreCard__figure--pending" {...figure('frq-scored')}>{t('summaryScored', { scored, total: criteria })}</p>
          <p class="ScoreCard__prompt">{text.summaryFinishScoring}</p>
          <TextButton variant="link" onClick={onScoring}>{text.summaryOpenScoring}</TextButton>
        </> : <>
          <p class="ScoreCard__figure" {...figure('frq-points')}>{t('summaryPoints', { points, total: criteria })}</p>
          <p class="ScoreCard__prompt" {...figure('frq-scored')}>{t('summaryScored', { scored, total: criteria })}</p>
        </>}
      </section>
      {composite !== null && points !== null ? <section class="ScoreCard ScoreCard--composite" aria-labelledby="score-composite" {...data('card', 'composite')}>
        <h2 class="ScoreCard__title" id="score-composite">{text.summaryComposite}</h2>
        <p class="ScoreCard__figure" {...figure('composite')}>{t('summaryCompositeValue', { value: composite })}</p>
        <p class="ScoreCard__prompt" {...figure('formula')}>{t('summaryFormula', { correct: mcq.correct, mcq: mcq.total, points, criteria })}</p>
      </section> : null}
    </div>
    <section class="Summary__times" aria-labelledby="summary-time">
      <h2 class="Summary__heading" id="summary-time">{text.summaryTime}</h2>
      <dl class="Summary__timeList">{model.time.map(time => <TimeRow key={time.section} time={time} />)}</dl>
    </section>
    <div class="Summary__tables">
      <UnitTable units={model.units} correct={mcq.correct} total={mcq.total} />
      <CategoryTable categories={model.categories} correct={mcq.correct} total={mcq.total} />
    </div>
  </div>;
}

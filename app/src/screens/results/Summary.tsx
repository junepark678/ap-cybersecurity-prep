import { useState } from 'preact/hooks';
import { Disclosure, TextButton } from '../../components';
import { t, text } from '../../text/catalogue';
import type { BreakdownCard, BreakdownFigure, BreakdownRow, BreakdownTable, BreakdownTime, ScoreBreakdown } from './breakdown';
import type { TallyRow } from './model';

/** Hooks for the browser tests and print: each shown figure says which rule produced it. */
const figure = (name: string | null) => name === null ? {} : { 'data-figure': name };
/** Data attributes and fixed attribute values, so the text-catalogue lint rule sees that none of them is shown. */
const data = (name: string, value: string) => ({ [`data-${name}`]: value });
const COL = 'col';
const ROW = 'row';
const LINK = 'link';

/** The statement the ruling requires on the summary and in print, whatever else is shown. */
export function NoScale() {
  return <p class="Results__noScale" role="note">{text.resultsNoScale}</p>;
}

/** A row's count, or the table's words for nothing to count (a plan section of written work only, #341). */
const tally = (counts: { correct: number; total: number }, empty: string | null) =>
  !counts.total && empty !== null ? empty : t('summaryTally', { correct: counts.correct, total: counts.total });

function TallyCell({ row, kind, empty = null }: { row: TallyRow & { figure?: string; shown?: string }; kind: string; empty?: string | null }) {
  return <td class="Tally__value" {...figure(row.figure ?? `${kind}-${row.id}`)}>{row.shown ?? tally(row, empty)}</td>;
}

function GroupRows({ row, table }: { row: BreakdownRow; table: BreakdownTable }) {
  const [open, setOpen] = useState(false);
  const rowId = (child: string) => `summary-${table.childKind}-${child.replace('.', '-')}`;
  return <tbody class="Tally__group" data-row={row.id}>
    <tr class="Tally__category">
      <th scope={ROW}>
        <div class="Tally__categoryLabel">
          <span class="Tally__categoryName">{row.label}</span>
          {row.children.length ? <Disclosure open={open} onToggle={() => setOpen(!open)} controls={row.children.map(child => rowId(child.id)).join(' ')}
            label={row.childrenName ?? row.label}>{text.summarySkills}</Disclosure> : null}
        </div>
      </th>
      <TallyCell row={row} kind={table.kind} empty={table.empty} />
    </tr>
    {row.children.map(child => <tr key={child.id} class="Tally__skill" {...data(table.childKind, child.id)} id={rowId(child.id)}
      hidden={!open}><th scope={ROW}>{child.label}</th><TallyCell row={child} kind={table.childKind} /></tr>)}
  </tbody>;
}

/** One tally table: a row per code the provider found, and a total row that sums to the card's figure. */
function TallyTable({ table }: { table: BreakdownTable }) {
  return <section class="Summary__table" aria-labelledby={table.headingId}>
    <h2 class="Summary__heading" id={table.headingId}>{table.heading}</h2>
    <table class="Tally" {...data('table', table.id)}>
      <thead><tr><th scope={COL}>{table.column}</th><th scope={COL} class="Tally__num">{table.value ?? text.summaryColumnCorrect}</th></tr></thead>
      {table.grouped ? table.rows.map(row => <GroupRows key={row.id} row={row} table={table} />)
        : <tbody>{table.rows.map(row => <tr key={row.id} data-row={row.id}><th scope={ROW}>{row.label}</th>
          <TallyCell row={row} kind={table.kind} empty={table.empty} /></tr>)}</tbody>}
      <tfoot><tr><th scope={ROW}>{text.summaryAll}</th>
        <td class="Tally__value" {...figure(`${table.id}-total`)}>{table.totalShown ?? tally(table.total, table.empty)}</td></tr></tfoot>
    </table>
  </section>;
}

function TimeRow({ time }: { time: BreakdownTime }) {
  return <div class="Summary__time" data-section={time.id}>
    <dt>{time.label}</dt>
    <dd {...figure(`time-${time.id}`)}>{time.text}{time.how ? <span class="Summary__timeHow">{time.how}</span> : null}</dd>
  </div>;
}

const Note = ({ note }: { note: BreakdownFigure }) => <p class="ScoreCard__prompt" {...figure(note.name)}>{note.text}</p>;

function Card({ card, onScoring }: { card: BreakdownCard; onScoring: () => void }) {
  const titleId = `score-${card.id}`;
  return <section class={`ScoreCard${card.emphasis ? ' ScoreCard--composite' : ''}`} aria-labelledby={titleId} {...data('card', card.id)}>
    <h2 class="ScoreCard__title" id={titleId}>{card.title}</h2>
    <p class={`ScoreCard__figure${card.figure.pending ? ' ScoreCard__figure--pending' : ''}`} {...figure(card.figure.name)}>{card.figure.text}</p>
    {card.facts.length ? <ul class="ScoreCard__facts">{card.facts.map(fact => <li key={fact.text} {...figure(fact.name)}>{fact.text}</li>)}</ul> : null}
    {card.notes.map(note => <Note key={note.text} note={note} />)}
    {card.action ? <TextButton variant={LINK} onClick={onScoring}>{card.action}</TextButton> : null}
  </section>;
}

/**
 * The summary (practice-and-results, Results and self-scoring), drawn from the profile's score breakdown (#341): the
 * statement that no official scale exists, the provider's cards, time used per section where it was measured, and its
 * tally tables, whose total rows each sum to the keyed card. For the legacy lens that is Section I's C/60 correct, W
 * incorrect selections and B unanswered; Section II's D/14 scored, then F/14 points and the composite only once every
 * criterion is decided. No 1–5 estimate, grade, cutoff or section percentage under any profile.
 */
export function Summary({ breakdown, onScoring }: { breakdown: ScoreBreakdown; onScoring: () => void }) {
  return <div class="Summary" {...data('scoring', breakdown.scoring)}>
    <NoScale />
    {breakdown.notes.map(note => <p key={note} class="Summary__note">{note}</p>)}
    <div class="Summary__cards">{breakdown.cards.map(card => <Card key={card.id} card={card} onScoring={onScoring} />)}</div>
    {breakdown.times.length ? <section class="Summary__times" aria-labelledby="summary-time">
      <h2 class="Summary__heading" id="summary-time">{text.summaryTime}</h2>
      <dl class="Summary__timeList">{breakdown.times.map(time => <TimeRow key={time.id} time={time} />)}</dl>
    </section> : null}
    {breakdown.tables.length ? <div class="Summary__tables">{breakdown.tables.map(table => <TallyTable key={table.id} table={table} />)}</div> : null}
  </div>;
}

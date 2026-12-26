import { useState } from 'preact/hooks';
import { Icon } from '../../../components';
import { fill } from '../../../text/trainer';
import { numbersText } from '../../../text/trainer-progress';
import { levelNames } from '../../../text/trainer-skills';
import type { TrainerIndex } from '../../../trainer/types';
import { Button } from '../layout';
import { titleOf } from '../skills/model';
import { countWords, inSeconds } from './Parts';
import { FIRST_UP, percent, sortRows, VALUES, type Change, type Column, type Row } from './numbers';

const COLUMNS = Object.keys(numbersText.columns) as Column[];
const SHOWN = 10;
const HEAD = 'col';
const NAME = 'row';

/** How the table was left, for a return to it from the page of a skill. */
export interface TableView { column: Column; up: boolean; all: boolean }
export const FIRST_VIEW: TableView = { column: 'share', up: true, all: false };

export function changeShort({ verdict, now, before }: Change): string {
  if (verdict === 'few') return numbersText.tooFew;
  if (verdict === 'same') return numbersText.about;
  return fill(verdict === 'more' ? numbersText.up : numbersText.down, { points: Math.abs(percent(now) - percent(before)) });
}

function cellWords(column: Column, { count, change, answers, time, level }: Row): string {
  switch (column) {
    case 'share': return count.total ? countWords(count) : numbersText.noneNew;
    case 'change': return changeShort(change);
    case 'answers': return String(answers);
    case 'time': return time.ms === null ? numbersText.tooFew : fill(numbersText.seconds, { seconds: inSeconds(time.ms) });
    case 'level': return level ? levelNames[level] : numbersText.missing;
  }
}

/**
 * Every skill with its numbers. On a narrow page each skill is a block of its own, which names
 * its numbers and leaves out those there are too few answers for.
 */
export function SkillTable({ rows, index, view, arrive, onView, onOpen }: {
  rows: readonly Row[]; index: TrainerIndex; view: TableView; arrive: string | null; onView: (view: TableView) => void; onOpen: (skill: string) => void;
}) {
  const [{ column, up, all }, setView] = useState(view);
  const show = (next: TableView) => { onView(next); setView(next); };
  const sorted = sortRows(rows, column, up), shown = all ? sorted : sorted.slice(0, SHOWN);
  const by = (next: Column) => show({ column: next, up: next === column ? !up : FIRST_UP[next], all });
  return <section class="NumbersTable" aria-labelledby="numbers-skills">
    <h2 id="numbers-skills">{numbersText.skills}</h2>
    <p class="Quiet">{numbersText.skillsAbout}</p>
    <label class="NumbersTable__sort">{numbersText.sortBy}
      <select value={column} onChange={event => { const next = event.currentTarget.value as Column; show({ column: next, up: FIRST_UP[next], all }); }}>
        {COLUMNS.map(id => <option key={id} value={id}>{numbersText.columns[id]}</option>)}
      </select>
    </label>
    <table role="table">
      <thead role="rowgroup"><tr role="row">
        <th scope={HEAD} role="columnheader">{numbersText.skill}</th>
        {COLUMNS.map(id => <th key={id} scope={HEAD} role="columnheader" aria-sort={id !== column ? undefined : up ? 'ascending' : 'descending'}>
          <button type="button" onClick={() => by(id)}>{numbersText.columns[id]}{id === column ? <Icon icon={up ? 'chevron-up' : 'chevron-down'} /> : null}</button>
        </th>)}
      </tr></thead>
      <tbody role="rowgroup">{shown.map(row => <tr key={row.skill} role="row">
        <th scope={NAME} role="rowheader"><button type="button" class="NumbersLink" data-arrive={row.skill === arrive || undefined} onClick={() => onOpen(row.skill)}>{titleOf(index, row.skill)}</button></th>
        {COLUMNS.map(id => <td key={id} role="cell" class={VALUES[id](row) === null ? 'NumbersTable__none' : undefined} data-kept={id === 'share' || id === column || undefined} data-name={numbersText.columns[id]}>{cellWords(id, row)}</td>)}
      </tr>)}</tbody>
    </table>
    {all || rows.length <= SHOWN ? null : <Button onClick={() => show({ column, up, all: true })}>{fill(numbersText.showAll, { count: rows.length })}</Button>}
  </section>;
}

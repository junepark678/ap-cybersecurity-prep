import { Icon } from '../../components';
import { text } from '../../text/catalogue';

export type LegendEntry = 'current' | 'unanswered' | 'marked';

/** DEC-45: the navigator's three entries, "Open now" first; the review card omits it. */
export const NAVIGATOR_LEGEND: LegendEntry[] = ['current', 'unanswered', 'marked'];
export const REVIEW_LEGEND: LegendEntry[] = ['unanswered', 'marked'];
/** DEC-61: Section II has no marks. The parts menu shows the current part; S9's only entry is "No answer". */
export const PARTS_LEGEND: LegendEntry[] = ['current', 'unanswered'];
export const PARTS_REVIEW_LEGEND: LegendEntry[] = ['unanswered'];

/**
 * The key to the cells (UI-NAV-06, UI-NAV-13, DEC-45): our own icon and caption for the open question, a question
 * with no answer and a marked question. It explains the grid and is not a control.
 */
export function Legend({ entries, parts = false }: { entries: LegendEntry[]; parts?: boolean }) {
  return <ul class="Legend" aria-label={parts ? text.partsLegendLabel : text.legendLabel}>
    {entries.map(entry => <li class={`Legend__entry Legend__entry--${entry}`} key={entry}>
      {entry === 'current' ? <Icon icon="location" class="Legend__icon" /> : null}
      {entry === 'unanswered' ? <Icon icon="unanswered" class="Legend__icon" /> : null}
      {entry === 'marked' ? <Icon icon="bookmark" filled width={13} height={15} class="Legend__icon Legend__icon--marked" /> : null}
      <span class="Legend__caption">{entry === 'current' ? text.legendCurrent : entry === 'unanswered' ? text.legendUnanswered : text.legendMarked}</span>
    </li>)}
  </ul>;
}

import { h } from 'preact';
import { SEPARATOR } from '../styles/tokens';
import './Separator.css';

/**
 * Ruling R2: our multicolour dashed separator (UI-SEP-01, UI-SEP-02). It is 2 px thick, spans the full width of its
 * container, and holds a whole number of periods of our dash rhythm, so dash and gap lengths scale with the
 * container: `band` for the rules under the header and above the footer, `bar` for the rule along the bottom of the
 * 664 px question bar (UI-QBAR-09). Decorative only.
 */
export function Separator({ placement = 'band' }: { placement?: 'band' | 'bar' }) {
  const period = SEPARATOR.rhythm.reduce((sum, length) => sum + length, 0);
  const periods = SEPARATOR.periods[placement];
  const dashes = [];
  for (let repeat = 0, x = 0; repeat < periods; repeat += 1) {
    for (let index = 0; index < SEPARATOR.rhythm.length; index += 2) {
      const colour = index / 2 + 1;
      dashes.push(h('rect', { key: `${repeat}-${index}`, class: `Separator__dash Separator__dash--${colour}`, x, y: 0, width: SEPARATOR.rhythm[index], height: SEPARATOR.thickness }));
      x += SEPARATOR.rhythm[index] + SEPARATOR.rhythm[index + 1];
    }
  }
  return <div class={`Separator Separator--${placement}`} aria-hidden="true">
    {h('svg', { class: 'Separator__svg', viewBox: `0 0 ${period * periods} ${SEPARATOR.thickness}`, preserveAspectRatio: 'none', focusable: 'false' }, dashes)}
  </div>;
}

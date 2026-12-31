import { Blocks } from '../../render';
import { t, text } from '../../text/catalogue';
import { domId, inlineBlocks, type SubpartView } from './model';

type Inline = Parameters<typeof inlineBlocks>[0];
/** List tones: guidance, does not earn, earns. Fixed values, never shown. */
const TONE = { info: 'info', no: 'no', yes: 'yes' } as const;

/** "(i)", or nothing for a part without subparts. */
export const subLabel = (sub: string | null) => sub ? t('subpartLabel', { sub }) : '';
/** A subpart's key in ids and data attributes: "A", or "A-i". */
export const subpartKey = (letter: string, sub: string | null) => domId(letter, sub);
export const pointsPossible = (points: number) => points === 1 ? text.scoringPointsOne : t('scoringPoints', { points });

function InlineList({ title, items, scope, exam, tone }: { title: string; items: readonly Inline[]; scope: string; exam: string; tone: string }) {
  if (!items.length) return null;
  return <section class={`Guide__list Guide__list--${tone}`}>
    <h5 class="Guide__listTitle">{title}</h5>
    <ul>{items.map((item, index) => <li key={index}><Blocks blocks={inlineBlocks(item)} scope={domId(scope, index)} exam={exam} /></li>)}</ul>
  </section>;
}

/**
 * What a subpart's guidelines say beyond its criteria: guidance, no-earn rules, examples, notes and evidence rows. The
 * self-scoring screen and the printed grading copy both draw them, under a `scope` of their own.
 */
export function GuideNotes({ subpart, scope, exam }: { subpart: SubpartView; scope: string; exam: string }) {
  return <>
    <InlineList title={text.scoringGuidance} items={subpart.guidance} scope={domId(scope, 'guidance')} exam={exam} tone={TONE.info} />
    <InlineList title={text.scoringNoEarn} items={subpart.noEarn} scope={domId(scope, 'noearn')} exam={exam} tone={TONE.no} />
    <InlineList title={text.scoringEarnExamples} items={subpart.earnExamples} scope={domId(scope, 'earn-ex')} exam={exam} tone={TONE.yes} />
    <InlineList title={text.scoringNoEarnExamples} items={subpart.noEarnExamples} scope={domId(scope, 'noearn-ex')} exam={exam} tone={TONE.no} />
    {subpart.notes ? <section class="Guide__list Guide__list--info">
      <h5 class="Guide__listTitle">{text.scoringNotes}</h5><p class="Guide__note">{subpart.notes}</p>
    </section> : null}
    {subpart.evidence.length ? <section class="Guide__list Guide__list--info">
      <h5 class="Guide__listTitle">{text.scoringEvidence}</h5>
      <ul class="Guide__evidence">{subpart.evidence.map(row => <li key={`${row.source}-${row.row}`}>{t('scoringEvidenceRow', { source: row.source, row: row.row })}</li>)}</ul>
    </section> : null}
  </>;
}

import { t } from '../text/catalogue';
import { BREAK_ATTRIBUTE, OFFSET_ATTRIBUTE, START_ATTRIBUTE, passageText, validTextRange, type AnnotationLayer, type OffsetRange } from './dom-contract';
import { visitRuns, type HighlightStop, type PlannedBlock, type Run } from './plan';

/**
 * Decorate a fresh render plan, never the package or live DOM. Check both endpoint blocks before
 * painting anything, so a stale anchor cannot partially colour a different passage.
 */
export function paintHighlights(plan: PlannedBlock[], layer: AnnotationLayer, separate?: HighlightStop[]): void {
  const bounds = new Map<string, OffsetRange>();
  const runs: Run[] = [];
  visitRuns(plan, (run, path) => {
    runs.push(run);
    bounds.set(path, { start: bounds.get(path)?.start ?? run.start, end: run.start + run.text.length });
  });
  const contains = (block: string, offset: number) => {
    const span = bounds.get(block);
    return span && span.start <= offset && offset < span.end;
  };
  const text = runs.map(run => run.text).join('');
  const records = layer.records.filter(({ anchor: a }) =>
    a.scope === layer.scope && validTextRange(text, a) && contains(a.startBlock, a.start) &&
    contains(a.endBlock, a.end - 1) && text.slice(a.start, a.end).trim()).sort((a, b) => a.order - b.order);
  for (const run of runs) {
    const end = run.start + run.text.length;
    const covering = records.filter(({ anchor }) => anchor.start < end && anchor.end > run.start);
    if (!covering.length) continue;
    const cuts = new Set([run.start, end]);
    for (const { anchor } of covering) {
      cuts.add(Math.max(run.start, anchor.start));
      cuts.add(Math.min(end, anchor.end));
    }
    const edges = [...cuts].sort((a, b) => a - b);
    run.pieces = edges.slice(0, -1).map((start, i) => {
      const highlights = covering.filter(({ anchor }) => anchor.start <= start && anchor.end > start);
      // One stop per record, including identical ranges. The open draft has no action to take.
      const stops = layer.reopen === false ? [] : highlights
        .filter(item => item.anchor.start === start && item.order !== layer.editing)
        .map(({ order, anchor }) => ({ order, label: t('editHighlight', { order, quote: passageText(runs, anchor) }) }));
      separate?.push(...stops);
      return {
        start, text: run.text.slice(start - run.start, edges[i + 1] - run.start), highlights,
        editing: highlights.some(item => item.order === layer.editing),
        stops: separate ? [] : stops,
      };
    });
  }
}

const stopProps = ({ order, label }: HighlightStop) => ({
  tabIndex: 0, role: 'button' as const, 'aria-haspopup': 'dialog' as const, 'aria-label': label, [START_ATTRIBUTE]: order,
});

/**
 * Preserve the semantic outer element (especially chips, log grid cells and header names).
 * Every offset still sits on a leaf with exactly one text child. All covering ids survive an
 * overlap, with the first saved highlight's style visible in the intersection (DEC-50).
 */
export function runProps(run: Run) {
  const at = (start: number) => ({
    [OFFSET_ATTRIBUTE]: start, [BREAK_ATTRIBUTE]: run.breakBefore && start === run.start ? '' : undefined,
  });
  if (!run.pieces) return { ...at(run.start), children: run.text };
  return {
    children: run.pieces.map(({ start, text, highlights, editing, stops }) => {
      if (!highlights.length) return <span key={start} {...at(start)}>{text}</span>;
      const { colour, underline } = highlights[0].style;
      const mark = <mark key={start} {...at(start)} {...(stops.length ? stopProps(stops[0]) : {})} data-apcy-mark={highlights.map(item => item.order).join(' ')}
        class={'Blocks__mark Blocks__mark--' + colour + (underline ? ' Blocks__mark--underline' : '') + (editing ? ' Blocks__mark--editing' : '')}>{text}</mark>;
      if (stops.length <= 1) return mark;
      // Extra stops have no text nodes. Selection, copy and the offset contract still see the passage exactly once.
      return <span key={start} class="Blocks__starts">{mark}
        {stops.slice(1).map(stop => <span key={stop.order} class="Blocks__extra" {...stopProps(stop)} />)}
      </span>;
    }),
  };
}

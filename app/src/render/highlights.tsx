import { blockLine } from '../text/blocks';
import { BREAK_ATTRIBUTE, OFFSET_ATTRIBUTE, START_ATTRIBUTE, passageText, validTextRange, type AnnotationLayer, type Highlight, type OffsetRange } from './dom-contract';
import { visitRuns, type HighlightStop, type PlannedBlock, type Run } from './plan';

/**
 * Decorate a fresh render plan, never the package or live DOM. Check both endpoint blocks before
 * painting anything, so a stale anchor cannot partially colour a different passage.
 */
export function paintHighlights(plan: PlannedBlock[], layer: AnnotationLayer, separate?: HighlightStop[]): void {
  const entries: [Run, string][] = [];
  visitRuns(plan, (run, path) => entries.push([run, path]));
  paintRuns(entries, layer, separate);
}

/**
 * Decorate planned runs, each with its innermost block path, in document order: the shared step of every renderer.
 * A formula (#342) is atomic, so an anchor with an end inside one is stale and paints nothing.
 */
export function paintRuns(entries: readonly (readonly [Run, string])[], layer: AnnotationLayer, separate?: HighlightStop[]): void {
  const bounds = new Map<string, OffsetRange>();
  const runs: Run[] = [];
  for (const [run, path] of entries) {
    runs.push(run);
    bounds.set(path, { start: bounds.get(path)?.start ?? run.start, end: run.start + run.text.length });
  }
  const cutsFormula = (offset: number) => runs.some(run => run.kind === 'math' && run.start < offset && offset < run.start + run.text.length);
  const contains = (block: string, offset: number) => {
    const span = bounds.get(block);
    return span && span.start <= offset && offset < span.end;
  };
  const text = runs.map(run => run.text).join('');
  const records = layer.records.filter(({ anchor: a }) =>
    a.scope === layer.scope && validTextRange(text, a) && !cutsFormula(a.start) && !cutsFormula(a.end) && contains(a.startBlock, a.start) &&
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
        .map(({ order, anchor }) => ({ order, label: blockLine('editHighlight', { order, quote: passageText(runs, anchor) }) }));
      separate?.push(...stops);
      return {
        start, text: run.text.slice(start - run.start, edges[i + 1] - run.start), highlights,
        editing: highlights.some(item => item.order === layer.editing),
        stops: separate ? [] : stops,
      };
    });
  }
}

export const stopProps = ({ order, label }: HighlightStop) => ({
  tabIndex: 0, role: 'button' as const, 'aria-haspopup': 'dialog' as const, 'aria-label': label, [START_ATTRIBUTE]: order,
});

/** The classes of a painted piece: the earliest record's colour and underline, and the editing fill (DEC-48 to DEC-50). */
export function markClass(highlights: readonly Highlight[], editing: boolean): string {
  const { colour, underline } = highlights[0].style;
  return 'Blocks__mark Blocks__mark--' + colour + (underline ? ' Blocks__mark--underline' : '') + (editing ? ' Blocks__mark--editing' : '');
}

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
      const mark = <mark key={start} {...at(start)} {...(stops.length ? stopProps(stops[0]) : {})} data-apcy-mark={highlights.map(item => item.order).join(' ')}
        class={markClass(highlights, editing)}>{text}</mark>;
      if (stops.length <= 1) return mark;
      // Extra stops have no text nodes. Selection, copy and the offset contract still see the passage exactly once.
      return <span key={start} class="Blocks__starts">{mark}
        {stops.slice(1).map(stop => <span key={stop.order} class="Blocks__extra" {...stopProps(stop)} />)}
      </span>;
    }),
  };
}

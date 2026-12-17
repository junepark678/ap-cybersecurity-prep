import { OFFSET_ATTRIBUTE, START_ATTRIBUTE, validTextRange, type AnnotationLayer, type OffsetRange } from './dom-contract';
import { visitRuns, type PlannedBlock, type Run } from './plan';

/**
 * Decorate a fresh render plan, never the package or live DOM. Check both endpoint blocks before
 * painting anything, so a stale anchor cannot partially colour a different passage.
 */
export function paintHighlights(plan: PlannedBlock[], layer: AnnotationLayer): void {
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
      return {
        start, text: run.text.slice(start - run.start, edges[i + 1] - run.start), highlights,
        editing: highlights.some(item => item.order === layer.editing),
        // DEC-50: the piece where a record starts is that record's keyboard stop, unless the view has no annotate tool.
        opens: layer.reopen === false ? undefined : highlights.find(item => item.anchor.start === start)?.order,
      };
    });
  }
}

/**
 * Preserve the semantic outer element (especially chips, log grid cells and header names).
 * Every offset still sits on a leaf with exactly one text child. All covering ids survive an
 * overlap, with the first saved highlight's style visible in the intersection (DEC-50).
 */
export function runProps(run: Run) {
  if (!run.pieces) return { [OFFSET_ATTRIBUTE]: run.start, children: run.text };
  return {
    children: run.pieces.map(({ start, text, highlights, editing, opens }) => {
      const props = { [OFFSET_ATTRIBUTE]: start };
      if (!highlights.length) return <span key={start} {...props}>{text}</span>;
      const { colour, underline } = highlights[0].style;
      // DEC-50: Enter or Space on the piece where a record starts reopens that record, so a record that begins inside
      // an earlier one is still reachable from the keyboard; a click opens the first covering record.
      const stop = opens ? { tabIndex: 0, role: 'button' as const, 'aria-haspopup': 'dialog' as const, [START_ATTRIBUTE]: opens } : {};
      return <mark key={start} {...props} {...stop} data-apcy-mark={highlights.map(item => item.order).join(' ')}
        class={'Blocks__mark Blocks__mark--' + colour + (underline ? ' Blocks__mark--underline' : '') + (editing ? ' Blocks__mark--editing' : '')}>{text}</mark>;
    }),
  };
}

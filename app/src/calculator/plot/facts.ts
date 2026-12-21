import { graphLine, graphText } from '../../text/graph';
import type { Curve } from './sampler';
import { formatAt, formatDistinct } from './numbers';
import type { Viewport } from './viewport';

const SHOWN = 8;

/**
 * Text about a drawn curve: its pieces, breaks and roots, so none of it depends on seeing the canvas. It claims only what
 * the sampling established: a curve with a place it could not settle is never "one piece" or "without roots" and never
 * has a complete list of roots, and one that is too coarse to follow lists no root or break at all. Numbers are printed
 * with the digits the view can tell apart (`columns` pixel columns across `view`), and more where neighbours would
 * otherwise read alike.
 */
export function factsOf(curve: Curve, view: Viewport, columns: number): string {
  if (curve.coarse) return graphText.tooCoarse;
  const resolution = (view.xMax - view.xMin) / Math.max(1, columns);
  const some = (values: readonly number[]): string => formatDistinct(values.slice(0, SHOWN), resolution).join(', ') + (values.length > SHOWN ? ', ...' : '');
  const parts: string[] = [];
  const visible = curve.segments.length;
  const unsettled = curve.unresolved.length > 0;
  if (visible === 0) parts.push(graphText.nothingInView);
  else if (visible > 1) parts.push(graphLine('plottedPieces', { count: visible }));
  else if (!unsettled) parts.push(graphText.plottedOnePiece);
  if (curve.breaks.length) parts.push(graphLine('breaksAt', { list: some(curve.breaks) }));
  if (unsettled) parts.push(graphLine('unresolvedAt', { list: some(curve.unresolved) }));
  if (curve.zeroSpans.length) {
    const spans = curve.zeroSpans.slice(0, 4).map(([from, to]) => `${formatAt(from, resolution)} to ${formatAt(to, resolution)}`);
    parts.push(graphLine('zeroOn', { list: spans.join(', ') + (curve.zeroSpans.length > 4 ? ', ...' : '') }));
  }
  if (curve.roots.length) {
    const id = unsettled ? (curve.rootsLimited ? 'rootsFoundMore' : 'rootsFound') : curve.rootsLimited ? 'rootsMore' : 'rootsAt';
    parts.push(graphLine(id, { list: formatDistinct(curve.roots, resolution).join(', ') }));
  } else if (visible > 0 && curve.zeroSpans.length === 0) parts.push(unsettled ? graphText.noRootsFound : graphText.noRoots);
  return parts.join(' ');
}

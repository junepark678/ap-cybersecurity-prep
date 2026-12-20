import { graphLine, graphText } from '../../text/graph';
import type { Curve } from './sampler';
import { formatNumber } from './numbers';

const list = (values: readonly number[]): string => values.map(value => formatNumber(value)).join(', ');
const some = (values: readonly number[]): string => list(values.slice(0, 8)) + (values.length > 8 ? ', ...' : '');

/**
 * Text about a drawn curve: its pieces, breaks and roots, so none of it depends on seeing the canvas. It claims only what
 * the sampling established: a curve with a place it could not settle is never "one piece" or "without roots", and one
 * that is too coarse to follow lists no root or break at all.
 */
export function factsOf(curve: Curve): string {
  if (curve.coarse) return graphText.tooCoarse;
  const parts: string[] = [];
  const visible = curve.segments.length;
  const unsettled = curve.unresolved.length > 0;
  if (visible === 0) parts.push(graphText.nothingInView);
  else if (visible > 1) parts.push(graphLine('plottedPieces', { count: visible }));
  else if (!unsettled) parts.push(graphText.plottedOnePiece);
  if (curve.breaks.length) parts.push(graphLine('breaksAt', { list: some(curve.breaks) }));
  if (unsettled) parts.push(graphLine('unresolvedAt', { list: some(curve.unresolved) }));
  if (curve.roots.length) parts.push(graphLine(curve.rootsLimited ? 'rootsMore' : 'rootsAt', { list: list(curve.roots) }));
  else if (visible > 0) parts.push(unsettled ? graphText.noRootsFound : graphText.noRoots);
  return parts.join(' ');
}


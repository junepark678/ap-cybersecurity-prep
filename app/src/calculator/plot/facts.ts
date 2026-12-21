import { graphLine, graphText } from '../../text/graph';
import type { Curve } from './sampler';
import { formatAt, formatDistinct } from './numbers';
import type { Viewport } from './viewport';

const SHOWN = 8;

/**
 * The roots of a curve as point discovery checked them (points.ts), the stretches where it is zero with their ends as found
 * and printed, and whether every one could be checked. The legend, the root buttons and the points list say the same.
 */
export interface CheckedRoots {
  readonly roots: readonly number[];
  readonly zeroSpans: readonly (readonly [string, string])[];
  readonly complete: boolean;
  readonly hasRootBands?: boolean;
}

/**
 * Text about a drawn curve: its pieces, breaks and roots, so none of it depends on seeing the canvas. It claims only what
 * the sampling established: a curve with a place it could not settle is never "one piece" or "without roots" and never
 * has a complete list of roots, and one that is too coarse to follow lists no root or break at all. Numbers are printed
 * with the digits the view can tell apart (`columns` pixel columns across `view`), and more where neighbours would
 * otherwise read alike. The roots and stretches of zeros are the `checked` ones; while those are still being found
 * (`null`) the text says so. Without `checked` they are the sampling's own, for looking at the sampling alone.
 */
export function factsOf(curve: Curve, view: Viewport, columns: number, checked?: CheckedRoots | null): string {
  if (curve.coarse && !curve.illConditioned?.length) return graphText.tooCoarse;
  const resolution = (view.xMax - view.xMin) / Math.max(1, columns);
  const some = (values: readonly number[]): string => formatDistinct(values.slice(0, SHOWN), resolution).join(', ') + (values.length > SHOWN ? ', ...' : '');
  const parts: string[] = [];
  const visible = curve.segments.length;
  const unsettled = curve.unresolved.length > 0;
  if (curve.coarse) return graphText.tooCoarse + ' ' + graphLine('illConditionedAt', { list: some(curve.illConditioned!) });
  if (visible === 0 && !curve.illConditioned?.length) parts.push(graphText.nothingInView);
  else if (visible > 1) parts.push(graphLine('plottedPieces', { count: visible }));
  else if (visible === 1 && !unsettled) parts.push(graphText.plottedOnePiece);
  if (curve.breaks.length) parts.push(graphLine('breaksAt', { list: some(curve.breaks) }));
  if (curve.illConditioned?.length) parts.push(graphLine('illConditionedAt', { list: some(curve.illConditioned) }));
  const otherUnresolved = curve.unresolved.filter(x => !curve.illConditioned?.includes(x));
  if (otherUnresolved.length) parts.push(graphLine('unresolvedAt', { list: some(otherUnresolved) }));
  if (checked === null) {
    if (visible > 0) parts.push(graphText.rootsChecking);
    return parts.join(' ');
  }
  const spans = checked ? checked.zeroSpans : curve.zeroSpans.map(([from, to]) => [formatAt(from, resolution), formatAt(to, resolution)] as const);
  if (checked?.hasRootBands) parts.push(graphText.pointsBandsFound);
  if (spans.length) {
    const list = spans.slice(0, 4).map(([from, to]) => graphLine('spanFromTo', { from, to })).join(', ') + (spans.length > 4 ? ', ...' : '');
    parts.push(graphLine(checked ? 'zeroFrom' : 'zeroOn', { list }));
  }
  const roots = checked ? checked.roots : curve.roots;
  const partial = unsettled || (checked ? !checked.complete : false);
  if (roots.length) {
    const id = partial ? (curve.rootsLimited ? 'rootsFoundMore' : 'rootsFound') : curve.rootsLimited ? 'rootsMore' : 'rootsAt';
    parts.push(graphLine(id, { list: formatDistinct(roots, resolution).join(', ') }));
  } else if (visible > 0 && spans.length === 0 && !checked?.hasRootBands) parts.push(partial ? graphText.noRootsFound : graphText.noRoots);
  return parts.join(' ');
}

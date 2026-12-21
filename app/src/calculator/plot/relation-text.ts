import { graphLine, graphText, type GraphTextId } from '../../text/graph';
import { hatchAngle } from './draw';
import { formatDistinct } from './numbers';
import { insideDrawn, type RelationShape } from './relation';
import type { Viewport } from './viewport';

/**
 * Words for a relation on the graph (#376), for the legend: which side is shaded, how it is hatched, what its boundary's
 * dash means, and what the drawing could not establish. Nothing here computes; it says what `RelationShape` records, so
 * none of it depends on seeing the canvas.
 */

const SIDE: Record<NonNullable<RelationShape['region']>['side'], GraphTextId> = {
  below: 'regionBelow', above: 'regionAbove', left: 'regionLeft', right: 'regionRight'
};

/** The hatch directions of `HATCH.angles`, in words, by angle in degrees. */
const HATCH_WORDS: Readonly<Record<number, GraphTextId>> = {
  0: 'hatchLevel', 22.5: 'hatchShallowRising', 45: 'hatchRising', 67.5: 'hatchSteepRising',
  90: 'hatchUpright', 112.5: 'hatchSteepFalling', 135: 'hatchFalling', 157.5: 'hatchShallowFalling'
};

const SHOWN = 8;

/**
 * The shading of an inequality: its side, its hatching (the row's own direction, `styleIndex` as in the drawing) and what its
 * boundary's dash means. Empty for an equation.
 */
export function regionFacts(shape: RelationShape, styleIndex: number): string {
  const region = shape.region;
  if (!region || shape.coarse) return '';
  const side = shape.form === 'implicit' ? graphText.regionHolds : graphText[SIDE[region.side]];
  const words = HATCH_WORDS[hatchAngle(styleIndex)];
  const hatch = words ? graphLine('regionHatch', { direction: graphText[words] }) : '';
  return [side, hatch, region.strict ? graphText.boundaryStrict : graphText.boundaryInclusive].filter(Boolean).join(' ');
}

/**
 * Everything the legend says about a relation that is not a function of x (forms x and implicit). `rows` is the plot's height
 * in pixels: places along y are printed with the digits a pixel row tells apart.
 */
export function relationFacts(shape: RelationShape, styleIndex: number, view: Viewport, rows: number): string {
  if (shape.coarse) return graphText.relationCoarse;
  const parts: string[] = [];
  if (shape.region) parts.push(regionFacts(shape, styleIndex));
  else if (shape.everywhere) parts.push(graphText.relationEverywhere);
  else parts.push(graphText.relationCurve);
  if (!shape.everywhere && !inView(shape, view)) parts.push(graphText.relationNothing);
  const along = shape.along;
  if (along) {
    const resolution = (view.yMax - view.yMin) / Math.max(1, rows);
    const some = (values: readonly number[]): string => formatDistinct(values.slice(0, SHOWN), resolution).join(', ') + (values.length > SHOWN ? ', ...' : '');
    if (along.breaks.length) parts.push(graphLine('relationBreaksAt', { list: some(along.breaks) }));
    if (along.unresolved.length) parts.push(graphLine('relationUnresolvedAt', { list: some(along.unresolved) }));
  }
  if (shape.gridPx !== null) parts.push(graphLine('relationGrid', { px: shape.gridPx }));
  if (shape.unchecked) parts.push(graphText.relationUnchecked);
  return parts.join(' ');
}

/** Whether any of the relation shows in the view: a point of its boundary inside it, or a shaded point on a lattice across it. */
function inView(shape: RelationShape, view: Viewport): boolean {
  for (const piece of shape.boundary) {
    for (let at = 0; at < piece.length; at += 2) {
      const x = piece[at]!, y = piece[at + 1]!;
      if (x >= view.xMin && x <= view.xMax && y >= view.yMin && y <= view.yMax) return true;
    }
  }
  if (!shape.region) return false;
  const steps = 16;
  for (let i = 0; i <= steps; i += 1) {
    for (let j = 0; j <= steps; j += 1) {
      if (insideDrawn(shape, view.xMin + (view.xMax - view.xMin) * i / steps, view.yMin + (view.yMax - view.yMin) * j / steps)) return true;
    }
  }
  return false;
}

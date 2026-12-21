import { graphLine, graphText } from '../../text/graph';
import type { Angle } from '../types';
import { digitsFor, formatNumber } from './numbers';
import type { PathShape, SequenceShape } from './paths';
import type { PieceMarks } from './piecewise';
import type { Viewport } from './viewport';

/**
 * Words for paths, sequences and the ends of pieces (#363), for the legend: what the canvas shows as a curve, a dot or a ring is
 * also said here, with the numbers, so none of it depends on seeing the canvas. Nothing here computes; it says what the shapes record.
 */

const inView = (view: Viewport, x: number, y: number): boolean => x >= view.xMin && x <= view.xMax && y >= view.yMin && y <= view.yMax;

const list = (values: readonly number[]): string => values.map(value => formatNumber(value)).join(', ');

/** The legend's facts for a path: its range and ends, its unit, where it breaks, and what it could not follow. */
export function pathFacts(shape: PathShape, kind: 'parametric' | 'polar', parameter: string, angle: Angle, view: Viewport): string {
  const parts: string[] = [];
  const { range } = shape;
  parts.push(graphLine('pathRange', {
    parameter: kind === 'polar' ? 'theta' : parameter,
    from: formatNumber(range.from), fromEnd: range.fromClosed ? graphText.pathIncluded : graphText.pathExcluded,
    to: formatNumber(range.to), toEnd: range.toClosed ? graphText.pathIncluded : graphText.pathExcluded
  }));
  if (!range.written) parts.push(graphText.pathDefaultRange);
  if (kind === 'polar') parts.push(angle === 'degrees' ? graphText.pathDegrees : graphText.pathRadians);
  if (shape.coarse) {
    parts.push(graphText.pathCoarse);
  } else {
    if (!shape.segments.length) parts.push(graphText.pathNothing);
    else if (!shape.segments.some(piece => piece.some((value, at) => at % 2 === 0 && inView(view, value, piece[at + 1]!)))) parts.push(graphText.pathOutOfView);
    if (shape.gaps.length) parts.push(graphLine('pathGaps', { parameter: kind === 'polar' ? 'theta' : parameter, list: list(shape.gaps) }));
    if (shape.unresolved.length) parts.push(graphLine('pathUnresolved', { parameter: kind === 'polar' ? 'theta' : parameter, list: list(shape.unresolved) }));
  }
  parts.push(graphText.piecesKey, graphText.pathNoPoints);
  return parts.join(' ');
}

/** The legend's facts for a sequence: how many terms, which indexes have none, and whether any is in the view. */
export function sequenceFacts(shape: SequenceShape, view: Viewport): string {
  const parts = [graphLine('sequenceTerms', { from: shape.from, to: shape.to, count: shape.terms.length })];
  if (shape.undefinedAt.length) parts.push(graphLine('sequenceUndefined', { list: shape.undefinedAt.join(', ') }));
  if (shape.terms.length && !shape.terms.some(term => inView(view, term.n, term.y))) parts.push(graphText.sequenceOutOfView);
  parts.push(graphText.pathNoPoints);
  return parts.join(' ');
}

/** The ends of a piecewise function's pieces, in order, each open or closed, and the ends that had no value to mark. */
export function marksFacts(marks: PieceMarks, view: Viewport): string {
  if (!marks.marks.length && !marks.unmarked.length) return '';
  const resolution = (view.xMax - view.xMin) / 1000;
  const x = (value: number): string => formatNumber(value, digitsFor(value, resolution));
  const y = (value: number): string => formatNumber(value, digitsFor(value, (view.yMax - view.yMin) / 1000));
  const parts: string[] = [];
  if (marks.marks.length) {
    const ends = [...marks.marks].sort((a, b) => a.x - b.x || a.y - b.y).map(mark => graphLine(mark.closed ? 'pieceClosed' : 'pieceOpen', { x: x(mark.x), y: y(mark.y) }));
    parts.push(graphLine('piecesEnds', { list: ends.join('; ') }), graphText.piecesKey);
  }
  if (marks.unmarked.length) parts.push(graphLine('piecesUnmarked', { list: marks.unmarked.map(end => x(end.x)).join(', ') }));
  return parts.join(' ');
}

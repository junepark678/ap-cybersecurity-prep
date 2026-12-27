import { graphLine, graphNotes, graphText, noteLine, type GraphNoteId, type GraphTextId } from '../../text/graph';
import { formatAt, formatDistinct } from './numbers';
import { honestText, ulp, type GraphPoint, type PointKind, type PointNote } from './points';
import type { Viewport } from './viewport';

/**
 * Words for what point discovery found (points.ts): a point's name ("Root and minimum of f(x)"), its coordinates with the
 * digits its check supports, and each note about what could not be listed. Nothing here computes; `labelOf` names a function
 * by its id (`f(x)`, `y1`).
 */

/** The kinds a list of points can be narrowed to. */
export const POINT_FILTERS = ['all', 'roots', 'intersections', 'extrema', 'endpoints'] as const;
export type PointFilter = (typeof POINT_FILTERS)[number];

const KIND_WORD: Record<PointKind, GraphTextId> = {
  root: 'kindRoot', intersection: 'kindIntersection', maximum: 'kindMaximum', minimum: 'kindMinimum', endpoint: 'kindEndpoint',
  intercept: 'kindIntercept', left: 'kindLeft', right: 'kindRight'
};

/** Whether a point is one the filter shows. A point of several kinds (a root and minimum) shows under each. */
export function shownBy(filter: PointFilter, point: GraphPoint): boolean {
  switch (filter) {
    case 'all': return true;
    case 'roots': return point.kinds.includes('root');
    case 'intersections': return point.kinds.includes('intersection');
    case 'extrema': return point.kinds.includes('maximum') || point.kinds.includes('minimum');
    case 'endpoints': return point.kinds.includes('endpoint');
  }
}

const capital = (text: string): string => text.charAt(0).toUpperCase() + text.slice(1);

/** "Root of f(x)", "Root and minimum of f(x)", "Intersection of f(x) and g(x)". */
export function pointName(point: GraphPoint, labelOf: (id: string) => string): string {
  const words: string[] = point.kinds.map(kind => graphText[KIND_WORD[kind]]);
  const kinds = capital(words.reduce((joined, word) => graphLine('kindsJoin', { first: joined, second: word })));
  return point.ids.length > 1
    ? graphLine('pointTwo', { kinds, first: labelOf(point.ids[0]!), second: labelOf(point.ids[1]!) })
    : graphLine('pointOne', { kinds, name: labelOf(point.ids[0]!) });
}

/** "(1.41421356237, 0)". */
export const pointCoordinates = (point: GraphPoint): string => graphLine('pointCoordinates', { x: point.xText, y: point.yText });

/** Where a point is off the view vertically, in words, or ''. Points are only ever found inside the view's x range. */
export function pointWhere(point: GraphPoint, view: Viewport): string {
  if (point.y > view.yMax) return graphNotes.pointAbove;
  if (point.y < view.yMin) return graphNotes.pointBelow;
  return '';
}

/** The sentence the readout says for a chosen point. */
export function pointSentence(point: GraphPoint, labelOf: (id: string) => string, view: Viewport): string {
  let line = noteLine('pointSelected', { what: pointName(point, labelOf), x: point.xText, y: point.yText });
  if (point.touch) line += point.kinds.includes('intersection') ? graphNotes.pointTouchIntersection : graphNotes.pointTouchRoot;
  if (point.y > view.yMax) line += graphNotes.traceAbove;
  else if (point.y < view.yMin) line += graphNotes.traceBelow;
  return line;
}

/**
 * One note in words. The ends of a stretch and the place of a gap are printed as found (with the digits their search
 * supports); other places with the digits the view can tell apart (`columns` pixel columns across `view`, or `rows` pixel
 * rows up it for a place that is a value of y: a note `along` y, #376).
 */
export function pointNoteText(note: PointNote, labelOf: (id: string) => string, view: Viewport, columns: number, rows = columns): string {
  const alongY = 'along' in note && note.along === 'y';
  const resolution = alongY ? (view.yMax - view.yMin) / Math.max(1, rows) : (view.xMax - view.xMin) / Math.max(1, columns);
  const at = (x: number): string => formatAt(x, resolution);
  const pair = note.ids.length > 1;
  const names: Record<string, string> = pair ? { first: labelOf(note.ids[0]!), second: labelOf(note.ids[1]!) } : { name: labelOf(note.ids[0]!) };
  const line = (single: GraphNoteId, double: GraphNoteId, values: Record<string, string> = {}): string =>
    noteLine(pair ? double : single, { ...names, axis: alongY ? 'y' : 'x', ...values });
  switch (note.kind) {
    case 'notDrawn':
      return note.failure ? noteLine('noteNotDrawn', { ...names, reason: note.failure.code === 'budgetExceeded' ? graphNotes.budget : note.failure.message })
        : noteLine('noteNotDrawnPlain', names);
    case 'coarse': return line('noteCoarse', 'noteCoarsePair');
    case 'unresolved': return line('noteUnresolved', 'noteUnresolvedPair', { list: formatDistinct(note.at.slice(0, 8), resolution).join(', ') + (note.at.length > 8 ? ', ...' : '') });
    case 'rootBand': {
      const precision = (note.to - note.from) / 100;
      // Move one representable step outward before decimal rounding to keep both displayed ends outside the bracket.
      return noteLine(note.unresolved ? 'noteRootBandUnresolved' : 'noteRootBand', {
        ...names, from: honestText(note.from - ulp(note.from), precision, -1), to: honestText(note.to + ulp(note.to), precision, 1)
      });
    }
    case 'zero': return line('noteZero', 'noteZeroPair', { from: note.fromText, to: note.toText });
    case 'level': return noteLine(note.extreme === 'maximum' ? 'noteLevelMaximum' : 'noteLevelMinimum', { ...names, y: formatAt(note.y, Math.abs(note.y) * 1e-12 || 1e-12), from: note.fromText, to: note.toText });
    case 'gap': return line('noteGap', 'noteGapPair', { x: note.atText });
    case 'more': return pair ? line('noteMorePair', 'noteMorePair') : noteLine(note.what === 'extrema' ? 'noteMoreExtrema' : 'noteMoreRoots', names);
    case 'rejected': return line('noteRejected', 'noteRejectedPair', { x: at(note.at) });
    case 'unfinished': return line('noteUnfinished', 'noteUnfinishedPair');
  }
}

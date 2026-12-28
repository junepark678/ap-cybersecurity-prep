import { graphLine, graphNote, graphNotes, graphText, type GraphNoteId, type GraphTextId } from '../../text/graph';
import { formatAt, formatDistinct } from './numbers';
import { honestText, ulp, type GraphPoint, type PointKind, type PointNote } from './points';
import type { Viewport } from './viewport';

/**
 * Words for what point discovery found (points.ts): a point's name ("Root and minimum of f(x)"), and each note about what
 * could not be listed. Nothing here computes; `labelOf` names a function by its id (`f(x)`, `y1`).
 */

type PointFilter = 'all' | 'roots' | 'intersections' | 'extrema' | 'endpoints';

const KIND_WORD: Record<PointKind, GraphTextId> = {
  root: 'kindRoot', intersection: 'kindIntersection', maximum: 'kindMaximum', minimum: 'kindMinimum', endpoint: 'kindEndpoint',
  intercept: 'kindIntercept', left: 'kindLeft', right: 'kindRight', pole: 'kindPole'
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

/**
 * "Root of f(x)", "Root and minimum of f(x)", "Intersection of f(x) and g(x)". Where a relation (`relation`: a circle, a
 * line in x and y) meets the x axis that is its x-intercept: a relation has no roots (#720).
 */
export function pointName(point: GraphPoint, labelOf: (id: string) => string, relation = false): string {
  const words: string[] = point.kinds.map(kind => graphText[relation && kind === 'root' ? 'kindXIntercept' : KIND_WORD[kind]]);
  const kinds = capital(words.reduce((joined, word) => graphLine('kindsJoin', { first: joined, second: word })));
  return point.ids.length > 1
    ? graphLine('pointTwo', { kinds, first: labelOf(point.ids[0]!), second: labelOf(point.ids[1]!) })
    : graphLine('pointOne', { kinds, name: labelOf(point.ids[0]!) });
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
    graphNote(pair ? double : single, { ...names, axis: alongY ? 'y' : 'x', ...values });
  switch (note.kind) {
    case 'notDrawn':
      return note.failure ? graphNote('noteNotDrawn', { ...names, reason: note.failure.code === 'budgetExceeded' ? graphNotes.budget : note.failure.message })
        : graphNote('noteNotDrawnPlain', names);
    case 'coarse': return line('noteCoarse', 'noteCoarsePair');
    case 'unresolved': return line('noteUnresolved', 'noteUnresolvedPair', { list: formatDistinct(note.at.slice(0, 8), resolution).join(', ') + (note.at.length > 8 ? ', ...' : '') });
    case 'rootBand': {
      const precision = (note.to - note.from) / 100;
      // Move one representable step outward before decimal rounding to keep both displayed ends outside the bracket.
      return graphNote(note.unresolved ? 'noteRootBandUnresolved' : 'noteRootBand', {
        ...names, from: honestText(note.from - ulp(note.from), precision, -1), to: honestText(note.to + ulp(note.to), precision, 1)
      });
    }
    case 'zero': return line('noteZero', 'noteZeroPair', { from: note.fromText, to: note.toText });
    case 'level': return graphNote(note.extreme === 'maximum' ? 'noteLevelMaximum' : 'noteLevelMinimum', { ...names, y: formatAt(note.y, Math.abs(note.y) * 1e-12 || 1e-12), from: note.fromText, to: note.toText });
    case 'gap': return line('noteGap', 'noteGapPair', { x: note.atText });
    case 'more': return pair ? line('noteMorePair', 'noteMorePair') : graphNote(note.what === 'extrema' ? 'noteMoreExtrema' : 'noteMoreRoots', names);
    case 'rejected': return line('noteRejected', 'noteRejectedPair', { x: at(note.at) });
    case 'unfinished': return line('noteUnfinished', 'noteUnfinishedPair');
  }
}

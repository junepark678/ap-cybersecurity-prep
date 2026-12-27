/**
 * The words of the calculator's graph (ADR 0004 section 4) and of the points found on it. Placeholders are `{name}`;
 * `graphLine` fills them.
 */
export const graphText = {
  surfaceHome: 'Home',
  surfaceLabel: 'Graph of {rows}. x from {xMin} to {xMax}, y from {yMin} to {yMax}.',
  surfaceLabelEmpty: 'Empty graph. x from {xMin} to {xMax}, y from {yMin} to {yMax}.',
  surfaceView: 'x from {xMin} to {xMax}, y from {yMin} to {yMax}.',
  surfacePoint: '{what}: {at}',
  surfacePlace: '{row}: {at}',
  surfaceAlong: '{name} = {value}  {at}',
  surfaceUndefined: 'undefined',
  surfaceSearching: 'Finding points…',
  surfaceUnfinished: 'Not every point was found',
  surfaceNoPoints: 'No points here.',
  surfaceTooFine: 'Zoom in to see this',
  surfaceTooLong: 'Too long to draw',
  kindRoot: 'root',
  kindIntersection: 'intersection',
  kindMaximum: 'maximum',
  kindMinimum: 'minimum',
  kindEndpoint: 'endpoint',
  kindIntercept: 'y-intercept',
  kindLeft: 'leftmost point',
  kindRight: 'rightmost point',
  kindsJoin: '{first} and {second}',
  pointOne: '{kinds} of {name}',
  pointTwo: '{kinds} of {first} and {second}',
  pointCoordinates: '({x}, {y})',
} as const;

/** What point discovery says in words about what it could not list (`pointNoteText`). No screen shows these now, so they are apart and not shipped. */
export const graphNotes = {
  budget: 'This function is too expensive to draw completely.',
  xMin: 'x min',
  xMax: 'x max',
  yMin: 'y min',
  yMax: 'y max',
  traceAbove: ' The point is above the view.',
  traceBelow: ' The point is below the view.',
  pointSelected: '{what}: x = {x}, y = {y}.',
  pointTouchRoot: ' The curve touches zero here without crossing it.',
  pointTouchIntersection: ' The curves touch here without crossing.',
  pointAbove: 'above the view',
  pointBelow: 'below the view',
  noteNotDrawn: '{name} has no points listed: {reason}',
  noteNotDrawnPlain: '{name} has no points listed, because it is not graphed.',
  noteCoarse: '{name} is too fine to follow at this zoom, so no points are listed for it. Zoom in.',
  noteCoarsePair: 'Where {first} and {second} meet is too fine to follow at this zoom, so no intersections are listed. Zoom in.',
  noteUnresolved: '{name} could not be checked near {axis} = {list}; points there may be missing.',
  noteUnresolvedPair: 'Where {first} and {second} meet could not be checked near {axis} = {list}; intersections there may be missing.',
  noteRootBand: '{name} has a possible root between {from} and {to}.',
  noteRootBandUnresolved: '{name} has an unresolved root between {from} and {to}.',
  noteZero: '{name} is zero from {axis} = {from} to {to}: every {axis} there is a root, so no single root is listed.',
  noteZeroPair: '{first} and {second} are equal from {axis} = {from} to {to}: every {axis} there is an intersection, so none is listed.',
  noteLevelMaximum: '{name} is level at its highest, y = {y}, from x = {from} to {to}, so no single maximum is listed.',
  noteLevelMinimum: '{name} is level at its lowest, y = {y}, from x = {from} to {to}, so no single minimum is listed.',
  noteMoreRoots: '{name} has more roots in view than are listed. Zoom in to see the rest.',
  noteMoreExtrema: '{name} has more maxima and minima in view than are listed. Zoom in to see the rest.',
  noteMorePair: '{first} and {second} meet more often in view than is listed. Zoom in to see the rest.',
  noteRejected: 'A possible root of {name} near {axis} = {x} failed its check, so it is not listed.',
  noteGap: '{name} is not defined at {axis} = {x}, so the point its graph approaches there is not listed.',
  noteGapPair: '{first} and {second} are not both defined at {axis} = {x}, where they would meet, so no intersection is listed there.',
  noteRejectedPair: 'A possible intersection of {first} and {second} near {axis} = {x} failed its check, so it is not listed.',
  noteUnfinished: 'Not every point of {name} could be checked in the time allowed. Zoom in for the rest.',
  noteUnfinishedPair: 'Not every intersection of {first} and {second} could be checked in the time allowed. Zoom in for the rest.',
} as const;

export type GraphTextId = keyof typeof graphText;
export type GraphNoteId = keyof typeof graphNotes;

const filled = (text: string, values: Readonly<Record<string, string | number>>): string =>
  text.replace(/\{(\w+)\}/g, (_, key: string) => String(values[key] ?? `{${key}}`));

/** A catalogue entry with its `{name}` placeholders filled. */
export const graphLine = (id: GraphTextId, values: Readonly<Record<string, string | number>> = {}): string => filled(graphText[id], values);

/** The same for a note. */
export const noteLine = (id: GraphNoteId, values: Readonly<Record<string, string | number>> = {}): string => filled(graphNotes[id], values);

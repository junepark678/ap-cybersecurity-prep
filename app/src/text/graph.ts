/**
 * The words of the calculator's graph (ADR 0004 section 4) and of the points found on it. Placeholders are `{name}`;
 * `graphLine` fills them.
 */
export const graphText = {
  // Shown: only the two lines for a row that has nothing to draw.
  surfaceHome: 'Home',
  surfaceLabel: 'Graph of {rows}. x from {xMin} to {xMax}, y from {yMin} to {yMax}.',
  surfaceLabelEmpty: 'Empty graph. x from {xMin} to {xMax}, y from {yMin} to {yMax}.',
  surfaceView: 'x from {xMin} to {xMax}, y from {yMin} to {yMax}.',
  surfacePoint: '{what}: ({x}, {y})',
  surfacePlace: '{row}: ({x}, {y})',
  surfaceNoPoints: 'No points here.',
  surfaceTooFine: 'Zoom in to see this',
  surfaceTooLong: 'Too long to draw',
  budget: 'This function is too expensive to draw completely.',
  xMin: 'x min',
  xMax: 'x max',
  yMin: 'y min',
  yMax: 'y max',
  traceAbove: ' The point is above the view.',
  traceBelow: ' The point is below the view.',
  pointsAll: 'All points',
  pointsRoots: 'Roots',
  pointsIntersections: 'Intersections',
  pointsExtrema: 'Maxima and minima',
  pointsEndpoints: 'Endpoints',
  kindRoot: 'root',
  kindIntersection: 'intersection',
  kindMaximum: 'maximum',
  kindMinimum: 'minimum',
  kindEndpoint: 'endpoint',
  kindsJoin: '{first} and {second}',
  pointOne: '{kinds} of {name}',
  pointTwo: '{kinds} of {first} and {second}',
  pointCoordinates: '({x}, {y})',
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
  notePairsLimited: 'Intersections are looked for among the first {count} graphed rows only.',
  noteNotSearched: 'Where {first} and {second} meet is not looked for, because neither is a function of x or of y.',
} as const;

export type GraphTextId = keyof typeof graphText;

/** A catalogue entry with its `{name}` placeholders filled. */
export function graphLine(id: GraphTextId, values: Readonly<Record<string, string | number>> = {}): string {
  return graphText[id].replace(/\{(\w+)\}/g, (_, key: string) => String(values[key] ?? `{${key}}`));
}

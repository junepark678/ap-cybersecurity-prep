/**
 * Strings of the graph lab (dist/gallery-graph.html, development builds only): a test bench that mounts the graph panel
 * the way the calculator workspace will, with rows to edit and the saved state of two attempts. Nothing here ships in
 * a release build.
 */
export const graphLabText = {
  windowTitle: 'Graph lab',
  title: 'Graph lab',
  devNote: 'Development build only',
  intro: 'The graph panel on its own, with its state kept per attempt the way the calculator will keep it. Close and reopen the calculator, or switch attempts, to see that the saved viewport and table come back unchanged and never leak between attempts.',
  attempts: 'Attempt',
  attempt: 'Attempt {n}',
  rows: 'Rows',
  row: 'Row {n}',
  preset: 'Example rows',
  presetLines: 'Lines',
  presetQuadratics: 'Quadratics',
  presetCurvature: 'High curvature',
  presetRoots: 'Roots',
  presetDomain: 'Restricted domains',
  presetAsymptotes: 'Vertical asymptotes',
  presetJumps: 'Jumps',
  presetMixed: 'Mixed',
  presetVertical: 'Vertical line',
  presetCircleLine: 'Circle and line',
  presetInequalities: 'Strict and inclusive inequalities',
  presetSystem: 'System of inequalities',
  presetEmpty: 'System with no solution',
  presetTangent: 'Line tangent to a circle',
  presetNested: 'Nested regions',
  presetUnsupported: 'Relations not graphed',
  presetPiecewise: 'Piecewise functions',
  presetParametric: 'Parameter and parametric paths',
  presetPolar: 'Polar curve',
  presetSequences: 'Sequence and sum',
  presetFine: 'Curve too fine to draw',
  presetUnsupportedCurves: 'Curves not graphed',
  addRow: 'Add row',
  closeCalculator: 'Close calculator',
  reopenCalculator: 'Reopen calculator',
  closed: 'The calculator is closed. Its work is cancelled and its state is saved.',
  stored: 'Saved calculator state',
  resetNotice: 'Saved state for this attempt could not be used, so the defaults were restored.'
} as const;

export const fitText = {
  title: 'Fit paired data',
  row: 'Row',
  x: 'x',
  y: 'y',
  model: 'Model',
  linear: 'Linear',
  quadratic: 'Quadratic',
  exponential: 'Exponential',
  linearFormula: 'y = m·x + b',
  quadraticFormula: 'y = a·x² + b·x + c',
  exponentialFormula: 'y = a·bˣ',
  addRow: 'Add data row',
  predictAt: 'Predict at x',
  invalidPrediction: 'Enter a number for the prediction x.',
  outsideRange: 'The result is outside the calculator’s numeric range.',
  undefined: 'undefined',
  m: 'm',
  a: 'a',
  b: 'b',
  c: 'c',
  r: 'r',
  r2: 'r²',
  R2: 'R²',
  logR2: 'r² (log-linear fit)',
  scatter: 'Data points',
  curve: 'Fitted curve'
} as const;

export const fitCell = (row: number, column: 'x' | 'y'): string => `Row ${row}, ${column}`;
export const fitMissing = (row: number, column: 'x' | 'y'): string => `Row ${row} needs a value in column ${column}.`;
export const fitNumeric = (row: number, column: 'x' | 'y'): string => `Row ${row}, column ${column}: enter a finite number.`;
export const fitPositive = (rows: readonly number[]): string =>
  `Exponential fitting requires y > 0. Check ${rows.length === 1 ? 'row' : 'rows'} ${rows.join(', ')}.`;
export const fitDistinct = (count: number): string => `This model needs at least ${count} distinct x values.`;
export const fitEqual = 'All x values are equal. Use different x values to fit a model.';
export const fitSingular = 'The x values are too nearly dependent to fit this model reliably.';
export const fitPointCount = (count: number): string => `${count} data ${count === 1 ? 'point' : 'points'}`;
export const fitPrediction = (value: string): string => `Predicted y = ${value}`;

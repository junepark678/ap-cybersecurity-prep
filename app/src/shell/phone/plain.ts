// A sentence of the bank as the phone's own text (#709). A sheet names its traps with small formulas in them, `\(x^{2}\)`,
// which the document draws and a native row cannot.

const SIGNS: Record<string, string> = {
  pi: 'π', theta: 'θ', infty: '∞', int: '∫', cdot: '·', times: '×', le: '≤', leq: '≤', ge: '≥', geq: '≥', ne: '≠', neq: '≠', pm: '±', to: '→', sum: '∑', Delta: 'Δ',
};
const NORMAL = '0123456789+-=()n', RAISED = '⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾ⁿ', LOWERED = '₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎ₙ';

/** The characters of `text` in the small letters there are for them. Where one has none, all stay and `mark` says it. */
function small(text: string, letters: string, mark: string): string {
  const found = [...text].map(sign => sign === 'x' && mark === '^' ? 'ˣ' : NORMAL.includes(sign) ? letters[NORMAL.indexOf(sign)] : null);
  return found.includes(null) ? `${mark}${text.length > 1 ? `(${text})` : text}` : found.join('');
}
const inOne = (text: string): string => /^[\p{L}\d∞]+$/u.test(text) ? text : `(${text})`;

const plainFormula = (source: string): string => source
  // A long space or a thin one is one space, or none.
  .replace(/\\[,;:! ]/g, ' ')
  // The signs first, so that a fraction or a power holds what will be shown.
  .replace(/\\([A-Za-z]+)/g, (command, name: string) => name === 'frac' || name === 'sqrt' ? command : SIGNS[name] ?? `${name}`)
  .replace(/([πθ∞]) (?=[\p{L}\d(])/gu, '$1')
  .replace(/\^(?:\{([^{}]*)\}|(.))/g, (_, group?: string, one?: string) => small(group ?? one!, RAISED, '^'))
  .replace(/_(?:\{([^{}]*)\}|(.))/g, (_, group?: string, one?: string) => small(group ?? one!, LOWERED, '_'))
  .replace(/\\frac\{([^{}]*)\}\{([^{}]*)\}/g, (_, top: string, bottom: string) => `${inOne(top)}/${inOne(bottom)}`)
  .replace(/\\sqrt\{([^{}]*)\}/g, (_, under: string) => `√(${under})`)
  .replace(/'/g, '′').replace(/-/g, '−').replace(/[\\{}]/g, '');

/** The sentence with its formulas in plain characters. */
export const plainWords = (words: string): string => words.replace(/\\\((.*?)\\\)/g, (_, source: string) => plainFormula(source));

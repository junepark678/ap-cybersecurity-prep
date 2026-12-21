/**
 * Words a screen reader hears for a formula (#342, ADR 0005 section 4). The renderer builds each formula's spoken text
 * from these, in reading order, unless the package gives the formula its own `alt`. All wording is ours.
 */
export const mathSpeech = {
  fraction: 'the fraction {num}, over {den}, end fraction',
  simpleFraction: '{num} over {den}',
  binomial: '{top} choose {bottom}',
  squareRoot: 'the square root of {body}, end root',
  cubeRoot: 'the cube root of {body}, end root',
  root: 'the root of index {index} of {body}, end root',
  squared: '{base} squared',
  cubed: '{base} cubed',
  prime: '{base} prime',
  doublePrime: '{base} double prime',
  power: '{base} to the power {sup}',
  powerEnd: '{base} to the power {sup}, end power',
  subscript: '{base} sub {sub}',
  subscriptEnd: '{base} sub {sub}, end sub',
  sumFromTo: 'the sum from {sub} to {sup} of',
  sumOver: 'the sum over {sub} of',
  productFromTo: 'the product from {sub} to {sup} of',
  productOver: 'the product over {sub} of',
  integralFromTo: 'the {name} from {sub} to {sup} of',
  integralOver: 'the {name} over {sub} of',
  integral: 'the {name} of',
  largeOnlyAbove: 'the {name}, with {sup} above, of',
  limit: 'the limit as {sub} of',
  limitAbove: 'the limit as {sub}, with {sup} above, of',
  limitFunction: 'the {name} over {sub} of',
  limitFunctionAbove: 'the {name} over {sub}, with {sup} above, of',
  limitFunctionOnlyAbove: 'the {name}, with {sup} above, of',
  absolute: 'the absolute value of {body}, end absolute value',
  norm: 'the norm of {body}, end norm',
  matrix: 'the {rows} by {columns} matrix: {body}; end matrix',
  determinant: 'the {rows} by {columns} determinant: {body}; end determinant',
  matrixRow: 'row {n}: {cells}',
  piecewise: 'piecewise: {body}; end piecewise',
  caseWhen: '{value}, if {condition}',
  caseOtherwise: '{value}, {condition}',
  /**
   * A condition authored with its own punctuation first (`\text{, otherwise}`) follows its value directly, unless a
   * digit follows the mark (`\text{.5}`): that condition takes caseWhen.
   */
  caseAttached: '{value}{condition}',
  bar: '{base} bar',
  hat: '{base} hat',
  vector: 'vector {base}',
  capital: 'capital {letter}',
  approaches: 'approaches',
} as const;

/** Spoken names of single characters. Anything absent is read as itself. */
export const mathWords: Record<string, string> = {
  '+': 'plus', '−': 'minus', '=': 'equals', '<': 'is less than', '>': 'is greater than', '≤': 'is less than or equal to',
  '≥': 'is greater than or equal to', '≠': 'is not equal to', '≈': 'is approximately equal to', '≡': 'is equivalent to',
  '∼': 'is similar to', '≃': 'is asymptotically equal to', '≅': 'is congruent to', '∝': 'is proportional to',
  '×': 'times', '⋅': 'times', '÷': 'divided by', '/': 'divided by', '±': 'plus or minus', '∓': 'minus or plus',
  '∘': 'composed with', '∪': 'union', '∩': 'intersection', '∖': 'set minus', '∧': 'and', '∨': 'or', '¬': 'not',
  '∈': 'is an element of', '∉': 'is not an element of', '⊂': 'is a subset of', '⊆': 'is a subset of or equal to',
  '⊃': 'is a superset of', '⊇': 'is a superset of or equal to', '→': 'right arrow', '←': 'left arrow',
  '⇒': 'implies', '⟹': 'implies', '⇐': 'is implied by', '⇔': 'if and only if', '⟺': 'if and only if',
  '↦': 'maps to', '⊥': 'is perpendicular to', '∥': 'is parallel to', '∣': 'divides', '∀': 'for all',
  '∃': 'there exists', '∠': 'angle', '′': 'prime', '…': 'dot dot dot', '⋯': 'dot dot dot', '⋮': 'vertical dots',
  '⋱': 'diagonal dots', '∞': 'infinity', '∂': 'partial', '∇': 'nabla', '∅': 'the empty set', 'ℓ': 'ell', '%': 'percent',
  '(': 'open paren', ')': 'close paren', '[': 'open bracket', ']': 'close bracket', '{': 'open brace',
  '}': 'close brace', '|': 'vertical bar', '‖': 'double vertical bar', '⟨': 'open angle bracket',
  '⟩': 'close angle bracket', '⌊': 'open floor', '⌋': 'close floor', '⌈': 'open ceiling', '⌉': 'close ceiling',
  ',': 'comma', ';': 'semicolon', ':': 'colon', '!': 'factorial', '.': 'point', '∑': 'sum', '∏': 'product',
  '∫': 'integral', '∬': 'double integral', '∭': 'triple integral', '∮': 'contour integral',
  'α': 'alpha', 'β': 'beta', 'γ': 'gamma', 'δ': 'delta', 'ϵ': 'epsilon', 'ε': 'epsilon', 'ζ': 'zeta', 'η': 'eta',
  'θ': 'theta', 'ϑ': 'theta', 'ι': 'iota', 'κ': 'kappa', 'λ': 'lambda', 'μ': 'mu', 'ν': 'nu', 'ξ': 'xi', 'π': 'pi',
  'ρ': 'rho', 'σ': 'sigma', 'τ': 'tau', 'υ': 'upsilon', 'ϕ': 'phi', 'φ': 'phi', 'χ': 'chi', 'ψ': 'psi', 'ω': 'omega',
  'Γ': 'capital gamma', 'Δ': 'capital delta', 'Θ': 'capital theta', 'Λ': 'capital lambda', 'Ξ': 'capital xi',
  'Π': 'capital pi', 'Σ': 'capital sigma', 'Υ': 'capital upsilon', 'Φ': 'capital phi', 'Ψ': 'capital psi',
  'Ω': 'capital omega', 'ℝ': 'the real numbers', 'ℕ': 'the natural numbers', 'ℤ': 'the integers',
  'ℚ': 'the rational numbers', 'ℂ': 'the complex numbers',
};

/** Spoken names of named functions. */
export const mathFunctions: Record<string, string> = {
  sin: 'sine', cos: 'cosine', tan: 'tangent', sec: 'secant', csc: 'cosecant', cot: 'cotangent', arcsin: 'arc sine',
  arccos: 'arc cosine', arctan: 'arc tangent', sinh: 'hyperbolic sine', cosh: 'hyperbolic cosine',
  tanh: 'hyperbolic tangent', ln: 'natural log', log: 'log', exp: 'exponential', det: 'determinant',
  gcd: 'greatest common divisor', lim: 'limit', max: 'maximum', min: 'minimum', sup: 'supremum', inf: 'infimum',
};

/** Words that already introduce a condition in a piecewise case, so none is added before them. */
export const mathConditionWords = ['if', 'when', 'for', 'otherwise', 'else', 'unless'];

/** Fill `{name}` slots. */
export const fillMath = (template: string, values: Record<string, string | number>): string =>
  template.replace(/\{(\w+)\}/g, (_, name: string) => String(values[name] ?? ''));

/** Names and labels the v2 renderer shows or speaks around formulas and diagrams (#342). */
export const mathText = {
  /** A display formula wider than its pane takes focus so the keyboard can scroll it. */
  formulaScroll: 'Formula, scroll sideways to read all of it',
  table: 'Table',
  diagram: 'Diagram: {alt}',
  flowStep: 'Step {n}',
  /** A diagram label wider than its box takes focus so the keyboard can scroll it. */
  flowStepScroll: 'Step {n}, scroll sideways to read all of it',
  flowLeadsTo: 'Leads to {targets}',
  flowTarget: 'step {n}',
  flowEnd: 'End of diagram',
  /** A figure wider than its pane takes focus so the keyboard can scroll it (ADR 0008). */
  figureScroll: 'Figure, scroll sideways to see all of it',
  /** The disclosure that holds a figure's long description. */
  figureDescription: 'Description of figure',
  /** What stands in a figure's place when its image cannot be shown. */
  figureMissing: 'Figure could not be shown: {alt}',
} as const;

// The closed TeX subset of schema-v2 content (#342, ADR 0005). Formulas are written in a small, fixed part of TeX and
// drawn as native MathML by the renderer. Anything outside the subset is refused when a package is compiled
// (tools/apcy/mathtex.py, which mirrors this file) and again when the app loads it, so an unsupported command never
// reaches a student as raw source. The shared corpus (math-corpus.json) holds both implementations to the same verdicts.
//
// A formula appears in two ways:
//   - a `math-inline` or `math-display` stem block, whose `tex` is the formula alone;
//   - inside any other content string (directions, paragraphs, choices, table cells, diagram labels, explanations and
//     rubric criteria), between `\(` and `\)` for inline math or `\[` and `\]` for display math. Outside math those
//     four pairs are reserved; every other backslash in prose is literal text.

export type MathProblemCode = 'math.syntax' | 'math.unsupported' | 'math.delimiter' | 'math.limit';
/** `at` is a UTF-16 offset into the string that was checked. */
export interface MathProblem { code: MathProblemCode; at: number; detail: string }

export type MathEnv = 'matrix' | 'pmatrix' | 'bmatrix' | 'Bmatrix' | 'vmatrix' | 'cases';
/** How an operator behaves: a fence stretches only between \left and \right; a large operator takes limits. */
export type OpRole = 'fence' | 'large' | 'rel' | 'bin' | 'punct' | 'ord';

export type MathNode =
  | { t: 'row'; items: MathNode[] }
  | { t: 'mi'; text: string; normal?: boolean }
  | { t: 'mn'; text: string }
  | { t: 'mo'; text: string; role: OpRole; limits?: boolean }
  /** A named function such as sin or lim. `limits` puts its scripts under it in display style. */
  | { t: 'fn'; name: string; limits: boolean }
  | { t: 'mtext'; text: string }
  | { t: 'space'; em: number }
  | { t: 'frac'; num: MathNode; den: MathNode; style?: 'display' | 'text' }
  | { t: 'binom'; top: MathNode; bottom: MathNode }
  | { t: 'sqrt'; body: MathNode; index?: MathNode }
  | { t: 'scripts'; base: MathNode; sub?: MathNode; sup?: MathNode }
  | { t: 'fenced'; open: string; close: string; body: MathNode }
  | { t: 'table'; env: MathEnv; rows: MathNode[][] }
  | { t: 'accent'; base: MathNode; mark: string };

export type MathResult = { ok: true; node: MathNode } | { ok: false; problem: MathProblem };

/** Limits that keep a formula small enough to lay out and speak (ADR 0005 section 3). */
export const MATH_LIMITS = { length: 4000, depth: 32, rows: 20, columns: 20 } as const;

const GREEK: Record<string, string> = {
  alpha: 'α', beta: 'β', gamma: 'γ', delta: 'δ', epsilon: 'ϵ', varepsilon: 'ε', zeta: 'ζ', eta: 'η', theta: 'θ',
  vartheta: 'ϑ', iota: 'ι', kappa: 'κ', lambda: 'λ', mu: 'μ', nu: 'ν', xi: 'ξ', pi: 'π', rho: 'ρ', sigma: 'σ',
  tau: 'τ', upsilon: 'υ', phi: 'ϕ', varphi: 'φ', chi: 'χ', psi: 'ψ', omega: 'ω',
};
const CAPITAL_GREEK: Record<string, string> = {
  Gamma: 'Γ', Delta: 'Δ', Theta: 'Θ', Lambda: 'Λ', Xi: 'Ξ', Pi: 'Π', Sigma: 'Σ', Upsilon: 'Υ', Phi: 'Φ', Psi: 'Ψ',
  Omega: 'Ω',
};
/** Identifiers drawn upright or italic by the engine's own rules. */
const ORDINARY: Record<string, string> = { infty: '∞', partial: '∂', nabla: '∇', emptyset: '∅', ell: 'ℓ' };
const OPERATORS: Record<string, [string, OpRole]> = {
  pm: ['±', 'bin'], mp: ['∓', 'bin'], times: ['×', 'bin'], div: ['÷', 'bin'], cdot: ['⋅', 'bin'], circ: ['∘', 'bin'],
  cup: ['∪', 'bin'], cap: ['∩', 'bin'], setminus: ['∖', 'bin'], land: ['∧', 'bin'], lor: ['∨', 'bin'],
  le: ['≤', 'rel'], leq: ['≤', 'rel'], ge: ['≥', 'rel'], geq: ['≥', 'rel'], ne: ['≠', 'rel'], neq: ['≠', 'rel'],
  lt: ['<', 'rel'], gt: ['>', 'rel'], approx: ['≈', 'rel'], equiv: ['≡', 'rel'], sim: ['∼', 'rel'], simeq: ['≃', 'rel'],
  cong: ['≅', 'rel'], propto: ['∝', 'rel'], in: ['∈', 'rel'], notin: ['∉', 'rel'], subset: ['⊂', 'rel'],
  subseteq: ['⊆', 'rel'], supset: ['⊃', 'rel'], supseteq: ['⊇', 'rel'], to: ['→', 'rel'], rightarrow: ['→', 'rel'],
  leftarrow: ['←', 'rel'], Rightarrow: ['⇒', 'rel'], Leftarrow: ['⇐', 'rel'], Leftrightarrow: ['⇔', 'rel'],
  implies: ['⟹', 'rel'], iff: ['⟺', 'rel'], mapsto: ['↦', 'rel'], perp: ['⊥', 'rel'], parallel: ['∥', 'rel'],
  mid: ['∣', 'rel'], forall: ['∀', 'ord'], exists: ['∃', 'ord'], neg: ['¬', 'ord'], angle: ['∠', 'ord'],
  prime: ['′', 'ord'], ldots: ['…', 'punct'], dots: ['…', 'punct'], cdots: ['⋯', 'punct'], vdots: ['⋮', 'punct'],
  ddots: ['⋱', 'punct'], langle: ['⟨', 'fence'], rangle: ['⟩', 'fence'], lvert: ['|', 'fence'], rvert: ['|', 'fence'],
  lVert: ['‖', 'fence'], rVert: ['‖', 'fence'], lfloor: ['⌊', 'fence'], rfloor: ['⌋', 'fence'], lceil: ['⌈', 'fence'],
  rceil: ['⌉', 'fence'],
  '{': ['{', 'fence'], '}': ['}', 'fence'], '|': ['‖', 'fence'], '%': ['%', 'ord'],
};
/** Large operators: a sum or product takes its limits under and over it in display style; an integral beside it. */
const LARGE: Record<string, [string, boolean]> = {
  sum: ['∑', true], prod: ['∏', true], int: ['∫', false], iint: ['∬', false], iiint: ['∭', false], oint: ['∮', false],
};
const FUNCTIONS = new Set(['sin', 'cos', 'tan', 'sec', 'csc', 'cot', 'arcsin', 'arccos', 'arctan', 'sinh', 'cosh', 'tanh',
  'ln', 'log', 'exp', 'det', 'gcd']);
const LIMIT_FUNCTIONS = new Set(['lim', 'max', 'min', 'sup', 'inf']);
const SPACES: Record<string, number> = { ',': 0.1667, ':': 0.2222, ';': 0.2778, ' ': 0.3333, quad: 1, qquad: 2 };
const ACCENTS: Record<string, string> = { bar: '¯', hat: '^', vec: '→' };
const ENVIRONMENTS = new Set<MathEnv>(['matrix', 'pmatrix', 'bmatrix', 'Bmatrix', 'vmatrix', 'cases']);
/** Delimiters \left and \right accept; '' is the invisible `.`. */
const DELIMITERS: Record<string, string> = {
  '(': '(', ')': ')', '[': '[', ']': ']', '|': '|', '.': '', '\\{': '{', '\\}': '}', '\\langle': '⟨', '\\rangle': '⟩',
  '\\lvert': '|', '\\rvert': '|', '\\lVert': '‖', '\\rVert': '‖', '\\|': '‖', '\\lfloor': '⌊', '\\rfloor': '⌋',
  '\\lceil': '⌈', '\\rceil': '⌉',
};
const ASCII_OPERATORS: Record<string, [string, OpRole]> = {
  '+': ['+', 'bin'], '-': ['−', 'bin'], '=': ['=', 'rel'], '<': ['<', 'rel'], '>': ['>', 'rel'], '(': ['(', 'fence'],
  ')': [')', 'fence'], '[': ['[', 'fence'], ']': [']', 'fence'], '|': ['|', 'fence'], '/': ['/', 'ord'],
  ',': [',', 'punct'], ';': [';', 'punct'], ':': [':', 'rel'], '!': ['!', 'ord'], '.': ['.', 'punct'],
};

const has = (record: object, key: string) => Object.prototype.hasOwnProperty.call(record, key);

/** Commands that take no argument and stand for one symbol: valid as a bare script or fraction argument. */
function symbolOf(name: string): MathNode | null {
  if (has(GREEK, name)) return { t: 'mi', text: GREEK[name] };
  if (has(CAPITAL_GREEK, name)) return { t: 'mi', text: CAPITAL_GREEK[name], normal: true };
  if (has(ORDINARY, name)) return { t: 'mi', text: ORDINARY[name] };
  if (has(OPERATORS, name)) return { t: 'mo', text: OPERATORS[name][0], role: OPERATORS[name][1] };
  if (has(LARGE, name)) return { t: 'mo', text: LARGE[name][0], role: 'large', limits: LARGE[name][1] };
  if (FUNCTIONS.has(name)) return { t: 'fn', name, limits: false };
  if (LIMIT_FUNCTIONS.has(name)) return { t: 'fn', name, limits: true };
  return null;
}

class Problem extends Error {
  constructor(readonly problem: MathProblem) { super(problem.detail); }
}

type Token = { kind: 'cmd'; name: string; at: number; end: number } | { kind: 'char'; ch: string; at: number; end: number } | { kind: 'eof'; at: number; end: number };

const isLetter = (ch: string) => /^[A-Za-z]$/.test(ch);
const isDigit = (ch: string) => /^[0-9]$/.test(ch);
const isSpace = (ch: string) => ch === ' ' || ch === '\t' || ch === '\n' || ch === '\r';

class Parser {
  private at = 0;
  private depth = 0;
  constructor(private readonly src: string) {}

  private fail(code: MathProblemCode, detail: string, at = this.at): never {
    throw new Problem({ code, at, detail });
  }

  private skipSpace() {
    while (this.at < this.src.length && isSpace(this.src[this.at])) this.at += 1;
  }

  /** The next token without consuming it. */
  private peek(): Token {
    this.skipSpace();
    const { src, at } = this;
    if (at >= src.length) return { kind: 'eof', at, end: at };
    const ch = src[at];
    if (ch !== '\\') return { kind: 'char', ch, at, end: at + 1 };
    if (at + 1 >= src.length) this.fail('math.syntax', 'a backslash ends the formula', at);
    if (!isLetter(src[at + 1])) return { kind: 'cmd', name: src[at + 1], at, end: at + 2 };
    let end = at + 1;
    while (end < src.length && isLetter(src[end])) end += 1;
    return { kind: 'cmd', name: src.slice(at + 1, end), at, end };
  }

  private take(): Token {
    const token = this.peek();
    this.at = token.end;
    return token;
  }

  private enter(at: number) {
    this.depth += 1;
    if (this.depth > MATH_LIMITS.depth) this.fail('math.limit', 'the formula nests too deeply', at);
  }

  parse(): MathNode {
    if (this.src.length > MATH_LIMITS.length) this.fail('math.limit', 'the formula is too long', 0);
    const lone = loneSurrogate(this.src);
    if (lone >= 0) this.fail('math.syntax', `${describeChar(this.src[lone])} is half of a character`, lone);
    if ([...this.src].every(isSpace)) this.fail('math.syntax', 'the formula is empty', 0);
    const items = this.row(() => false);
    const rest = this.peek();
    if (rest.kind !== 'eof') this.fail('math.syntax', `unexpected ${display(rest)}`, rest.at);
    return items.length === 1 ? items[0] : { t: 'row', items };
  }

  /** Atoms with their scripts until `stop` accepts the next token or the formula ends. */
  private row(stop: (token: Token) => boolean): MathNode[] {
    const items: MathNode[] = [];
    for (;;) {
      const token = this.peek();
      if (token.kind === 'eof' || stop(token)) return items;
      items.push(this.scripted());
    }
  }

  private scripted(): MathNode {
    const start = this.peek();
    const base = this.primary();
    let sub: MathNode | undefined;
    let sup: MathNode | undefined;
    const primes: MathNode[] = [];
    let explicitSup = false;
    for (;;) {
      const token = this.peek();
      if (token.kind !== 'char') break;
      if (token.ch === "'") {
        if (explicitSup) this.fail('math.syntax', 'a prime follows a superscript', token.at);
        this.take();
        primes.push({ t: 'mo', text: '′', role: 'ord' });
      } else if (token.ch === '^') {
        if (explicitSup) this.fail('math.syntax', 'double superscript', token.at);
        this.take();
        explicitSup = true;
        sup = this.argument('^');
      } else if (token.ch === '_') {
        if (sub) this.fail('math.syntax', 'double subscript', token.at);
        this.take();
        sub = this.argument('_');
      } else break;
    }
    if (primes.length) sup = sup ? { t: 'row', items: [...primes, sup] } : primes.length === 1 ? primes[0] : { t: 'row', items: primes };
    if (!sub && !sup) return base;
    if (base.t === 'space') this.fail('math.syntax', 'a script needs a base', start.at);
    return { t: 'scripts', base, ...(sub ? { sub } : {}), ...(sup ? { sup } : {}) };
  }

  /** A script or command argument: a braced group or one character or symbol. */
  private argument(what: string): MathNode {
    const token = this.peek();
    if (token.kind === 'eof') this.fail('math.syntax', `${what} needs an argument`, token.at);
    if (token.kind === 'char') {
      if (token.ch === '{') return this.group();
      this.take();
      if (isDigit(token.ch)) return { t: 'mn', text: token.ch };
      if (isLetter(token.ch)) return { t: 'mi', text: token.ch };
      return this.fail('math.syntax', `put the argument of ${what} in braces`, token.at);
    }
    const symbol = symbolOf(token.name);
    if (!symbol) {
      if (this.known(token.name)) this.fail('math.syntax', `put the argument of ${what} in braces`, token.at);
      this.fail('math.unsupported', `\\${token.name}`, token.at);
    }
    this.take();
    return symbol;
  }

  private known(name: string): boolean {
    return symbolOf(name) !== null || ['frac', 'dfrac', 'tfrac', 'binom', 'sqrt', 'left', 'right', 'begin', 'end', 'text',
      'mathrm', 'mathbb', '\\'].includes(name) || has(SPACES, name) || has(ACCENTS, name);
  }

  private group(): MathNode {
    const open = this.take();
    this.enter(open.at);
    const items = this.row(token => token.kind === 'char' && token.ch === '}');
    const close = this.take();
    if (close.kind !== 'char' || close.ch !== '}') this.fail('math.syntax', 'a brace is not closed', open.at);
    this.depth -= 1;
    return items.length === 1 ? items[0] : { t: 'row', items };
  }

  private primary(): MathNode {
    const token = this.peek();
    if (token.kind === 'eof') this.fail('math.syntax', 'the formula ends early', token.at);
    if (token.kind === 'char') return this.character(token);
    return this.command(token);
  }

  private character(token: Extract<Token, { kind: 'char' }>): MathNode {
    const { ch, at } = token;
    if (ch === '{') return this.group();
    if (isDigit(ch)) {
      let end = at;
      while (end < this.src.length && isDigit(this.src[end])) end += 1;
      if (this.src[end] === '.' && isDigit(this.src[end + 1] ?? '')) {
        end += 1;
        while (end < this.src.length && isDigit(this.src[end])) end += 1;
      }
      this.at = end;
      return { t: 'mn', text: this.src.slice(at, end) };
    }
    if (isLetter(ch)) { this.take(); return { t: 'mi', text: ch }; }
    if (has(ASCII_OPERATORS, ch)) {
      this.take();
      const [text, role] = ASCII_OPERATORS[ch];
      return { t: 'mo', text, role };
    }
    if (ch === '}') this.fail('math.syntax', 'a closing brace has no opening brace', at);
    if (ch === '^' || ch === '_' || ch === "'") this.fail('math.syntax', 'a script needs a base', at);
    if (ch === '&') this.fail('math.syntax', '& is used outside a matrix or cases', at);
    return this.fail('math.unsupported', describeChar(ch), at);
  }

  private command(token: Extract<Token, { kind: 'cmd' }>): MathNode {
    const { name, at } = token;
    const symbol = symbolOf(name);
    if (symbol) { this.take(); return symbol; }
    if (has(SPACES, name)) { this.take(); return { t: 'space', em: SPACES[name] }; }
    this.take();
    this.enter(at);
    const node = this.structure(name, at);
    this.depth -= 1;
    return node;
  }

  private structure(name: string, at: number): MathNode {
    switch (name) {
      case 'frac': case 'dfrac': case 'tfrac': {
        const num = this.argument(`\\${name}`);
        const den = this.argument(`\\${name}`);
        return { t: 'frac', num, den, ...(name === 'dfrac' ? { style: 'display' as const } : name === 'tfrac' ? { style: 'text' as const } : {}) };
      }
      case 'binom': return { t: 'binom', top: this.argument('\\binom'), bottom: this.argument('\\binom') };
      case 'sqrt': {
        let index: MathNode | undefined;
        const next = this.peek();
        if (next.kind === 'char' && next.ch === '[') {
          this.take();
          const items = this.row(token => token.kind === 'char' && token.ch === ']');
          const close = this.take();
          if (close.kind !== 'char' || close.ch !== ']') this.fail('math.syntax', 'the root index is not closed', next.at);
          if (!items.length) this.fail('math.syntax', 'the root index is empty', next.at);
          index = items.length === 1 ? items[0] : { t: 'row', items };
        }
        const body = this.argument('\\sqrt');
        return index ? { t: 'sqrt', body, index } : { t: 'sqrt', body };
      }
      case 'left': {
        const open = this.delimiter('\\left');
        const items = this.row(token => token.kind === 'cmd' && token.name === 'right');
        const right = this.take();
        if (right.kind !== 'cmd' || right.name !== 'right') this.fail('math.syntax', '\\left has no \\right', at);
        const close = this.delimiter('\\right');
        return { t: 'fenced', open, close, body: items.length === 1 ? items[0] : { t: 'row', items } };
      }
      case 'right': return this.fail('math.syntax', '\\right has no \\left', at);
      case 'begin': return this.environment(at);
      case 'end': return this.fail('math.syntax', '\\end has no \\begin', at);
      case '\\': return this.fail('math.syntax', '\\\\ is used outside a matrix or cases', at);
      case 'text': return { t: 'mtext', text: this.braced('\\text', /^[^\\{}$\u0000-\u001f\u007f]$/u, at) };
      case 'mathrm': {
        const text = this.braced('\\mathrm', /^[A-Za-z0-9 ]$/, at).trim();
        if (!text) this.fail('math.syntax', '\\mathrm is empty', at);
        return { t: 'mi', text, normal: true };
      }
      case 'mathbb': {
        const text = this.braced('\\mathbb', /^[A-Z ]$/, at).trim();
        if (text.length !== 1) this.fail('math.unsupported', '\\mathbb takes one capital letter', at);
        return { t: 'mi', text: doubleStruck(text) };
      }
      default:
        if (has(ACCENTS, name)) return { t: 'accent', base: this.argument(`\\${name}`), mark: ACCENTS[name] };
        return this.fail('math.unsupported', `\\${name}`, at);
    }
  }

  private delimiter(what: string): string {
    const token = this.take();
    const key = token.kind === 'char' ? token.ch : token.kind === 'cmd' ? `\\${token.name}` : '';
    if (!has(DELIMITERS, key)) this.fail(token.kind === 'cmd' && !this.known(token.name) ? 'math.unsupported' : 'math.syntax', `${what} needs a delimiter`, token.at);
    return DELIMITERS[key];
  }

  /** The raw characters of a braced argument, each accepted by `allowed`. */
  private braced(what: string, allowed: RegExp, at: number): string {
    const open = this.take();
    if (open.kind !== 'char' || open.ch !== '{') this.fail('math.syntax', `${what} needs a braced argument`, at);
    const start = this.at;
    let end = start;
    while (end < this.src.length && this.src[end] !== '}') {
      const ch = this.src[end];
      if (!allowed.test(ch)) this.fail('math.unsupported', `${what} cannot hold ${describeChar(ch)}`, end);
      end += 1;
    }
    if (end >= this.src.length) this.fail('math.syntax', 'a brace is not closed', open.at);
    this.at = end + 1;
    return this.src.slice(start, end);
  }

  private environment(at: number): MathNode {
    const env = this.braced('\\begin', /^[A-Za-z*]$/, at);
    if (!ENVIRONMENTS.has(env as MathEnv)) this.fail('math.unsupported', `environment ${env}`, at);
    const rows: MathNode[][] = [];
    let cells: MathNode[] = [];
    for (;;) {
      const items = this.row(token => (token.kind === 'char' && token.ch === '&') ||
        (token.kind === 'cmd' && (token.name === '\\' || token.name === 'end')));
      cells.push(items.length === 1 ? items[0] : { t: 'row', items });
      const token = this.take();
      if (token.kind === 'eof') this.fail('math.syntax', `\\begin{${env}} has no \\end`, at);
      if (token.kind === 'char') {
        if (cells.length >= (env === 'cases' ? 2 : MATH_LIMITS.columns)) this.fail('math.limit', `too many columns in ${env}`, token.at);
        continue;
      }
      if (token.kind === 'cmd' && token.name === '\\') {
        rows.push(cells);
        cells = [];
        if (rows.length > MATH_LIMITS.rows) this.fail('math.limit', `too many rows in ${env}`, token.at);
        continue;
      }
      const name = this.braced('\\end', /^[A-Za-z*]$/, token.at);
      if (name !== env) this.fail('math.syntax', `\\begin{${env}} ends with \\end{${name}}`, token.at);
      // A trailing \\ leaves one empty cell behind; it adds no row.
      if (!(cells.length === 1 && isEmpty(cells[0]))) rows.push(cells);
      break;
    }
    if (!rows.length) this.fail('math.syntax', `${env} is empty`, at);
    if (rows.length > MATH_LIMITS.rows) this.fail('math.limit', `too many rows in ${env}`, at);
    return { t: 'table', env: env as MathEnv, rows };
  }
}

const isEmpty = (node: MathNode) => node.t === 'row' && node.items.length === 0;

/**
 * The UTF-16 offset of the first unpaired surrogate, or -1. Such a string is not text: it cannot be encoded, so the
 * compiler and the app both refuse it with a diagnostic rather than draw or speak half a character.
 */
function loneSurrogate(text: string): number {
  for (let at = 0; at < text.length; at += 1) {
    const unit = text.charCodeAt(at);
    if (unit >= 0xdc00 && unit <= 0xdfff) return at;
    if (unit < 0xd800 || unit > 0xdbff) continue;
    const next = text.charCodeAt(at + 1);
    if (!(next >= 0xdc00 && next <= 0xdfff)) return at;
    at += 1;
  }
  return -1;
}
const display = (token: Token) => token.kind === 'cmd' ? `\\${token.name}` : token.kind === 'char' ? describeChar(token.ch) : 'end';

function describeChar(ch: string): string {
  const code = ch.codePointAt(0) ?? 0;
  return code < 0x20 || code > 0x7e ? `U+${code.toString(16).toUpperCase().padStart(4, '0')}` : `'${ch}'`;
}

function doubleStruck(letter: string): string {
  const holes: Record<string, string> = { C: 'ℂ', H: 'ℍ', N: 'ℕ', P: 'ℙ', Q: 'ℚ', R: 'ℝ', Z: 'ℤ' };
  return holes[letter] ?? String.fromCodePoint(0x1d538 + letter.charCodeAt(0) - 65);
}

/** Parse one formula of the subset. */
export function parseTex(tex: string): MathResult {
  try {
    return { ok: true, node: new Parser(tex).parse() };
  } catch (error) {
    if (error instanceof Problem) return { ok: false, problem: error.problem };
    throw error;
  }
}

export type MathSegment =
  | { kind: 'text'; text: string; start: number }
  /** `source` is the formula with its delimiters, exactly as the string holds it; `tex` is what lies between them. */
  | { kind: 'math'; display: boolean; tex: string; source: string; start: number };

export type SplitResult = { ok: true; segments: MathSegment[] } | { ok: false; problem: MathProblem };

/**
 * Split a content string into prose and formulas. Only the delimiters are found here; each formula is parsed by
 * `checkMathText`. Inside math, a backslash always starts a command, so `\\)` is a row break followed by `)`.
 */
export function splitMath(text: string): SplitResult {
  const segments: MathSegment[] = [];
  let prose = 0;
  let at = 0;
  while (at < text.length) {
    if (text[at] !== '\\') { at += 1; continue; }
    const next = text[at + 1];
    if (next === ')' || next === ']') return { ok: false, problem: { code: 'math.delimiter', at, detail: `\\${next} closes no formula` } };
    if (next !== '(' && next !== '[') { at += 1; continue; }
    const display = next === '[';
    const close = display ? ']' : ')';
    let end = at + 2;
    let found = -1;
    while (end < text.length) {
      if (text[end] !== '\\') { end += 1; continue; }
      const after = text[end + 1];
      if (after === close) { found = end; break; }
      if (after === '(' || after === '[' || after === ')' || after === ']')
        return { ok: false, problem: { code: 'math.delimiter', at: end, detail: `\\${after} inside \\${next}` } };
      end += 2;
    }
    if (found < 0) return { ok: false, problem: { code: 'math.delimiter', at, detail: `\\${next} is not closed` } };
    if (at > prose) segments.push({ kind: 'text', text: text.slice(prose, at), start: prose });
    segments.push({ kind: 'math', display, tex: text.slice(at + 2, found), source: text.slice(at, found + 2), start: at });
    at = found + 2;
    prose = at;
  }
  if (prose < text.length) segments.push({ kind: 'text', text: text.slice(prose), start: prose });
  return { ok: true, segments };
}

/** The first problem with the formulas of a content string, or null when every formula is in the subset. */
export function checkMathText(text: string): MathProblem | null {
  const split = splitMath(text);
  if (!split.ok) return split.problem;
  for (const segment of split.segments) {
    if (segment.kind !== 'math') continue;
    const result = parseTex(segment.tex);
    if (!result.ok) return { ...result.problem, at: segment.start + 2 + result.problem.at };
  }
  return null;
}

/** The first problem with a lone formula (a `math-inline` or `math-display` block's `tex`), or null. */
export function checkTex(tex: string): MathProblem | null {
  const result = parseTex(tex);
  return result.ok ? null : result.problem;
}

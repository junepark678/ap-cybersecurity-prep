// Formulas of the closed TeX subset (content/math.ts) as native MathML Core, with the words a screen reader hears and
// a linear text form for a host without MathML layout (#342, ADR 0005). Everything here is built with `h`, never from
// markup, so nothing in a formula can become an element or attribute of its own: each token's text is a child string.
import { h, type ComponentChild, type VNode } from 'preact';
import type { MathNode } from '../content/math';
import { fillMath, mathConditionWords, mathFunctions, mathSpeech, mathWords } from '../text/math';

// Attribute values, held in constants so the text-catalogue lint rule sees they are never shown.
const TRUE = 'true';
const FALSE = 'false';
const ZERO = '0';
const LEFT = 'left';
const PREFIX = 'prefix';
const THIN = '0.1667em';
const FUNCTION_APPLICATION = '⁡';
const MATHML = 'http://www.w3.org/1998/Math/MathML';

/** Where each table environment draws its fences; cases opens with a brace only. */
const ENV_FENCES: Record<string, [string, string]> = {
  matrix: ['', ''], pmatrix: ['(', ')'], bmatrix: ['[', ']'], Bmatrix: ['{', '}'], vmatrix: ['|', '|'], cases: ['{', ''],
};

/** Fences that open a group: after one, a sign is unary and a function name needs no space before its argument. */
const OPENING = '([{⟨⌊⌈|‖';
const opens = (node: MathNode | undefined): boolean => !!node && (
  (node.t === 'mo' && node.role === 'fence' && OPENING.includes(node.text)) || node.t === 'fenced' || node.t === 'binom' ||
  (node.t === 'table' && ENV_FENCES[node.env][0] !== '') || (node.t === 'row' && opens(node.items[0])));
/** A sign with nothing before it to combine (`-b`, `= -x`, `(-1)`) is unary. */
const operand = (node: MathNode | undefined) => !!node &&
  !(node.t === 'mo' && (['rel', 'bin', 'punct', 'large'].includes(node.role) || (node.role === 'fence' && '([{⟨⌊⌈'.includes(node.text))));
const isPrime = (node: MathNode) => node.t === 'mo' && node.text === '′';

const isLimitBase = (node: MathNode): boolean =>
  (node.t === 'mo' && node.role === 'large' && node.limits === true) || (node.t === 'fn' && node.limits);

/** A MathML element. Every attribute value is one of this file's constants or a number; text is a child string. */
const m = (tag: string, props: Record<string, string | number> | null, ...kids: ComponentChild[]): VNode => h(tag, props, ...kids) as VNode;

/**
 * The invisible operator after a function name. As in TeX, a thin space parts the name from a bare argument
 * (`sin x`, `det A`) and none comes before a fence (`gcd(a, b)`).
 */
const apply = (next: MathNode | undefined) => m('mo', opens(next) ? null : { rspace: THIN }, FUNCTION_APPLICATION);

/** One formula as a list of MathML children: a function name adds its invisible application operator. */
function children(node: MathNode, next?: MathNode): VNode[] {
  switch (node.t) {
    case 'row': return node.items.flatMap((item, index) => {
      // A sign that follows no operand is unary and set close to what it signs, as TeX does.
      if (item.t === 'mo' && item.role === 'bin' && !operand(node.items[index - 1]))
        return [m('mo', { form: PREFIX, lspace: ZERO, rspace: ZERO }, item.text)];
      const drawn = children(item, node.items[index + 1] ?? next);
      // A large operator with limits is parted from its operand by a thin space, as in TeX (`∫_0^1 x dx`, `∑_k a_k`).
      const following = node.items[index + 1];
      if (item.t === 'scripts' && item.base.t === 'mo' && item.base.role === 'large' && following &&
          !(following.t === 'mo' && following.role !== 'ord' && !(following.role === 'fence' && OPENING.includes(following.text))))
        drawn.push(m('mspace', { width: THIN }));
      return drawn;
    });
    case 'fn': return [m('mi', null, node.name), apply(next)];
    case 'scripts': {
      const scripted = scripts(node);
      return node.base.t === 'fn' && !node.base.limits ? [scripted, apply(next)] : [scripted];
    }
    default: return [element(node)];
  }
}

/** One formula as a single MathML element, wrapping several children in an mrow. */
function one(node: MathNode): VNode {
  const list = children(node);
  return list.length === 1 ? list[0] : m('mrow', null, ...list);
}

function fence(text: string, form: 'prefix' | 'postfix'): VNode | null {
  return text ? m('mo', { fence: TRUE, stretchy: TRUE, form }, text) : null;
}

function scripts(node: Extract<MathNode, { t: 'scripts' }>): VNode {
  const { base, sub, sup } = node;
  if ((base.t === 'mo' || base.t === 'fn') && isLimitBase(base)) {
    const operator = base.t === 'fn'
      ? m('mo', { movablelimits: TRUE, lspace: ZERO, rspace: THIN }, base.name)
      : m('mo', { movablelimits: TRUE }, base.text);
    if (sub && sup) return m('munderover', null, operator, one(sub), one(sup));
    return sub ? m('munder', null, operator, one(sub)) : m('mover', null, operator, one(sup!));
  }
  let drawn = base.t === 'fn' ? m('mi', null, base.name) : one(base);
  let raised = sup;
  // Primes: the math face draws ′ already raised, so it follows its base as it is and any further superscript
  // goes after it (f′, f″ as two primes, h′²), rather than being raised and shrunk a second time.
  const items = !sup ? [] : sup.t === 'row' ? sup.items : [sup];
  const primes = items.findIndex(item => !isPrime(item));
  const count = primes === -1 ? items.length : primes;
  if (count) {
    drawn = m('mrow', null, drawn, ...items.slice(0, count).map(item => element(item)));
    const rest = items.slice(count);
    raised = rest.length ? { t: 'row', items: rest } : undefined;
  }
  if (sub && raised) return m('msubsup', null, drawn, one(sub), one(raised));
  if (sub) return m('msub', null, drawn, one(sub));
  return raised ? m('msup', null, drawn, one(raised)) : drawn;
}

function element(node: MathNode): VNode {
  switch (node.t) {
    case 'mi': return m('mi', node.normal && [...node.text].length === 1 ? { mathvariant: 'normal' } : null, node.text);
    case 'mn': return m('mn', null, node.text);
    // Punctuation: an engine reads a character outside its operator dictionary with wide spaces on both sides, so
    // set TeX's: a thin space after a comma or semicolon, none around a full stop or dots.
    case 'mo': return m('mo', node.role === 'punct' ? { lspace: ZERO, rspace: ',;'.includes(node.text) ? THIN : ZERO }
      : node.role === 'fence' || node.text === '/' ? { stretchy: FALSE } : null, node.text);
    // Spaces at either end of \text would be dropped by the token's whitespace rules; keep them as no-break spaces.
    case 'mtext': return m('mtext', null, node.text.replace(/^ +| +$/g, spaces => ' '.repeat(spaces.length)));
    case 'space': return m('mspace', { width: `${node.em}em` });
    case 'frac': return m('mfrac', node.style ? { displaystyle: node.style === 'display' ? TRUE : FALSE } : null, one(node.num), one(node.den));
    case 'binom': return m('mrow', null, m('mo', null, '('), m('mfrac', { linethickness: ZERO }, one(node.top), one(node.bottom)), m('mo', null, ')'));
    case 'sqrt': return node.index ? m('mroot', null, one(node.body), one(node.index)) : m('msqrt', null, ...children(node.body));
    case 'fenced': return m('mrow', null, fence(node.open, 'prefix'), ...children(node.body), fence(node.close, 'postfix'));
    case 'table': {
      const [open, close] = ENV_FENCES[node.env];
      const cases = node.env === 'cases';
      const table = m('mtable', { class: `Math__table Math__table--${cases ? 'cases' : 'matrix'}`, ...(cases ? { columnalign: LEFT } : {}) },
        ...node.rows.map((row, r) => m('mtr', { key: r }, ...row.map((cell, c) => m('mtd', { key: c }, ...children(cell))))));
      return m('mrow', null, fence(open, 'prefix'), table, fence(close, 'postfix'));
    }
    case 'accent': return m('mover', { accent: TRUE }, one(node.base), m('mo', { stretchy: FALSE }, node.mark));
    // Rows, functions and scripts are drawn by `children`.
    default: return one(node);
  }
}

/** The formula's <math> element. `display` sets display style; the caller places it on its own line. */
export function mathElement(node: MathNode, { display, label }: { display: boolean; label: string }): VNode {
  return m('math', { class: 'Math__math', 'aria-label': label, ...(display ? { displaystyle: TRUE } : {}) }, ...children(node));
}

// Spoken text -----------------------------------------------------------------------------------------------------

/**
 * A dictionary entry of the key itself, never one inherited from Object.prototype: `\mathrm{constructor}` is a valid
 * identifier, and must read as its letters rather than as a function.
 */
const own = <T>(record: Record<string, T>, key: string): T | undefined =>
  (Object.prototype.hasOwnProperty.call(record, key) ? record[key] : undefined);
const word = (text: string) => own(mathWords, text) ?? text;
const functionName = (name: string) => own(mathFunctions, name) ?? name;
const join = (parts: string[]) => parts.filter(Boolean).join(' ').replace(/\s+/g, ' ').trim();
/** A single token is read without "end" markers around it. */
const simple = (node: MathNode): boolean => node.t === 'mi' || node.t === 'mn' || (node.t === 'row' && node.items.length === 1 && simple(node.items[0]));
/**
 * Authored text that is one word or one number (`max`, `kg`, `12`, `0.5`), and so one unit when read or written out.
 * Text with an operator or a slash in it (`m/s`, `x+y`) is not, though it has no space.
 */
const plainWord = (node: MathNode): boolean => node.t === 'mtext' && /^(?:[\p{L}\p{Nd}]+|\p{Nd}*\.\p{Nd}+)$/u.test(node.text.trim());

function speakRow(items: MathNode[], context: Context): string {
  return join(items.map(item => say(item, context)));
}

interface Context { limit?: boolean }

/** The words for a formula, in reading order, with single spaces. */
export const speak = (node: MathNode): string => say(node, {}).replace(/\s+/g, ' ').trim();

function say(node: MathNode, context: Context): string {
  switch (node.t) {
    case 'row': return speakRow(node.items, context);
    case 'mi': return /^[A-Z]$/.test(node.text) ? fillMath(mathSpeech.capital, { letter: node.text }) : word(node.text);
    case 'mn': return node.text;
    case 'mo': return node.text === '→' && context.limit ? mathSpeech.approaches : word(node.text);
    case 'fn': return functionName(node.name);
    case 'mtext': return node.text.trim();
    case 'space': return '';
    case 'frac': {
      const num = say(node.num, context);
      const den = say(node.den, context);
      return fillMath(simple(node.num) && simple(node.den) ? mathSpeech.simpleFraction : mathSpeech.fraction, { num, den });
    }
    case 'binom': return fillMath(mathSpeech.binomial, { top: say(node.top, context), bottom: say(node.bottom, context) });
    case 'sqrt': {
      const body = say(node.body, context);
      // An index with nothing to read (`\sqrt[{}]{2}`) is drawn as no index at all.
      const index = node.index ? say(node.index, context).trim() : '';
      if (!index) return fillMath(mathSpeech.squareRoot, { body });
      if (index === '3') return fillMath(mathSpeech.cubeRoot, { body });
      return fillMath(mathSpeech.root, { index, body });
    }
    case 'scripts': return speakScripts(node, context);
    case 'fenced': {
      const body = say(node.body, context);
      if (node.open === '|' && node.close === '|') return fillMath(mathSpeech.absolute, { body });
      if (node.open === '‖' && node.close === '‖') return fillMath(mathSpeech.norm, { body });
      return join([node.open ? word(node.open) : '', body, node.close ? word(node.close) : '']);
    }
    case 'table': return speakTable(node, context);
    case 'accent': {
      const base = say(node.base, context);
      return fillMath(node.mark === '¯' ? mathSpeech.bar : node.mark === '^' ? mathSpeech.hat : mathSpeech.vector, { base });
    }
  }
}

/** A script read without an "end" marker: one token, or one word or number of text. */
const oneWord = (node: MathNode): boolean => simple(node) || plainWord(node);

/**
 * Each script is spoken exactly once on every path, so nested scripts cost time in proportion to their size: speaking
 * a superscript twice per level would double the work at each of up to 32 levels.
 */
function speakScripts({ base, sub, sup }: Extract<MathNode, { t: 'scripts' }>, context: Context): string {
  const subText = sub ? say(sub, { ...context, limit: base.t === 'fn' && base.name === 'lim' }) : '';
  if (base.t === 'mo' && base.role === 'large') {
    const supText = sup ? say(sup, context) : '';
    const name = word(base.text);
    if (sup && !sub) return fillMath(mathSpeech.largeOnlyAbove, { name, sup: supText });
    if (base.text === '∑' || base.text === '∏') {
      const [fromTo, over] = base.text === '∑' ? [mathSpeech.sumFromTo, mathSpeech.sumOver] : [mathSpeech.productFromTo, mathSpeech.productOver];
      return sub && sup ? fillMath(fromTo, { sub: subText, sup: supText }) : fillMath(over, { sub: subText });
    }
    return sub && sup ? fillMath(mathSpeech.integralFromTo, { name, sub: subText, sup: supText })
      : sub ? fillMath(mathSpeech.integralOver, { name, sub: subText }) : fillMath(mathSpeech.integral, { name });
  }
  if (base.t === 'fn' && base.limits) {
    // A limit function's scripts are limits, never a power: what is under it, then what is over it (`\max^{n}`).
    const values = { name: functionName(base.name), sub: subText, sup: sup ? say(sup, context) : '' };
    if (!sub) return fillMath(mathSpeech.limitFunctionOnlyAbove, values);
    if (base.name === 'lim') return fillMath(sup ? mathSpeech.limitAbove : mathSpeech.limit, values);
    return fillMath(sup ? mathSpeech.limitFunctionAbove : mathSpeech.limitFunction, values);
  }
  let spoken = say(base, context);
  // A compound subscript says where it ends, so a sub n plus 1, end sub (a_{n+1}) differs from a sub n plus 1 (a_n + 1).
  if (sub) spoken = fillMath(oneWord(sub) ? mathSpeech.subscript : mathSpeech.subscriptEnd, { base: spoken, sub: subText });
  if (sup) spoken = power(spoken, sup, context);
  return spoken;
}

/** Leading primes of a superscript, and what is raised after them. */
function splitPrimes(sup: MathNode): { count: number; rest: MathNode | null } {
  const items = sup.t === 'row' ? sup.items : [sup];
  const first = items.findIndex(item => !isPrime(item));
  const count = first === -1 ? items.length : first;
  const rest = items.slice(count);
  return { count, rest: !rest.length ? null : rest.length === 1 ? rest[0] : { t: 'row', items: rest } };
}

function power(base: string, sup: MathNode, context: Context): string {
  const { count, rest } = splitPrimes(sup);
  const primed = count === 0 ? base : count === 1 ? fillMath(mathSpeech.prime, { base }) : count === 2
    ? fillMath(mathSpeech.doublePrime, { base }) : join([base, ...Array<string>(count).fill(word('′'))]);
  if (!rest) return primed;
  if (rest.t === 'mn' && rest.text === '2') return fillMath(mathSpeech.squared, { base: primed });
  if (rest.t === 'mn' && rest.text === '3') return fillMath(mathSpeech.cubed, { base: primed });
  return fillMath(simple(rest) ? mathSpeech.power : mathSpeech.powerEnd, { base: primed, sup: say(rest, context) });
}

/** The first item of a formula that draws something: rows are entered and spaces passed over. */
function leading(node: MathNode): MathNode | undefined {
  if (node.t !== 'row') return node.t === 'space' ? undefined : node;
  for (const item of node.items) {
    const found = leading(item);
    if (found) return found;
  }
  return undefined;
}

/**
 * How a case's condition follows its value. Authored text that opens with punctuation (`\text{, otherwise}`) follows
 * the value directly; text that opens with its own word (`\text{if } x > 0`, `\text{otherwise}`, `\mathrm{when}`)
 * follows after a space. Neither the speech nor the linear form adds an "if" before either; any other condition gets
 * one. A mark with a digit straight after it in the condition's linear text (`\text{.5}`, `\text{,5}`, `\text{:5}`,
 * `\text{.}5`) opens a number or ratio, not a clause: written straight after the value it would make `1.5` of "1 if
 * .5", so it gets an "if" too. Characters that draw nothing (a zero-width space, a word joiner, a soft hyphen, a
 * direction mark) do not part the mark from its digit, since they are drawn as `.5` all the same. Read from the tree
 * and the condition's linear text, so both forms decide alike.
 */
function conditionLead(condition: MathNode, written: string): 'attached' | 'worded' | 'if' {
  const first = leading(condition);
  if (!first || !(first.t === 'mtext' || (first.t === 'mi' && first.normal))) return 'if';
  if (/^\s*[,;:.]/.test(first.text) && !/^.\p{Default_Ignorable_Code_Point}*\p{Nd}/u.test(written)) return 'attached';
  return mathConditionWords.includes(/^\s*([A-Za-z]+)/.exec(first.text)?.[1]?.toLowerCase() ?? '') ? 'worded' : 'if';
}
const CASE_SPEECH = { attached: mathSpeech.caseAttached, worded: mathSpeech.caseOtherwise, if: mathSpeech.caseWhen } as const;

function speakTable(node: Extract<MathNode, { t: 'table' }>, context: Context): string {
  if (node.env === 'cases') {
    const body = node.rows.map(([value, condition]) => {
      const valueText = say(value, context);
      if (!condition) return valueText;
      const conditionText = say(condition, context);
      return fillMath(CASE_SPEECH[conditionLead(condition, linear(condition).trim())], { value: valueText, condition: conditionText });
    }).join('; ');
    return fillMath(mathSpeech.piecewise, { body });
  }
  const columns = Math.max(...node.rows.map(row => row.length));
  const body = node.rows.map((row, index) => fillMath(mathSpeech.matrixRow, { n: index + 1, cells: row.map(cell => say(cell, context)).join(', ') })).join('; ');
  return fillMath(node.env === 'vmatrix' ? mathSpeech.determinant : mathSpeech.matrix, { rows: node.rows.length, columns, body });
}

// Plain ASCII --------------------------------------------------------------------------------------------------------

const ASCII: Record<string, string> = {
  '−': '-', '≤': '<=', '≥': '>=', '≠': '!=', '≈': '~=', '≡': '==', '∼': '~', '×': '*', '⋅': '*', '÷': '/', '±': '+-',
  '∓': '-+', '→': '->', '←': '<-', '⇒': '=>', '⟹': '=>', '⇐': '<=', '⇔': '<=>', '⟺': '<=>', '↦': '|->', '′': "'",
  '…': '...', '⋯': '...', '∞': 'inf', '∪': ' union ', '∩': ' intersect ', '‖': '||',
  '⟨': '<', '⟩': '>', '⌊': 'floor(', '⌋': ')', '⌈': 'ceil(', '⌉': ')', '∑': 'sum', '∏': 'prod', '∫': 'int',
  '∬': 'iint', '∭': 'iiint', '∮': 'oint', '∂': 'd', '∇': 'grad', '∅': '{}', 'ℝ': 'R', 'ℕ': 'N', 'ℤ': 'Z', 'ℚ': 'Q',
  'ℂ': 'C', '¯': 'bar', '^': 'hat', '∀': 'forall', '∃': 'exists', '¬': 'not ', '∧': ' and ', '∨': ' or ',
};
const asciiOf = (text: string) => own(ASCII, text) ??
  (/^[\x20-\x7e]*$/.test(text) ? text : own(mathWords, text)?.replace(/^capital (\w)/, (_, letter: string) => letter.toUpperCase()) ?? text);

/**
 * Whether a node's linear text is one unit by the tree's structure, never by how its text happens to look: a token
 * (`x`, `12`, `pi`, `sin`), text of one word or number (`\text{kg}`), or a form that brackets itself (`sqrt(x)`,
 * `C(n, k)`, `(a + b)`, a matrix). So `\frac{1}{xy}` is `1/(xy)`, apart from `\frac{1}{x}y`, and `\frac{1}{\text{m/s}}`
 * is `1/(m/s)`.
 */
function unit(node: MathNode): boolean {
  switch (node.t) {
    case 'mi': case 'mn': case 'fn': return true;
    case 'mo': return /^\S+$/.test(asciiOf(node.text).trim());
    case 'mtext': return plainWord(node);
    case 'row': return node.items.length === 0 || (node.items.length === 1 && unit(node.items[0]));
    case 'sqrt': case 'binom': case 'accent': case 'table': return true;
    case 'fenced': return node.open !== '' && node.close !== '';
    default: return false;
  }
}
/** A script, numerator, denominator or base: in parentheses unless it is one unit. */
const grouped = (node: MathNode) => {
  const text = linear(node).trim();
  return unit(node) || !text ? text : `(${text})`;
};
/** Operators, functions and large operators that take what follows them, so a space sets that apart. */
const leads = (node: MathNode) => node.t === 'fn' || (node.t === 'mo' && node.role === 'large') ||
  (node.t === 'scripts' && (node.base.t === 'fn' || (node.base.t === 'mo' && node.base.role === 'large')));
/** A large operator or limit function, which takes all that follows it as its operand. */
const governs = (node: MathNode | undefined): boolean => !!node && (node.t === 'scripts' ? governs(node.base)
  : (node.t === 'mo' && node.role === 'large') || (node.t === 'fn' && node.limits));
/** The nearest neighbour in a row that is not a space, before (-1) or after (1) an index. */
function neighbour(items: MathNode[], index: number, step: -1 | 1): MathNode | undefined {
  for (let at = index + step; at >= 0 && at < items.length; at += step) if (items[at].t !== 'space') return items[at];
  return undefined;
}
/** Whether a neighbour multiplies by juxtaposition: an operand, or a fence that opens after (or closes before) it. */
const juxtaposed = (node: MathNode | undefined, side: 'before' | 'after') => !!node && (node.t !== 'mo' || node.role === 'ord' ||
  (node.role === 'fence' && (side === 'after' ? '([{⟨⌊⌈' : ')]}⟩⌋⌉').includes(node.text)));


/** The linear form drawn by a host without MathML layout (ADR 0005 section 4). */
export function linear(node: MathNode): string {
  switch (node.t) {
    case 'row': return node.items.map((item, index) => {
      let text = linear(item);
      if (item.t === 'mo' && item.role === 'rel') return ` ${text.trim()} `;
      if ((item.t === 'mi' || item.t === 'mo') && '∀∃∇'.includes(item.text)) return ` ${text} `;
      if (item.t === 'mo' && item.text === ',') return ', ';
      if (item.t === 'mo' && item.role === 'bin') return operand(node.items[index - 1]) ? ` ${text.trim()} ` : text.trim();
      const previous = neighbour(node.items, index, -1);
      const next = neighbour(node.items, index, 1);
      // A fraction multiplied by what stands beside it is bracketed: (1/x)y, 2(1/3), (a/b)/c, sin (pi/2). The operand of
      // a sum, an integral or a limit is not: sum_k 1/(2^k).
      if (item.t === 'frac' && ((juxtaposed(previous, 'before') && !governs(previous)) || juxtaposed(next, 'after'))) text = `(${text})`;
      // A function name is parted from an operand before it (x cos x, 2 sin x) and from a bare argument after it
      // (sin x), but not from its own parentheses (gcd(a, b)).
      if (leads(item) && previous && previous.t !== 'mo') text = ` ${text}`;
      const opensAfter = !!next && next.t === 'mo' && next.role === 'fence' && '([{⟨⌊⌈'.includes(next.text);
      // A script is parted from an operand after it: a_n b_n, x^2 y, e^x sin x; but f'(x), x^2/y and x^2 + 1 are not.
      const spaced = (leads(item) && !opensAfter) || (item.t === 'scripts' && !!next && next.t !== 'mo' && next.t !== 'fenced');
      return spaced && index < node.items.length - 1 ? `${text} ` : text;
    }).join('').replace(/ {2,}/g, ' ').trim();
    case 'mi': return asciiOf(node.text);
    case 'mn': return node.text;
    case 'mo': return node.role === 'rel' ? own(ASCII, node.text) ?? node.text : asciiOf(node.text);
    case 'fn': return node.name;
    case 'mtext': return node.text;
    case 'space': return ' ';
    case 'frac': return `${grouped(node.num)}/${grouped(node.den)}`;
    case 'binom': return `C(${linear(node.top)}, ${linear(node.bottom)})`;
    case 'sqrt': return node.index ? `root(${linear(node.index)}, ${linear(node.body)})` : `sqrt(${linear(node.body)})`;
    case 'scripts': {
      const base = node.base.t === 'fn' ? node.base.name : node.base.t === 'mo' ? asciiOf(node.base.text) : grouped(node.base);
      const { count, rest } = node.sup ? splitPrimes(node.sup) : { count: 0, rest: null };
      return `${base}${"'".repeat(count)}${node.sub ? `_${grouped(node.sub)}` : ''}${rest ? `^${grouped(rest)}` : ''}`;
    }
    case 'fenced': return `${asciiOf(node.open)}${linear(node.body)}${asciiOf(node.close)}`;
    case 'table': {
      if (node.env === 'cases') {
        const rows = node.rows.map(([value, condition]) => {
          if (!condition) return linear(value).trim();
          const written = linear(condition).trim();
          const lead = conditionLead(condition, written);
          return `${linear(value).trim()}${lead === 'attached' ? '' : lead === 'worded' ? ' ' : ' if '}${written}`;
        });
        return `{ ${rows.join('; ')} }`;
      }
      const rows = `[${node.rows.map(row => `[${row.map(linear).join(', ')}]`).join(', ')}]`;
      return node.env === 'vmatrix' ? `det${rows}` : rows;
    }
    case 'accent': return `${asciiOf(node.mark)}(${linear(node.base)})`;
  }
}

// Layout support -------------------------------------------------------------------------------------------------------

let layout: boolean | undefined;

/**
 * Whether this engine lays out MathML: a probe `<mspace>` of fixed size must measure as that size. Chromium (from 109)
 * and WebKit do; a host that does not gets the ASCII form instead of unstyled tokens. Measured once per page.
 */
export function mathLayout(): boolean {
  if (layout !== undefined) return layout;
  if (typeof document === 'undefined' || !document.body) return false;
  const probe = document.createElementNS(MATHML, 'math');
  const space = document.createElementNS(MATHML, 'mspace');
  space.setAttribute('width', '77px');
  space.setAttribute('height', '23px');
  probe.append(space);
  document.body.append(probe);
  const box = space.getBoundingClientRect();
  probe.remove();
  layout = Math.abs(box.width - 77) < 1 && Math.abs(box.height - 23) < 1;
  return layout;
}

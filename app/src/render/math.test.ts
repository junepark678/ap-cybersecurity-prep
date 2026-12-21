import type { VNode } from 'preact';
import { describe, expect, it } from 'vitest';
import corpus from '../content/math-corpus.json';
import printCorpus from '../content/math-print-corpus.json';
import { parseTex, type MathNode } from '../content/math';
import { linear, mathElement, speak } from './math';
import { mathAtom, planVersioned, planVersionedText, visitVersionedRuns } from './versioned-plan';
import type { Run } from './plan';

type Json = Record<string, any>;

const node = (tex: string): MathNode => {
  const parsed = parseTex(tex);
  if (!parsed.ok) throw new Error(`${tex}: ${parsed.problem.code} ${parsed.problem.detail}`);
  return parsed.node;
};
/** Characters that draw nothing, so `.` and `5` either side of one are drawn as `.5` all the same. */
const INVISIBLE = [['U+200B', '\u200B'], ['U+2060', '\u2060'], ['U+00AD', '\u00AD'], ['U+200E', '\u200E']] as const;
/** A case whose condition opens with a decimal point, an invisible character, then the digit, in one text or two. */
const invisibleCases = (mark: string) => ({
  joined: `\\begin{cases} 1 & \\text{.${mark}5} < x \\\\ 0 & \\text{otherwise} \\end{cases}`,
  split: `\\begin{cases} 1 & \\text{.${mark}}5 < x \\\\ 0 & \\text{otherwise} \\end{cases}`,
});
const drawn = (tex: string, display = false) => mathElement(node(tex), { display, label: 'label' }) as VNode<Json>;

/** Every element of a MathML tree, in document order, with its tag, props and child strings. */
function elements(tree: VNode<Json>): VNode<Json>[] {
  const out: VNode<Json>[] = [];
  const visit = (item: unknown) => {
    if (Array.isArray(item)) { item.forEach(visit); return; }
    if (!item || typeof item !== 'object') return;
    out.push(item as VNode<Json>);
    visit((item as VNode<Json>).props.children);
  };
  visit(tree);
  return out;
}
const tags = (tree: VNode<Json>) => elements(tree).map(item => item.type as string);
const strings = (item: VNode<Json>) => [item.props.children].flat(Infinity).filter(child => typeof child === 'string');
const textOf = (tree: VNode<Json>, tag: string) => elements(tree).filter(item => item.type === tag).map(item => strings(item).join(''));

// MathML Core's elements: anything else would be drawn as an unknown element.
const CORE = new Set(['math', 'mrow', 'mi', 'mn', 'mo', 'mtext', 'mspace', 'mfrac', 'msqrt', 'mroot', 'msub', 'msup', 'msubsup',
  'munder', 'mover', 'munderover', 'mtable', 'mtr', 'mtd']);
const TOKENS = new Set(['mi', 'mn', 'mo', 'mtext']);
// Attribute values the builder may set. A package string reaches only aria-label, on <math> itself.
const ATTRIBUTES: Record<string, RegExp> = {
  class: /^Math__(math|table Math__table--(matrix|cases))$/, 'aria-label': /^label$/, displaystyle: /^(true|false)$/,
  stretchy: /^(true|false)$/, fence: /^true$/, form: /^(prefix|postfix)$/, movablelimits: /^true$/, lspace: /^0$/,
  rspace: /^(0|0\.1667em)$/, mathvariant: /^normal$/, width: /^\d+(\.\d+)?em$/, linethickness: /^0$/, accent: /^true$/,
  columnalign: /^left$/,
};

describe('MathML from the TeX subset', () => {
  for (const { name, tex } of corpus.accept) {
    it(`draws "${name}" with MathML Core elements, fixed attributes and text-only tokens`, () => {
      const tree = drawn(tex, true);
      expect(tree.type).toBe('math');
      for (const item of elements(tree)) {
        expect(CORE, String(item.type)).toContain(item.type);
        for (const [key, value] of Object.entries(item.props)) {
          if (key === 'children' || key === 'key') continue;
          expect(ATTRIBUTES[key], `${String(item.type)} ${key}`).toBeDefined();
          expect(String(value)).toMatch(ATTRIBUTES[key]);
        }
        const kids = [item.props.children].flat(Infinity).filter(child => child !== null && child !== undefined);
        if (TOKENS.has(item.type as string)) expect(kids.every(child => typeof child === 'string'), String(item.type)).toBe(true);
        else expect(kids.every(child => typeof child === 'object'), String(item.type)).toBe(true);
      }
    });
  }

  it('sets display style only for display formulas', () => {
    expect(drawn('x', true).props.displaystyle).toBe('true');
    expect(drawn('x').props.displaystyle).toBeUndefined();
    expect(drawn('x').props['aria-label']).toBe('label');
  });

  it('draws fractions, radicals and binomials', () => {
    expect(tags(drawn('\\frac{3}{4}'))).toEqual(['math', 'mfrac', 'mn', 'mn']);
    expect(elements(drawn('\\dfrac{1}{x}'))[1].props.displaystyle).toBe('true');
    expect(elements(drawn('\\tfrac{1}{x}'))[1].props.displaystyle).toBe('false');
    expect(tags(drawn('\\sqrt{2}'))).toEqual(['math', 'msqrt', 'mn']);
    expect(tags(drawn('\\sqrt[3]{x}'))).toEqual(['math', 'mroot', 'mi', 'mn']);
    const binomial = drawn('\\binom{n}{k}');
    expect(tags(binomial)).toEqual(['math', 'mrow', 'mo', 'mfrac', 'mi', 'mi', 'mo']);
    expect(elements(binomial)[3].props.linethickness).toBe('0');
  });

  it('draws matrices as a table between stretchy fences', () => {
    const tree = drawn('\\begin{pmatrix} 2 & 1 \\\\ 0 & 3 \\end{pmatrix}');
    expect(tags(tree).filter(tag => tag === 'mtr')).toHaveLength(2);
    expect(tags(tree).filter(tag => tag === 'mtd')).toHaveLength(4);
    const fences = elements(tree).filter(item => item.props.fence === 'true');
    expect(fences.map(item => [strings(item).join(''), item.props.form, item.props.stretchy])).toEqual([['(', 'prefix', 'true'], [')', 'postfix', 'true']]);
    expect(textOf(drawn('\\begin{vmatrix} a \\end{vmatrix}'), 'mo')).toEqual(['|', '|']);
    expect(textOf(drawn('\\begin{matrix} a \\end{matrix}'), 'mo')).toEqual([]);
  });

  it('draws piecewise functions as a left-aligned table after one brace', () => {
    const tree = drawn('f(x) = \\begin{cases} x^2 & x \\ge 0 \\\\ -x & \\text{otherwise} \\end{cases}');
    const table = elements(tree).find(item => item.type === 'mtable')!;
    expect(table.props.columnalign).toBe('left');
    expect(table.props.class).toContain('Math__table--cases');
    expect(elements(tree).filter(item => item.props.fence === 'true').map(item => strings(item).join(''))).toEqual(['{']);
    expect(textOf(tree, 'mtext')).toEqual(['otherwise']);
  });

  it('puts limits under and over lim, sum and product, and beside integrals', () => {
    const limit = drawn('\\lim_{x \\to 0} f(x)');
    const under = elements(limit).find(item => item.type === 'munder')!;
    expect(under).toBeDefined();
    const operator = elements(under)[1];
    expect(strings(operator)).toEqual(['lim']);
    expect(operator.props.movablelimits).toBe('true');
    expect(tags(drawn('\\sum_{n=1}^{\\infty} a_n'))).toContain('munderover');
    expect(tags(drawn('\\prod_{k=1}^{n} k'))).toContain('munderover');
    const integral = drawn('\\int_0^1 3x^2 \\, dx');
    expect(tags(integral)).toContain('msubsup');
    expect(tags(integral)).not.toContain('munderover');
    expect(tags(integral)).toContain('mspace');
  });

  it('sets a sign that follows no operand close to what it signs', () => {
    const signs = (tex: string) => elements(drawn(tex)).filter(item => item.type === 'mo' && ['−', '+', '±'].includes(strings(item).join('')))
      .map(item => [strings(item).join(''), item.props.form ?? 'infix']);
    expect(signs('-b \\pm \\sqrt{x}')).toEqual([['−', 'prefix'], ['±', 'infix']]);
    expect(signs('f(-3) = -x + 1')).toEqual([['−', 'prefix'], ['−', 'prefix'], ['+', 'infix']]);
    expect(elements(drawn('-x')).find(item => item.type === 'mo')!.props).toMatchObject({ lspace: '0', rspace: '0' });
  });

  it('spaces punctuation as TeX does, and parts a large operator with limits from its operand', () => {
    const marks = (tex: string) => elements(drawn(tex)).filter(item => item.type === 'mo').map(item => [strings(item).join(''), item.props.lspace, item.props.rspace]);
    expect(marks('1, 2; \\ldots, n.')).toEqual([[',', '0', '0.1667em'], [';', '0', '0.1667em'], ['…', '0', '0'], [',', '0', '0.1667em'], ['.', '0', '0']]);
    const integral = tags(drawn('\\int_0^1 x \\, dx'));
    expect(integral.slice(0, 7)).toEqual(['math', 'msubsup', 'mo', 'mn', 'mn', 'mspace', 'mi']);
    expect(tags(drawn('\\sum_{k=1}^{n} = 0'))).not.toContain('mspace');
  });

  it('draws primes after their base, unraised, with any further superscript after them', () => {
    expect(tags(drawn("f'"))).toEqual(['math', 'mrow', 'mi', 'mo']);
    expect(tags(drawn("g''"))).toEqual(['math', 'mrow', 'mi', 'mo', 'mo']);
    expect(tags(drawn("h'^2"))).toEqual(['math', 'msup', 'mrow', 'mi', 'mo', 'mn']);
    expect(tags(drawn("y'_1"))).toEqual(['math', 'msub', 'mrow', 'mi', 'mo', 'mn']);
    expect(textOf(drawn("f'"), 'mo')).toEqual(['′']);
  });

  it('gives named functions the invisible application operator, with a thin space before a bare argument', () => {
    const operator = (tex: string) => elements(drawn(tex)).filter(item => item.type === 'mo').map(item => item.props.rspace ?? 'none');
    expect(operator('\\sin x')).toEqual(['0.1667em']);
    expect(operator('\\gcd(a, b)')).toEqual(['none', 'none', '0.1667em', 'none']);
    expect(operator('\\sin^2 x')).toEqual(['0.1667em']);
    const tree = drawn('\\sin x');
    expect(textOf(tree, 'mi')).toEqual(['sin', 'x']);
    expect(textOf(tree, 'mo')).toEqual(['⁡']);
  });

  it('keeps the spaces at the ends of \\text', () => {
    expect(textOf(drawn('x \\text{ if } y'), 'mtext')).toEqual([' if ']);
  });
});

describe('spoken text', () => {
  const cases: [string, string][] = [
    ['\\frac{3}{4}', '3 over 4'],
    ['\\frac{a+b}{2}', 'the fraction a plus b, over 2, end fraction'],
    ['\\sqrt{50} = 5\\sqrt{2}', 'the square root of 50, end root equals 5 the square root of 2, end root'],
    ['\\sqrt[3]{x}', 'the cube root of x, end root'],
    ['\\sqrt[n]{x}', 'the root of index n of x, end root'],
    ['\\binom{n}{k}', 'n choose k'],
    ['\\begin{pmatrix} 2 & 1 \\\\ 0 & 3 \\end{pmatrix}', 'the 2 by 2 matrix: row 1: 2, 1; row 2: 0, 3; end matrix'],
    ['\\begin{vmatrix} a & b \\\\ c & d \\end{vmatrix}', 'the 2 by 2 determinant: row 1: a, b; row 2: c, d; end determinant'],
    ['\\lim_{x \\to 0} f(x)', 'the limit as x approaches 0 of f open paren x close paren'],
    ['\\sum_{n=1}^{\\infty} a_n', 'the sum from n equals 1 to infinity of a sub n'],
    ['\\prod_{k=1}^{n} k', 'the product from k equals 1 to n of k'],
    ['\\int_0^1 x^2 \\, dx', 'the integral from 0 to 1 of x squared d x'],
    ['\\oint_C h', 'the contour integral over capital C of h'],
    ['f(x) = \\begin{cases} x^2 & x \\ge 0 \\\\ -x & \\text{otherwise} \\end{cases}',
      'f open paren x close paren equals piecewise: x squared, if x is greater than or equal to 0; minus x, otherwise; end piecewise'],
    ['A', 'capital A'],
    ["f''(x) + y'", 'f double prime open paren x close paren plus y prime'],
    ["h'^2 + k'''", 'h prime squared plus k prime prime prime'],
    ['x^{2k}', 'x to the power 2 k, end power'],
    ['e^x', 'e to the power x'],
    ['\\left| x \\right| + |y|', 'the absolute value of x, end absolute value plus vertical bar y vertical bar'],
    ['\\bar{x} + \\vec{v}', 'x bar plus vector v'],
    ['\\max_{i} a_i', 'the maximum over i of a sub i'],
    // A compound subscript says where it ends, so these two differ.
    ['a_{n+1}', 'a sub n plus 1, end sub'],
    ['a_n+1', 'a sub n plus 1'],
    ['a_{n+1}^2 - a_{i}', 'a sub n plus 1, end sub squared minus a sub i'],
    ['x_{i_j}', 'x sub i sub j, end sub'],
    ['T_{\\text{max}} + T_{\\text{at rest}}', 'capital T sub max plus capital T sub at rest, end sub'],
    // A limit function keeps both of its scripts.
    ['\\lim_{x \\to 0}^{+} g(x)', 'the limit as x approaches 0, with plus above, of g open paren x close paren'],
    ['\\max_{1 \\le i}^{n} a_i', 'the maximum over 1 is less than or equal to i, with n above, of a sub i'],
    // A limit function with only an upper script reads it as a limit above, as it is drawn, never as a power.
    ['\\max^{n} a_i', 'the maximum, with n above, of a sub i'],
    ['\\lim^{+} g', 'the limit, with plus above, of g'],
    // Text with an operator or slash in it is more than one word, so a subscript of it says where it ends.
    ['v_{\\text{kg}} + v_{\\text{m/s}} + 1', 'v sub kg plus v sub m/s, end sub plus 1'],
    // Authored condition words are not doubled.
    ['\\begin{cases} 0 & \\text{if } x < 0 \\\\ 1 & \\text{otherwise} \\end{cases}', 'piecewise: 0, if x is less than 0; 1, otherwise; end piecewise'],
    ['\\begin{cases} 1 & \\, \\mathrm{when} \\; x = 0 \\\\ 2 & x \\ne 0 \\end{cases}', 'piecewise: 1, when x equals 0; 2, if x is not equal to 0; end piecewise'],
    // A condition authored with its own punctuation follows its value directly, with no "if".
    ['\\begin{cases} 0 & x < 0 \\\\ 1 & \\text{, otherwise} \\end{cases}', 'piecewise: 0, if x is less than 0; 1, otherwise; end piecewise'],
    // A mark with a digit straight after it opens a number or a ratio, not a clause, so it is not run into the value.
    ['\\begin{cases} 1 & \\text{.5} < x \\\\ 0 & \\text{otherwise} \\end{cases}', 'piecewise: 1, if .5 is less than x; 0, otherwise; end piecewise'],
    ['\\begin{cases} 1 & \\text{,5} < x \\\\ 0 & \\text{otherwise} \\end{cases}', 'piecewise: 1, if ,5 is less than x; 0, otherwise; end piecewise'],
    ['\\begin{cases} 1 & \\text{:5} \\\\ 0 & \\text{otherwise} \\end{cases}', 'piecewise: 1, if :5; 0, otherwise; end piecewise'],
    ['\\begin{cases} 1 & \\text{.}5 < x \\\\ 0 & \\text{otherwise} \\end{cases}', 'piecewise: 1, if . 5 is less than x; 0, otherwise; end piecewise'],
    // Identifiers that name Object.prototype members read as their letters.
    ['\\mathrm{constructor} + \\mathrm{toString}', 'constructor plus toString'],
    ['\\mathrm{hasOwnProperty}', 'hasOwnProperty'],
  ];
  for (const [tex, words] of cases) it(`reads ${tex}`, () => expect(speak(node(tex))).toBe(words));
  // An invisible character between the decimal point and its digit does not part them: the condition still gets "if".
  for (const [name, mark] of INVISIBLE) {
    const { joined, split } = invisibleCases(mark);
    it(`reads a condition with ${name} between a decimal point and its digit with an "if"`, () => {
      expect(speak(node(joined))).toBe(`piecewise: 1, if .${mark}5 is less than x; 0, otherwise; end piecewise`);
      expect(speak(node(split))).toBe(`piecewise: 1, if .${mark} 5 is less than x; 0, otherwise; end piecewise`);
    });
  }

  it('speaks and writes the deepest nesting the subset allows in linear time', () => {
    // 32 nested superscripts, subscripts and both: speaking a script twice per level would take 2^32 steps.
    const depth = 32;
    const power = `${'x^{'.repeat(depth)}x${'}'.repeat(depth)}`;
    const index = `${'x_{'.repeat(depth)}x${'}'.repeat(depth)}`;
    const both = `${'x_{y}^{'.repeat(depth)}x${'}'.repeat(depth)}`;
    expect(parseTex(`{${power}}`)).toMatchObject({ ok: false, problem: { code: 'math.limit' } });
    for (const tex of [power, index, both]) {
      const tree = node(tex);
      const started = performance.now();
      const words = speak(tree);
      linear(tree);
      mathElement(tree, { display: true, label: words });
      expect(performance.now() - started, tex).toBeLessThan(100);
      expect(words.split(' end ').length - 1, tex).toBeLessThanOrEqual(depth);
    }
    expect(speak(node(power))).toBe(`x${' to the power x'.repeat(depth)}${', end power'.repeat(depth - 1)}`);
  });

  it('keeps inherited object properties out of every dictionary lookup', () => {
    for (const name of ['constructor', 'toString', 'valueOf', 'hasOwnProperty', 'isPrototypeOf']) {
      const tree = node(`\\mathrm{${name}}`);
      expect(speak(tree)).toBe(name);
      expect(linear(tree)).toBe(name);
      expect(mathElement(tree, { display: false, label: speak(tree) }).props).toMatchObject({ 'aria-label': name });
    }
  });

  it('reads an authored alt in place of generated words', () => {
    expect(mathAtom('\\frac{1}{2}', true, 'one half').speech).toBe('one half');
    expect(mathAtom('\\frac{1}{2}', true).speech).toBe('1 over 2');
  });

  it('reads every corpus formula as words, without TeX commands', () => {
    for (const { tex } of corpus.accept) {
      const words = speak(node(tex));
      expect(words, tex).not.toMatch(/\\|\{|\}|\s{2}/);
    }
  });
});

describe('linear fallback', () => {
  const cases: [string, string][] = [
    ['\\frac{a+b}{2}', '(a + b)/2'],
    ['x=\\frac{-b\\pm\\sqrt{b^2-4ac}}{2a}', 'x = (-b +- sqrt(b^2 - 4ac))/(2a)'],
    ['\\sqrt[3]{x}', 'root(3, x)'],
    ['\\begin{pmatrix} 2 & 1 \\\\ 0 & 3 \\end{pmatrix}', '[[2, 1], [0, 3]]'],
    ['\\sin x + \\frac{1}{x}', 'sin x + 1/x'],
    ['\\lim_{x \\to 0} f(x)', 'lim_(x -> 0) f(x)'],
    ['\\sum_{n=1}^{\\infty} a_n', 'sum_(n = 1)^inf a_n'],
    ['f(x) = \\begin{cases} x^2 & x \\ge 0 \\\\ 0 & x < 0 \\end{cases}', 'f(x) = { x^2 if x >= 0; 0 if x < 0 }'],
    ['\\int_0^1 x \\, dx', 'int_0^1 x dx'],
    ['\\Gamma + \\pi', 'Gamma + pi'],
    ["f'(x) + g''(x) + h'^2 + y'_1", "f'(x) + g''(x) + h'^2 + y'_1"],
    // Grouping follows the tree, not how the text looks.
    ['\\frac{1}{xy}', '1/(xy)'],
    ['\\frac{1}{x}y', '(1/x)y'],
    ['2\\frac{1}{3} + \\frac{a}{b}/c', '2(1/3) + (a/b)/c'],
    ['\\sin\\frac{\\pi}{2}', 'sin (pi/2)'],
    ['\\sum_{k=1}^{n} \\frac{1}{2^k}', 'sum_(k = 1)^n 1/(2^k)'],
    ['\\left(1 + \\frac{1}{n}\\right)^n', '(1 + 1/n)^n'],
    ['\\frac{1}{\\sqrt{x}} + \\frac{\\text{rise}}{\\text{run}}', '1/sqrt(x) + rise/run'],
    ['a_n b_n + x^2y + e^{x}\\cos x', 'a_n b_n + x^2 y + e^x cos x'],
    ['x\\sin x + \\gcd(a, b)', 'x sin x + gcd(a, b)'],
    ['a_{n+1} - a_n+1', 'a_(n + 1) - a_n + 1'],
    // Authored condition words are not doubled.
    ['\\begin{cases} 0 & \\text{if } x < 0 \\\\ 1 & \\text{otherwise} \\end{cases}', '{ 0 if x < 0; 1 otherwise }'],
    ['\\begin{cases} 1 & \\mathrm{when} \\; x = 0 \\\\ 2 & x \\ne 0 \\end{cases}', '{ 1 when x = 0; 2 if x != 0 }'],
    ['\\begin{cases} 0 & x < 0 \\\\ 1 & \\text{, otherwise} \\end{cases}', '{ 0 if x < 0; 1, otherwise }'],
    // A mark with a digit straight after it, in its text or the next item, opens a number: never 1.5 for "1 if .5".
    ['\\begin{cases} 1 & \\text{.5} < x \\\\ 0 & \\text{otherwise} \\end{cases}', '{ 1 if .5 < x; 0 otherwise }'],
    ['\\begin{cases} 1 & \\text{,5} < x \\\\ 0 & \\text{otherwise} \\end{cases}', '{ 1 if ,5 < x; 0 otherwise }'],
    ['\\begin{cases} 1 & \\text{:5} \\\\ 0 & \\text{otherwise} \\end{cases}', '{ 1 if :5; 0 otherwise }'],
    ['\\begin{cases} 1 & \\text{.}5 < x \\\\ 0 & \\text{otherwise} \\end{cases}', '{ 1 if .5 < x; 0 otherwise }'],
    // Text is one unit only when it is one word or number; anything else is bracketed like any compound.
    ['\\frac{1}{\\text{m/s}}', '1/(m/s)'],
    ['\\frac{1}{\\text{x+y}}', '1/(x+y)'],
    ['\\frac{\\text{a/b}}{\\text{c/d}}', '(a/b)/(c/d)'],
    ['\\frac{3}{\\text{kg}} + \\frac{\\text{0.5}}{\\text{m/s}}', '3/kg + 0.5/(m/s)'],
  ];
  for (const [tex, text] of cases) it(`writes ${tex} as ${text}`, () => expect(linear(node(tex))).toBe(text));
  // An invisible character between the decimal point and its digit does not part them: never 1.5 for "1 if .5".
  for (const [name, mark] of INVISIBLE) {
    const { joined, split } = invisibleCases(mark);
    it(`writes a condition with ${name} between a decimal point and its digit after "if"`, () => {
      expect(linear(node(joined))).toBe(`{ 1 if .${mark}5 < x; 0 otherwise }`);
      expect(linear(node(split))).toBe(`{ 1 if .${mark}5 < x; 0 otherwise }`);
    });
  }

  it('writes every corpus formula in printable ASCII, apart from authored \\text, blackboard letters and relation glyphs', () => {
    for (const { tex } of corpus.accept) {
      if (/\\text|\\mathbb\{A\}/.test(tex)) continue;
      expect(linear(node(tex)).replace(/[∈∉⊂⊆⊃⊇≃≅∝⊥∥∣]/g, ''), tex).toMatch(/^[\x20-\x7e]*$/);
    }
  });
});

describe('the v2 text model', () => {
  const blocks = [
    { type: 'paragraph', text: 'Find \\(x^2\\) when \\[x = \\frac{1}{2}\\] holds.' },
    { type: 'math-display', tex: '\\sqrt{2}', alt: 'root two' },
    { type: 'table', columns: ['n', '\\(n^2\\)'], rows: [['2', '\\(4\\)']] },
    { type: 'diagram', kind: 'flow', alt: 'Two steps', data: { nodes: [{ id: 'a', label: 'Start \\(a\\)' }, { id: 'b', label: 'End' }], edges: [{ from: 'a', to: 'b' }] } },
  ] as const;
  const plan = planVersioned(blocks as never);
  const runs: Run[] = [];
  visitVersionedRuns(plan, run => runs.push(run));

  it('indexes the package strings exactly, delimiters included', () => {
    expect(planVersionedText(plan)).toBe('Find \\(x^2\\) when \\[x = \\frac{1}{2}\\] holds.' + '\\sqrt{2}' + 'n\\(n^2\\)2\\(4\\)' + 'Start \\(a\\)End');
    let at = 0;
    for (const run of runs) { expect(run.start).toBe(at); at += run.text.length; }
  });

  it('makes each formula one atomic run with its words and drawing', () => {
    const formulas = runs.filter(run => run.kind === 'math');
    expect(formulas.map(run => run.text)).toEqual(['\\(x^2\\)', '\\[x = \\frac{1}{2}\\]', '\\sqrt{2}', '\\(n^2\\)', '\\(4\\)', '\\(a\\)']);
    expect(formulas.map(run => run.math!.display)).toEqual([false, true, true, false, false, false]);
    expect(formulas[0].spoken).toBe('x squared');
    expect(formulas[2].spoken).toBe('root two');
    expect(formulas.every(run => run.math!.node)).toBe(true);
  });

  it('starts a break at each structural unit only', () => {
    expect(runs.filter(run => run.breakBefore).map(run => run.text)).toEqual(['Find ', '\\sqrt{2}', 'n', '\\(n^2\\)', '2', '\\(4\\)', 'Start ', 'End']);
  });

  it('draws an unparsable formula as its source rather than failing', () => {
    expect(mathAtom('\\href{x}', false)).toEqual({ node: null, display: false, speech: '\\href{x}', linear: '\\href{x}' });
  });
});

describe('print and linear fallback corpus', () => {
  for (const { tex, fallback } of printCorpus) {
    it(tex, () => expect(linear(node(tex))).toBe(fallback));
  }
  it('speaks upper-only bounds before the operand', () => {
    for (const [cmd, name] of [['sum', 'sum'], ['prod', 'product'], ['int', 'integral']]) {
      expect(speak(node(`\\${cmd}^{n}x`))).toBe(`the ${name}, with n above, of x`);
    }
  });
});

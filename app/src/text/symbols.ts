/**
 * The special-character picker's glyphs (UI-FRQ-08), our own selection. Names follow the character's standard name,
 * in sentence case. Every glyph lies inside the ranges of the vendored reading face or the vendored symbol face, so
 * the picker draws offline exactly as the response box does (`symbols.test.ts` checks this against fonts.json).
 */
export type SymbolCategory = 'all' | 'common' | 'currency' | 'greek' | 'latin' | 'mathematical' | 'arrows' | 'text';
export type Glyph = { char: string; name: string };

export const symbolCategoryNames: Record<SymbolCategory, string> = {
  all: 'All', common: 'Common', currency: 'Currency', greek: 'Greek', latin: 'Latin',
  mathematical: 'Mathematical', arrows: 'Arrows', text: 'Text'
};

const list = (entries: [string, string][]): Glyph[] => entries.map(([char, name]) => ({ char, name }));

const GREEK_NAMES = ['alpha', 'beta', 'gamma', 'delta', 'epsilon', 'zeta', 'eta', 'theta', 'iota', 'kappa', 'lambda', 'mu',
  'nu', 'xi', 'omicron', 'pi', 'rho', 'sigma', 'tau', 'upsilon', 'phi', 'chi', 'psi', 'omega'];
const greek = (): Glyph[] => {
  const glyphs: Glyph[] = [];
  // U+03A2 is unassigned, so capitals after rho are one code point further on.
  GREEK_NAMES.forEach((name, index) => {
    const offset = index >= 17 ? index + 1 : index;
    glyphs.push({ char: String.fromCodePoint(0x03b1 + offset), name: `Greek small letter ${name}` });
  });
  glyphs.splice(18, 0, { char: 'ς', name: 'Greek small letter final sigma' });
  GREEK_NAMES.forEach((name, index) => {
    const offset = index >= 17 ? index + 1 : index;
    glyphs.push({ char: String.fromCodePoint(0x0391 + offset), name: `Greek capital letter ${name}` });
  });
  return glyphs;
};

// Letter, then its mark, for the accented Latin letters of the Latin-1 block and a few more.
const ACCENTED: [string, string, string][] = [
  ['À', 'A', 'grave'], ['Á', 'A', 'acute'], ['Â', 'A', 'circumflex'], ['Ã', 'A', 'tilde'], ['Ä', 'A', 'diaeresis'],
  ['Å', 'A', 'ring above'], ['Ç', 'C', 'cedilla'], ['È', 'E', 'grave'], ['É', 'E', 'acute'], ['Ê', 'E', 'circumflex'],
  ['Ë', 'E', 'diaeresis'], ['Ì', 'I', 'grave'], ['Í', 'I', 'acute'], ['Î', 'I', 'circumflex'], ['Ï', 'I', 'diaeresis'],
  ['Ñ', 'N', 'tilde'], ['Ò', 'O', 'grave'], ['Ó', 'O', 'acute'], ['Ô', 'O', 'circumflex'], ['Õ', 'O', 'tilde'],
  ['Ö', 'O', 'diaeresis'], ['Ø', 'O', 'stroke'], ['Ù', 'U', 'grave'], ['Ú', 'U', 'acute'], ['Û', 'U', 'circumflex'],
  ['Ü', 'U', 'diaeresis'], ['Ý', 'Y', 'acute'], ['Š', 'S', 'caron'], ['Ž', 'Z', 'caron'], ['Ł', 'L', 'stroke']
];
const latin = (): Glyph[] => {
  const glyphs: Glyph[] = [];
  for (const [char, letter, mark] of ACCENTED) {
    glyphs.push({ char, name: `Latin capital letter ${letter} with ${mark}` });
    const lower = char.toLowerCase();
    if (lower !== char) glyphs.push({ char: lower, name: `Latin small letter ${letter.toLowerCase()} with ${mark}` });
  }
  return [...glyphs, ...list([
    ['Æ', 'Latin capital letter AE'], ['æ', 'Latin small letter ae'], ['Œ', 'Latin capital ligature OE'],
    ['œ', 'Latin small ligature oe'], ['ß', 'Latin small letter sharp s'], ['Ð', 'Latin capital letter eth'],
    ['ð', 'Latin small letter eth'], ['Þ', 'Latin capital letter thorn'], ['þ', 'Latin small letter thorn'],
    ['ÿ', 'Latin small letter y with diaeresis'], ['ı', 'Latin small letter dotless i']
  ])];
};

export const SYMBOLS: Record<Exclude<SymbolCategory, 'all'>, Glyph[]> = {
  common: list([
    ['©', 'Copyright sign'], ['®', 'Registered sign'], ['™', 'Trade mark sign'], ['§', 'Section sign'],
    ['¶', 'Pilcrow sign'], ['•', 'Bullet'], ['…', 'Horizontal ellipsis'], ['–', 'En dash'], ['—', 'Em dash'],
    ['°', 'Degree sign'], ['±', 'Plus-minus sign'], ['×', 'Multiplication sign'], ['÷', 'Division sign'],
    ['≠', 'Not equal to'], ['≤', 'Less-than or equal to'], ['≥', 'Greater-than or equal to'], ['≈', 'Almost equal to'],
    ['→', 'Rightwards arrow'], ['←', 'Leftwards arrow'], ['↔', 'Left right arrow'], ['✓', 'Check mark'],
    ['²', 'Superscript two'], ['³', 'Superscript three'], ['½', 'Vulgar fraction one half'], ['µ', 'Micro sign']
  ]),
  currency: list([
    ['$', 'Dollar sign'], ['¢', 'Cent sign'], ['£', 'Pound sign'], ['¥', 'Yen sign'], ['€', 'Euro sign'],
    ['¤', 'Currency sign'], ['₩', 'Won sign'], ['₹', 'Indian rupee sign'], ['₽', 'Ruble sign'],
    ['₺', 'Turkish lira sign'], ['₿', 'Bitcoin sign'], ['₱', 'Peso sign'], ['₦', 'Naira sign'],
    ['₫', 'Dong sign'], ['₪', 'New sheqel sign'], ['₴', 'Hryvnia sign'], ['₸', 'Tenge sign'], ['₣', 'French franc sign']
  ]),
  greek: greek(),
  latin: latin(),
  mathematical: list([
    ['−', 'Minus sign'], ['±', 'Plus-minus sign'], ['∓', 'Minus-or-plus sign'], ['×', 'Multiplication sign'],
    ['÷', 'Division sign'], ['·', 'Middle dot'], ['∘', 'Ring operator'], ['≠', 'Not equal to'], ['≈', 'Almost equal to'],
    ['≡', 'Identical to'], ['≤', 'Less-than or equal to'], ['≥', 'Greater-than or equal to'], ['∞', 'Infinity'],
    ['√', 'Square root'], ['∑', 'N-ary summation'], ['∏', 'N-ary product'], ['∫', 'Integral'],
    ['∂', 'Partial differential'], ['∆', 'Increment'], ['∇', 'Nabla'], ['∈', 'Element of'], ['∉', 'Not an element of'],
    ['⊂', 'Subset of'], ['⊃', 'Superset of'], ['⊆', 'Subset of or equal to'], ['⊇', 'Superset of or equal to'],
    ['∪', 'Union'], ['∩', 'Intersection'], ['∅', 'Empty set'], ['∀', 'For all'], ['∃', 'There exists'],
    ['¬', 'Not sign'], ['∧', 'Logical and'], ['∨', 'Logical or'], ['⊕', 'Circled plus'], ['⊗', 'Circled times'],
    ['∴', 'Therefore'], ['∵', 'Because'], ['′', 'Prime'], ['″', 'Double prime'], ['‰', 'Per mille sign'],
    ['¼', 'Vulgar fraction one quarter'], ['¾', 'Vulgar fraction three quarters'], ['¹', 'Superscript one'], ['⁰', 'Superscript zero']
  ]),
  arrows: list([
    ['←', 'Leftwards arrow'], ['↑', 'Upwards arrow'], ['→', 'Rightwards arrow'], ['↓', 'Downwards arrow'],
    ['↔', 'Left right arrow'], ['↕', 'Up down arrow'], ['⇐', 'Leftwards double arrow'], ['⇑', 'Upwards double arrow'],
    ['⇒', 'Rightwards double arrow'], ['⇓', 'Downwards double arrow'], ['⇔', 'Left right double arrow'],
    ['↦', 'Rightwards arrow from bar'], ['↩', 'Leftwards arrow with hook'], ['↪', 'Rightwards arrow with hook'],
    ['⟵', 'Long leftwards arrow'], ['⟶', 'Long rightwards arrow'], ['⇄', 'Rightwards arrow over leftwards arrow']
  ]),
  text: list([
    ['¡', 'Inverted exclamation mark'], ['¿', 'Inverted question mark'], ['«', 'Left-pointing double angle quotation mark'],
    ['»', 'Right-pointing double angle quotation mark'], ['‹', 'Single left-pointing angle quotation mark'],
    ['›', 'Single right-pointing angle quotation mark'], ['‘', 'Left single quotation mark'], ['’', 'Right single quotation mark'],
    ['“', 'Left double quotation mark'], ['”', 'Right double quotation mark'], ['‚', 'Single low-9 quotation mark'],
    ['„', 'Double low-9 quotation mark'], ['†', 'Dagger'], ['‡', 'Double dagger'], ['‐', 'Hyphen'],
    ['‑', 'Non-breaking hyphen'], ['‒', 'Figure dash'], ['―', 'Horizontal bar'], ['‖', 'Double vertical line'],
    ['⁄', 'Fraction slash'], ['¦', 'Broken bar'], ['¨', 'Diaeresis'], ['¯', 'Macron'], ['´', 'Acute accent'],
    ['¸', 'Cedilla'], ['ª', 'Feminine ordinal indicator'], ['º', 'Masculine ordinal indicator'], ['‽', 'Interrobang']
  ])
};

/** Every glyph once, in category order: the picker's first category. */
export const ALL_SYMBOLS: Glyph[] = Object.values(SYMBOLS).flat()
  .filter((glyph, index, all) => all.findIndex(other => other.char === glyph.char) === index);

export const symbolsIn = (category: SymbolCategory): Glyph[] => category === 'all' ? ALL_SYMBOLS : SYMBOLS[category];

/** "U+03B1": the code point shown under the grid. */
export const codePoint = (char: string): string => `U+${char.codePointAt(0)!.toString(16).toUpperCase().padStart(4, '0')}`;

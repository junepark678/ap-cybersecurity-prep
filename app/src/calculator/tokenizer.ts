import { CalcFailure } from './errors';
import { KEPT } from './kept';
import { nameLength, type Names } from './names';
import type { Span } from './types';

/** Punctuation tokens carry their own characters as `kind`: one character, or two for `<=` and `>=`. */
export type TokenKind = 'number' | 'name' | '+' | '-' | '*' | '/' | '^' | '!' | '%' | "'" | '(' | ')' | '{' | '}' | ':' | ',' | '=' | '<' | '<=' | '>' | '>=' | '_' | 'end';

export interface Token {
  readonly kind: TokenKind;
  readonly text: string;
  readonly span: Span;
  /** Parsed value of a `number` token. */
  readonly value?: number;
}

// Decimal or scientific notation. `2e` is the number 2 followed by the constant e, not a malformed exponent.
const NUMBER = /(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?/y;
const NAME = /[A-Za-z_][A-Za-z0-9_]*/y;
const PUNCTUATION = "+-*/^!%'(){}:,=<>";

/**
 * Splits one row of text into tokens, ending with an `end` token whose empty span sits at the end of the
 * text (the position reported for "input ended too early"). Only ASCII syntax is accepted; any other
 * character is a `syntax` failure on that character. Length limits are the caller's business. With `names`, a run of letters
 * is cut into the names it is made of; `_` is a token of its own only after `log`, where it begins the base.
 */
export function tokenize(text: string, names?: Names): Token[] {
  const tokens: Token[] = [];
  let position = 0;
  while (position < text.length) {
    const char = text[position]!;
    if (/\s/.test(char)) {
      position += 1;
      continue;
    }
    const numberMatch = match(NUMBER, text, position);
    if (numberMatch) {
      const end = position + numberMatch.length;
      // `1.2.3` would otherwise read as 1.2 times .3.
      if (text[end] === '.') throw new CalcFailure('syntax', { start: end, end: end + 1 }, "A number cannot contain a second '.'.");
      tokens.push({ kind: 'number', text: numberMatch, span: { start: position, end }, value: Number(numberMatch) });
      position = end;
      continue;
    }
    const kept = match(KEPT, text, position);
    if (kept) {
      const digits = kept.slice(4, -1);
      const end = position + kept.length;
      tokens.push({ kind: 'number', text: digits, span: { start: position, end }, value: Number(digits) });
      position = end;
      continue;
    }
    if (char === '_' && names && tokens[tokens.length - 1]?.text === 'log' && text[position - 1] === 'g') {
      tokens.push({ kind: '_', text: char, span: { start: position, end: position + 1 } });
      position += 1;
      continue;
    }
    const run = match(NAME, text, position);
    if (run) {
      const nameMatch = names ? run.slice(0, nameLength(run, names)) : run;
      tokens.push({ kind: 'name', text: nameMatch, span: { start: position, end: position + nameMatch.length } });
      position += nameMatch.length;
      continue;
    }
    if (PUNCTUATION.includes(char)) {
      // `<=` and `>=` are one token each, so a comparison is never read as `<` followed by a stray `=`.
      const width = (char === '<' || char === '>') && text[position + 1] === '=' ? 2 : 1;
      const symbol = text.slice(position, position + width);
      tokens.push({ kind: symbol as TokenKind, text: symbol, span: { start: position, end: position + width } });
      position += width;
      continue;
    }
    throw new CalcFailure('syntax', { start: position, end: position + 1 }, `Unsupported character '${char}'.`);
  }
  tokens.push({ kind: 'end', text: '', span: { start: text.length, end: text.length } });
  return tokens;
}

function match(pattern: RegExp, text: string, position: number): string | null {
  pattern.lastIndex = position;
  return pattern.exec(text)?.[0] ?? null;
}

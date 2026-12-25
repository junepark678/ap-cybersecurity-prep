// A pack somebody dropped into the sync folder (ADR 0010 section 2.9): a `TrainerPack` as plain JSON, which no build
// has looked at. It is taken whole or not at all, and a refusal says why in words for the person who put it there.
// The rules are those of the schema and of `apcy trainer check` that the app needs to show a question safely and whole.
// Whatever the pack says is data: it is only ever drawn as text and as MathML the app builds itself.
import type { ErrorObject } from 'ajv';
import { refusalText } from '../text/trainer-packs';
import { fill } from '../text/trainer';
import type { TrainerPack } from './generated/trainer';
import { validateTrainerPackShape } from './generated/validators';
import { checkMathText, checkTex, type MathProblem } from './math';
import { findDuplicateKey } from './strict-json';

/** `unfinished`: the text stops part way through, as a file that is still being copied does. */
export type PackReading = { pack: TrainerPack } | { refused: string } | 'unfinished';

const MOST_QUESTIONS = 500;

// Read as plain JSON: none of it is vouched for until the last line.
type Json = Record<string, any>;
const isObject = (value: unknown): value is Json => typeof value === 'object' && value !== null && !Array.isArray(value);
const list = (value: unknown): any[] => Array.isArray(value) ? value : [];
/** A string of the pack's, short enough to quote. The page takes a backtick for the mark around a name, so it has none. */
const quoted = (value: string): string => (value.length > 60 ? `${value.slice(0, 60)}…` : value).replace(/`/g, "'");

// The loop is unrolled: a string of a whole megabyte must neither run out of stack nor backtrack.
const STRING = String.raw`"[^"\\\x00-\x1f]*(?:\\(?:["\\/bfnrt]|u[0-9a-fA-F]{4})[^"\\\x00-\x1f]*)*`;
const TOKEN = new RegExp(String.raw`[{}[\]:,]|${STRING}"|-?(?:0|[1-9]\d*)(?:\.\d+)?(?:[eE][+-]?\d+)?|true|false|null`, 'y');
/** What may be left of a string, a number or a word that was cut off. */
const CUT_TOKEN = new RegExp(String.raw`^(?:${STRING}(?:\\(?:u[0-9a-fA-F]{0,3})?)?|-|-?(?:0|[1-9]\d*)(?:\.\d*)?(?:[eE][+-]?\d*)?|t(?:ru?)?|f(?:a(?:ls?)?)?|n(?:ul?)?)$`);

/** Where `text`, which is not JSON, first goes wrong: null when it does not, and only ends too soon. */
function mistakeAt(text: string): number | null {
  /** The brackets that are open, and what may come next. */
  const open: string[] = [];
  let want: 'value' | 'first-value' | 'key' | 'first-key' | 'colon' | 'more' = 'value';
  let at = 0;
  for (;;) {
    while (' \t\n\r'.includes(text[at] ?? 'x')) at++;
    if (at >= text.length) return null;
    // A number that was cut after its point or its `e` begins like a whole one.
    if ('-0123456789'.includes(text[at]) && CUT_TOKEN.test(text.slice(at, at + 400))) return at + 400 >= text.length ? null : at;
    TOKEN.lastIndex = at;
    const token = TOKEN.exec(text)?.[0];
    if (token === undefined) return CUT_TOKEN.test(text.slice(at)) ? null : at;
    const inside = open[open.length - 1];
    if ((token === '}' && inside === '{' && (want === 'more' || want === 'first-key'))
      || (token === ']' && inside === '[' && (want === 'more' || want === 'first-value'))) {
      open.pop();
      want = 'more';
    } else if (want === 'more') {
      if (token !== ',' || !inside) return at;
      want = inside === '{' ? 'key' : 'value';
    } else if (want === 'colon') {
      if (token !== ':') return at;
      want = 'value';
    } else if (want === 'key' || want === 'first-key') {
      if (token[0] !== '"') return at;
      want = 'colon';
    } else if (token === '{' || token === '[') {
      open.push(token);
      want = token === '{' ? 'first-key' : 'first-value';
    } else {
      if ('}]:,'.includes(token)) return at;
      want = 'more';
    }
    at += token.length;
  }
}

/** Every list of blocks a question shows. */
function blockLists(item: Json): Json[][] {
  const options = list(item.answer?.options).map(option => option?.content);
  return [item.passage, item.stem, item.explanation, ...options].map(blocks => list(blocks).filter(isObject));
}

function* strings(value: unknown): Generator<string> {
  if (typeof value === 'string') yield value;
  else if (typeof value === 'object' && value !== null) for (const part of Object.values(value)) yield* strings(part);
}

const hasFigure = (value: unknown): boolean => typeof value === 'object' && value !== null
  && ((value as Json).type === 'figure' || Object.values(value).some(hasFigure));

/** Tables, numbered lines and diagrams that the schema cannot judge. The words name the question as `where`. */
function blockProblem(blocks: Json[], where: string): string | null {
  for (const block of blocks) {
    if (block.type === 'table') {
      if (block.rows.some((row: unknown[]) => row.length !== block.columns.length)) return fill(refusalText.row, { where });
      if (block.first_row !== undefined && !block.row_numbers) return fill(refusalText.rowNumbers, { where });
    } else if (block.type === 'log') {
      if (block.rows.some((row: Json, i: number) => i > 0 && row.n <= block.rows[i - 1].n)) return fill(refusalText.rowNumbers, { where });
    } else if (block.type === 'diagram') {
      const nodes = new Set(block.data.nodes.map((node: Json) => node.id));
      if (nodes.size !== block.data.nodes.length
        || block.data.edges.some((edge: Json) => !nodes.has(edge.from) || !nodes.has(edge.to))) return fill(refusalText.diagram, { where });
    }
  }
  return null;
}

/** A formula outside the app's TeX. The text of cy questions holds none: a backslash there is a backslash. */
function formulaProblem(item: Json): MathProblem | null {
  if (item.skill.startsWith('cy-')) return null;
  const blocks = blockLists(item).flat();
  const answer = item.answer;
  const plain: string[] = [...list(answer.options), ...list(answer.near)].map(row => row.feedback);
  if (answer.kind === 'short') plain.push(answer.format);
  for (const block of blocks) {
    const problem = block.type === 'math-inline' || block.type === 'math-display' ? checkTex(block.tex) : null;
    if (problem) return problem;
    if (!('tex' in block)) plain.push(...strings(block));
  }
  for (const text of plain) {
    const problem = checkMathText(text);
    if (problem) return problem;
  }
  return null;
}

const fieldName = (path: string): string => path.replace(/^\/items\/\d+\//, '').replace(/\/(\d+)/g, '[$1]').replace(/\//g, '.');

/** The one thing to say of the many a schema may have found wrong with a question. */
function shapeProblem(errors: ErrorObject[], where: (n: number) => string): string {
  const item = errors.map(error => ({ error, n: /^\/items\/(\d+)(?=\/|$)/.exec(error.instancePath)?.[1] })).filter(found => found.n !== undefined);
  if (!item.length) return refusalText.notPack;
  // The first question with anything wrong.
  const n = Math.min(...item.map(found => Number(found.n)));
  const here = item.filter(found => Number(found.n) === n).map(found => found.error);
  const top = here.find(error => error.instancePath === `/items/${n}` && (error.keyword === 'required' || error.keyword === 'additionalProperties'));
  if (top?.keyword === 'required') return fill(refusalText.missing, { where: where(n), field: top.params.missingProperty });
  if (top) return fill(refusalText.extra, { where: where(n), field: quoted(top.params.additionalProperty) });
  if (here.some(error => error.keyword === 'not' && error.instancePath.endsWith('/feedback'))) return fill(refusalText.letters, { where: where(n) });
  if (here.some(error => error.keyword === 'contains' && error.instancePath.endsWith('/options'))) return fill(refusalText.oneRight, { where: where(n) });
  // The deepest place is the nearest to the mistake. The first of equals is as good as any.
  // The kinds of answer and of block that the item is not also complain, about its `kind` or `type`.
  const telling = here.filter(error => !(/\/(?:kind|type)$/.test(error.instancePath) && (error.keyword === 'const' || error.keyword === 'enum')));
  const depth = (error: ErrorObject) => error.instancePath.split('/').length;
  const worst = (telling.length ? telling : here).reduce((a, b) => depth(b) > depth(a) ? b : a);
  return fill(refusalText.wrong, { where: where(n), field: quoted(fieldName(worst.instancePath)) });
}

function judge(name: string, value: unknown, skills: ReadonlySet<string>): PackReading {
  const refused = (words: string, values: Record<string, string | number> = {}) => ({ refused: fill(words, values) });
  if (!isObject(value) || value.format !== 1) return refused(refusalText.notPack);
  if (typeof value.id === 'string' && value.id !== name) return refused(refusalText.wrongName, { id: quoted(value.id), name: `${name}.json` });
  if (Array.isArray(value.sheets) && value.sheets.length) return refused(refusalText.sheets);
  const items = list(value.items);
  if (items.length > MOST_QUESTIONS) return refused(refusalText.tooMany, { count: items.length });
  if (Array.isArray(value.items) && !items.length) return refused(refusalText.noQuestions);
  const where = (n: number): string => {
    const id = items[n]?.id;
    return typeof id === 'string' ? fill(refusalText.questionWithId, { n: n + 1, id: quoted(id) }) : fill(refusalText.question, { n: n + 1 });
  };
  // These come before the schema, whose words for them would say less.
  const form = new RegExp(`^x-${name}-[0-9]{3}$`);
  const ids = new Set<string>();
  for (const [n, item] of items.entries()) {
    if (!isObject(item)) continue;
    if (hasFigure(item)) return refused(refusalText.figure, { where: where(n) });
    if (typeof item.skill === 'string' && !skills.has(item.skill)) return refused(refusalText.unknownSkill, { where: where(n), skill: quoted(item.skill) });
    if (typeof item.id !== 'string') continue;
    if (!form.test(item.id)) return refused(refusalText.badId, { where: where(n), pack: name });
    if (ids.has(item.id)) return refused(refusalText.twiceId, { id: item.id });
    ids.add(item.id);
  }
  if (!validateTrainerPackShape(value)) return { refused: shapeProblem(validateTrainerPackShape.errors ?? [], where) };
  const pack = value as TrainerPack;
  for (const [n, item] of (pack.items as Json[]).entries()) {
    for (const blocks of blockLists(item)) {
      const problem = blockProblem(blocks, where(n));
      if (problem) return { refused: problem };
    }
    const formula = formulaProblem(item);
    if (formula) return refused(refusalText.formula, { where: where(n), detail: quoted(formula.detail) });
  }
  return { pack };
}

/** Reads the text of `packs/<name>.json`. `skills` are those this copy of the app has. It never throws. */
export function readDroppedPack(name: string, text: string, skills: ReadonlySet<string>): PackReading {
  try {
    let value: unknown, broken = false;
    try { value = JSON.parse(text); } catch { broken = true; }
    const mistake = broken ? mistakeAt(text) : null;
    if (broken && mistake === null) return 'unfinished';
    // The bridge gives U+FFFD for each byte that is not ASCII, so what the file meant by it is gone.
    if (text.includes('�')) return { refused: refusalText.notAscii };
    if (broken) return { refused: fill(refusalText.notJson, { line: text.slice(0, mistake!).split('\n').length }) };
    const twice = findDuplicateKey(text);
    if (twice) return { refused: fill(refusalText.duplicateKey, { key: quoted(twice.key) }) };
    return judge(name, value, skills);
  } catch {
    // Nesting deep enough to run out of stack, and whatever else was not thought of: this pack is left out, and no more.
    return { refused: refusalText.unreadable };
  }
}

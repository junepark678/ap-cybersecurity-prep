// The text model of rendered content (#77). Before anything is drawn, a list of blocks is planned: every piece of
// selectable text becomes a run with its start offset in the scope's text, which is all the scope's runs joined in
// document order. Offsets count UTF-16 code units of the content strings exactly as the package holds them. They
// depend on nothing but the content, never on layout, pane width, wrapping or the browser, so an annotation anchored
// to them stays put.
//
// Row numbers of logs and tables, message header colons and figure images are not runs: they are drawn by CSS or are
// not text, so they can be neither selected nor counted (DEC-41).
import type { MathNode } from '../content/math';
import type { BlockKind, Code, ContentBlock, FlowBlock, Inline } from '../content/types';
import type { Highlight } from './dom-contract';

export type RunKind = 'text' | 'em' | 'code' | 'math';
/**
 * A formula of a schema-v2 string or block (#342). `node` is null only for a formula the loader would have refused;
 * it is then shown as its source. `speech` is what a screen reader and a quotation read; `linear` is the ASCII form.
 */
export interface MathAtom { node: MathNode | null; display: boolean; speech: string; linear: string }
/**
 * One piece of selectable text: drawn as one element holding exactly one text node. A `math` run is atomic instead:
 * its `text` is the formula's source with any delimiters, it is drawn as MathML, and it is selected and painted whole.
 */
export interface Run { kind: RunKind; text: string; start: number; breakBefore: boolean; pieces?: RunPiece[]; math?: MathAtom; spoken?: string }
export interface HighlightStop { order: number; label: string }
export interface RunPiece { text: string; start: number; highlights: Highlight[]; editing: boolean; stops: HighlightStop[] }

interface Planned<K extends string> {
  type: K;
  /** Index of the block in its list; a block inside a message or excerpt body adds its own index, "2.0". */
  path: string;
}
export interface PlannedParagraph extends Planned<'paragraph'> { text: Run[] }
export interface PlannedList extends Planned<'list'> { style: 'ordered' | 'unordered'; items: Run[][] }
export interface PlannedCode extends Planned<'code'> { variant: NonNullable<Code['variant']>; lang?: string; text: Run }
export interface PlannedLog extends Planned<'log'> { caption?: Run[]; rows: { n: number; text: Run }[]; digits: number }
export interface PlannedTable extends Planned<'table'> {
  caption?: Run[];
  columns: Run[][];
  /** `n` is the citable row number when the table has `row_numbers`, else null. */
  rows: { n: number | null; cells: Run[][] }[];
  numbered: boolean;
  digits: number;
}
export interface PlannedFigure extends Planned<'figure'> { src: string; alt: string; caption?: Run[] }
export interface PlannedMessage extends Planned<'message'> { headers: { name: Run; value: Run }[]; body: PlannedFlow[] }
export interface PlannedExcerpt extends Planned<'excerpt'> { title: Run; body: PlannedFlow[] }
export type PlannedFlow = PlannedParagraph | PlannedList | PlannedCode;

/** One planned shape per block kind. A kind added to blocks.schema.json stops this file type-checking until it has one. */
export interface PlannedByKind {
  paragraph: PlannedParagraph;
  list: PlannedList;
  code: PlannedCode;
  log: PlannedLog;
  table: PlannedTable;
  figure: PlannedFigure;
  message: PlannedMessage;
  excerpt: PlannedExcerpt;
}
export type PlannedBlock = PlannedByKind[BlockKind];
type BlockOf<K extends BlockKind> = Extract<ContentBlock, { type: K }>;
// Every planned kind is a schema kind and the reverse.
type Exact<A, B> = [A] extends [B] ? ([B] extends [A] ? true : false) : false;
type MustBeTrue<T extends true> = T;
export type PlannedKindsAreSchemaKinds = MustBeTrue<Exact<keyof PlannedByKind, BlockKind>>;

/** Hands out consecutive offsets in document order. */
class Cursor {
  at = 0;
  take(kind: RunKind, text: string, breakBefore = true): Run {
    const run = { kind, text, start: this.at, breakBefore };
    this.at += text.length;
    return run;
  }
}

function planInline(inline: Inline, cursor: Cursor): Run[] {
  const parts = typeof inline === 'string' ? [inline] : inline;
  return parts.map((part, index) => {
    if (typeof part === 'string') return cursor.take('text', part, index === 0);
    return 'em' in part ? cursor.take('em', part.em, index === 0) : cursor.take('code', part.code, index === 0);
  });
}
const planOptional = (inline: Inline | undefined, cursor: Cursor) => (inline === undefined ? undefined : planInline(inline, cursor));
const digits = (numbers: (number | null)[]) => Math.max(1, ...numbers.map((n) => (n === null ? 0 : String(n).length)));

const planFlow = (blocks: readonly FlowBlock[], path: string, cursor: Cursor): PlannedFlow[] =>
  blocks.map((block, index) => PLANNERS[block.type](block as never, `${path}.${index}`, cursor) as PlannedFlow);

/** The planner of each kind; its keys are exactly the schema's kinds (checked above and by the tests). */
export const PLANNERS: { [K in BlockKind]: (block: BlockOf<K>, path: string, cursor: Cursor) => PlannedByKind[K] } = {
  paragraph: (block, path, cursor) => ({ type: 'paragraph', path, text: planInline(block.text, cursor) }),
  list: (block, path, cursor) => ({ type: 'list', path, style: block.style, items: block.items.map((item) => planInline(item, cursor)) }),
  code: (block, path, cursor) => ({ type: 'code', path, variant: block.variant ?? 'code', lang: block.lang, text: cursor.take('code', block.text) }),
  log: (block, path, cursor) => {
    const caption = planOptional(block.caption, cursor);
    const rows = block.rows.map((row) => ({ n: row.n, text: cursor.take('code', row.text) }));
    return { type: 'log', path, caption, rows, digits: digits(rows.map((row) => row.n)) };
  },
  table: (block, path, cursor) => {
    const caption = planOptional(block.caption, cursor);
    const columns = block.columns.map((column) => planInline(column, cursor));
    const numbered = block.row_numbers === true;
    const first = block.first_row ?? 1;
    const rows = block.rows.map((row, index) => ({ n: numbered ? first + index : null, cells: row.map((cell) => planInline(cell, cursor)) }));
    return { type: 'table', path, caption, columns, rows, numbered, digits: digits(rows.map((row) => row.n)) };
  },
  figure: (block, path, cursor) => ({ type: 'figure', path, src: block.src, alt: block.alt, caption: planOptional(block.caption, cursor) }),
  message: (block, path, cursor) => {
    const headers = block.headers.map((header) => ({ name: cursor.take('text', header.name), value: cursor.take('text', header.value) }));
    return { type: 'message', path, headers, body: planFlow(block.body, path, cursor) };
  },
  excerpt: (block, path, cursor) => {
    const title = cursor.take('text', block.title);
    return { type: 'excerpt', path, title, body: planFlow(block.body, path, cursor) };
  },
};

/**
 * Plans one scope: a stem, an option, a stimulus, a source, a prompt, directions or an explanation. The blocks must
 * already have passed the package checks of the loader; a block of a kind this build does not know is an error.
 */
export function planBlocks(blocks: readonly ContentBlock[]): PlannedBlock[] {
  const cursor = new Cursor();
  return blocks.map((block, index) => {
    const planner = Object.prototype.hasOwnProperty.call(PLANNERS, block.type) ? PLANNERS[block.type] : undefined;
    if (!planner) throw new Error(`No renderer for block kind ${JSON.stringify(block.type)}.`);
    return planner(block as never, String(index), cursor);
  });
}

/** Visit each run with its innermost block path, in document order. */
export function visitRuns(plan: readonly PlannedBlock[], accept: (run: Run, path: string) => void): void {
  const visit = (block: PlannedBlock): void => {
    const take = (run: Run) => accept(run, block.path);
    const inline = (list: Run[] | undefined) => list?.forEach(take);
    switch (block.type) {
      case 'paragraph': inline(block.text); break;
      case 'list': block.items.forEach(inline); break;
      case 'code': take(block.text); break;
      case 'log': inline(block.caption); block.rows.forEach((row) => take(row.text)); break;
      case 'table': inline(block.caption); block.columns.forEach(inline); block.rows.forEach((row) => row.cells.forEach(inline)); break;
      case 'figure': inline(block.caption); break;
      case 'message': block.headers.forEach((header) => { take(header.name); take(header.value); }); block.body.forEach(visit); break;
      case 'excerpt': take(block.title); block.body.forEach(visit); break;
      default: { const unknown: never = block; throw new Error(`No text model for ${JSON.stringify(unknown)}.`); }
    }
  };
  plan.forEach(visit);
}

export function planRuns(plan: readonly PlannedBlock[]): Run[] {
  const runs: Run[] = [];
  visitRuns(plan, run => runs.push(run));
  return runs;
}

/** The scope's text: what offsets index into. */
export const planText = (plan: readonly PlannedBlock[]): string => planRuns(plan).map((run) => run.text).join('');

/** Exam ids and figure paths as the schemas allow them; anything else is never turned into a URL. */
const EXAM_ID = /^[a-z0-9]+(-[a-z0-9]+)*$/;
const FIGURE_SRC = /^figures\/[a-z0-9][a-z0-9._-]*\.svg$/;

/** The Trainer's figures (ADR 0010 section 3.5): one directory, with a folder for each skill, beside the exams'. */
export const TRAINER_FIGURES = 'trainer';
const TRAINER_SRC = /^figures\/[a-z0-9]+(?:-[a-z0-9]+)*\/[a-z0-9][a-z0-9._-]*\.svg$/;
export const trainerFigureUrl = (src: string): string | null => TRAINER_SRC.test(src) ? `${TRAINER_FIGURES}/${src}` : null;

/**
 * The page-relative URL of a figure: `exams/<exam>/figures/<name>.svg`, where the build copies the exam's figures
 * (ADR 0001 section 4). It is drawn by `<img>`, so an SVG can neither run script nor fetch anything. Returns null
 * for an exam id or path the schemas would refuse, and the figure is then shown by its alternative text only.
 */
export function figureUrl(exam: string, src: string): string | null {
  if (exam === TRAINER_FIGURES) return trainerFigureUrl(src);
  return exam.length <= 40 && EXAM_ID.test(exam) && FIGURE_SRC.test(src) ? `exams/${exam}/${src}` : null;
}

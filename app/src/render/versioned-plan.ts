// The text model of schema-v2 content (#342): the same runs and offsets as plan.ts, over the v2 block kinds. Prose runs
// count UTF-16 units of the package strings exactly; each formula is one atomic run whose text is its source with any
// `\(`, `\)`, `\[`, `\]` delimiters, so offsets still index the package string and never depend on layout or engine.
import { parseTex, splitMath } from '../content/math';
import type { VersionedBlock } from '../content/versioned';
import { linear, speak } from './math';
import type { MathAtom, Run, RunKind } from './plan';

interface Planned<K extends string> { type: K; path: string }
export interface PlannedVParagraph extends Planned<'paragraph'> { text: Run[] }
/** A `math-inline` or `math-display` block: one formula, in a line of its own. */
export interface PlannedVFormula extends Planned<'formula'> { run: Run }
export interface PlannedVTable extends Planned<'table'> { alt?: string; columns: Run[][]; rows: Run[][][] }
export interface PlannedVDiagram extends Planned<'diagram'> {
  alt: string;
  nodes: { id: string; label: Run[] }[];
  edges: { from: string; to: string }[];
}
/**
 * A figure (ADR 0008): an SVG file of the package, its alt text, its long description as paragraphs and its caption. It
 * has no runs: none of its words are text of the scope, so it takes no offsets and no highlight.
 */
export interface PlannedVFigure extends Planned<'figure'> {
  src: string;
  sha256: string;
  alt: string;
  description: string[];
  caption?: string;
}
export type PlannedVBlock = PlannedVParagraph | PlannedVFormula | PlannedVTable | PlannedVDiagram | PlannedVFigure;

class Cursor {
  at = 0;
  take(kind: RunKind, text: string, breakBefore: boolean, math?: MathAtom): Run {
    const run: Run = { kind, text, start: this.at, breakBefore, ...(math ? { math, spoken: math.speech } : {}) };
    this.at += text.length;
    return run;
  }
}

/** A formula's drawing data; the authored `alt`, when given, is what it reads. */
export function mathAtom(tex: string, display: boolean, alt?: string): MathAtom {
  const parsed = parseTex(tex);
  if (!parsed.ok) return { node: null, display, speech: alt ?? tex, linear: tex };
  return { node: parsed.node, display, speech: alt ?? speak(parsed.node), linear: linear(parsed.node) };
}

/**
 * Closing punctuation that must not begin a line: what follows a formula directly, as in a sentence ending on one (#435). It is
 * planned as a run of its own so the renderer can keep it on the formula's line.
 */
export const TRAILING_PUNCTUATION = /^[.,;:!?)\]}\u2019\u201d\u2026'"]+/;

/** A content string as prose and formula runs. The first run of a structural unit starts a break. */
function planString(text: string, cursor: Cursor): Run[] {
  const split = splitMath(text);
  // The loader refuses a string whose delimiters do not pair up; were one drawn anyway, it would read as plain text.
  if (!split.ok) return text ? [cursor.take('text', text, true)] : [];
  return split.segments.flatMap((segment, index) => {
    if (segment.kind !== 'text') return [cursor.take('math', segment.source, index === 0, mathAtom(segment.tex, segment.display))];
    // Punctuation straight after an inline formula is its own run, which the renderer attaches to the formula.
    const before = split.segments[index - 1];
    const attached = before?.kind === 'math' && !before.display ? TRAILING_PUNCTUATION.exec(segment.text)?.[0] : undefined;
    if (!attached) return [cursor.take('text', segment.text, index === 0)];
    const rest = segment.text.slice(attached.length);
    return [cursor.take('text', attached, false), ...(rest ? [cursor.take('text', rest, false)] : [])];
  });
}

/** Plans one scope of v2 content: a stem, a choice, directions, an explanation or a rubric criterion. */
export function planVersioned(blocks: readonly VersionedBlock[]): PlannedVBlock[] {
  const cursor = new Cursor();
  return blocks.map((block, index): PlannedVBlock => {
    const path = String(index);
    switch (block.type) {
      case 'paragraph': return { type: 'paragraph', path, text: planString(block.text, cursor) };
      case 'math-inline':
      case 'math-display': {
        const display = block.type === 'math-display';
        return { type: 'formula', path, run: cursor.take('math', block.tex, true, mathAtom(block.tex, display, block.alt)) };
      }
      case 'table': {
        const columns = block.columns.map(cell => planString(cell, cursor));
        const rows = block.rows.map(row => row.map(cell => planString(cell, cursor)));
        return { type: 'table', path, alt: block.alt, columns, rows };
      }
      case 'diagram': {
        const nodes = block.data.nodes.map(node => ({ id: node.id, label: planString(node.label, cursor) }));
        return { type: 'diagram', path, alt: block.alt, nodes, edges: block.data.edges.map(edge => ({ ...edge })) };
      }
      case 'figure': {
        const { src, sha256, alt, long_description: description, caption } = block;
        return { type: 'figure', path, src, sha256, alt, description: description.split('\n'), ...(caption === undefined ? {} : { caption }) };
      }
    }
  });
}

/** Paragraph blocks for plain content strings: directions lines, a choice, an explanation, a rubric criterion. */
export const paragraphs = (texts: readonly string[]): VersionedBlock[] => texts.map(text => ({ type: 'paragraph', text }));

/** Visit each run with its block path, in document order. */
export function visitVersionedRuns(plan: readonly PlannedVBlock[], accept: (run: Run, path: string) => void): void {
  for (const block of plan) {
    const take = (runs: Run[]) => runs.forEach(run => accept(run, block.path));
    switch (block.type) {
      case 'paragraph': take(block.text); break;
      case 'formula': accept(block.run, block.path); break;
      case 'table': block.columns.forEach(take); block.rows.forEach(row => row.forEach(take)); break;
      case 'diagram': block.nodes.forEach(node => take(node.label)); break;
      case 'figure': break;
    }
  }
}

/** The scope's text: what offsets index into. */
export function planVersionedText(plan: readonly PlannedVBlock[]): string {
  let text = '';
  visitVersionedRuns(plan, run => { text += run.text; });
  return text;
}

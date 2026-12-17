// One renderer for every content block kind (#77): stems, options, stimuli, Section II sources and prompts,
// directions and answer explanations all draw through <Blocks>.
//
// Every string from a package is a child string, which Preact draws as a text node: markup in content stays literal
// text and nothing in it runs. Figures are <img> elements on a checked relative URL, so an SVG cannot run script or
// fetch anything. Runs carry their scope offsets (plan.ts, dom-contract.ts). Marks (#84) are drawn here, as an input
// of the render: a marked run is cut into pieces (marks.ts), so Preact alone writes the DOM it owns.
import type { ComponentChildren, CSSProperties, JSX } from 'preact';
import type { BlockKind, ContentBlock } from '../content/types';
import { t, text } from '../text/catalogue';
import { BLOCK_ATTRIBUTE, MARK_ATTRIBUTE, OFFSET_ATTRIBUTE, SCOPE_ATTRIBUTE, type TextMark } from './dom-contract';
import { piecesOf, type Piece } from './marks';
import { figureUrl, planBlocks, type PlannedBlock, type PlannedByKind, type PlannedFlow, type Run } from './plan';
import './Blocks.css';

/** Where a scope is shown: `stem` sets reading text at the stem pitch (UI-TYPE-09), `directions` at 24 px (UI-DIR-03). */
export type BlocksVariant = 'stem' | 'directions';

interface Context {
  /** The scope id: unique on the page, and the stem of every id the blocks give their elements. */
  scope: string;
  /** The exam whose figures the blocks point at. */
  exam: string;
  /** The marks painted on the scope, in drawing order. */
  marks: readonly TextMark[];
}
type RendererProps<K extends BlockKind> = { block: PlannedByKind[K]; context: Context };

/** One piece of a marked run, inside a <mark> for each mark over it: the first mark outermost, the last innermost. */
function PieceView({ piece }: { piece: Piece }) {
  let node: JSX.Element = <span class="Blocks__piece" {...{ [OFFSET_ATTRIBUTE]: piece.start }}>{piece.text}</span>;
  for (let index = piece.marks.length - 1; index >= 0; index -= 1) {
    const mark = piece.marks[index];
    const look = `Mark Mark--${mark.colour}${mark.underline === 'solid' ? ' Mark--underline' : ''}${mark.active ? ' Mark--active' : ''}`;
    node = <mark class={look} {...{ [MARK_ATTRIBUTE]: mark.id }}>{node}</mark>;
  }
  return node;
}

/**
 * The offset attribute and the content of a run's element. Unmarked, the element holds the run's text and carries its
 * offset, as #77 draws it. Marked, it carries no offset and holds the pieces, each of which is a run in its own right.
 */
function runBody(run: Run, context: Context): { [OFFSET_ATTRIBUTE]?: number; children: ComponentChildren } {
  const pieces = context.marks.length ? piecesOf(run, context.marks) : null;
  if (!pieces) return { [OFFSET_ATTRIBUTE]: run.start, children: run.text };
  return { children: pieces.map((piece) => <PieceView key={piece.start} piece={piece} />) };
}
const blockAttributes = (block: PlannedBlock) => ({ [BLOCK_ATTRIBUTE]: block.path });
const elementId = (context: Context, block: PlannedBlock, part: string) => `${context.scope}--b${block.path}--${part}`;
// Fixed attribute values, held in constants so the text-catalogue lint rule sees that they are not words shown.
const COLUMN_HEADER = 'col';
const ROW_HEADER = 'row';

/** Inline runs: plain text, emphasis and inline code chips, each one element holding one text node. */
function Runs({ runs, context }: { runs: Run[]; context: Context }) {
  return <>{runs.map((run) => {
    if (run.kind === 'em') return <em class="Blocks__em" key={run.start} {...runBody(run, context)} />;
    if (run.kind === 'code') return <code class="Blocks__chip" key={run.start} {...runBody(run, context)} />;
    return <span class="Blocks__text" key={run.start} {...runBody(run, context)} />;
  })}</>;
}

const Caption = ({ runs, id, context }: { runs?: Run[]; id?: string; context: Context }) =>
  runs ? <figcaption class="Blocks__caption" id={id}><Runs runs={runs} context={context} /></figcaption> : null;

function ParagraphBlock({ block, context }: RendererProps<'paragraph'>) {
  return <p class="Blocks__paragraph" {...blockAttributes(block)}><Runs runs={block.text} context={context} /></p>;
}

function ListBlock({ block, context }: RendererProps<'list'>) {
  const items = block.items.map((runs) => <li class="Blocks__item" key={runs[0].start}><Runs runs={runs} context={context} /></li>);
  return block.style === 'ordered'
    ? <ol class="Blocks__list Blocks__list--ordered" {...blockAttributes(block)}>{items}</ol>
    : <ul class="Blocks__list Blocks__list--unordered" {...blockAttributes(block)}>{items}</ul>;
}

/** Code and terminal output: preformatted in the code face, wrapping inside the pane (DEC-06, DEC-41). */
function CodeBlock({ block, context }: RendererProps<'code'>) {
  return <pre class={`Code Code--${block.variant}`} data-lang={block.lang} {...blockAttributes(block)}>
    <code class="Code__text" {...runBody(block.text, context)} />
  </pre>;
}

/**
 * A log: one row per line, the row number in a gutter on the left. The number is drawn by CSS from `data-n`, so it
 * is never selected, copied or counted, and it sits on the first visual line however the text wraps (DEC-41).
 */
function LogBlock({ block, context }: RendererProps<'log'>) {
  const captionId = block.caption ? elementId(context, block, 'caption') : undefined;
  const gutter = { '--blocks-digits': String(block.digits) } satisfies CSSProperties;
  return <figure class="Log" {...blockAttributes(block)}>
    <Caption runs={block.caption} id={captionId} context={context} />
    <div class="Log__rows" role="list" style={gutter} aria-labelledby={captionId} aria-label={captionId ? undefined : text.blockLog}>
      {block.rows.map((row) => <div class="Log__row" role="listitem" key={row.text.start}>
        <span class="Log__n" data-n={row.n} />
        <code class="Log__text" {...runBody(row.text, context)} />
      </div>)}
    </div>
  </figure>;
}

/**
 * A table with a styled header row. A wide table scrolls sideways inside its own focusable box, never the page; row
 * numbers stay pinned at the left edge while it does (DEC-41). Cells are interface text.
 */
function TableBlock({ block, context }: RendererProps<'table'>) {
  const captionId = block.caption ? elementId(context, block, 'caption') : undefined;
  const gutter = { '--blocks-digits': String(block.digits) } satisfies CSSProperties;
  return <figure class="Table" {...blockAttributes(block)}>
    <Caption runs={block.caption} id={captionId} context={context} />
    <div class="Table__scroll" role="region" tabIndex={0} aria-labelledby={captionId} aria-label={captionId ? undefined : text.blockTable}>
      <table class={`Table__table${block.numbered ? ' Table__table--numbered' : ''}`} style={gutter} aria-labelledby={captionId}>
        <thead><tr>
          {block.numbered ? <th class="Table__n" scope={COLUMN_HEADER} aria-label={text.blockRowNumber} /> : null}
          {block.columns.map((runs) => <th class="Table__head" scope={COLUMN_HEADER} key={runs[0].start}><Runs runs={runs} context={context} /></th>)}
        </tr></thead>
        <tbody>{block.rows.map((row) => <tr key={row.cells[0][0].start}>
          {row.n === null ? null : <th class="Table__n" scope={ROW_HEADER} data-n={row.n} />}
          {row.cells.map((runs) => <td class="Table__cell" key={runs[0].start}><Runs runs={runs} context={context} /></td>)}
        </tr>)}</tbody>
      </table>
    </div>
  </figure>;
}

/** Our own SVG drawing, scaled down to the pane, with its alternative text. */
function FigureBlock({ block, context }: RendererProps<'figure'>) {
  const url = figureUrl(context.exam, block.src);
  return <figure class="Figure" {...blockAttributes(block)}>
    {url
      ? <img class="Figure__image" src={url} alt={block.alt} draggable={false} />
      : <p class="Figure__missing" role="img" aria-label={block.alt}>{t('blockFigureUnavailable', { alt: block.alt })}</p>}
    <Caption runs={block.caption} context={context} />
  </figure>;
}

function FlowBody({ blocks, context }: { blocks: PlannedFlow[]; context: Context }) {
  return <>{blocks.map((block) => <BlockView key={block.path} block={block} context={context} />)}</>;
}

/** A message: its header fields (the colon after each name is drawn by CSS), then its body. */
function MessageBlock({ block, context }: RendererProps<'message'>) {
  return <article class="Message" {...blockAttributes(block)}>
    <dl class="Message__headers">{block.headers.map((header) => <div class="Message__header" key={header.name.start}>
      <dt class="Message__name" {...runBody(header.name, context)} />
      <dd class="Message__value" {...runBody(header.value, context)} />
    </div>)}</dl>
    <div class="Message__body"><FlowBody blocks={block.body} context={context} /></div>
  </article>;
}

/** A titled excerpt of a document. */
function ExcerptBlock({ block, context }: RendererProps<'excerpt'>) {
  const titleId = elementId(context, block, 'title');
  return <section class="Excerpt" aria-labelledby={titleId} {...blockAttributes(block)}>
    <p class="Excerpt__title" id={titleId} {...runBody(block.title, context)} />
    <div class="Excerpt__body"><FlowBody blocks={block.body} context={context} /></div>
  </section>;
}

/** The renderer of each kind. Its keys are exactly the schema's kinds: a new kind does not type-check until it has one. */
export const RENDERERS: { [K in BlockKind]: (props: RendererProps<K>) => JSX.Element } = {
  paragraph: ParagraphBlock,
  list: ListBlock,
  code: CodeBlock,
  log: LogBlock,
  table: TableBlock,
  figure: FigureBlock,
  message: MessageBlock,
  excerpt: ExcerptBlock,
};

function BlockView({ block, context }: { block: PlannedBlock; context: Context }) {
  const Renderer = RENDERERS[block.type] as (props: { block: PlannedBlock; context: Context }) => JSX.Element;
  return <Renderer block={block} context={context} />;
}

export interface BlocksProps {
  blocks: readonly ContentBlock[];
  /** Unique on the page; annotations are scoped to it (DEC-51). */
  scope: string;
  /** The exam the blocks belong to, for figure files. */
  exam: string;
  variant?: BlocksVariant;
  class?: string;
  /**
   * Ranges of the scope's text to paint (#84), in drawing order; offsets as in `planText(planBlocks(blocks))`. A mark
   * may span blocks. One that is empty, reversed or not in whole code units is not drawn.
   */
  marks?: readonly TextMark[];
}

const NO_MARKS: readonly TextMark[] = [];

/**
 * One scope of content. Its text and offsets are those of `planBlocks(blocks)`. Planning is a single pass over the
 * blocks, so it is simply redone on each render; Preact's diff keeps the DOM, and with it any selection, in place.
 */
export function Blocks({ blocks, scope, exam, variant = 'stem', class: extra, marks = NO_MARKS }: BlocksProps) {
  const context: Context = { scope, exam, marks };
  return <div class={`Blocks Blocks--${variant}${extra ? ` ${extra}` : ''}`} {...{ [SCOPE_ATTRIBUTE]: scope }}>
    {planBlocks(blocks).map((block) => <BlockView key={block.path} block={block} context={context} />)}
  </div>;
}

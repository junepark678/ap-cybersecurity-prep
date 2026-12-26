// One renderer for every content block kind (#77): stems, options, stimuli, Section II sources and prompts,
// directions and answer explanations all draw through <Blocks>.
//
// Every string from a package is a child string, which Preact draws as a text node: markup in content stays literal
// text and nothing in it runs. Figures are <img> elements on a checked relative URL, so an SVG cannot run script or
// fetch anything. Runs carry their scope offsets (plan.ts, dom-contract.ts).
import type { CSSProperties, JSX } from 'preact';
import type { BlockKind, ContentBlock } from '../content/types';
import { blockLine, blockText } from '../text/blocks';
import { ANNOTATIONS_ATTRIBUTE, BLOCK_ATTRIBUTE, SCOPE_ATTRIBUTE, type AnnotationLayer } from './dom-contract';
import { paintHighlights, runProps } from './highlights';
import { figureUrl, planBlocks, type HighlightStop, type PlannedBlock, type PlannedByKind, type PlannedFlow, type Run } from './plan';
import './Blocks.css';

/** Where a scope is shown: `stem` sets reading text at the stem pitch (UI-TYPE-09), `directions` at 24 px (UI-DIR-03). */
export type BlocksVariant = 'stem' | 'directions';

interface Context {
  /** The scope id: unique on the page, and the stem of every id the blocks give their elements. */
  scope: string;
  /** The exam whose figures the blocks point at. */
  exam: string;
}
type RendererProps<K extends BlockKind> = { block: PlannedByKind[K]; context: Context };

const blockAttributes = (block: PlannedBlock) => ({ [BLOCK_ATTRIBUTE]: block.path });
const elementId = (context: Context, block: PlannedBlock, part: string) => `${context.scope}--b${block.path}--${part}`;
// Fixed attribute values, held in constants so the text-catalogue lint rule sees that they are not words shown.
const COLUMN_HEADER = 'col';
const ROW_HEADER = 'row';

/** Inline runs: plain text, emphasis and inline code chips, each one element holding one text node. */
function Runs({ runs }: { runs: Run[] }) {
  return <>{runs.map((run) => {
    if (run.kind === 'em') return <em class="Blocks__em" key={run.start} {...runProps(run)} />;
    if (run.kind === 'code') return <code class="Blocks__chip" key={run.start} {...runProps(run)} />;
    return <span class="Blocks__text" key={run.start} {...runProps(run)} />;
  })}</>;
}

const Caption = ({ runs, id }: { runs?: Run[]; id?: string }) =>
  runs ? <figcaption class="Blocks__caption" id={id}><Runs runs={runs} /></figcaption> : null;

function ParagraphBlock({ block }: RendererProps<'paragraph'>) {
  return <p class="Blocks__paragraph" {...blockAttributes(block)}><Runs runs={block.text} /></p>;
}

function ListBlock({ block }: RendererProps<'list'>) {
  const items = block.items.map((runs) => <li class="Blocks__item" key={runs[0].start}><Runs runs={runs} /></li>);
  return block.style === 'ordered'
    ? <ol class="Blocks__list Blocks__list--ordered" {...blockAttributes(block)}>{items}</ol>
    : <ul class="Blocks__list Blocks__list--unordered" {...blockAttributes(block)}>{items}</ul>;
}

/** Code and terminal output keep their line breaks and scroll inside the pane (DEC-06, DEC-41). */
function CodeBlock({ block }: RendererProps<'code'>) {
  return <pre class={`Code Code--${block.variant} Blocks__scroll`} data-lang={block.lang} {...blockAttributes(block)}
    role="region" tabIndex={0} aria-label={blockText.blockCode}>
    <code class="Code__text" {...runProps(block.text)} />
  </pre>;
}

/**
 * A log: one row per line, the row number in a gutter on the left. The number is drawn by CSS from `data-n`, so it
 * is never selected, copied or counted. All rows scroll together below the caption (DEC-41).
 */
function LogBlock({ block, context }: RendererProps<'log'>) {
  const captionId = block.caption ? elementId(context, block, 'caption') : undefined;
  const gutter = { '--blocks-digits': String(block.digits) } satisfies CSSProperties;
  return <figure class="Log" {...blockAttributes(block)}>
    <Caption runs={block.caption} id={captionId} />
    <div class="Log__rows Blocks__scroll" role="list" tabIndex={0} style={gutter} aria-labelledby={captionId} aria-label={captionId ? undefined : blockText.blockLog}>
      {block.rows.map((row) => <div class="Log__row" role="listitem" key={row.text.start}>
        <span class="Log__n" data-n={row.n} />
        <code class="Log__text" {...runProps(row.text)} />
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
  const gutter: CSSProperties | undefined = block.numbered ? { '--blocks-digits': String(block.digits) } : undefined;
  return <figure class="Table" {...blockAttributes(block)}>
    <Caption runs={block.caption} id={captionId} />
    <div class={`Table__scroll Blocks__scroll${block.numbered ? ' Table__scroll--numbered' : ''}`} style={gutter}
      role="region" tabIndex={0} aria-labelledby={captionId} aria-label={captionId ? undefined : blockText.blockTable}>
      <table class="Table__table" aria-labelledby={captionId}>
        <thead><tr>
          {block.numbered ? <th class="Table__n" scope={COLUMN_HEADER} aria-label={blockText.blockRowNumber} /> : null}
          {block.columns.map((runs) => <th class="Table__head" scope={COLUMN_HEADER} key={runs[0].start}><Runs runs={runs} /></th>)}
        </tr></thead>
        <tbody>{block.rows.map((row) => <tr key={row.cells[0][0].start}>
          {row.n === null ? null : <th class="Table__n" scope={ROW_HEADER} data-n={row.n} />}
          {row.cells.map((runs) => <td class="Table__cell" key={runs[0].start}><Runs runs={runs} /></td>)}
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
      : <p class="Figure__missing" role="img" aria-label={block.alt}>{blockLine('blockFigureUnavailable', { alt: block.alt })}</p>}
    <Caption runs={block.caption} />
  </figure>;
}

function FlowBody({ blocks, context }: { blocks: PlannedFlow[]; context: Context }) {
  return <>{blocks.map((block) => <BlockView key={block.path} block={block} context={context} />)}</>;
}

/** A message: its header fields (the colon after each name is drawn by CSS), then its body. */
function MessageBlock({ block, context }: RendererProps<'message'>) {
  return <article class="Message" {...blockAttributes(block)}>
    <dl class="Message__headers">{block.headers.map((header) => <div class="Message__header" key={header.name.start}>
      <dt class="Message__name" {...runProps(header.name)} />
      <dd class="Message__value" {...runProps(header.value)} />
    </div>)}</dl>
    <div class="Message__body"><FlowBody blocks={block.body} context={context} /></div>
  </article>;
}

/** A titled excerpt of a document. */
function ExcerptBlock({ block, context }: RendererProps<'excerpt'>) {
  const titleId = elementId(context, block, 'title');
  return <section class="Excerpt" aria-labelledby={titleId} {...blockAttributes(block)}>
    <p class="Excerpt__title" id={titleId} {...runProps(block.title)} />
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
  /** Unique on the page, even for views sharing an annotation key (DEC-51). */
  scope: string;
  /** The exam the blocks belong to, for figure files. */
  exam: string;
  /** Omit for directions, explanations and other read-only content. */
  annotations?: AnnotationLayer;
  variant?: BlocksVariant;
  class?: string;
}

/**
 * One scope of content. Its text and offsets are those of `planBlocks(blocks)`. Planning is a single pass over the
 * blocks, so it is simply redone on each render; Preact's diff keeps the DOM, and with it any selection, in place.
 */
export function Blocks(props: BlocksProps) {
  return renderBlocks(props);
}

/** A radio's descendants are presentational. Give its caller the controls to draw alongside it instead. */
export function blocksWithSeparateStops(props: BlocksProps) {
  const stops: HighlightStop[] = [];
  return { content: renderBlocks(props, stops), stops };
}

function renderBlocks({ blocks, scope, exam, annotations, variant = 'stem', class: extra }: BlocksProps, stops?: HighlightStop[]) {
  const context: Context = { scope, exam };
  const plan = planBlocks(blocks);
  if (annotations?.records.length) paintHighlights(plan, annotations, stops);
  return <div class={`Blocks Blocks--${variant}${extra ? ` ${extra}` : ''}`} {...{ [SCOPE_ATTRIBUTE]: scope, [ANNOTATIONS_ATTRIBUTE]: annotations?.scope }}>
    {plan.map((block) => <BlockView key={block.path} block={block} context={context} />)}
  </div>;
}

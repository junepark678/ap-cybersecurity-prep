import type { ContentBlock } from '../content/types';
import type { VersionedQuestions } from '../content/generated/versioned-questions';
import { t } from '../text/catalogue';
import { Blocks } from './Blocks';
import './PlanBlocks.css';

/** A v2 item's stem block (ADR 0003 section 4). */
export type PlanBlock = VersionedQuestions['items'][number]['stem'][number];
type MathBlock = Extract<PlanBlock, { type: 'math-inline' | 'math-display' }>;
type DiagramBlock = Extract<PlanBlock, { type: 'diagram' }>;

/**
 * Paragraphs and tables have the same shape as the legacy blocks, so the shared renderer draws them. A table's authored
 * `alt` becomes its caption, which the renderer shows above the table and uses as the table's accessible name.
 */
function legacyShape(block: PlanBlock): ContentBlock | null {
  if (block.type === 'paragraph') return { type: 'paragraph', text: block.text };
  if (block.type === 'table') return { type: 'table', columns: block.columns, rows: block.rows, ...(block.alt ? { caption: block.alt } : {}) };
  return null;
}

/**
 * A math placeholder until math rendering lands (#342): the source is shown as written, in the code face, and
 * assistive technology reads the author's description in its place. Nothing is typeset or evaluated.
 */
function MathPlaceholder({ block }: { block: MathBlock }) {
  const display = block.type === 'math-display';
  const Tag = display ? 'div' : 'span';
  return <Tag class={`PlanMath${display ? ' PlanMath--display' : ''}`} role="math" aria-label={block.alt ?? block.tex}>
    <code class="PlanMath__source" aria-hidden="true">{block.tex}</code>
  </Tag>;
}

/** A flow diagram as its description and its edges in order: the same facts a drawn diagram would show. */
function DiagramPlaceholder({ block }: { block: DiagramBlock }) {
  const labels = new Map(block.data.nodes.map(node => [node.id, node.label]));
  const label = (id: string) => labels.get(id) ?? id;
  return <figure class="PlanDiagram">
    <figcaption class="PlanDiagram__caption">{block.alt}</figcaption>
    <ol class="PlanDiagram__edges">
      {block.data.edges.map(edge => <li key={`${edge.from}-${edge.to}`}>{t('diagramEdge', { from: label(edge.from), to: label(edge.to) })}</li>)}
    </ol>
  </figure>;
}

/**
 * A v2 stem (#341 placeholder): paragraphs and tables through the shared block renderer, math and diagrams as plain
 * stand-ins. Each run of legacy-shaped blocks is one `Blocks` scope, named after the item scope and its first index.
 */
export function PlanBlocks({ blocks, scope, exam }: { blocks: readonly PlanBlock[]; scope: string; exam: string }) {
  const parts: preact.JSX.Element[] = [];
  let run: { start: number; blocks: ContentBlock[] } | null = null;
  const flush = () => {
    if (run) parts.push(<Blocks key={run.start} blocks={run.blocks} scope={[scope, run.start].join('-')} exam={exam} />);
    run = null;
  };
  blocks.forEach((block, index) => {
    const shaped = legacyShape(block);
    if (shaped) {
      run ??= { start: index, blocks: [] };
      run.blocks.push(shaped);
      return;
    }
    flush();
    if (block.type === 'diagram') parts.push(<DiagramPlaceholder key={index} block={block} />);
    else if (block.type === 'math-inline' || block.type === 'math-display') parts.push(<MathPlaceholder key={index} block={block} />);
  });
  flush();
  return <div class="PlanBlocks">{parts}</div>;
}

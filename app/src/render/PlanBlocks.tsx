import type { VersionedQuestions } from '../content/generated/versioned-questions';
import type { BlocksVariant } from './Blocks';
import type { AnnotationLayer } from './dom-contract';
import { VersionedBlocks, type FigureSource } from './VersionedBlocks';
import './PlanBlocks.css';

/** A v2 item's stem block (ADR 0003 section 4). */
export type PlanBlock = VersionedQuestions['items'][number]['stem'][number];

/**
 * A v2 stem, a v2 module's directions or a v2 choice, drawn by the schema-v2 renderer (#342, ADR 0005): paragraphs and
 * tables as text runs, formulas as native MathML (or their linear text where the engine lays no MathML out, never the
 * source), and flow diagrams as ordered steps. The plan lab, the framed plan sitting (#435) and its results all draw
 * plan content through this one component, so a formula reads, scrolls and highlights the same wherever it appears.
 *
 * `figures` is the package a stem's figures come from (ADR 0008): its catalogue directory and figure inventory, passed
 * down from the catalogue entry that opened it. Content without figures needs none.
 */
export function PlanBlocks({ blocks, scope, annotations, variant, class: extra, figures }: {
  blocks: readonly PlanBlock[]; scope: string; annotations?: AnnotationLayer; variant?: BlocksVariant; class?: string;
  figures?: FigureSource;
}) {
  return <div class="PlanBlocks">
    <VersionedBlocks blocks={blocks} scope={scope} annotations={annotations} variant={variant} class={extra} figures={figures} />
  </div>;
}

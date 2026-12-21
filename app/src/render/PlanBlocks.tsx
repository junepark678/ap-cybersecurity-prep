import type { VersionedQuestions } from '../content/generated/versioned-questions';
import type { BlocksVariant } from './Blocks';
import type { AnnotationLayer } from './dom-contract';
import { VersionedBlocks } from './VersionedBlocks';
import './PlanBlocks.css';

/** A v2 item's stem block (ADR 0003 section 4). */
export type PlanBlock = VersionedQuestions['items'][number]['stem'][number];

/**
 * A v2 stem, a v2 module's directions or a v2 choice, drawn by the schema-v2 renderer (#342, ADR 0005): paragraphs and
 * tables as text runs, formulas as native MathML (or their linear text where the engine lays no MathML out, never the
 * source), and flow diagrams as ordered steps. The plan lab, the framed plan sitting (#435) and its results all draw
 * plan content through this one component, so a formula reads, scrolls and highlights the same wherever it appears.
 *
 * `exam` is kept for the callers' symmetry with the legacy `Blocks`: v2 content has no figures to resolve against it.
 */
export function PlanBlocks({ blocks, scope, annotations, variant, class: extra }: {
  blocks: readonly PlanBlock[]; scope: string; exam?: string; annotations?: AnnotationLayer; variant?: BlocksVariant; class?: string;
}) {
  return <div class="PlanBlocks">
    <VersionedBlocks blocks={blocks} scope={scope} annotations={annotations} variant={variant} class={extra} />
  </div>;
}

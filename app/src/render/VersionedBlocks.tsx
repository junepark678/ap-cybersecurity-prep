// One renderer for schema-v2 content (#342): directions, stems, choices, tables, flow diagrams, explanations and rubric
// criteria, with formulas drawn as native MathML in the vendored math face (ADR 0005). Every string from a package is a
// child string or a formula built element by element (render/math.ts), so nothing in content becomes markup. Runs keep
// the offsets of versioned-plan.ts, and a formula is one atomic run, so selection and highlights take it whole.
import type { ComponentChildren, JSX } from 'preact';
import { useEffect, useRef } from 'preact/hooks';
import type { VersionedBlock } from '../content/versioned';
import { fillMath, mathText } from '../text/math';
import type { BlocksVariant } from './Blocks';
import {
  ANNOTATIONS_ATTRIBUTE, ATOM_ATTRIBUTE, BLOCK_ATTRIBUTE, BREAK_ATTRIBUTE, OFFSET_ATTRIBUTE, SAY_ATTRIBUTE, SCOPE_ATTRIBUTE,
  type AnnotationLayer,
} from './dom-contract';
import { markClass, paintRuns, runProps, stopProps } from './highlights';
import { mathElement, mathLayout } from './math';
import type { HighlightStop, Run } from './plan';
import { planVersioned, visitVersionedRuns, type PlannedVBlock } from './versioned-plan';
import './Blocks.css';
import './Math.css';

// Fixed attribute values, held in constants so the text-catalogue lint rule sees that they are not words shown.
const COLUMN_HEADER = 'col';
const MATH_ROLE = 'math';
const REGION = 'region';
const OVERFLOW_ATTRIBUTE = 'data-overflow';

/**
 * A display formula sits in a box that scrolls sideways when the formula is wider than its pane, so nothing is cut off
 * at a narrow width or a high zoom. Only then does the box take focus, so the keyboard can scroll it without adding a
 * stop for every formula that fits, and its `data-overflow` names the edges with more formula beyond them, which the
 * style sheet shades: scroll bars are often hidden until used.
 */
function FormulaScroll({ children }: { children: ComponentChildren }) {
  const box = useRef<HTMLSpanElement>(null);
  useEffect(() => {
    const element = box.current;
    if (!element || typeof ResizeObserver === 'undefined') return;
    const edges = () => {
      const hidden = [element.scrollLeft > 1 ? 'start' : '', element.scrollLeft + element.clientWidth < element.scrollWidth - 1 ? 'end' : '']
        .filter(Boolean).join(' ');
      if (hidden) element.setAttribute(OVERFLOW_ATTRIBUTE, hidden);
      else element.removeAttribute(OVERFLOW_ATTRIBUTE);
    };
    const update = () => {
      edges();
      const wide = element.scrollWidth > element.clientWidth + 1;
      if (wide === element.hasAttribute('tabindex')) return;
      if (wide) {
        element.tabIndex = 0;
        element.setAttribute('role', REGION);
        element.setAttribute('aria-label', mathText.formulaScroll);
      } else {
        element.removeAttribute('tabindex');
        element.removeAttribute('role');
        element.removeAttribute('aria-label');
      }
    };
    const observer = new ResizeObserver(update);
    observer.observe(element);
    if (element.firstElementChild) observer.observe(element.firstElementChild);
    element.addEventListener('scroll', edges, { passive: true });
    update();
    return () => {
      observer.disconnect();
      element.removeEventListener('scroll', edges);
    };
  }, []);
  return <span class="Math__scroll" ref={box}>{children}</span>;
}

/**
 * A formula: an atomic run whose model text is its source. Drawn as MathML where the engine lays MathML out, else as
 * its ASCII form; either way it reads its spoken text. When highlighted, the run element is the mark itself.
 */
function MathRun({ run }: { run: Run }) {
  const atom = run.math!;
  const laid = Boolean(atom.node && mathLayout());
  const drawn = laid
    ? mathElement(atom.node!, { display: atom.display, label: atom.speech })
    : <span class="Math__fallback" role={MATH_ROLE} aria-label={atom.speech}>{atom.linear}</span>;
  const attributes = {
    [OFFSET_ATTRIBUTE]: run.start, [ATOM_ATTRIBUTE]: run.text, [SAY_ATTRIBUTE]: atom.speech,
    [BREAK_ATTRIBUTE]: run.breakBefore ? '' : undefined,
  };
  const kind = `Math Math--${atom.display ? 'display' : 'inline'}${laid ? ' Math--laid' : ''}`;
  const piece = run.pieces?.find(item => item.highlights.length);
  let element: JSX.Element;
  if (!piece) element = <span class={kind} {...attributes}>{drawn}</span>;
  else {
    const mark = <mark class={`${kind} ${markClass(piece.highlights, piece.editing)}`} {...attributes}
      {...(piece.stops.length ? stopProps(piece.stops[0]) : {})} data-apcy-mark={piece.highlights.map(item => item.order).join(' ')}>{drawn}</mark>;
    element = piece.stops.length <= 1 ? mark : <span class="Blocks__starts">{mark}
      {piece.stops.slice(1).map(stop => <span key={stop.order} class="Blocks__extra" {...stopProps(stop)} />)}
    </span>;
  }
  return atom.display ? <FormulaScroll>{element}</FormulaScroll> : element;
}

function Runs({ runs }: { runs: Run[] }) {
  return <>{runs.map(run => run.kind === 'math'
    ? <MathRun key={run.start} run={run} />
    : <span class="Blocks__text" key={run.start} {...runProps(run)} />)}</>;
}

const blockAttributes = (block: PlannedVBlock) => ({ [BLOCK_ATTRIBUTE]: block.path });

/** Steps in authored order. A step that leads only to the next one shows an arrow; any other link is written out. */
function FlowDiagram({ block }: { block: Extract<PlannedVBlock, { type: 'diagram' }> }) {
  const number = new Map(block.nodes.map((node, index) => [node.id, index + 1]));
  return <figure class="Flow" role="group" aria-label={fillMath(mathText.diagram, { alt: block.alt })} {...blockAttributes(block)}>
    <ol class="Flow__steps">{block.nodes.map((node, index) => {
      const targets = block.edges.filter(edge => edge.from === node.id).map(edge => number.get(edge.to)!);
      const chained = targets.length === 1 && targets[0] === index + 2;
      const links = targets.length
        ? fillMath(mathText.flowLeadsTo, { targets: targets.map(n => fillMath(mathText.flowTarget, { n })).join(', ') })
        : mathText.flowEnd;
      return <li class={`Flow__step${chained ? ' Flow__step--chained' : ''}`} key={node.id} data-step={index + 1}>
        <span class="Flow__label" data-n={fillMath(mathText.flowStep, { n: index + 1 })}><Runs runs={node.label} /></span>
        <span class={`Flow__links${chained || !targets.length ? ' Flow__links--hidden' : ''}`}>{links}</span>
      </li>;
    })}</ol>
  </figure>;
}

function BlockView({ block }: { block: PlannedVBlock }) {
  switch (block.type) {
    case 'paragraph': return <p class="Blocks__paragraph" {...blockAttributes(block)}><Runs runs={block.text} /></p>;
    case 'formula': return <div class={`Blocks__formula Blocks__formula--${block.run.math?.display ? 'display' : 'inline'}`} {...blockAttributes(block)}>
      <MathRun run={block.run} />
    </div>;
    case 'table': return <figure class="Table" {...blockAttributes(block)}>
      <div class="Table__scroll Blocks__scroll" role={REGION} tabIndex={0} aria-label={block.alt ?? mathText.table}>
        <table class="Table__table">
          <thead><tr>{block.columns.map((runs, index) => <th class="Table__head" scope={COLUMN_HEADER} key={index}><Runs runs={runs} /></th>)}</tr></thead>
          <tbody>{block.rows.map((row, index) => <tr key={index}>
            {row.map((runs, column) => <td class="Table__cell" key={column}><Runs runs={runs} /></td>)}
          </tr>)}</tbody>
        </table>
      </div>
    </figure>;
    case 'diagram': return <FlowDiagram block={block} />;
  }
}

export interface VersionedBlocksProps {
  blocks: readonly VersionedBlock[];
  /** Unique on the page; the stem of nothing else. */
  scope: string;
  /** Omit for read-only content. */
  annotations?: AnnotationLayer;
  variant?: BlocksVariant;
  class?: string;
}

/** One scope of v2 content. Planning is a single pass, redone on each render; Preact's diff keeps the DOM in place. */
export function VersionedBlocks(props: VersionedBlocksProps) {
  return renderVersioned(props);
}

/** For a choice whose control is drawn beside it: the highlight stops come back separately (as `blocksWithSeparateStops`). */
export function versionedWithSeparateStops(props: VersionedBlocksProps) {
  const stops: HighlightStop[] = [];
  return { content: renderVersioned(props, stops), stops };
}

function renderVersioned({ blocks, scope, annotations, variant = 'stem', class: extra }: VersionedBlocksProps, stops?: HighlightStop[]) {
  const plan = planVersioned(blocks);
  if (annotations?.records.length) {
    const entries: [Run, string][] = [];
    visitVersionedRuns(plan, (run, path) => entries.push([run, path]));
    paintRuns(entries, annotations, stops);
  }
  return <div class={`Blocks Blocks--${variant} Blocks--versioned${extra ? ` ${extra}` : ''}`} {...{ [SCOPE_ATTRIBUTE]: scope, [ANNOTATIONS_ATTRIBUTE]: annotations?.scope }}>
    {plan.map(block => <BlockView key={block.path} block={block} />)}
  </div>;
}

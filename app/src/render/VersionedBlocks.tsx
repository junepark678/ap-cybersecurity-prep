// One renderer for schema-v2 content (#342): directions, stems, choices, tables, flow diagrams, figures, explanations
// and rubric criteria, with formulas drawn as native MathML in the vendored math face (ADR 0005). Every string from a
// package is a child string or a formula built element by element (render/math.ts), so nothing in content becomes
// markup, and a figure is an <img> of an SVG file the compiler checked (ADR 0008), so it can neither run script nor
// fetch anything. Runs keep the offsets of versioned-plan.ts, and a formula is one atomic run, so selection and
// highlights take it whole; a figure has no runs.
import type { ComponentChildren, JSX, RefObject } from 'preact';
import { useLayoutEffect, useRef, useState } from 'preact/hooks';
import type { VersionedBlock } from '../content/versioned';
import { fillMath, mathText } from '../text/math';
import type { BlocksVariant } from './Blocks';
import {
  ANNOTATIONS_ATTRIBUTE, ATOM_ATTRIBUTE, BLOCK_ATTRIBUTE, BREAK_ATTRIBUTE, FIGURE_ATTRIBUTE, OFFSET_ATTRIBUTE, SAY_ATTRIBUTE,
  SCOPE_ATTRIBUTE, type AnnotationLayer,
} from './dom-contract';
import { markClass, paintRuns, runProps, stopProps } from './highlights';
import { mathElement, mathLayout } from './math';
import { TRAINER_FIGURES, trainerFigureUrl, type HighlightStop, type Run } from './plan';
import { planVersioned, TRAILING_PUNCTUATION, visitVersionedRuns, type PlannedVBlock, type PlannedVFigure } from './versioned-plan';
import './Blocks.css';
import './Math.css';

// Fixed attribute values, held in constants so the text-catalogue lint rule sees that they are not words shown.
const COLUMN_HEADER = 'col';
const MATH_ROLE = 'math';
const REGION = 'region';
const OVERFLOW_ATTRIBUTE = 'data-overflow';
const WIDE_ATTRIBUTE = 'data-wide';
const TABINDEX = 'tabindex';
const ARIA_LABEL = 'aria-label';
const ROLE = 'role';

/** Whether an element's content runs past its sides: its box scrolls. */
const scrolls = (element: HTMLElement) => element.scrollWidth > element.clientWidth + 1;

/**
 * A box whose content can be wider than the room it has: a display formula, an inline formula wider than its line, or
 * a diagram label. It scrolls sideways inside its own box, so nothing is cut off or pushes the page wider at a narrow
 * width or a high zoom. Only while it does is the box a focusable region named `label`, so the keyboard can scroll
 * it without a stop for every box that fits, and its `data-overflow` names the edges with more content beyond them,
 * which the style sheet shades: scroll bars are often hidden until used.
 *
 * `wide` measures whether the content is too wide. It runs in a layout effect, before the box is first painted, so
 * the box is already focusable when anything can see it; a resize of the box or of `watched`, or a scroll, measures
 * again. The box outlives what it holds: a highlight redraws its run as a mark, and the next question can put another
 * formula in the same place. So any change inside the box finds `watched` afresh, moves the resize observer to the
 * elements now there, and measures again, before the change is painted.
 */
function useScrollRegion(box: RefObject<HTMLElement | null>, label: string, wide: (element: HTMLElement) => boolean = scrolls,
  watched: (element: HTMLElement) => (Element | null)[] = () => []) {
  useLayoutEffect(() => {
    const element = box.current;
    if (!element) return;
    const edges = () => {
      const hidden = [element.scrollLeft > 1 ? 'start' : '', element.scrollLeft + element.clientWidth < element.scrollWidth - 1 ? 'end' : '']
        .filter(Boolean).join(' ');
      if (hidden) element.setAttribute(OVERFLOW_ATTRIBUTE, hidden);
      else element.removeAttribute(OVERFLOW_ATTRIBUTE);
    };
    const update = () => {
      const now = wide(element);
      if (now !== element.hasAttribute(WIDE_ATTRIBUTE)) {
        if (now) {
          element.setAttribute(WIDE_ATTRIBUTE, '');
          element.tabIndex = 0;
          element.setAttribute(ROLE, REGION);
          element.setAttribute(ARIA_LABEL, label);
        } else {
          for (const name of [WIDE_ATTRIBUTE, TABINDEX, ROLE, ARIA_LABEL]) element.removeAttribute(name);
        }
      }
      edges();
    };
    const resizes = typeof ResizeObserver === 'undefined' ? null : new ResizeObserver(update);
    let targets: Element[] = [];
    const watch = () => {
      const now = [element, ...watched(element)].filter((target): target is Element => target !== null);
      if (now.length !== targets.length || now.some((target, index) => target !== targets[index])) {
        resizes?.disconnect();
        for (const target of now) resizes?.observe(target);
        targets = now;
      }
      update();
    };
    watch();
    const changes = typeof MutationObserver === 'undefined' ? null : new MutationObserver(watch);
    changes?.observe(element, { childList: true, characterData: true, subtree: true });
    element.addEventListener('scroll', edges, { passive: true });
    return () => {
      resizes?.disconnect();
      changes?.disconnect();
      element.removeEventListener('scroll', edges);
    };
  }, [label]);
}

/** A display formula, centred in its own box, which scrolls when the formula is wider than its pane. */
function FormulaScroll({ children }: { children: ComponentChildren }) {
  const box = useRef<HTMLSpanElement>(null);
  // The run inside is an inline block as wide as its formula: a change in the formula's width is a resize of it.
  useScrollRegion(box, mathText.formulaScroll, scrolls, element => [element.firstElementChild]);
  return <span class="Math__scroll" ref={box}>{children}</span>;
}

/** The box whose width an inline box's line has: its nearest ancestor that is not itself inline. */
function lineBox(element: HTMLElement): HTMLElement | null {
  let box = element.parentElement;
  while (box && /^(inline|contents)/.test(getComputedStyle(box).display)) box = box.parentElement;
  return box;
}

/**
 * Whether an inline formula is wider than a whole line of the box it sits in. The comparison is with the line's room,
 * not with the wrapper's own box, so it reads the same whether the wrapper is inline or already scrolling. A formula in
 * a table cell never scrolls on its own: the cell grows to fit it, and the table scrolls (`Table__scroll`).
 */
function widerThanLine(wrapper: HTMLElement): boolean {
  const drawn = wrapper.querySelector('math') ?? wrapper.firstElementChild;
  const line = lineBox(wrapper);
  if (!drawn || !line) return false;
  const style = getComputedStyle(line);
  if (style.display === 'table-cell') return false;
  // Punctuation kept on the formula's line (#435) takes its own room from the line.
  const attached = wrapper.parentElement?.classList.contains('Math__attach') ? wrapper.nextElementSibling?.getBoundingClientRect().width ?? 0 : 0;
  const room = line.clientWidth - parseFloat(style.paddingLeft) - parseFloat(style.paddingRight) - attached;
  return drawn.getBoundingClientRect().width > room + 1;
}

/**
 * An inline formula: an inline box on the text's line while it fits. One wider than a whole line becomes a box of the
 * line's width that scrolls the formula sideways, as a display formula's does (ADR 0005 section 6), rather than run
 * past its column and widen the page.
 */
function InlineFormula({ children }: { children: ComponentChildren }) {
  const box = useRef<HTMLSpanElement>(null);
  useScrollRegion(box, mathText.formulaScroll, widerThanLine, element => [lineBox(element), element.querySelector('math')]);
  return <span class="Math__inline" ref={box}>{children}</span>;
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
  return atom.display ? <FormulaScroll>{element}</FormulaScroll> : <InlineFormula>{element}</InlineFormula>;
}

/** Punctuation planned as its own run straight after an inline formula (versioned-plan.ts). */
const attaches = (run: Run, next: Run | undefined): next is Run =>
  run.kind === 'math' && !run.math?.display && next?.kind === 'text' && TRAILING_PUNCTUATION.exec(next.text)?.[0] === next.text;

/**
 * Prose and formula runs. Closing punctuation right after an inline formula goes with it in one box that does not
 * break (#435), so a sentence's full stop never starts a line of its own; a formula too wide for the line scrolls in
 * its own box and leaves the punctuation room beside it.
 */
function Runs({ runs }: { runs: Run[] }) {
  const drawn: JSX.Element[] = [];
  for (let index = 0; index < runs.length; index++) {
    const run = runs[index];
    const next = runs[index + 1];
    if (attaches(run, next)) {
      drawn.push(<span class="Math__attach" key={run.start}>
        <MathRun run={run} /><span class="Blocks__text" {...runProps(next)} />
      </span>);
      index++;
    } else drawn.push(run.kind === 'math' ? <MathRun key={run.start} run={run} /> : <span class="Blocks__text" key={run.start} {...runProps(run)} />);
  }
  return <>{drawn}</>;
}

const blockAttributes = (block: PlannedVBlock) => ({ [BLOCK_ATTRIBUTE]: block.path });

/**
 * A step's label: its text wraps, and a formula wider than the label scrolls inside it. Should the label's content
 * still be wider than the label, the label scrolls and takes focus like a formula box.
 */
function FlowLabel({ n, runs }: { n: number; runs: Run[] }) {
  const box = useRef<HTMLSpanElement>(null);
  useScrollRegion(box, fillMath(mathText.flowStepScroll, { n }));
  return <span class="Flow__label" ref={box} data-n={fillMath(mathText.flowStep, { n })}><Runs runs={runs} /></span>;
}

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
        <FlowLabel n={index + 1} runs={node.label} />
        <span class={`Flow__links${chained || !targets.length ? ' Flow__links--hidden' : ''}`}>{links}</span>
      </li>;
    })}</ol>
  </figure>;
}

/**
 * Where a v2 scope's figures are (ADR 0008 section 4): the validated catalogue directory of the package, and its
 * inventory of figure files by digest as the manifest lists it. The directory is always the catalogue's, never made
 * from a form id.
 */
export interface FigureSource { directory: string; inventory: Readonly<Record<string, string>> }

const SEGMENT = '[a-z0-9]+(?:-[a-z0-9]+)*';
const FIGURE_DIRECTORY = new RegExp(`^exams(?:/${SEGMENT})+$`);
const FIGURE_SRC = /^figures\/[a-z0-9][a-z0-9._-]*\.svg$/;

/**
 * The page-relative URL of a figure: the package's directory and the figure's path in it. Null where the directory or
 * the path is not one the catalogue and the schema allow, or the package's inventory does not list the file by the
 * digest the block names; the figure is then shown as its fallback box.
 */
export function versionedFigureUrl(source: FigureSource | undefined, figure: { src: string; sha256: string }): string | null {
  // The Trainer's build checks each figure file against its digest, and the pack's hash covers the digest.
  if (source?.directory === TRAINER_FIGURES) return trainerFigureUrl(figure.src);
  if (!source || !FIGURE_DIRECTORY.test(source.directory) || !FIGURE_SRC.test(figure.src)) return null;
  const listed = Object.prototype.hasOwnProperty.call(source.inventory, figure.src) && source.inventory[figure.src] === figure.sha256;
  return listed ? `${source.directory}/${figure.src}` : null;
}

/**
 * A figure (ADR 0008 section 4): the image at its own size, never wider than the column, in a box that scrolls sideways
 * when the column is narrower than 15rem; its caption under it; and its long description in a disclosure after it,
 * closed until opened. An image that cannot be shown leaves a box with its alt text in its place, and the description
 * still opens. None of it is text of the scope: no runs, and a selection that starts or ends in it is refused
 * (`FIGURE_ATTRIBUTE`, ADR 0007).
 */
function FigureView({ block, figures }: { block: PlannedVFigure; figures?: FigureSource }) {
  const url = versionedFigureUrl(figures, block);
  const [broken, setBroken] = useState<string | null>(null);
  const box = useRef<HTMLDivElement>(null);
  // The image is sized once it has loaded: a resize of it measures again.
  useScrollRegion(box, mathText.figureScroll, scrolls, element => [element.firstElementChild]);
  const missing = fillMath(mathText.figureMissing, { alt: block.alt });
  return <div class="PlanFigure" {...blockAttributes(block)} {...{ [FIGURE_ATTRIBUTE]: '' }}>
    <figure class="PlanFigure__figure">
      <div class="PlanFigure__scroll" ref={box}>
        {url !== null && broken !== url
          ? <img class="PlanFigure__image" src={url} alt={block.alt} draggable={false} onError={() => setBroken(url)} />
          : <div class="PlanFigure__missing" role="img" aria-label={missing}>{missing}</div>}
      </div>
      {block.caption === undefined ? null : <figcaption class="PlanFigure__caption">{block.caption}</figcaption>}
    </figure>
    <details class="PlanFigure__description">
      {/* WebKit leaves a summary out of the tab order unless it is given a place in it. */}
      <summary class="PlanFigure__summary" tabIndex={0}>{mathText.figureDescription}</summary>
      <div class="PlanFigure__text">{block.description.map((line, index) => <p class="PlanFigure__paragraph" key={index}>{line}</p>)}</div>
    </details>
  </div>;
}

function BlockView({ block, figures }: { block: PlannedVBlock; figures?: FigureSource }) {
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
    case 'figure': return <FigureView block={block} figures={figures} />;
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
  /** The package the scope's figures come from. Without it a figure shows its fallback box. */
  figures?: FigureSource;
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

function renderVersioned({ blocks, scope, annotations, variant = 'stem', class: extra, figures }: VersionedBlocksProps, stops?: HighlightStop[]) {
  const plan = planVersioned(blocks);
  if (annotations?.records.length) {
    const entries: [Run, string][] = [];
    visitVersionedRuns(plan, (run, path) => entries.push([run, path]));
    paintRuns(entries, annotations, stops);
  }
  return <div class={`Blocks Blocks--${variant} Blocks--versioned${extra ? ` ${extra}` : ''}`} {...{ [SCOPE_ATTRIBUTE]: scope, [ANNOTATIONS_ATTRIBUTE]: annotations?.scope }}>
    {/* A figure is keyed by its scope and file too: the next prompt's figure is a new one, with its description closed. */}
    {plan.map(block => <BlockView key={block.type === 'figure' ? `${block.path} ${scope} ${block.src}` : block.path} block={block} figures={figures} />)}
  </div>;
}

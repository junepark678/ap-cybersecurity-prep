import { h, type ComponentChildren, type Ref, type VNode } from 'preact';
import { useLayoutEffect, useRef, useState } from 'preact/hooks';
import { referenceFigures, type FigureNode, type ReferenceFigureName } from '../../assets/generated/reference-figures';
import { IconButton } from '../../components';
import { parseTex, splitMath } from '../../content/math';
import { linear, mathElement, mathLayout, speak } from '../../render/math';
import '../../render/Math.css';
import { TOKENS } from '../../styles/tokens';
import { referenceText, type ReferenceTextKey } from '../../text/reference';
import './ReferencePanel.css';

/** One entry of the sheet: a figure of our own, its name, and lines of words and formulas (`\(...\)`). */
export interface ReferenceEntry {
  readonly id: string;
  readonly figure: ReferenceFigureName;
  readonly name: ReferenceTextKey;
  /** What the figure shows, said in full: the figure's accessible name. */
  readonly description: ReferenceTextKey;
  readonly lines: readonly ReferenceTextKey[];
}

export interface ReferenceGroup {
  readonly id: string;
  readonly heading: ReferenceTextKey;
  readonly entries: readonly ReferenceEntry[];
}

/**
 * What the sheet lists (#377), from the certified spec's list of reference content (specs/sat/blueprint.md, "Math
 * reference content"): the area of a rectangle, a triangle and a circle and a circle's circumference; the Pythagorean
 * theorem and the side ratios of the two special right triangles; the volume of a rectangular prism, a cylinder, a
 * sphere, a cone and a pyramid; and the angle of a full turn in degrees and radians and the angle sum of a triangle.
 * The grouping, order, words and figures are our own.
 */
export const REFERENCE_SHEET: readonly ReferenceGroup[] = [
  { id: 'area', heading: 'areaHeading', entries: [
    { id: 'rectangle', figure: 'rectangle', name: 'rectangle', description: 'rectangleFigure', lines: ['rectangleArea'] },
    { id: 'triangle', figure: 'triangle', name: 'triangle', description: 'triangleFigure', lines: ['triangleArea'] },
    { id: 'circle', figure: 'circle', name: 'circle', description: 'circleFigure', lines: ['circleArea', 'circleCircumference'] },
  ] },
  { id: 'right', heading: 'rightHeading', entries: [
    { id: 'pythagorean', figure: 'right-triangle', name: 'pythagorean', description: 'pythagoreanFigure', lines: ['pythagoreanRule', 'pythagoreanNote'] },
    { id: 'thirty-sixty', figure: 'triangle-30-60-90', name: 'thirtySixty', description: 'thirtySixtyFigure', lines: ['thirtySixtyRule', 'thirtySixtyNote'] },
    { id: 'forty-five', figure: 'triangle-45-45-90', name: 'fortyFive', description: 'fortyFiveFigure', lines: ['fortyFiveRule', 'fortyFiveNote'] },
  ] },
  { id: 'volume', heading: 'volumeHeading', entries: [
    { id: 'prism', figure: 'rectangular-prism', name: 'prism', description: 'prismFigure', lines: ['prismVolume'] },
    { id: 'cylinder', figure: 'cylinder', name: 'cylinder', description: 'cylinderFigure', lines: ['cylinderVolume'] },
    { id: 'sphere', figure: 'sphere', name: 'sphere', description: 'sphereFigure', lines: ['sphereVolume'] },
    { id: 'cone', figure: 'cone', name: 'cone', description: 'coneFigure', lines: ['coneVolume'] },
    { id: 'pyramid', figure: 'pyramid', name: 'pyramid', description: 'pyramidFigure', lines: ['pyramidVolume'] },
  ] },
  { id: 'angles', heading: 'anglesHeading', entries: [
    { id: 'full-turn', figure: 'full-turn', name: 'fullTurn', description: 'fullTurnFigure', lines: ['fullTurnRule'] },
    { id: 'triangle-angles', figure: 'triangle-angles', name: 'triangleAngles', description: 'triangleAnglesFigure', lines: ['triangleAnglesRule', 'triangleAnglesNote'] },
  ] },
];

/** The role of a formula drawn as ASCII where the engine lays out no MathML, as the question view gives it. */
const MATH_ROLE = 'math';

const draw = (node: FigureNode | string, key: number): VNode | string =>
  typeof node === 'string' ? node : h(node[0], { ...node[1], key }, node[2].map(draw));

/**
 * One of the sheet's figures (src/assets/own/reference), drawn inline from the generated module: no <img>, no data: URI
 * and no HTML string. The drawing is hidden from assistive technology; its box carries the description as an image.
 */
function ReferenceFigure({ figure, description }: { figure: ReferenceFigureName; description: string }) {
  const data = referenceFigures[figure];
  return <div class="RefSheet__figure" role="img" aria-label={description}>
    {h('svg', { class: 'RefFigure', viewBox: data.viewBox, width: data.width, height: data.height, 'aria-hidden': 'true', focusable: 'false', 'data-figure': figure },
      data.nodes.map(draw))}
  </div>;
}

/** A line of the sheet: its words, and each formula as MathML read by its spoken text (or as ASCII where none is laid out). */
function SheetLine({ source }: { source: string }) {
  const split = splitMath(source);
  // The sheet's lines are fixed and checked by its tests; a line that would not split is shown as written.
  if (!split.ok) return <>{source}</>;
  return <>{split.segments.map((segment, index) => {
    if (segment.kind === 'text') return segment.text;
    const parsed = parseTex(segment.tex);
    if (!parsed.ok) return <span key={index} class="Math__fallback">{segment.tex}</span>;
    const label = speak(parsed.node);
    return <span key={index} class="Math Math--inline RefSheet__formula">
      {mathLayout() ? mathElement(parsed.node, { display: false, label })
        : <span class="Math__fallback" role={MATH_ROLE} aria-label={label}>{linear(parsed.node)}</span>}
    </span>;
  })}</>;
}

/** The sheet itself: a lead, then each group under its heading, each entry a figure beside its name and lines. */
export function ReferenceSheet() {
  return <div class="RefSheet">
    <p class="RefSheet__lead">{referenceText.lead}</p>
    {REFERENCE_SHEET.map(group => <section key={group.id} class="RefSheet__group" aria-labelledby={`reference-${group.id}`}>
      <h3 class="RefSheet__heading" id={`reference-${group.id}`}>{referenceText[group.heading]}</h3>
      <ul class="RefSheet__entries">
        {group.entries.map(entry => <li key={entry.id} class="RefSheet__entry" data-entry={entry.id}>
          <ReferenceFigure figure={entry.figure} description={referenceText[entry.description]} />
          <div class="RefSheet__text">
            <h4 class="RefSheet__name">{referenceText[entry.name]}</h4>
            {entry.lines.map(line => <p key={line} class="RefSheet__line"><SheetLine source={referenceText[line]} /></p>)}
          </div>
        </li>)}
      </ul>
    </section>)}
  </div>;
}

export interface ReferencePanelProps {
  onClose: () => void;
}

/**
 * The reference sheet's panel in the exam frame (#377): a non-modal dialog with a title bar and the sheet, laid in its
 * own layer over the content band and docked at the band's left, which narrows by its width, so the question stays
 * whole between the sheet and a calculator docked at the right. It opens with focus on the sheet itself, which
 * scrolls, so the arrow keys and a screen reader start reading it at once; Escape anywhere in it, and Close, close it.
 */
export function ReferencePanel({ onClose }: ReferencePanelProps) {
  const titleId = 'reference-panel-title';
  const body = useRef<HTMLDivElement>(null);
  useLayoutEffect(() => { body.current?.focus(); }, []);
  return <div class="RefPanel" role="dialog" aria-modal="false" aria-labelledby={titleId}
    onKeyDown={event => {
      if (event.key !== 'Escape' || event.defaultPrevented) return;
      event.preventDefault();
      event.stopPropagation();
      onClose();
    }}>
    <div class="RefPanel__bar">
      <h2 class="RefPanel__title" id={titleId}>{referenceText.title}</h2>
      <span class="RefPanel__actions"><IconButton icon="close" label={referenceText.close} onClick={onClose} /></span>
    </div>
    <div class="RefPanel__body" ref={body} tabIndex={0} role="region" aria-label={referenceText.contents}>
      <ReferenceSheet />
    </div>
  </div>;
}

export interface ReferenceTool {
  /** The active part's policy allows the sheet, and nothing blocks it. */
  readonly available: boolean;
  readonly open: boolean;
  /**
   * The sheet is open in a window too narrow for the calculator to dock beside it as well (`BOTH_DOCK`): the host
   * floats the calculator instead (`CalculatorToolOptions.crowded`), so the frame keeps its floor and every control.
   */
  readonly crowds: boolean;
  readonly toggle: () => void;
  readonly close: () => void;
  readonly buttonRef: Ref<HTMLButtonElement>;
  /** The panel to lay in the frame while open; null otherwise. */
  readonly panel: ComponentChildren;
}

export interface ReferenceToolOptions {
  /** The active part's `tools.reference` (ADR 0003 section 5). */
  readonly allowed: boolean;
  /** Where the sheet's open state belongs: the open part of an attempt (`<attempt>/<part>`); null when none is open. */
  readonly scope: string | null;
}

const tokenPx = (name: string) => parseFloat(TOKENS.find(token => token.name === name)!.value);

/**
 * Where both panels dock beside the question: a window at least the frame's 960 px floor plus the sheet's width wide
 * (1280 px), so the question keeps at least the band the calculator alone leaves it at the floor.
 */
export const BOTH_DOCK = `(min-width: ${tokenPx('--viewport-min-width') + tokenPx('--reference-panel-width')}px)`;

/** Whether `query` matches, kept current as the window changes. False where there is no `matchMedia` (jsdom). */
function useMedia(query: string): boolean {
  const read = () => typeof matchMedia === 'function' && matchMedia(query).matches;
  const [matches, setMatches] = useState(read);
  useLayoutEffect(() => {
    if (typeof matchMedia !== 'function') return undefined;
    const list = matchMedia(query);
    const change = () => setMatches(list.matches);
    change();
    list.addEventListener('change', change);
    return () => list.removeEventListener('change', change);
  }, [query]);
  return matches;
}

/**
 * The Reference tool of the exam frame (#377), shaped like the calculator's (#350): whether it is offered, whether its
 * panel is open, and the panel. Being open is this window's view of one part: it stays open from prompt to prompt,
 * and a new part, a part whose policy has no sheet, or a screen without a working part (a break, a pause, leaving, the
 * end of the part) closes it, so it is closed again when that part is reopened. Nothing about it is saved with the
 * attempt. Closing returns focus to the Reference button.
 */
export function useReferenceTool({ allowed, scope }: ReferenceToolOptions): ReferenceTool {
  const available = allowed && scope !== null;
  const [openIn, setOpenIn] = useState<string | null>(null);
  const buttonRef = useRef<HTMLButtonElement>(null);
  // Leaving the part, or losing the sheet, forgets it was open: coming back finds it closed.
  useLayoutEffect(() => { setOpenIn(current => available && current === scope ? current : null); }, [available, scope]);
  const open = available && openIn === scope;
  const roomy = useMedia(BOTH_DOCK);
  const close = () => {
    setOpenIn(null);
    buttonRef.current?.focus();
  };
  return {
    available, open, close, buttonRef, crowds: open && !roomy,
    toggle: () => { if (available) setOpenIn(current => current === scope ? null : scope); },
    panel: open ? <ReferencePanel key={scope} onClose={close} /> : null,
  };
}

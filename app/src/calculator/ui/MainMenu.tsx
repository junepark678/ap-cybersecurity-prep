import { useState } from 'preact/hooks';
import { homeView, type Viewport } from '../graph';
import { formatNumber } from '../plot/numbers';
import { viewportProblem } from '../plot/viewport';
import { wt } from '../../text/calculator-workspace';
import type { Angle } from '../types';
import { Cell, type Typing } from './Cell';
import { cellNumber } from './reading';
import { PART } from './parts';

export interface MainMenuProps {
  readonly angle: Angle;
  readonly onAngle: (angle: Angle) => void;
  /** The view of the graph, or null where nothing is drawn: its edges are then not shown. */
  readonly view: { readonly now: Viewport | null; readonly size: { readonly width: number; readonly height: number } } | null;
  readonly onView: (view: Viewport) => void;
  /** Whether the keypad is open, or null where it is always there (a phone). */
  readonly keypad: boolean | null;
  readonly onKeypad: (open: boolean) => void;
  readonly canClear: boolean;
  readonly onClear: () => void;
  readonly systemKeyboard: boolean;
  readonly onTyping: (typing: Typing) => void;
}

const EDGES = ['xMin', 'xMax', 'yMin', 'yMax'] as const;
type Edge = typeof EDGES[number];
const EDGE_WORD = { xMin: 'xFrom', xMax: 'xTo', yMin: 'yFrom', yMax: 'yTo' } as const;

/** An edge as it is typed back: six digits, plain text. */
const edgeText = (value: number): string => formatNumber(value, 6);

/**
 * The one small menu (#717): degrees or radians, the edges of the view, the keypad on a desktop, and Clear. Nothing in
 * it is explained; an edge that cannot be used is marked and changes nothing.
 */
export function MainMenu({ angle, onAngle, view, onView, keypad, onKeypad, canClear, onClear, systemKeyboard, onTyping }: MainMenuProps) {
  const shown = view ? view.now ?? homeView(view.size) : null;
  const [typed, setTyped] = useState<Record<Edge, string> | null>(null);
  const texts = typed ?? (shown ? { xMin: edgeText(shown.xMin), xMax: edgeText(shown.xMax), yMin: edgeText(shown.yMin), yMax: edgeText(shown.yMax) } : null);
  const numbers = texts ? EDGES.map(edge => cellNumber(texts[edge])) : [];
  const usable = numbers.every(value => value !== null) && !viewportProblem({ xMin: numbers[0]!, xMax: numbers[1]!, yMin: numbers[2]!, yMax: numbers[3]! });
  const type = (edge: Edge, text: string) => {
    const next = { ...texts!, [edge]: text };
    setTyped(next);
    const values = EDGES.map(name => cellNumber(next[name]));
    if (values.some(value => value === null)) return;
    const wanted = { xMin: values[0]!, xMax: values[1]!, yMin: values[2]!, yMax: values[3]! };
    if (!viewportProblem(wanted)) onView(wanted);
  };
  const cell = (edge: Edge) => <Cell class="WkMenu__edge" value={texts![edge]} label={wt(EDGE_WORD[edge])} systemKeyboard={systemKeyboard}
    onTyping={onTyping} maxLength={14} invalid={typed !== null && !usable} onValue={text => type(edge, text)} />;
  return <div class="WkMenu">
    <div class="WkSwitch" role="radiogroup" aria-label={wt('angle')}>
      {(['radians', 'degrees'] as const).map(unit => <button key={unit} type="button" role="radio" class="WkSwitch__part" data-angle={unit}
        aria-checked={angle === unit} onClick={() => onAngle(unit)}>{wt(unit)}</button>)}
    </div>
    {texts ? <div class="WkMenu__view" role="group" aria-label={wt('viewEdges')}>
      <span class="WkMenu__axis" aria-hidden="true">{wt('xAxis')}</span>{cell('xMin')}<span class="WkMenu__to" aria-hidden="true">{wt('to')}</span>{cell('xMax')}
      <span class="WkMenu__axis" aria-hidden="true">{wt('yAxis')}</span>{cell('yMin')}<span class="WkMenu__to" aria-hidden="true">{wt('to')}</span>{cell('yMax')}
    </div> : null}
    {keypad === null ? null : <button type="button" class="WkMenu__line" role="switch" aria-checked={keypad} data-part={PART.keypad} onClick={() => onKeypad(!keypad)}>
      <span>{wt('keypad')}</span><span class="WkToggle" aria-hidden="true" />
    </button>}
    <button type="button" class="WkMenu__line WkMenu__line--clear" data-part={PART.clear} aria-disabled={canClear ? undefined : 'true'}
      onClick={() => { if (canClear) onClear(); }}>{wt('clear')}</button>
  </div>;
}

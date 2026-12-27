// The calculator on the phone (#718): a thing put on the desk, over the scratch paper or over the question. It is the
// calculator of the desktop in another box: the same engine, the same field for a line, the same number at a line's
// end and the same graph, mounted here and not written again. It has its own color and its own keys, in the places
// of the paper's keys where they mean the same. It has one to three rows; what is typed stays for the next question,
// on this device. Nothing goes from it to the paper by itself.
import type { VNode } from 'preact';
import { useEffect, useLayoutEffect, useReducer, useRef, useState } from 'preact/hooks';
import { Icon } from '../../../components';
import { MathField, type MathFieldHandle } from '../../../calculator/field';
import { GraphSurface } from '../../../calculator/graph';
import { viewportProblem, type Viewport } from '../../../calculator/plot/viewport';
import '../../../calculator/ui/Calculator.css';
import { LineValue, useLines } from '../../../calculator/ui/line';
import { numberText } from '../../../calculator/ui/numbers';
import type { CalculatorStore } from '../../../calculator/ui/store';
import { wt } from '../../../text/calculator-workspace';
import { paperText } from '../../../text/trainer-paper';
import { practiceStore } from '../../practice-store';
import { Keys, type Flick, type Key } from '../Keys';

const LOOK = 'phone';
/** As many rows as a phone has room for. With the third full, the first one goes when a new one is begun. */
export const ROWS = 3;

/** What a key gives the field of the row that is written in, or the answer of the row above. */
type Press = { press: readonly string[] } | { ans: true };
const press = (...keys: string[]): Press => ({ press: keys });
const sign = (face: string, name: string, act: Press): Flick<Press> => ({ face, name, act });
const digit = (n: string): Key<Press> => ({ id: n, face: n, name: n, act: press(n), tone: 'digit' });
const letter = (name: string) => wt('keyLetter', { letter: name });

const KEYS: readonly Key<Press>[] = [
  { id: 'x', face: 'x', name: letter('x'), act: press('x'), up: sign('x²', wt('keySquare'), press('x', '^2')), right: sign('y', letter('y'), press('y')) },
  digit('7'), digit('8'), digit('9'),
  { id: 'bracket', face: '(', name: wt('keyOpen'), act: press('('), right: sign(')', wt('keyClose'), press(')')) },
  { id: 'back', face: { icon: 'backspace' }, name: wt('keyBackspace'), act: press('Backspace'), repeat: true, tone: 'act' },

  { id: 'sin', face: 'sin', name: wt('keySin'), act: press('sin'), up: sign('cos', wt('keyCos'), press('cos')), down: sign('tan', wt('keyTan'), press('tan')), small: true },
  digit('4'), digit('5'), digit('6'),
  { id: 'minus', face: '−', name: wt('keyMinus'), act: press('-'), up: sign('·', wt('keyTimes'), press('*')) },
  { id: 'raise', face: '^', name: wt('keyPower'), act: press('^'), right: sign('→', wt('keyRight'), press('ArrowRight')), left: sign('←', wt('keyLeft'), press('ArrowLeft')) },

  { id: 'ln', face: 'ln', name: wt('keyLn'), act: press('ln'), up: sign('log', wt('keyLog'), press('log')), down: sign('eˣ', wt('keyExp'), press('e', '^')), small: true },
  digit('1'), digit('2'), digit('3'),
  { id: 'plus', face: '+', name: wt('keyPlus'), act: press('+') },
  { id: 'ans', face: paperText.ans, name: paperText.lastAnswer, act: { ans: true }, tone: 'act', small: true },

  { id: 'pi', face: 'π', name: wt('keyPi'), act: press('pi'), up: sign('e', wt('keyE'), press('e')) },
  digit('0'),
  { id: 'point', face: '.', name: wt('keyPoint'), act: press('.'), tone: 'digit' },
  { id: 'over', face: '/', name: wt('keyDivide'), act: press('/'), up: sign('√', wt('keySqrt'), press('sqrt')), down: sign('%', wt('keyPercent'), press('%')) },
  { id: 'equals', face: '=', name: wt('keyEquals'), act: press('=') },
  { id: 'enter', face: { icon: 'return' }, name: wt('keyEnter'), act: press('Enter'), tone: 'act' },
];

/** The stored view as the graph takes it: four numbers it can use, or null for home. */
function viewOf(stored: unknown): Viewport | null {
  if (typeof stored !== 'object' || stored === null) return null;
  const { xMin, xMax, yMin, yMax } = stored as Record<string, unknown>;
  if (typeof xMin !== 'number' || typeof xMax !== 'number' || typeof yMin !== 'number' || typeof yMax !== 'number') return null;
  const view = { xMin, xMax, yMin, yMax };
  return viewportProblem(view) ? null : view;
}

export interface PhoneCalculator {
  /** Its rows and its keys: one block, which stands at the bottom of the screen. */
  panel: VNode;
  /** The graph, while a row draws one: it is put over the paper. */
  graph: VNode | null;
  /** Types a number of the question into the row that is written in. */
  type: (text: string) => void;
}

/** The calculator's parts over its store, for the page that puts them in their places. */
export function useCalculator(store: CalculatorStore, { open, onTick }: { /** It is on the desk. */ open: boolean; onTick: () => void }): PhoneCalculator {
  const dark = document.documentElement.classList.contains('Phone--dark'), theme = dark ? 'dark' : 'light';
  const [, redraw] = useReducer((count: number, _: void) => count + 1, 0);
  useEffect(() => store.subscribe(() => redraw()), [store]);
  const { expressions, angle, viewport } = store.state;
  const shown = expressions.slice(-ROWS);
  const { lines, rows, names } = useLines(shown.map(row => row.text), angle);
  const fields = useRef(new Map<string, MathFieldHandle>());
  const [active, setActive] = useState(() => shown[shown.length - 1].id);
  const at = Math.max(0, shown.findIndex(row => row.id === active));
  const here = shown[at].id;
  /** Which numbers are shown as fractions. */
  const [fractions, setFractions] = useState<readonly string[]>([]);
  const [view, setView] = useState<Viewport | null>(() => viewOf(viewport));
  const panel = useRef<HTMLDivElement>(null), list = useRef<HTMLDivElement>(null);
  // The row that is written in is in sight, however tall the rows over it are.
  useLayoutEffect(() => {
    const box = list.current, row = box?.querySelector<HTMLElement>('.PaperCalc__row--here');
    if (!box || !row) return;
    const low = row.offsetTop + row.offsetHeight - box.clientHeight;
    if (box.scrollTop < low) box.scrollTop = low; else if (box.scrollTop > row.offsetTop) box.scrollTop = row.offsetTop;
  });

  // The caret is in the row that is written in, from the first frame and after a row came or went.
  const wanted = useRef<string | null>(null);
  // It is opened to work something out: the caret goes into an empty row at the end, a new one where the last holds
  // something. What was kept stands over it, and a graph that was kept does not come up over the paper by itself.
  useLayoutEffect(() => {
    if (!open) return;
    const last = shown[shown.length - 1];
    if (!last.text.trim()) return go(last.id);
    if (expressions.length >= ROWS) return go(last.id);
    const made = store.insert(last.id);
    go(made ?? last.id);
  }, [open]);
  useLayoutEffect(() => {
    if (wanted.current === null || !open) return;
    fields.current.get(wanted.current)?.focus('end');
    wanted.current = null;
  });
  const go = (id: string) => { wanted.current = id; setActive(id); };
  const field = (): MathFieldHandle | undefined => {
    const handle = fields.current.get(here);
    if (handle && !panel.current?.contains(document.activeElement)) handle.focus();
    return handle;
  };

  function enter(id: string) {
    const place = shown.findIndex(row => row.id === id);
    if (place < shown.length - 1) return go(shown[place + 1].id);
    if (!shown[place].text.trim()) return;
    // The paper of a calculator runs on: with every row in use, the first one goes.
    if (expressions.length >= ROWS) store.removeItem(expressions[0].id);
    const made = store.insert(id);
    if (made) go(made);
  }
  function emptied(id: string) {
    if (shown.length < 2) return;
    const place = shown.findIndex(row => row.id === id), to = shown[place - 1] ?? shown[place + 1];
    store.removeItem(id);
    go(to.id);
  }
  function act(key: Press) {
    const handle = field();
    if (!handle) return;
    if ('press' in key) { for (const one of key.press) handle.press(one); return; }
    // The number of the nearest row above that has one, as it is read there.
    for (let k = at - 1; k >= 0; k -= 1) {
      const above = lines[k].shown;
      if (above.kind !== 'value') continue;
      const text = numberText(above.value);
      if (/^-?[0-9.]+$/.test(text)) for (const c of text.startsWith('-') ? `(${text})` : text) handle.press(c);
      return;
    }
  }
  const has = lines.slice(0, at).some(line => line.shown.kind === 'value');
  const keys = has ? KEYS : KEYS.map(key => key.id === 'ans' ? { ...key, idle: true } : key);
  // The graph is there while the caret is in a row that draws. All rows that draw are in it then.
  const curve = lines[at]?.curve ? lines[at] : undefined;

  return {
    panel: <div ref={panel} class="PaperCalc" data-theme={theme}>
      <div ref={list} class="PaperCalc__rows" role="group" aria-label={paperText.rows}>
        {shown.map((row, k) => {
          const line = lines[k].shown;
          return <div key={row.id} class={`PaperCalc__row${row.id === here ? ' PaperCalc__row--here' : ''}`}>
            <div class="PaperCalc__field">
              <MathField text={row.text} names={names} label={wt('rowLabel', { number: k + 1 })} systemKeyboard={false}
                ref={handle => { if (handle) fields.current.set(row.id, handle); else fields.current.delete(row.id); }}
                onText={text => store.edit(row.id, text)} onEnter={() => enter(row.id)} onEmptyBackspace={() => emptied(row.id)} onFocus={() => setActive(row.id)}
                onMove={direction => { const to = shown[k + (direction === 'up' ? -1 : 1)]; if (to) go(to.id); }} />
            </div>
            <div class="PaperCalc__end">
              {line.kind === 'value' ? <LineValue value={line.value} look={LOOK} dark={dark} asFraction={fractions.includes(row.id)}
                onToggle={() => setFractions(now => now.includes(row.id) ? now.filter(id => id !== row.id) : [...now, row.id])} />
                : line.kind === 'problem' && row.id !== here ? <span class="PaperCalc__mark" role="img" aria-label={paperText.notYet}><Icon icon="warning" /></span> : null}
            </div>
          </div>;
        })}
      </div>
      <Keys keys={keys} columns={6} label={paperText.calculatorKeys} class="CalcKeys" onAct={act} onTick={onTick} />
    </div>,
    graph: curve ? <div class="PaperGraph" role="group" aria-label={paperText.graph}>
      <GraphSurface rows={rows} angle={angle} view={view} chosen={curve.id} onChoose={() => undefined} theme={theme}
        onView={next => { setView(next); store.setView(next === null ? null : { ...next }); }} />
    </div> : null,
    type(text) { const handle = field(); if (handle) for (const c of text) handle.press(c); },
  };
}

type Held = Pick<Storage, 'getItem' | 'setItem'>;
/** This device's own keeping, where it has one. */
const DEVICE: Held = {
  getItem(key) { try { return localStorage.getItem(key); } catch { return null; } },
  setItem(key, value) { try { localStorage.setItem(key, value); } catch { /* It then lasts as long as the app is open. */ } },
};
let kept: CalculatorStore | null = null;
/** The one calculator of the practice questions: the same for every question. */
export const calculatorStore = (): CalculatorStore => kept ??= practiceStore(DEVICE);
let questionOfGraph: string | null = null;
/** A graph belongs to one question: leave it alone while that question is open, reset it for the next. */
export function questionChanged(question: string): void {
  if (questionOfGraph === question) return;
  questionOfGraph = question;
  calculatorStore().setView(null);
}

/** The calculator over the question, with no paper under it: its graph stands on it. */
export function CalculatorAlone({ onTick }: { onTick: () => void }) {
  const { panel, graph } = useCalculator(calculatorStore(), { open: true, onTick });
  return <div class="PaperDesk">{graph}{panel}</div>;
}

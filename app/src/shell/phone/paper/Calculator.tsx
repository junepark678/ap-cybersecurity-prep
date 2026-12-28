// The calculator on the phone (#718): a thing put on the desk, over the scratch paper or over the question. It is the
// calculator of the desktop in another box: the same engine, the same field for a line, the same number at a line's
// end and the same graph, mounted here and not written again. It has its own color and its own keys, in the places
// of the paper's keys where they mean the same. It has one to three rows; what is typed stays for the next question,
// on this device. Nothing goes from it to the paper by itself.
import type { VNode } from 'preact';
import { useEffect, useLayoutEffect, useMemo, useReducer, useRef, useState } from 'preact/hooks';
import { Icon } from '../../../components';
import { MathField, type MathFieldHandle } from '../../../calculator/field';
import { GraphSurface } from '../../../calculator/graph';
import { viewportProblem, type Viewport } from '../../../calculator/plot/viewport';
import '../../../calculator/ui/Calculator.css';
import { LineValue, useLines } from '../../../calculator/ui/line';
import { keptText } from '../../../calculator/kept';
import type { CalculatorStore } from '../../../calculator/ui/store';
import { wt } from '../../../text/calculator-workspace';
import { paperText } from '../../../text/trainer-paper';
import { practiceStore } from '../../practice-store';
import { Keys } from '../Keys';
import { calculatorFunctions, calculatorKeys, calculatorLetters, readable, type Press } from './calc-keys';
import type { Given } from './given';
import type { Program } from './keys';
import { Strip } from './Strip';

const LOOK = 'phone';
/** As many rows that hold something as are kept, over an empty one. */
const ROWS = 3;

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
  /** Whether a row can read that part of the question. */
  reads: (part: Given) => boolean;
  /** Writes it into the row that is written in. */
  take: (part: Given) => void;
}

/** The calculator's parts over its store, for the page that puts them in their places. */
export function useCalculator(program: Program, { open, onTick }: { /** It is on the desk. */ open: boolean; onTick: () => void }): PhoneCalculator {
  const store = calculatorStore(program);
  const dark = document.documentElement.classList.contains('Phone--dark'), theme = dark ? 'dark' : 'light';
  const [, redraw] = useReducer((count: number, _: void) => count + 1, 0);
  useEffect(() => store.subscribe(() => redraw()), [store]);
  const { expressions, angle, viewport } = store.state;
  const shown = expressions;
  /** How many rows hold something. */
  const filled = expressions.filter(row => row.text.trim()).length;
  const { lines, rows, names } = useLines(shown.map(row => row.text), angle, shown.map(row => row.id));
  const fields = useRef(new Map<string, MathFieldHandle>());
  const [active, setActive] = useState(() => shown[shown.length - 1].id);
  const at = Math.max(0, shown.findIndex(row => row.id === active));
  const here = shown[at].id;
  /** What a held key shows over the rows. */
  const [more, setMore] = useState<'letters' | 'functions' | null>(null);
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
  // something: a new number never joins an old one, and no row goes for it. What was kept stands over it, and a graph
  // that was kept does not come up over the paper by itself.
  useLayoutEffect(() => {
    if (!open) return;
    const last = shown[shown.length - 1];
    if (!last.text.trim()) return go(last.id);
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
    // The paper of a calculator runs on: past the rows it keeps, the first ones go.
    for (const row of expressions.slice(0, Math.max(0, filled - ROWS))) store.removeItem(row.id);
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
    // Any key ends what a held key showed.
    setMore(null);
    const handle = field();
    if (!handle) return;
    if ('press' in key) { for (const one of key.press) handle.press(one); return; }
    // The number of the nearest row above that has one, with every digit it has.
    for (let k = at - 1; k >= 0; k -= 1) {
      const above = lines[k].shown;
      if (above.kind === 'value') return handle.press(keptText(above.value));
    }
  }
  const has = lines.slice(0, at).some(line => line.shown.kind === 'value');
  const all = useMemo(() => calculatorKeys(program), [program]);
  const keys = has ? all : all.map(key => key.id === 'ans' ? { ...key, idle: true } : key);
  // The graph is there while the caret is in a row that draws. All rows that draw are in it then.
  const curve = lines[at]?.curve ? lines[at] : undefined;

  return {
    panel: <div ref={panel} class="PaperCalc" data-theme={theme}>
      {more ? <Strip items={more === 'letters' ? calculatorLetters(names, false) : calculatorFunctions(program)} {...(more === 'letters' ? { capitals: calculatorLetters(names, true) } : {})}
        label={more === 'letters' ? paperText.letters : paperText.functions} onTake={key => { onTick(); act(key); }} /> : null}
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
              {row.id === here ? <button type="button" class="PaperCalc__angle" aria-label={angle === 'degrees' ? paperText.degrees : paperText.radians}
                onMouseDown={event => event.preventDefault()} onClick={() => { onTick(); store.setAngle(angle === 'degrees' ? 'radians' : 'degrees'); }}>{angle === 'degrees' ? paperText.deg : paperText.rad}</button> : null}
            </div>
          </div>;
        })}
      </div>
      <Keys keys={keys} columns={6} label={paperText.calculatorKeys} class="CalcKeys" onAct={act} onTick={onTick}
        onHold={id => setMore(now => { const kind = id === 'x' ? 'letters' : 'functions'; return now === kind ? null : kind; })} />
    </div>,
    graph: curve ? <div class="PaperGraph" role="group" aria-label={paperText.graph}>
      <GraphSurface rows={rows} angle={angle} view={view} chosen={curve.id} onChoose={() => undefined} theme={theme}
        onView={next => { setView(next); store.setView(next === null ? null : { ...next }); }} />
    </div> : null,
    reads: part => part.kind === 'number' || (part.kind === 'formula' && readable(part.node, program, names) !== null),
    take(part) {
      const handle = field();
      if (!handle || part.kind === 'words') return;
      setMore(null);
      if (part.kind === 'number') { for (const c of part.line) handle.press(c as string); return; }
      const text = readable(part.node, program, names);
      if (text !== null) handle.insert(text);
    },
  };
}

type Held = Pick<Storage, 'getItem' | 'setItem'>;
/** This device's own keeping, where it has one. */
const DEVICE: Held = {
  getItem(key) { try { return localStorage.getItem(key); } catch { return null; } },
  setItem(key, value) { try { localStorage.setItem(key, value); } catch { /* It then lasts as long as the app is open. */ } },
};
const kept = new Map<Program, CalculatorStore>();
/** The one calculator of a program's practice questions, with its rows and its unit of angles: the same for every question. */
export function calculatorStore(program: Program): CalculatorStore {
  const store = kept.get(program) ?? practiceStore(DEVICE, `apcy:calculator:${program}`);
  kept.set(program, store);
  return store;
}
let questionOfGraph: string | null = null;
/** A graph belongs to one question: left alone while that question is open, home again for the next. */
export function questionChanged(program: Program, question: string): void {
  if (questionOfGraph === question) return;
  questionOfGraph = question;
  calculatorStore(program).setView(null);
}

/** The calculator over the question, with no paper under it: its graph stands on it. */
export function CalculatorAlone({ program, onTick }: { program: Program; onTick: () => void }) {
  const { panel, graph } = useCalculator(program, { open: true, onTick });
  return <div class="PaperDesk">{graph}{panel}</div>;
}

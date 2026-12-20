import { useEffect, useId, useMemo, useRef, useState } from 'preact/hooks';
import { graphLine, graphText } from '../../text/graph';
import type { Clock, Scheduler } from '../scheduler';
import type { Angle, Failure } from '../types';
import { compileAll, type CompiledFunction, type PlotFunction } from './compile';
import { CURVE_STYLES, curveStyle, drawGraph, MARGINS, plotRectOf, type CanvasSize } from './draw';
import { parseNumber } from './input';
import { browserScheduler, LatestJob, plotJob, tableJob, type PlotEntry } from './jobs';
import { clamp, formatNumber, niceStep, snapToStep, tidy } from './numbers';
import type { PlotState } from './state';
import {
  pageTable, tableForView, tableProblem, TABLE_LIMIT, TABLE_MIN_STEP, TABLE_ROWS, type TableRow, type TableSpec
} from './table';
import {
  axisProblem, DEFAULT_VIEWPORT, panByFraction, panByPixels, pxToX, sameViewport, zoomAt, BOUND_LIMIT, type BoundsProblem, type Viewport
} from './viewport';
import './GraphPanel.css';

/**
 * The calculator's graph (ADR 0004 section 4): several functions of x on labelled axes, with pan, zoom, reset, manual
 * bounds, tracing and a table of values. The panel is controlled: it draws `state` (the viewport and the table, the
 * two things the calculator saves) and asks the owner to change it through `onStateChange`.
 *
 * Every number the canvas shows is also text: the legend lists each function's roots and breaks, the trace reads one
 * point out and moves by keyboard, and the table gives values at chosen x. Pan, zoom, bounds and trace all work from
 * the keyboard alone. Sampling runs in cooperative slices (scheduler.ts); changing the bounds or a function
 * cancels the sampling still running, so a stale picture can never replace a newer one.
 */
export interface GraphPanelProps {
  /** The rows to graph, in order; blank rows and rows that are not functions of x are listed but not drawn. */
  readonly functions: readonly PlotFunction[];
  readonly angle?: Angle;
  /** Numbers the functions may use by name, such as the values of rows `a=2`. */
  readonly variables?: Readonly<Record<string, number>>;
  readonly state: PlotState;
  readonly onStateChange: (state: PlotState) => void;
  /** False while the calculator is hidden or unavailable: running work is cancelled and none is started. */
  readonly active?: boolean;
  /** Injected for tests; the browser's message-channel scheduler and `performance.now` by default. */
  readonly schedule?: Scheduler;
  readonly now?: Clock;
}

const ZOOM_STEP = 1.5;
const PAN_STEP = 0.1;
const SMALL_SIZE: CanvasSize = { width: 640, height: 400 };
const FIELDS = ['xMin', 'xMax', 'yMin', 'yMax'] as const;
type Field = (typeof FIELDS)[number];
const FIELD_LABEL: Record<Field, string> = { xMin: graphText.xMin, xMax: graphText.xMax, yMin: graphText.yMin, yMax: graphText.yMax };
/** Attributes for a field that takes a number or an expression: kept apart so the catalogue lint sees only words. */
const NUMERIC_FIELD = { inputMode: 'decimal', autoComplete: 'off', spellCheck: false, autoCapitalize: 'off' } as const;
const SCOPE = { col: 'col', row: 'row' } as const;
const RENDER = { pending: 'pending', done: 'done' } as const;

const list = (values: readonly number[]): string => values.map(formatNumber).join(', ');

function canvasHeightFor(width: number): number {
  return clamp(Math.round(width * 0.62), 240, 520);
}

const boundsMessage = (problem: BoundsProblem, axis: 'x' | 'y'): string => {
  switch (problem) {
    case 'notFinite': return graphLine('boundsNotFinite', { field: axis });
    case 'order': return graphLine('boundsOrder', { axis });
    case 'tooLarge': return graphLine('boundsTooLarge', { axis });
    case 'tooNarrow': return graphLine('boundsTooNarrow', { axis });
  }
};

interface PlotResult { readonly signature: string; readonly entries: readonly PlotEntry[] }
interface TableResult { readonly signature: string; readonly spec: TableSpec; readonly rows: readonly TableRow[] }

export function GraphPanel(props: GraphPanelProps) {
  const { functions, angle = 'radians', variables, state, onStateChange, active = true } = props;
  const ids = useId();
  const id = (name: string): string => `${ids}-${name}`;
  const view = state.viewport;

  // Injected scheduling; the defaults are created once per panel.
  const defaults = useRef<{ schedule: Scheduler; now: Clock } | null>(null);
  if (!defaults.current) defaults.current = { schedule: browserScheduler(), now: () => performance.now() };
  const schedule = props.schedule ?? defaults.current.schedule;
  const now = props.now ?? defaults.current.now;
  const jobs = useMemo(() => ({ plot: new LatestJob({ schedule, now }), table: new LatestJob({ schedule, now }) }), [schedule, now]);

  // Functions are compiled once per distinct input; the compiled form holds no state, so jobs may share it.
  const signature = JSON.stringify([functions.map(fn => [fn.id, fn.text, fn.visible !== false]), angle, variables ?? {}]);
  const compiled = useMemo<CompiledFunction[]>(() => compileAll(functions, angle, variables ?? {}), [signature]);
  const plottable = useMemo(() => compiled.flatMap(fn => (fn.ok ? [fn] : [])), [compiled]);
  /** Position of a function among the rows given: its curve style, which does not change when other rows are hidden. */
  const styleIndexOf = (functionId: string): number => Math.max(0, functions.findIndex(fn => fn.id === functionId));

  // Size follows the stage; the canvas has one pixel column per CSS pixel of the plot area.
  const stageRef = useRef<HTMLDivElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [size, setSize] = useState<CanvasSize>(SMALL_SIZE);
  useEffect(() => {
    const stage = stageRef.current;
    if (!stage) return;
    const measure = (): void => {
      const width = Math.max(240, Math.floor(stage.clientWidth));
      setSize(previous => (previous.width === width ? previous : { width, height: canvasHeightFor(width) }));
    };
    measure();
    if (typeof ResizeObserver === 'undefined') return;
    const observer = new ResizeObserver(measure);
    observer.observe(stage);
    return () => observer.disconnect();
  }, []);
  const rect = plotRectOf(size);
  const columns = Math.floor(rect.width);

  // The newest viewport, for handlers that run several times between renders (dragging).
  const viewRef = useRef(view);
  viewRef.current = view;
  const [notice, setNotice] = useState('');

  const commitView = (next: Viewport): void => {
    if (sameViewport(next, viewRef.current)) return;
    viewRef.current = next;
    setNotice('');
    onStateChange({ ...state, viewport: next });
  };
  const zoomBy = (factor: number, ax = 0.5, ay = 0.5): void => {
    const result = zoomAt(viewRef.current, factor, ax, ay);
    commitView(result.viewport);
    if (result.limited) setNotice(graphText.zoomLimit);
  };
  const panBy = (right: number, up: number): void => commitView(panByFraction(viewRef.current, right, up));
  const resetView = (): void => commitView(DEFAULT_VIEWPORT);

  // Sampling. A new viewport, function or size cancels the job still running and starts another.
  const [plot, setPlot] = useState<PlotResult | null>(null);
  const [pending, setPending] = useState(true);
  const viewKey = `${view.xMin}|${view.xMax}|${view.yMin}|${view.yMax}`;
  useEffect(() => {
    if (!active) {
      jobs.plot.cancel();
      return;
    }
    setPending(true);
    jobs.plot.start(plotJob(compiled, { view, columns, height: rect.height }), entries => {
      setPlot({ signature, entries });
      setPending(false);
    });
    return () => jobs.plot.cancel();
  }, [jobs, compiled, viewKey, columns, rect.height, active]);

  const [tableResult, setTableResult] = useState<TableResult | null>(null);
  const table = state.table;
  useEffect(() => {
    if (!active) {
      jobs.table.cancel();
      return;
    }
    jobs.table.start(tableJob(plottable, table), rows => setTableResult({ signature, spec: table, rows }));
    return () => jobs.table.cancel();
  }, [jobs, plottable, table.start, table.step, active]);

  const entries = plot && plot.signature === signature ? plot.entries : [];
  const plotted = entries.filter(entry => entry.curve);

  // Tracing: one function at one x. Not saved: only the viewport and the table persist.
  const [traceId, setTraceId] = useState<string | null>(null);
  const [traceAt, setTraceAt] = useState<number | null>(null);
  const [traceDraft, setTraceDraft] = useState<string | null>(null);
  const [traceNote, setTraceNote] = useState('');
  const traceStep = niceStep((view.xMax - view.xMin) / 100, 'down');
  const traceFn = plottable.find(fn => fn.id === traceId) ?? plottable[0] ?? null;
  const traceX = traceAt ?? snapToStep((view.xMin + view.xMax) / 2, traceStep);
  const traceEntry = traceFn ? entries.find(entry => entry.id === traceFn.id) ?? null : null;
  const traceValue = useMemo(() => (traceFn ? traceFn.valueAt(traceX) : null), [traceFn, traceX]);
  const traceStyleIndex = traceFn ? styleIndexOf(traceFn.id) : 0;
  const moveTrace = (x: number): void => {
    setTraceAt(clamp(x, -BOUND_LIMIT, BOUND_LIMIT));
    setTraceDraft(null);
    setTraceNote('');
  };
  const stepRoot = (direction: 1 | -1): void => {
    const roots = traceEntry?.curve?.roots ?? [];
    const margin = 1e-9 * Math.max(1, Math.abs(traceX));
    const found = direction === 1 ? roots.find(root => root > traceX + margin) : [...roots].reverse().find(root => root < traceX - margin);
    if (found === undefined) {
      setTraceNote(graphText.traceNoRoot);
      return;
    }
    setTraceAt(found);
    setTraceDraft(null);
    setTraceNote('');
  };

  const traceText = (() => {
    if (!traceFn) return graphText.traceNone;
    if (traceNote) return traceNote;
    const x = formatNumber(traceX);
    if (typeof traceValue !== 'number') return graphLine('traceUndefined', { name: traceFn.label, x, reason: traceValue!.message });
    let line = graphLine('traceValue', { name: traceFn.label, x, y: formatNumber(traceValue) });
    if (traceX < view.xMin) line += graphText.traceLeft;
    else if (traceX > view.xMax) line += graphText.traceRight;
    if (traceValue > view.yMax) line += graphText.traceAbove;
    else if (traceValue < view.yMin) line += graphText.traceBelow;
    return line;
  })();

  // Drawing. Curves of the same functions drawn for older bounds are kept on screen (placed by the new bounds) until
  // the new sampling finishes; curves of other functions never are.
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const dpr = clamp(window.devicePixelRatio || 1, 1, 3);
    const width = Math.round(size.width * dpr);
    const height = Math.round(size.height * dpr);
    if (canvas.width !== width) canvas.width = width;
    if (canvas.height !== height) canvas.height = height;
    canvas.style.width = `${size.width}px`;
    canvas.style.height = `${size.height}px`;
    const context = canvas.getContext('2d');
    if (!context) return;
    context.setTransform(dpr, 0, 0, dpr, 0, 0);
    const marker = traceFn && traceValue !== null
      ? { x: traceX, y: typeof traceValue === 'number' ? traceValue : undefined, style: curveStyle(traceStyleIndex), label: traceFn.label }
      : null;
    drawGraph(context, {
      size, view, entries, styleIndex: entries.map(entry => styleIndexOf(entry.id)),
      trace: marker, fontFamily: getComputedStyle(canvas).fontFamily
    });
  }, [size, viewKey, plot, signature, traceFn, traceValue, traceX, traceStyleIndex]);

  // Pointer: drag pans, a click without movement traces, Control with the wheel zooms about the pointer.
  const drag = useRef<{ x: number; y: number; startX: number; startY: number; moved: boolean } | null>(null);
  const plotPoint = (event: { clientX: number; clientY: number }): { px: number; py: number } => {
    const box = canvasRef.current!.getBoundingClientRect();
    return { px: event.clientX - box.left - MARGINS.left, py: event.clientY - box.top - MARGINS.top };
  };
  const onPointerDown = (event: PointerEvent): void => {
    if (event.button !== 0) return;
    canvasRef.current?.setPointerCapture(event.pointerId);
    drag.current = { x: event.clientX, y: event.clientY, startX: event.clientX, startY: event.clientY, moved: false };
  };
  const onPointerMove = (event: PointerEvent): void => {
    const current = drag.current;
    if (!current) return;
    if (!current.moved && Math.hypot(event.clientX - current.startX, event.clientY - current.startY) < 4) return;
    current.moved = true;
    commitView(panByPixels(viewRef.current, rect, event.clientX - current.x, event.clientY - current.y));
    current.x = event.clientX;
    current.y = event.clientY;
  };
  const onPointerUp = (event: PointerEvent): void => {
    const current = drag.current;
    drag.current = null;
    if (!current || current.moved) return;
    const { px } = plotPoint(event);
    // Snapped to the trace step, so a click reads as 2 and not 1.99984; the x field takes any exact number.
    if (px >= 0 && px <= rect.width) moveTrace(snapToStep(pxToX(viewRef.current, rect, px), niceStep((viewRef.current.xMax - viewRef.current.xMin) / 100, 'down')));
  };
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const onWheel = (event: WheelEvent): void => {
      if (!event.ctrlKey) return; // plain wheel scrolls the page
      event.preventDefault();
      const box = canvas.getBoundingClientRect();
      const ax = clamp((event.clientX - box.left - MARGINS.left) / rect.width, 0, 1);
      const ay = clamp((event.clientY - box.top - MARGINS.top) / rect.height, 0, 1);
      zoomBy(event.deltaY < 0 ? ZOOM_STEP : 1 / ZOOM_STEP, ax, ay);
    };
    canvas.addEventListener('wheel', onWheel, { passive: false });
    return () => canvas.removeEventListener('wheel', onWheel);
  });

  const onKeyDown = (event: KeyboardEvent): void => {
    if (event.ctrlKey || event.metaKey || event.altKey) return; // the browser's own zoom and shortcuts keep their keys
    const amount = event.shiftKey ? 0.5 : PAN_STEP;
    switch (event.key) {
      case 'ArrowLeft': panBy(-amount, 0); break;
      case 'ArrowRight': panBy(amount, 0); break;
      case 'ArrowUp': panBy(0, amount); break;
      case 'ArrowDown': panBy(0, -amount); break;
      case '+': case '=': zoomBy(ZOOM_STEP); break;
      case '-': case '_': zoomBy(1 / ZOOM_STEP); break;
      case '0': resetView(); break;
      default: return;
    }
    event.preventDefault();
  };

  // Manual bounds. The text of a field is only parsed if the person changed it, so an untouched field keeps its exact number.
  const [drafts, setDrafts] = useState<Record<Field, string>>(() => draftsOf(view));
  const [boundsErrors, setBoundsErrors] = useState<{ messages: string[]; fields: Field[] }>({ messages: [], fields: [] });
  useEffect(() => { setDrafts(draftsOf(view)); setBoundsErrors({ messages: [], fields: [] }); }, [viewKey]);
  const applyBounds = (event: Event): void => {
    event.preventDefault();
    const messages: string[] = [];
    const fields: Field[] = [];
    const values = { ...view };
    for (const field of FIELDS) {
      if (drafts[field] === formatNumber(view[field])) continue;
      const parsed = parseNumber(drafts[field]);
      if (parsed.ok) values[field] = tidy(parsed.value);
      else {
        fields.push(field);
        messages.push(graphLine('boundsNotNumber', { field: FIELD_LABEL[field], reason: parsed.reason }).trim());
      }
    }
    if (!messages.length) {
      for (const axis of ['x', 'y'] as const) {
        const problem = axisProblem(values[`${axis}Min`], values[`${axis}Max`]);
        if (problem) {
          messages.push(boundsMessage(problem, axis));
          fields.push(`${axis}Min`, `${axis}Max`);
        }
      }
    }
    setBoundsErrors({ messages, fields });
    if (messages.length) return;
    commitView(values);
    setDrafts(draftsOf(values));
    setNotice(graphText.boundsApplied);
  };

  // The table's own fields, handled the same way.
  const [tableDraft, setTableDraft] = useState({ start: formatNumber(table.start), step: formatNumber(table.step) });
  const [tableErrors, setTableErrors] = useState<string[]>([]);
  useEffect(() => { setTableDraft({ start: formatNumber(table.start), step: formatNumber(table.step) }); setTableErrors([]); }, [table.start, table.step]);
  const setTable = (next: TableSpec): void => onStateChange({ ...state, table: next });
  const applyTable = (event: Event): void => {
    event.preventDefault();
    const errors: string[] = [];
    let { start, step } = table;
    if (tableDraft.start !== formatNumber(table.start)) {
      const parsed = parseNumber(tableDraft.start);
      if (parsed.ok) start = tidy(parsed.value);
      else errors.push(graphText.tableBadStart);
    }
    if (tableDraft.step !== formatNumber(table.step)) {
      const parsed = parseNumber(tableDraft.step);
      if (parsed.ok) step = tidy(parsed.value);
      else errors.push(graphText.tableBadStep);
    }
    const problem = errors.length ? null : tableProblem({ start, step });
    if (problem === 'start') errors.push(graphText.tableBadStart);
    else if (problem) errors.push(graphText.tableBadStep);
    setTableErrors(errors);
    if (errors.length) return;
    setTable({ start, step });
    setNotice(graphText.tableApplied);
  };

  const ariaLabel = graphLine(plotted.length ? 'canvasLabel' : 'canvasLabelEmpty', {
    functions: plotted.map(entry => entry.label).join(', '),
    xMin: formatNumber(view.xMin), xMax: formatNumber(view.xMax), yMin: formatNumber(view.yMin), yMax: formatNumber(view.yMax)
  });
  const tableCurrent = tableResult && tableResult.signature === signature && tableResult.spec.start === table.start && tableResult.spec.step === table.step
    ? tableResult.rows : null;

  return <section class="Graph" aria-labelledby={id('title')}>
    <h2 class="Graph__title" id={id('title')}>{graphText.title}</h2>

    <ul class="Graph__legend" aria-label={graphText.legend}>
      {compiled.flatMap(fn => (fn.ok || fn.reason !== 'blank' ? [fn] : [])).map(fn => {
        const entry = entries.find(candidate => candidate.id === fn.id);
        const curve = entry?.curve ?? null;
        const style = curveStyle(styleIndexOf(fn.id));
        return <li class="Graph__function" key={fn.id}>
          <span class="Graph__swatch" aria-hidden="true">
            <svg width="44" height="12" viewBox="0 0 44 12" focusable="false">
              <line x1="0" y1="6" x2="44" y2="6" stroke={fn.ok ? style.colour : PLAIN} stroke-width={style.width} stroke-dasharray={fn.ok ? style.dash.join(' ') : undefined} />
            </svg>
          </span>
          <span class="Graph__name">{fn.label}</span>
          <code class="Graph__expression">{fn.text}</code>
          <span class="Graph__facts">{curve ? factsOf(curve) : entry?.failure ? failureText(entry.failure) : fn.ok ? '' : unplottableText(fn)}</span>
        </li>;
      })}
      {plottable.length === 0 && compiled.every(fn => !fn.ok && fn.reason === 'blank') && <li class="Graph__empty">{graphText.noFunctions}</li>}
    </ul>

    <div class="Graph__tools" role="group" aria-label={graphText.viewControls}>
      <button type="button" class="Graph__button" onClick={() => panBy(-PAN_STEP, 0)}>{graphText.panLeft}</button>
      <button type="button" class="Graph__button" onClick={() => panBy(PAN_STEP, 0)}>{graphText.panRight}</button>
      <button type="button" class="Graph__button" onClick={() => panBy(0, PAN_STEP)}>{graphText.panUp}</button>
      <button type="button" class="Graph__button" onClick={() => panBy(0, -PAN_STEP)}>{graphText.panDown}</button>
      <button type="button" class="Graph__button" onClick={() => zoomBy(ZOOM_STEP)}>{graphText.zoomIn}</button>
      <button type="button" class="Graph__button" onClick={() => zoomBy(1 / ZOOM_STEP)}>{graphText.zoomOut}</button>
      <button type="button" class="Graph__button" onClick={resetView}>{graphText.resetView}</button>
    </div>

    <div class="Graph__stage" ref={stageRef} aria-busy={pending}>
      <canvas
        ref={canvasRef} class="Graph__canvas" width={size.width} height={size.height} tabIndex={0} role="img"
        aria-label={ariaLabel} aria-describedby={id('hint')} aria-keyshortcuts="ArrowLeft ArrowRight ArrowUp ArrowDown + - 0"
        data-render={pending ? RENDER.pending : RENDER.done}
        onKeyDown={onKeyDown} onPointerDown={onPointerDown} onPointerMove={onPointerMove} onPointerUp={onPointerUp}
        onPointerCancel={() => { drag.current = null; }}
      />
    </div>
    <p class="Graph__hint" id={id('hint')}>{graphText.canvasHint}</p>
    <p class="Graph__view" role="status">
      {graphLine('viewSummary', { xMin: formatNumber(view.xMin), xMax: formatNumber(view.xMax), yMin: formatNumber(view.yMin), yMax: formatNumber(view.yMax) })}
      {pending ? ` ${graphText.drawing}` : ''}
    </p>
    <p class="Graph__notice" role="status">{notice}</p>

    <fieldset class="Graph__group Graph__trace">
      <legend class="Graph__legendTitle">{graphText.traceTitle}</legend>
      {plottable.length > 1 && <div class="Graph__field">
        <label class="Graph__fieldLabel" for={id('trace-function')}>{graphText.traceFunction}</label>
        <select class="Graph__input" id={id('trace-function')} value={traceFn?.id} onChange={event => { setTraceId(event.currentTarget.value); setTraceNote(''); }}>
          {plottable.map(fn => <option key={fn.id} value={fn.id}>{fn.label}</option>)}
        </select>
      </div>}
      <label class="Graph__field Graph__field--wide">
        <span class="Graph__fieldLabel">{graphText.traceSlider}</span>
        <input
          class="Graph__range" type="range" disabled={!traceFn}
          min={tidy(Math.ceil(view.xMin / traceStep) * traceStep)} max={tidy(Math.floor(view.xMax / traceStep) * traceStep)} step={traceStep}
          value={clamp(snapToStep(traceX, traceStep), view.xMin, view.xMax)}
          aria-valuetext={traceText}
          onInput={event => moveTrace(Number(event.currentTarget.value))}
        />
      </label>
      <label class="Graph__field">
        <span class="Graph__fieldLabel">{graphText.traceX}</span>
        <input
          class="Graph__input" type="text" disabled={!traceFn} {...NUMERIC_FIELD}
          value={traceDraft ?? formatNumber(traceX)}
          onInput={event => setTraceDraft(event.currentTarget.value)}
          onChange={event => {
            const parsed = parseNumber(event.currentTarget.value);
            if (parsed.ok) moveTrace(parsed.value);
            else { setTraceNote(graphLine('traceBadX', { reason: parsed.reason }).trim()); setTraceDraft(null); }
          }}
        />
      </label>
      <div class="Graph__row">
        <button type="button" class="Graph__button" disabled={!traceFn} onClick={() => stepRoot(-1)}>{graphText.tracePrevious}</button>
        <button type="button" class="Graph__button" disabled={!traceFn} onClick={() => stepRoot(1)}>{graphText.traceNext}</button>
      </div>
      <p class="Graph__readout" role="status">{traceText}</p>
    </fieldset>

    <form class="Graph__group Graph__bounds" onSubmit={applyBounds} noValidate aria-labelledby={id('bounds')}>
      <h3 class="Graph__legendTitle" id={id('bounds')}>{graphText.boundsTitle}</h3>
      <div class="Graph__fields">
        {FIELDS.map(field => <label class="Graph__field" key={field}>
          <span class="Graph__fieldLabel">{FIELD_LABEL[field]}</span>
          <input
            class="Graph__input" type="text" {...NUMERIC_FIELD} value={drafts[field]}
            aria-invalid={boundsErrors.fields.includes(field) ? 'true' : undefined}
            aria-describedby={id('bounds-hint')}
            onInput={event => setDrafts({ ...drafts, [field]: event.currentTarget.value })}
          />
        </label>)}
      </div>
      <p class="Graph__hint" id={id('bounds-hint')}>{graphText.boundsHint}</p>
      <button type="submit" class="Graph__button Graph__button--primary">{graphText.applyBounds}</button>
      <ul class="Graph__errors" role="alert">{boundsErrors.messages.map(message => <li key={message}>{message}</li>)}</ul>
    </form>

    <section class="Graph__group Graph__tableSection" aria-labelledby={id('table')}>
      <h3 class="Graph__legendTitle" id={id('table')}>{graphText.tableTitle}</h3>
      <form class="Graph__tableTools" onSubmit={applyTable} noValidate>
        <label class="Graph__field">
          <span class="Graph__fieldLabel">{graphText.tableStart}</span>
          <input class="Graph__input" type="text" {...NUMERIC_FIELD} value={tableDraft.start}
            onInput={event => setTableDraft({ ...tableDraft, start: event.currentTarget.value })} />
        </label>
        <label class="Graph__field">
          <span class="Graph__fieldLabel">{graphText.tableStep}</span>
          <input class="Graph__input" type="text" {...NUMERIC_FIELD} value={tableDraft.step}
            onInput={event => setTableDraft({ ...tableDraft, step: event.currentTarget.value })} />
        </label>
        <button type="submit" class="Graph__button Graph__button--primary">{graphText.tableApply}</button>
        <button type="button" class="Graph__button" onClick={() => setTable(pageTable(table, -1))}>{graphText.tableEarlier}</button>
        <button type="button" class="Graph__button" onClick={() => setTable(pageTable(table, 1))}>{graphText.tableLater}</button>
        <button type="button" class="Graph__button" onClick={() => setTable(tableForView(viewRef.current))}>{graphText.tableFit}</button>
      </form>
      <ul class="Graph__errors" role="alert">{tableErrors.map(message => <li key={message}>{message}</li>)}</ul>
      {plottable.length === 0
        ? <p class="Graph__empty">{graphText.tableNone}</p>
        : <div class="Graph__tableWrap" tabIndex={0} role="region" aria-label={graphText.tableRegion}>
          <table class="Graph__table" aria-busy={tableCurrent === null}>
            <caption>{graphLine('tableCaption', { start: formatNumber(table.start), step: formatNumber(table.step) })}</caption>
            <thead>
              <tr>
                <th scope={SCOPE.col}>{graphText.tableX}</th>
                {plottable.map(fn => <th scope={SCOPE.col} key={fn.id}>{fn.label}</th>)}
              </tr>
            </thead>
            <tbody>
              {(tableCurrent ?? []).map(row => <tr key={row.x}>
                <th scope={SCOPE.row}>{formatNumber(row.x)}</th>
                {row.cells.map((cell, index) => <td key={plottable[index]?.id ?? index}>{typeof cell === 'number' ? formatNumber(cell) : graphText.tableUndefined}</td>)}
              </tr>)}
            </tbody>
          </table>
        </div>}
    </section>
  </section>;
}

/** The grey of a swatch for a row that has no curve. */
const PLAIN = '#767676';

function draftsOf(view: Viewport): Record<Field, string> {
  return { xMin: formatNumber(view.xMin), xMax: formatNumber(view.xMax), yMin: formatNumber(view.yMin), yMax: formatNumber(view.yMax) };
}

/** Text about a drawn curve: its pieces, breaks and roots, so none of it depends on seeing the canvas. */
function factsOf(curve: NonNullable<PlotEntry['curve']>): string {
  const parts: string[] = [];
  const visible = curve.segments.length;
  if (visible === 0) parts.push(graphText.nothingInView);
  else parts.push(visible === 1 ? graphText.plottedOnePiece : graphLine('plottedPieces', { count: visible }));
  if (curve.breaks.length) parts.push(graphLine('breaksAt', { list: list(curve.breaks.slice(0, 8)) + (curve.breaks.length > 8 ? ', ...' : '') }));
  if (curve.roots.length) parts.push(graphLine(curve.rootsLimited ? 'rootsMore' : 'rootsAt', { list: list(curve.roots) }));
  else if (visible > 0) parts.push(graphText.noRoots);
  return parts.join(' ');
}

function failureText(failure: Failure): string {
  return failure.code === 'budgetExceeded' ? graphText.budget : failure.message;
}

function unplottableText(fn: Extract<CompiledFunction, { ok: false }>): string {
  if (fn.reason === 'notFunction') return graphLine('notFunction', { name: fn.label });
  return fn.failure ? fn.failure.message : graphText.blankRow;
}

// Re-exported so the harness and the workspace can size things from the same constants.
export { CURVE_STYLES, DEFAULT_VIEWPORT, TABLE_LIMIT, TABLE_MIN_STEP, TABLE_ROWS };

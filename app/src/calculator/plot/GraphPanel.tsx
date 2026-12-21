import { useEffect, useId, useLayoutEffect, useMemo, useRef, useState } from 'preact/hooks';
import { fitPointCount, fitText } from '../../text/fit';
import { graphLine, graphText } from '../../text/graph';
import { fitRows } from '../fit/fit';
import { readFitTable } from '../fit/state';
import type { Clock, Scheduler } from '../scheduler';
import type { Angle, Failure } from '../types';
import { compileAll, type CompiledFunction, type CompiledRelation, type PlotFunction } from './compile';
import {
  CURVE_STYLES, curveStyle, drawGraph, hatchAngle, MARGINS, plotRectOf, STRICT_DASH, type CanvasSize, type Contrast, type CurveStyle, type PointMarker
} from './draw';
import { factsOf, type CheckedRoots } from './facts';
import { fitCurve } from './fit-curve';
import { parseNumber } from './input';
import { browserScheduler, LatestJob, overlapJob, pathTraceJob, plotJob, sequenceTraceJob, tableJob, traceJob, type PathTraceResult, type PlotEntry, type TraceResult } from './jobs';
import { marksFacts, pathFacts, sequenceFacts } from './curve-text';
import { PATHS } from './paths';
import { defaultSpec, numberText, parameterProblem, parameterRows, readParameters, rowText, withParameters, type ParameterProblem, type ParameterRow, type ParameterSpec } from './parameters';
import { clamp, digitsFor, formatAt, formatColumn, formatNumber, niceStep, snapToStep, tidy, tidyFine } from './numbers';
import { pointsJob, type GraphPoint, type PointNote, type PointsResult } from './points';
import { relationFacts, regionFacts } from './relation-text';
import { RELATIONS, type Overlap, type RelationShape } from './relation';
import {
  FILTER_LABEL, POINT_FILTERS, pointCoordinates, pointName, pointNoteText, pointSentence, pointWhere, shownBy, type PointFilter
} from './points-text';
import { tableOf, withTable, type PlotState } from './state';
import {
  pageTable, tableForView, tableProblem, TABLE_LIMIT, TABLE_MIN_STEP, TABLE_ROWS, type TableRow, type TableSpec
} from './table';
import {
  axisProblem, DEFAULT_VIEWPORT, panByFraction, panByPixels, pxToX, sameViewport, xToPx, yToPx, zoomAt, BOUND_LIMIT, type BoundsProblem, type Viewport
} from './viewport';
import './GraphPanel.css';

/**
 * The calculator's graph (ADR 0004 section 4): several functions of x on labelled axes, with pan, zoom, reset, manual
 * bounds, tracing and a table of values. The panel is controlled: it draws `state` (the `viewport` and `tables`, the
 * two things the calculator saves) and asks the owner to change it through `onStateChange`.
 *
 * Every number the canvas shows is also text: the legend lists each function's roots and breaks, the trace reads one
 * point out and moves by keyboard, the points list (#349) names every root, intersection, maximum, minimum and endpoint
 * found and checked in the view, and the table gives values at chosen x. Pan, zoom, bounds, trace and choosing a point all
 * work from the keyboard alone. Sampling runs in cooperative slices (scheduler.ts); changing the bounds or a function
 * cancels the sampling still running, so a stale picture can never replace a newer one.
 */
export interface GraphPanelProps {
  /**
   * The calculator's rows, in order. Every row is resolved through the row model, so a function may use the values and
   * functions of other rows (`a*x`, `g(x)=f(x)+1`), hidden rows included. Blank rows and rows that are not functions of
   * x are listed but not drawn.
   */
  readonly functions: readonly PlotFunction[];
  readonly angle?: Angle;
  readonly state: PlotState;
  readonly onStateChange: (state: PlotState) => void;
  /** False while the calculator is hidden or unavailable: running work is cancelled and none is started. */
  readonly active?: boolean;
  /** Injected for tests; the browser's message-channel scheduler and `performance.now` by default. */
  readonly schedule?: Scheduler;
  readonly now?: Clock;
  /**
   * Called to change the text of a row, for the sliders of a graph's parameters (#363): `a = 2` becomes `a = 2.5`. The value of a
   * parameter is the text of its row, so the owner saves, undoes and restores it with the rows. Without it no slider is offered.
   */
  readonly onRowText?: (id: string, text: string) => void;
}

const ZOOM_STEP = 1.5;
const PAN_STEP = 0.1;
/** Positions of the slider that walks a path's range: Left and Right move a hundredth of it. */
const CURVE_POSITIONS = 100;
/** Parameters offered a slider at most (the saved ranges are kept for up to 32). */
const PARAMETERS_SHOWN = 8;
const SMALL_SIZE: CanvasSize = { width: 640, height: 400 };
const FIELDS = ['xMin', 'xMax', 'yMin', 'yMax'] as const;
type Field = (typeof FIELDS)[number];
const FIELD_LABEL: Record<Field, string> = { xMin: graphText.xMin, xMax: graphText.xMax, yMin: graphText.yMin, yMax: graphText.yMax };
/** Attributes for a field that takes a number or an expression: kept apart so the catalogue lint sees only words. */
const NUMERIC_FIELD = { inputMode: 'decimal', autoComplete: 'off', spellCheck: false, autoCapitalize: 'off' } as const;
const SCOPE = { col: 'col', row: 'row' } as const;
const RENDER = { pending: 'pending', done: 'done' } as const;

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

interface PlotResult { readonly signature: string; readonly key: string; readonly entries: readonly PlotEntry[] }
interface PointsRead { readonly key: string; readonly result: PointsResult }
interface TraceRead { readonly key: string; readonly result: TraceResult }
interface OverlapRead { readonly key: string; readonly result: Overlap | null }
interface TableResult { readonly signature: string; readonly spec: TableSpec; readonly rows: readonly TableRow[] }

export function GraphPanel(props: GraphPanelProps) {
  const { functions, angle = 'radians', state, onStateChange, active = true, onRowText } = props;
  const ids = useId();
  const id = (name: string): string => `${ids}-${name}`;
  const view = state.viewport;

  // Injected scheduling; the defaults are created once per panel.
  const defaults = useRef<{ schedule: Scheduler; now: Clock } | null>(null);
  if (!defaults.current) defaults.current = { schedule: browserScheduler(), now: () => performance.now() };
  const schedule = props.schedule ?? defaults.current.schedule;
  const now = props.now ?? defaults.current.now;
  const jobs = useMemo(() => ({
    plot: new LatestJob({ schedule, now }), table: new LatestJob({ schedule, now }), trace: new LatestJob({ schedule, now }),
    points: new LatestJob({ schedule, now }), overlap: new LatestJob({ schedule, now }), curve: new LatestJob({ schedule, now })
  }), [schedule, now]);

  // Functions are compiled once per distinct input; the compiled form holds no state, so jobs may share it.
  const rowsKey = JSON.stringify([functions.map(fn => [fn.id, fn.text, fn.visible !== false]), angle]);
  const rows = useMemo(() => compileAll(functions, angle), [rowsKey]);
  const data = readFitTable(state.tables);
  const dataKey = JSON.stringify([data.rows, data.model]);
  const regression = useMemo(() => fitRows(data.rows, data.model), [dataKey]);
  let fitId = id('fit');
  while (functions.some(fn => fn.id === fitId)) fitId += '-';
  const signature = JSON.stringify([rowsKey, regression.status === 'fit' ? dataKey : '']);
  const compiled = useMemo<CompiledFunction[]>(() => regression.status === 'fit'
    ? [...rows, fitCurve(fitId, regression.fit)] : rows, [rows, regression, fitId]);
  const plottable = useMemo(() => compiled.flatMap(fn => (fn.ok ? [fn] : [])), [compiled]);
  /** Paths and sequences (#363): drawn, and traced by their parameter, but not by x, not tabulated, and not searched for points. */
  const curves = useMemo(() => compiled.flatMap(fn => (!fn.ok && (fn.path || fn.sequence) ? [{ id: fn.id, label: fn.label, path: fn.path ?? null, sequence: fn.sequence ?? null }] : [])), [compiled]);
  /** Relations that are not functions of x (#376): drawn, and searched for points, but not traced or tabulated. */
  const relations = useMemo(() => compiled.flatMap(fn => (!fn.ok && fn.relation ? [fn.relation] : [])), [compiled]);
  /** Position of a function among the rows given: its curve style, which does not change when other rows are hidden. */
  const styleIndexOf = (functionId: string): number => functionId === fitId ? functions.length : Math.max(0, functions.findIndex(fn => fn.id === functionId));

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
  const contrast = useContrast();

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

  // Sampling. A new viewport, function or size cancels the job still running and starts another. Every job is started and
  // cancelled in a layout effect, in the same task as the render that changes what it is for: a job for the old view never
  // runs another turn after it (a passive effect waits for the next frame, and the old job would go on until then).
  const [plot, setPlot] = useState<PlotResult | null>(null);
  const viewKey = viewKeyOf(view);
  // What the picture in `plot` was sampled for. Pending is worked out from it in the same render that changes the view,
  // never set afterwards by an effect: a status line that already shows the new bounds must not still say it is drawn.
  const jobKey = `${signature}|${viewKey}|${columns}|${rect.height}`;
  const pending = active && !(plot !== null && plot.key === jobKey);
  useLayoutEffect(() => {
    if (!active) {
      jobs.plot.cancel();
      return;
    }
    jobs.plot.start(plotJob(compiled, { view, columns, height: rect.height }), entries => setPlot({ signature, key: jobKey, entries }));
    return () => jobs.plot.cancel();
  }, [jobs, compiled, viewKey, columns, rect.height, active]);

  const [tableResult, setTableResult] = useState<TableResult | null>(null);
  const table = tableOf(state);
  useLayoutEffect(() => {
    if (!active) {
      jobs.table.cancel();
      return;
    }
    jobs.table.start(tableJob(plottable, table), rows => setTableResult({ signature, spec: table, rows }));
    return () => jobs.table.cancel();
  }, [jobs, plottable, table.start, table.step, active]);

  const entries = plot && plot.signature === signature ? plot.entries : [];
  // A row that is too fine to follow draws nothing; it is not named as drawn (#363, from the #348 judges), and the canvas says so.
  const isCoarse = (entry: PlotEntry): boolean => Boolean(entry.curve?.coarse || entry.relation?.coarse || entry.path?.coarse);
  const plotted = entries.filter(entry => (entry.curve || entry.relation || entry.path || entry.sequence) && !isCoarse(entry));
  const notDrawn = entries.filter(isCoarse);

  // Points (#349): found once the drawing for the same view and size is in, in a job of their own, so the curves never wait.
  const [pointsRead, setPointsRead] = useState<PointsRead | null>(null);
  const drawnNow = plot !== null && plot.key === jobKey ? plot : null;
  useLayoutEffect(() => {
    if (!active || !drawnNow) {
      jobs.points.cancel();
      return;
    }
    const key = drawnNow.key;
    jobs.points.start(pointsJob(plottable, drawnNow.entries, { view, columns, height: rect.height }, relations), result => setPointsRead({ key, result }));
    return () => jobs.points.cancel();
  }, [jobs, drawnNow, active]);
  const found = pointsRead && pointsRead.key === jobKey ? pointsRead.result : null;
  // Where shaded regions overlap (#376): read from the same drawing, in a job of its own.
  const [overlapRead, setOverlapRead] = useState<OverlapRead | null>(null);
  useLayoutEffect(() => {
    if (!active || !drawnNow) {
      jobs.overlap.cancel();
      return;
    }
    const key = drawnNow.key;
    jobs.overlap.start(overlapJob(compiled, drawnNow.entries, { view, columns, height: rect.height }), result => setOverlapRead({ key, result }));
    return () => jobs.overlap.cancel();
  }, [jobs, drawnNow, active]);
  const overlap = overlapRead && overlapRead.key === jobKey ? overlapRead.result : undefined;
  const shadedNow = entries.filter(entry => entry.relation?.region && !entry.relation.coarse);
  /** The checked roots of one function, which the legend and the root buttons share with the points list; null while they are found. */
  const rootsOf = (functionId: string): GraphPoint[] | null =>
    found && found.points.filter(point => point.ids.length === 1 && point.ids[0] === functionId && point.kinds.includes('root'));
  const checkedOf = (functionId: string): CheckedRoots | null => {
    const roots = rootsOf(functionId);
    if (!found || !roots) return null;
    const own = (note: PointNote): boolean => 'ids' in note && note.ids.length === 1 && note.ids[0] === functionId;
    return {
      roots: roots.map(point => point.x),
      zeroSpans: found.notes.flatMap(note => (note.kind === 'zero' && own(note) ? [[note.fromText, note.toText] as const] : [])),
      complete: !found.notes.some(note => (note.kind === 'unfinished' || note.kind === 'unresolved' || note.kind === 'rootBand') && own(note))
    };
  };
  const hasRootBandsOf = (functionId: string): boolean => Boolean(found?.notes.some(note => note.kind === 'rootBand' && 'ids' in note && note.ids.length === 1 && note.ids[0] === functionId));
  const anyGraph = plottable.length > 0 || relations.length > 0;
  const pointsPending = active && found === null && anyGraph;
  const [pointFilter, setPointFilter] = useState<PointFilter>('all');
  const shownPoints = found ? found.points.filter(point => shownBy(pointFilter, point)) : [];
  // The chosen point, by key: it stays chosen while a recomputation finds it again, and is let go when the trace moves on.
  const [chosenKey, setChosenKey] = useState<string | null>(null);
  const chosen = shownPoints.find(point => point.key === chosenKey) ?? null;
  const labelOf = (functionId: string): string => compiled.find(fn => fn.id === functionId)?.label ?? functionId;
  const bandAnnouncement = (pointFilter === 'all' || pointFilter === 'roots') ? found?.notes
    .filter(note => note.kind === 'rootBand')
    .map(note => pointNoteText(note, labelOf, view, columns, rect.height)).join(' ') : '';
  /** The function a point is traced on: the first of its rows that is a function of x, or null for a point of relations alone. */
  const traceIdOf = (point: GraphPoint): string | null => point.ids.find(pointId => plottable.some(fn => fn.id === pointId)) ?? null;

  // Tracing: one function at one x. Not saved: only the viewport and the table persist.
  const [traceId, setTraceId] = useState<string | null>(null);
  const [traceAt, setTraceAt] = useState<number | null>(null);
  const [traceDraft, setTraceDraft] = useState<string | null>(null);
  const [traceNote, setTraceNote] = useState('');
  const traceStep = niceStep((view.xMax - view.xMin) / 100, 'down');
  // Digits follow the step and the span, so a view a thousandth wide at x = 1000 reads 1000.0005, not 1000.
  const traceXText = (x: number): string => formatAt(x, traceStep);
  const traceFn = plottable.find(fn => fn.id === traceId) ?? plottable[0] ?? null;
  const traceX = traceAt ?? snapToStep((view.xMin + view.xMax) / 2, traceStep);
  // The value is read in a job, never during a render: the rows the function names can be many, and the first reading
  // prepares them all. What was read for another x or function is not shown.
  const [traceRead, setTraceRead] = useState<TraceRead | null>(null);
  const traceKey = traceFn ? `${signature}|${traceFn.id}|${traceX}|${traceStep}` : '';
  useLayoutEffect(() => {
    if (!active || !traceFn) {
      jobs.trace.cancel();
      return;
    }
    jobs.trace.start(traceJob(traceFn, traceX, traceStep), result => setTraceRead({ key: traceKey, result }));
    return () => jobs.trace.cancel();
  }, [jobs, traceFn, traceX, traceStep, active, signature]);
  const traced = traceRead && traceRead.key === traceKey ? traceRead.result : null;
  const traceValue = traced ? traced.value : null;
  // Digits of y follow the view's height, and also the change of y between neighbouring trace positions: with only x
  // zoomed (1 + x on [0, 1e-9]) the view says nothing about it, and two positions would read the same.
  const traceYText = (y: number): string => {
    const viewResolution = (view.yMax - view.yMin) / 1000;
    const next = traced?.next;
    const change = next === undefined ? 0 : Math.abs(next - y);
    return formatNumber(y, digitsFor(y, change > 0 ? Math.min(viewResolution, change / 4) : viewResolution));
  };
  const traceStyleIndex = traceFn ? styleIndexOf(traceFn.id) : 0;
  const moveTrace = (x: number): void => {
    setTraceAt(clamp(x, -BOUND_LIMIT, BOUND_LIMIT));
    setTraceDraft(null);
    setTraceNote('');
    setChosenKey(null);
  };
  /** Chooses a point: the trace moves to it, on its (first) function, and reads it out with the digits its check supports. */
  const choosePoint = (point: GraphPoint): void => {
    setChosenKey(point.key);
    const on = traceIdOf(point);
    if (on) setTraceId(on);
    setTraceAt(point.x);
    setTraceDraft(null);
    setTraceNote('');
  };
  // The trace is on the chosen point while it is where choosing put it. A point of relations alone has no function to trace on,
  // and is read out while the trace stays where choosing put it.
  const onChosen = chosen !== null && traceAt === chosen.x && (traceIdOf(chosen) === null || traceFn?.id === traceIdOf(chosen)) ? chosen : null;
  /** The next checked root along x, the same roots the points list shows, chosen as a point there. */
  const stepRoot = (direction: 1 | -1): void => {
    const roots = traceFn ? rootsOf(traceFn.id) : [];
    if (roots === null) {
      setTraceNote(graphText.traceRootsPending);
      return;
    }
    // A root within its own half-width of the trace's x (or rounding) is where the trace is, not the next one.
    const away = (point: GraphPoint): boolean => Math.abs(point.x - traceX) > Math.max(point.xError, Math.abs(traceX) * 2 ** -45);
    const next = direction === 1 ? roots.find(point => point.x > traceX && away(point)) : [...roots].reverse().find(point => point.x < traceX && away(point));
    if (!next) {
      setTraceNote(graphText.traceNoRoot);
      return;
    }
    choosePoint(next);
  };

  const traceText = (() => {
    if (traceNote) return traceNote;
    if (onChosen) return pointSentence(onChosen, labelOf, view);
    if (!traceFn) return graphText.traceNone;
    const x = traceXText(traceX);
    if (traceValue === null) return graphLine('traceBusy', { name: traceFn.label, x });
    if (typeof traceValue !== 'number') return graphLine('traceUndefined', { name: traceFn.label, x, reason: traceValue.message });
    let line = graphLine('traceValue', { name: traceFn.label, x, y: traceYText(traceValue) });
    if (traceX < view.xMin) line += graphText.traceLeft;
    else if (traceX > view.xMax) line += graphText.traceRight;
    if (traceValue > view.yMax) line += graphText.traceAbove;
    else if (traceValue < view.yMin) line += graphText.traceBelow;
    return line;
  })();

  // Tracing a path or a sequence by its parameter (#363): t or theta along the range, or the index n. Its own controls, apart from
  // the trace by x, which is a function of x. Not saved: what persists is the view, the table, the rows and the parameters' ranges.
  const [curveId, setCurveId] = useState<string | null>(null);
  const [curveAt, setCurveAt] = useState<number | null>(null);
  const [curveDraft, setCurveDraft] = useState<string | null>(null);
  const [curveNote, setCurveNote] = useState('');
  const curveTarget = curves.find(curve => curve.id === curveId) ?? curves[0] ?? null;
  const curveEntry = curveTarget ? entries.find(entry => entry.id === curveTarget.id) : undefined;
  const curveRange = curveEntry?.path ? { from: curveEntry.path.range.from, to: curveEntry.path.range.to }
    : curveEntry?.sequence ? { from: curveEntry.sequence.from, to: curveEntry.sequence.to } : null;
  const curveParameter = curveTarget?.sequence ? 'n' : curveTarget?.path?.kind === 'polar' ? 'theta' : 't';
  // What is traced is exactly what was typed or chosen: a value outside the range, or not a whole index, is refused by the job
  // (`invalidDomain`), never rounded or clamped. Only the slider's position is rounded and clamped. With nothing chosen yet the trace
  // starts at the first parameter the range includes, or the middle of a range that excludes its start.
  const startOpen = curveEntry?.path ? !curveEntry.path.range.fromClosed : false;
  const curveValue = curveRange ? curveAt ?? (startOpen ? (curveRange.from + curveRange.to) / 2 : curveRange.from) : 0;
  const slideTo = (value: number): number => clamp(curveRange ? Math.round(value) : 0, curveRange?.from ?? 0, curveRange?.to ?? 0);
  const [curveRead, setCurveRead] = useState<{ readonly key: string; readonly result: PathTraceResult | number } | null>(null);
  const curveKey = curveTarget && curveRange ? `${signature}|${curveTarget.id}|${curveValue}` : '';
  useLayoutEffect(() => {
    if (!active || !curveTarget || !curveRange) {
      jobs.curve.cancel();
      return;
    }
    const job: Generator<void, PathTraceResult | number> = curveTarget.path
      ? pathTraceJob(curveTarget.path, curveValue) : sequenceTraceJob(curveTarget.sequence!, curveValue);
    jobs.curve.start(job, result => setCurveRead({ key: curveKey, result }));
    return () => jobs.curve.cancel();
  }, [jobs, curveTarget, curveRange?.from, curveRange?.to, curveValue, active, signature]);
  const curveResult = curveRead && curveRead.key === curveKey ? curveRead.result : null;
  const moveCurve = (value: number): void => {
    setCurveAt(value);
    setCurveDraft(null);
    setCurveNote('');
  };
  const curveXText = (value: number): string => formatNumber(value, digitsFor(value, (view.xMax - view.xMin) / 1000));
  const curveYText = (value: number): string => formatNumber(value, digitsFor(value, (view.yMax - view.yMin) / 1000));
  const curveText = (() => {
    if (curveNote) return curveNote;
    if (!curveTarget) return graphText.curveTraceNone;
    if (!curveRange) return graphLine('curveTraceNoRange', { name: curveTarget.label });
    const value = formatNumber(curveValue, 8);
    if (curveResult === null) return graphLine('curveTraceBusy', { name: curveTarget.label, parameter: curveParameter, value });
    if (typeof curveResult === 'object' && 'code' in curveResult) {
      return graphLine('curveTraceUndefined', { name: curveTarget.label, parameter: curveParameter, value, reason: curveResult.message });
    }
    if (typeof curveResult === 'number') return graphLine('curveTraceTerm', { name: curveTarget.label, value, y: curveYText(curveResult) });
    if (curveTarget.path?.kind === 'polar') {
      return graphLine('curveTracePolar', {
        name: curveTarget.label, value, unit: angle === 'degrees' ? graphText.unitDegrees : graphText.unitRadians,
        r: formatNumber(curveResult.r ?? 0, 8), x: curveXText(curveResult.x), y: curveYText(curveResult.y)
      });
    }
    return graphLine('curveTracePath', { name: curveTarget.label, parameter: curveParameter, value, x: curveXText(curveResult.x), y: curveYText(curveResult.y) });
  })();
  const curveStyleIndex = curveTarget ? styleIndexOf(curveTarget.id) : 0;
  const curvePoint = curveResult === null || !curveTarget ? null
    : typeof curveResult === 'number' ? { x: curveValue, y: curveResult }
      : 'code' in curveResult ? null : { x: curveResult.x, y: curveResult.y };

  // Parameters (#363): the rows that define a number other rows use, moved by sliders whose range and step are saved with the graph.
  const parameterList = useMemo(() => parameterRows(functions), [rowsKey]);
  const savedRanges = readParameters(state.tables);
  const specOf = (row: ParameterRow): ParameterSpec => savedRanges.find(spec => spec.name === row.name) ?? defaultSpec(row.name, row.value);
  const setRange = (next: ParameterSpec): void => {
    const others = savedRanges.filter(spec => spec.name !== next.name);
    onStateChange({ ...state, tables: withParameters(state.tables, [...others, next]) as PlotState['tables'] });
  };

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
    const chosenOn = onChosen ? traceIdOf(onChosen) ?? onChosen.ids[0]! : '';
    const marker = onChosen
      ? { x: onChosen.x, y: onChosen.y, style: curveStyle(styleIndexOf(chosenOn)), label: labelOf(chosenOn), text: `${labelOf(chosenOn)}: ${pointCoordinates(onChosen)}` }
      : traceFn && traceValue !== null
        ? {
          x: traceX, y: typeof traceValue === 'number' ? traceValue : undefined, style: curveStyle(traceStyleIndex), label: traceFn.label,
          text: typeof traceValue === 'number' ? `${traceFn.label}: (${traceXText(traceX)}, ${traceYText(traceValue)})` : ''
        }
        : null;
    const computed = getComputedStyle(canvas);
    const paint: Contrast = contrast === 'forced' ? { kind: 'forced', ink: computed.color, page: computed.backgroundColor } : { kind: contrast };
    drawGraph(context, {
      size, view, entries, styleIndex: entries.map(entry => styleIndexOf(entry.id)),
      trace: marker, points: markersOf(shownPoints, chosen, styleIndexOf), scatter: regression.points,
      notes: entries.filter(isCoarse).map(entry => ({ text: graphLine('canvasNoteCoarse', { name: entry.label }), style: curveStyle(styleIndexOf(entry.id)) })),
      pathTrace: curveTarget && curvePoint
        ? {
          x: curvePoint.x, y: curvePoint.y, style: curveStyle(curveStyleIndex), label: curveTarget.label,
          text: `${curveTarget.label}: (${curveXText(curvePoint.x)}, ${curveYText(curvePoint.y)})`
        }
        : null,
      fontFamily: computed.fontFamily, contrast: paint
    });
  }, [size, viewKey, plot, signature, traceFn, traceValue, traced, traceX, traceStyleIndex, traceStep, found, pointFilter, chosen, onChosen, regression, contrast, curveTarget, curveResult, curveValue]);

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
    const { px, py } = plotPoint(event);
    // A click on (or within a few pixels of) a marked point chooses it.
    const hit = nearestPoint(shownPoints, viewRef.current, rect, px, py);
    if (hit) { choosePoint(hit); return; }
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
  // What was typed belongs to the view it was typed against: it is read back only while that view is the current one, so
  // a zoom or pan never leaves old text in a field, and nothing an effect does later can overwrite what is typed after it.
  const [draftState, setDraftState] = useState<BoundsDraft | null>(null);
  // A draft that was typed against a view the person has since left is dropped, so it does not come back when they return to the same bounds.
  useEffect(() => { setDraftState(draft => (draft && draft.key !== viewKey ? null : draft)); }, [viewKey]);
  const drafts = draftState && draftState.key === viewKey ? draftState.values : draftsOf(view);
  const boundsErrors = draftState && draftState.key === viewKey ? draftState.errors : NO_BOUNDS_ERRORS;
  const applyBounds = (event: Event): void => {
    event.preventDefault();
    const messages: string[] = [];
    const fields: Field[] = [];
    const values = { ...view };
    for (const field of FIELDS) {
      if (drafts[field] === boundText(view, field)) continue;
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
    if (messages.length) {
      setDraftState({ key: viewKey, values: drafts, errors: { messages, fields } });
      return;
    }
    commitView(values);
    setDraftState({ key: viewKeyOf(values), values: draftsOf(values), errors: NO_BOUNDS_ERRORS });
    setNotice(graphText.boundsApplied);
  };

  // The table's own fields, handled the same way.
  const tableKey = `${table.start}|${table.step}`;
  const tableTexts = { start: formatAt(table.start, table.step), step: formatNumber(table.step) };
  const [tableDraftState, setTableDraftState] = useState<TableDraft | null>(null);
  const tableDraft = tableDraftState && tableDraftState.key === tableKey ? tableDraftState.values : tableTexts;
  const tableErrors = tableDraftState && tableDraftState.key === tableKey ? tableDraftState.errors : NO_TABLE_ERRORS;
  const setTable = (next: TableSpec): void => onStateChange(withTable(state, next));
  const applyTable = (event: Event): void => {
    event.preventDefault();
    const errors: string[] = [];
    let { start, step } = table;
    if (tableDraft.start !== tableTexts.start) {
      const parsed = parseNumber(tableDraft.start);
      if (parsed.ok) start = tidyFine(parsed.value);
      else errors.push(graphText.tableBadStart);
    }
    if (tableDraft.step !== tableTexts.step) {
      const parsed = parseNumber(tableDraft.step);
      if (parsed.ok) step = tidyFine(parsed.value);
      else errors.push(graphText.tableBadStep);
    }
    const problem = errors.length ? null : tableProblem({ start, step });
    if (problem === 'start') errors.push(graphText.tableBadStart);
    else if (problem) errors.push(graphText.tableBadStep);
    if (errors.length) {
      setTableDraftState({ key: tableKey, values: tableDraft, errors });
      return;
    }
    setTable({ start, step });
    setTableDraftState({ key: `${start}|${step}`, values: { start: formatAt(start, step), step: formatNumber(step) }, errors: NO_TABLE_ERRORS });
    setNotice(graphText.tableApplied);
  };

  const drawnNames = plotted.map(entry => entry.label);
  if (regression.points.length) drawnNames.push(fitPointCount(regression.points.length));
  const notDrawnNames = notDrawn.map(entry => graphLine('notDrawnCoarse', { name: entry.label }));
  const ariaLabel = graphLine(drawnNames.length ? 'canvasLabel' : 'canvasLabelEmpty', {
    functions: drawnNames.join(', '),
    xMin: boundText(view, 'xMin'), xMax: boundText(view, 'xMax'), yMin: boundText(view, 'yMin'), yMax: boundText(view, 'yMax')
  }) + (notDrawnNames.length ? graphLine('canvasLabelNotDrawn', { list: notDrawnNames.join(', ') }) : '');
  const tableCurrent = tableResult && tableResult.signature === signature && tableResult.spec.start === table.start && tableResult.spec.step === table.step
    ? tableResult.rows : null;
  // Digits follow the step (x) and the neighbours (each column), so rows that differ never read alike.
  const tableRowsNow = tableCurrent ?? [];
  const xTexts = tableRowsNow.map(row => formatAt(row.x, table.step));
  const valueTexts = plottable.map((_, column) => formatColumn(tableRowsNow.map(row => { const cell = row.cells[column]; return typeof cell === 'number' ? cell : undefined; })));

  return <section class="Graph" aria-labelledby={id('title')}>
    <h2 class="Graph__title" id={id('title')}>{graphText.title}</h2>

    <details class="Graph__syntax">
      <summary>{graphText.syntaxHelp}</summary>
      <ul class="Graph__forms">
        {syntaxForms(angle).map(([label, example]) => <li key={label}><span>{label}</span><code>{example}</code></li>)}
      </ul>
      <p class="Graph__hint">{graphText.syntaxValues}</p>
      <p class="Graph__hint">{graphText.syntaxAngles}</p>
    </details>

    <ul class="Graph__legend" aria-label={graphText.legend}>
      {compiled.flatMap(fn => (fn.ok || fn.reason !== 'blank' ? [fn] : [])).map(fn => {
        const entry = entries.find(candidate => candidate.id === fn.id);
        const curve = entry?.curve ?? null;
        const shape = entry?.relation ?? null;
        const styleIndex = styleIndexOf(fn.id);
        const style = curveStyle(styleIndex);
        const drawn = fn.ok || fn.relation !== undefined || fn.path !== undefined || fn.sequence !== undefined;
        const region = fn.ok ? fn.region ?? null : fn.relation?.region ?? null;
        let facts: string;
        if (curve) {
          facts = factsOf(curve, view, columns, checkedOf(fn.id), hasRootBandsOf(fn.id));
          if (shape) facts = [facts, regionFacts(shape, styleIndex)].filter(Boolean).join(' ');
          if (entry?.marks) facts = [facts, marksFacts(entry.marks, view)].filter(Boolean).join(' ');
        } else if (shape) facts = relationFacts(shape, styleIndex, view, rect.height);
        else if (entry?.path && !fn.ok && fn.path) facts = pathFacts(entry.path, fn.path.kind, fn.path.parameter, angle, view);
        else if (entry?.sequence) facts = sequenceFacts(entry.sequence, view);
        else if (entry?.failure) facts = entry.reason === 'unsupported' ? graphLine('unsupported', { reason: entry.failure.message }) : failureText(entry.failure);
        else facts = fn.ok ? '' : unplottableText(fn, angle);
        return <li class="Graph__function" key={fn.id}>
          <span class="Graph__swatch" aria-hidden="true">
            <Swatch style={drawn ? style : null} region={region} angle={hatchAngle(styleIndex)} dots={!fn.ok && fn.sequence !== undefined} />
          </span>
          <span class="Graph__name">{fn.label}</span>
          <code class="Graph__expression">{fn.text}</code>
          <span class="Graph__facts">{facts}</span>
        </li>;
      })}
      {regression.points.length > 0 && <li class="Graph__function">
        <span class="Graph__pointSwatch" aria-hidden="true" />
        <span class="Graph__name">{fitText.scatter}</span>
      </li>}
      {regression.points.length === 0 && plottable.length === 0 && compiled.every(fn => !fn.ok && fn.reason === 'blank') && <li class="Graph__empty">{graphText.noFunctions}</li>}
    </ul>
    {(entries.some(entry => entry.marks?.marks.length || entry.path?.ends.length) || entries.some(entry => entry.path || entry.sequence)) && <p class="Graph__hint">
      {[entries.some(entry => entry.marks?.marks.length || entry.path?.ends.length) ? graphText.piecesKey : '', entries.some(entry => entry.path || entry.sequence) ? graphText.pathNoPoints : ''].filter(Boolean).join(' ')}
    </p>}
    {shadedNow.length > 1 && <p class="Graph__overlap" role="status">{overlapText(overlap, labelOf)}</p>}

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
      {graphLine('viewSummary', { xMin: boundText(view, 'xMin'), xMax: boundText(view, 'xMax'), yMin: boundText(view, 'yMin'), yMax: boundText(view, 'yMax') })}
      {pending ? ` ${graphText.drawing}` : ''}
    </p>
    <p class="Graph__notice" role="status">{notice}</p>

    {onRowText && parameterList.length > 0 && <fieldset class="Graph__group Graph__parameters">
      <legend class="Graph__legendTitle">{graphText.parametersTitle}</legend>
      <p class="Graph__hint">{graphText.parametersHint}</p>
      {parameterList.slice(0, PARAMETERS_SHOWN).map(row => <ParameterControl
        key={row.id} row={row} spec={specOf(row)} onRange={setRange}
        onValue={text => {
          // The first move saves the range in use, so that it stays where it is while the value moves.
          if (!savedRanges.some(spec => spec.name === row.name)) setRange(specOf(row));
          onRowText(row.id, text);
        }}
      />)}
      {parameterList.length > PARAMETERS_SHOWN && <p class="Graph__hint">{graphLine('parametersMore', { count: parameterList.length - PARAMETERS_SHOWN })}</p>}
    </fieldset>}

    {(traceFn || curves.length === 0) && <fieldset class="Graph__group Graph__trace">
      <legend class="Graph__legendTitle">{graphText.traceTitle}</legend>
      {plottable.length > 1 && <div class="Graph__field">
        <label class="Graph__fieldLabel" for={id('trace-function')}>{graphText.traceFunction}</label>
        <select class="Graph__input" id={id('trace-function')} value={traceFn?.id} onChange={event => { setTraceId(event.currentTarget.value); setTraceNote(''); setChosenKey(null); }}>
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
          value={traceDraft ?? (onChosen ? onChosen.xText : traceXText(traceX))}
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
    </fieldset>}

    {curves.length > 0 && <fieldset class="Graph__group Graph__trace Graph__curveTrace">
      <legend class="Graph__legendTitle">{graphText.curveTraceTitle}</legend>
      {curves.length > 1 && <div class="Graph__field">
        <label class="Graph__fieldLabel" for={id('curve-select')}>{graphText.curveTraceCurve}</label>
        <select class="Graph__input" id={id('curve-select')} value={curveTarget?.id} onChange={event => { setCurveId(event.currentTarget.value); setCurveAt(null); setCurveDraft(null); setCurveNote(''); }}>
          {curves.map(curve => <option key={curve.id} value={curve.id}>{curve.label}</option>)}
        </select>
      </div>}
      <label class="Graph__field Graph__field--wide">
        <span class="Graph__fieldLabel">{graphText.curveTraceSlider}</span>
        {curveTarget?.sequence
          ? <input
            class="Graph__range" type="range" disabled={!curveRange} min={curveRange?.from ?? 0} max={curveRange?.to ?? 0} step={1}
            value={slideTo(curveValue)} aria-valuetext={curveText} onInput={event => moveCurve(Number(event.currentTarget.value))}
          />
          : <input
            class="Graph__range" type="range" disabled={!curveRange} min={0} max={CURVE_POSITIONS} step={1}
            value={curveRange ? clamp(Math.round((curveValue - curveRange.from) / (curveRange.to - curveRange.from) * CURVE_POSITIONS), 0, CURVE_POSITIONS) : 0}
            aria-valuetext={curveText}
            onInput={event => {
              if (!curveRange) return;
              const position = Number(event.currentTarget.value);
              moveCurve(position >= CURVE_POSITIONS ? curveRange.to : tidyFine(curveRange.from + (curveRange.to - curveRange.from) * position / CURVE_POSITIONS));
            }}
          />}
      </label>
      <label class="Graph__field">
        <span class="Graph__fieldLabel">{graphLine('curveTraceValue', { parameter: curveParameter })}</span>
        <input
          class="Graph__input" type="text" disabled={!curveRange} {...NUMERIC_FIELD}
          value={curveDraft ?? formatNumber(curveValue, 8)}
          onInput={event => setCurveDraft(event.currentTarget.value)}
          onChange={event => {
            const parsed = parseNumber(event.currentTarget.value);
            if (parsed.ok) moveCurve(parsed.value);
            else { setCurveNote(graphLine('curveTraceBadValue', { parameter: curveParameter, reason: parsed.reason }).trim()); setCurveDraft(null); }
          }}
        />
      </label>
      <p class="Graph__readout" role="status">{curveText}</p>
    </fieldset>}

    <section class="Graph__group Graph__points" aria-labelledby={id('points')} aria-describedby={id('points-hint')}>
      <h3 class="Graph__legendTitle" id={id('points')}>{graphText.pointsTitle}</h3>
      <p class="Graph__hint" id={id('points-hint')}>{graphText.pointsHint}</p>
      <div class="Graph__field">
        <label class="Graph__fieldLabel" for={id('points-filter')}>{graphText.pointsShow}</label>
        <select class="Graph__input" id={id('points-filter')} value={pointFilter} onChange={event => setPointFilter(event.currentTarget.value as PointFilter)}>
          {POINT_FILTERS.map(filter => <option key={filter} value={filter}>{FILTER_LABEL[filter]}</option>)}
        </select>
      </div>
      <p class="Graph__pointsStatus" role="status">{pointsStatus(anyGraph, pointsPending, found, shownPoints.length, pointFilter)}{bandAnnouncement && ` ${bandAnnouncement}`}</p>
      {shownPoints.length > 0 && <PointList
        id={id('point')} label={graphText.pointsList} points={shownPoints} chosen={chosen} busy={pointsPending}
        nameOf={point => pointName(point, labelOf)} whereOf={point => pointWhere(point, view)}
        styleOf={point => curveStyle(styleIndexOf(point.ids[0]!))} onChoose={choosePoint}
      />}
      {found && found.notes.length > 0 && <section class="Graph__pointNotes" aria-labelledby={id('point-notes')}>
        <h4 class="Graph__notesTitle" id={id('point-notes')}>{graphText.pointsNotes}</h4>
        <ul class="Graph__notes">{found.notes.map((note, index) => <li key={index}>{pointNoteText(note, labelOf, view, columns, rect.height)}</li>)}</ul>
      </section>}
    </section>

    <form class="Graph__group Graph__bounds" onSubmit={applyBounds} noValidate aria-labelledby={id('bounds')}>
      <h3 class="Graph__legendTitle" id={id('bounds')}>{graphText.boundsTitle}</h3>
      <div class="Graph__fields">
        {FIELDS.map(field => <label class="Graph__field" key={field}>
          <span class="Graph__fieldLabel">{FIELD_LABEL[field]}</span>
          <input
            class="Graph__input" type="text" {...NUMERIC_FIELD} value={drafts[field]}
            aria-invalid={boundsErrors.fields.includes(field) ? 'true' : undefined}
            aria-describedby={id('bounds-hint')}
            onInput={event => setDraftState({ key: viewKey, values: { ...drafts, [field]: event.currentTarget.value }, errors: boundsErrors })}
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
            onInput={event => setTableDraftState({ key: tableKey, values: { ...tableDraft, start: event.currentTarget.value }, errors: tableErrors })} />
        </label>
        <label class="Graph__field">
          <span class="Graph__fieldLabel">{graphText.tableStep}</span>
          <input class="Graph__input" type="text" {...NUMERIC_FIELD} value={tableDraft.step}
            onInput={event => setTableDraftState({ key: tableKey, values: { ...tableDraft, step: event.currentTarget.value }, errors: tableErrors })} />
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
            <caption>{graphLine('tableCaption', { start: tableTexts.start, step: tableTexts.step })}</caption>
            <thead>
              <tr>
                <th scope={SCOPE.col}>{graphText.tableX}</th>
                {plottable.map(fn => <th scope={SCOPE.col} key={fn.id}>{fn.label}</th>)}
              </tr>
            </thead>
            <tbody>
              {tableRowsNow.map((row, at) => <tr key={row.x}>
                <th scope={SCOPE.row}>{xTexts[at]}</th>
                {row.cells.map((cell, index) => <td key={plottable[index]?.id ?? index}>{typeof cell === 'number' ? valueTexts[index]?.[at] : graphText.tableUndefined}</td>)}
              </tr>)}
            </tbody>
          </table>
        </div>}
    </section>
  </section>;
}

/** The grey of a swatch for a row that has no curve. */
const PLAIN = '#767676';
/** Spacing of the lattice the overlap of shaded regions is looked for on, as the overlap summary says it. */
const RELATIONS_OVERLAP_PX = RELATIONS.overlapPx;

const viewKeyOf = (view: Viewport): string => `${view.xMin}|${view.xMax}|${view.yMin}|${view.yMax}`;

/**
 * A bound as text, with the digits its axis needs: a thousandth of the span is the finest difference shown, so x from
 * 1000 to 1000.001 reads 1000 and 1000.001, not 1000 and 1000. Never fewer than six digits.
 */
function boundText(view: Viewport, field: Field): string {
  const span = field.startsWith('x') ? view.xMax - view.xMin : view.yMax - view.yMin;
  return formatNumber(view[field], digitsFor(view[field], span / 1000));
}

function draftsOf(view: Viewport): Record<Field, string> {
  return { xMin: boundText(view, 'xMin'), xMax: boundText(view, 'xMax'), yMin: boundText(view, 'yMin'), yMax: boundText(view, 'yMax') };
}

interface BoundsDraft { readonly key: string; readonly values: Record<Field, string>; readonly errors: { readonly messages: readonly string[]; readonly fields: readonly Field[] } }
interface TableDraft { readonly key: string; readonly values: { readonly start: string; readonly step: string }; readonly errors: readonly string[] }
const NO_BOUNDS_ERRORS = { messages: [], fields: [] } as const;
const NO_TABLE_ERRORS: readonly string[] = [];

function failureText(failure: Failure): string {
  return failure.code === 'budgetExceeded' ? graphText.budget : failure.message;
}

/** One whole turn as written in the calculator's angle unit. */
const turnOf = (angle: Angle): string => (angle === 'degrees' ? '360' : '2pi');

/** The forms the panel's help shows, each a label and an example, with the turn in the calculator's angle unit. */
function syntaxForms(angle: Angle): readonly (readonly [string, string])[] {
  const turn = turnOf(angle);
  return [
    [graphText.syntaxPiecewise, '{x < 0: -x, 0 <= x < 3: x^2, 5}'],
    [graphText.syntaxPath, `(cos(t), sin(t)) : 0 <= t <= ${turn}`],
    [graphText.syntaxPolar, `r = 1 + cos(theta) : 0 <= theta <= ${turn}`],
    [graphText.syntaxCircle, `r = 3 : 0 <= theta <= ${turn}`],
    [graphText.syntaxSum, 'sum(1/k, k, 1, 8)'],
    [graphText.syntaxSequence, 'seq(2n + 1, n, 1, 8)']
  ];
}

function unplottableText(fn: Extract<CompiledFunction, { ok: false }>, angle: Angle): string {
  if (fn.reason === 'notFunction') return fn.label === 'r' ? graphLine('notFunctionRadius', { name: fn.label, turn: turnOf(angle) }) : graphLine('notFunction', { name: fn.label });
  if (fn.reason === 'unsupported' && fn.failure) return graphLine('unsupported', { reason: fn.failure.message });
  if (fn.reason === 'relation') return '';
  return fn.failure ? fn.failure.message : graphText.blankRow;
}

/** "r1", "r1 and r2", "r1, r2 and r3". */
function namesOf(ids: readonly string[], labelOf: (id: string) => string): string {
  const names = ids.map(labelOf);
  return names.length < 2 ? names.join('') : graphLine('namesJoin', { first: names.slice(0, -1).join(', '), last: names[names.length - 1]! });
}

/** The line under the legend about where the shaded regions overlap (#376); `undefined` while it is looked for. */
function overlapText(overlap: Overlap | null | undefined, labelOf: (id: string) => string): string {
  if (!overlap) return graphText.overlapBusy;
  const names = namesOf(overlap.ids, labelOf);
  if (!overlap.found) return graphLine('overlapNone', { names, px: RELATIONS_OVERLAP_PX });
  if (!overlap.witness) return graphLine('overlapUnconfirmed', { names });
  return graphLine('overlapAt', { names, x: overlap.witness.xText, y: overlap.witness.yText });
}

/**
 * How the system asks for contrast (#376): forced colours (the system's own palette), more contrast, or neither. Follows
 * changes while the panel is open.
 */
function useContrast(): Contrast['kind'] {
  const read = (): Contrast['kind'] => {
    if (typeof matchMedia !== 'function') return 'normal';
    if (matchMedia('(forced-colors: active)').matches) return 'forced';
    return matchMedia('(prefers-contrast: more)').matches ? 'more' : 'normal';
  };
  const [kind, setKind] = useState(read);
  useEffect(() => {
    if (typeof matchMedia !== 'function') return;
    const queries = [matchMedia('(forced-colors: active)'), matchMedia('(prefers-contrast: more)')];
    const update = (): void => setKind(read());
    for (const query of queries) query.addEventListener?.('change', update);
    update();
    return () => { for (const query of queries) query.removeEventListener?.('change', update); };
  }, []);
  return kind;
}

const SWATCH = { width: 44, height: 16 } as const;

/**
 * A row's mark in the legend: its line, in its colour and dash, or for an inequality (#376) a patch hatched in the row's own
 * direction under its boundary, dashed when strict and solid when inclusive, as on the canvas. Grey for a row not drawn.
 */
function Swatch({ style, region, angle, dots = false }: { readonly style: CurveStyle | null; readonly region: RelationShape['region']; readonly angle: number; readonly dots?: boolean }) {
  const colour = style ? style.colour : PLAIN;
  const { width, height } = SWATCH;
  if (dots && style) {
    // A sequence is dots, not a line (#363).
    return <svg width={width} height={height} viewBox={`0 0 ${width} ${height}`} focusable="false">
      {[8, 22, 36].map(at => <circle key={at} cx={at} cy={height / 2} r="3.5" fill={colour} />)}
    </svg>;
  }
  if (!style || !region) {
    return <svg width={width} height={height} viewBox={`0 0 ${width} ${height}`} focusable="false">
      <line x1="0" y1={height / 2} x2={width} y2={height / 2} stroke={colour} stroke-width={style?.width ?? 2.5} stroke-dasharray={style ? style.dash.join(' ') : undefined} />
    </svg>;
  }
  return <svg width={width} height={height} viewBox={`0 0 ${width} ${height}`} focusable="false">
    <rect class="Graph__swatchTint" x="0" y="3" width={width} height={height - 3} fill={colour} fill-opacity="0.1" />
    {hatchSegments(width, height - 3, angle, 6).map(([x1, y1, x2, y2], index) =>
      <line key={index} x1={x1} y1={y1 + 3} x2={x2} y2={y2 + 3} stroke={colour} stroke-width="1.25" />)}
    <line x1="0" y1="2" x2={width} y2="2" stroke={colour} stroke-width="2.5" stroke-dasharray={region.strict ? STRICT_DASH.join(' ') : undefined} />
  </svg>;
}

/** Parallel lines `spacing` apart at `angle` degrees (anticlockwise, y down on screen), cut to a width-by-height box. */
function hatchSegments(width: number, height: number, angle: number, spacing: number): [number, number, number, number][] {
  const radians = angle * Math.PI / 180;
  const along = { x: Math.cos(radians), y: -Math.sin(radians) };
  const across = { x: -along.y, y: along.x };
  const reach = Math.hypot(width, height);
  const lines: [number, number, number, number][] = [];
  for (let offset = -Math.ceil(reach / spacing) * spacing; offset <= reach; offset += spacing) {
    const cx = width / 2 + across.x * offset, cy = height / 2 + across.y * offset;
    // Liang-Barsky: the part of the line through (cx, cy) inside the box.
    let low = -reach, high = reach;
    for (const [p, q] of [[-along.x, cx], [along.x, width - cx], [-along.y, cy], [along.y, height - cy]] as const) {
      if (p === 0 || Math.abs(p) < 1e-12) { if (q < 0) { low = 1; high = 0; } continue; }
      const t = q / p;
      if (p < 0) low = Math.max(low, t); else high = Math.min(high, t);
    }
    if (low < high) lines.push([cx + along.x * low, cy + along.y * low, cx + along.x * high, cy + along.y * high]);
  }
  return lines;
}

/** The line under the points filter: what was found, or why nothing is listed yet. */
function pointsStatus(anyFunction: boolean, pending: boolean, found: PointsResult | null, shown: number, filter: PointFilter): string {
  if (!anyFunction) return graphText.pointsNone;
  if (pending || !found) return graphText.pointsBusy;
  if (shown === 0 && (filter === 'all' || filter === 'roots') && found.notes.some(note => note.kind === 'rootBand')) {
    return graphText.pointsBandsFound;
  }
  if (shown === 0) return filter === 'all' ? graphText.pointsEmptyAll : graphText.pointsEmptyKind;
  return shown === 1 ? graphText.pointsCountOne : graphLine('pointsCount', { count: shown });
}

/** The listed points as markers for the canvas, in their curves' styles. */
function markersOf(points: readonly GraphPoint[], chosen: GraphPoint | null, styleIndexOf: (id: string) => number): PointMarker[] {
  return points.map(point => ({
    x: point.x, y: point.y, kind: point.kinds[0]!, style: curveStyle(styleIndexOf(point.ids[0]!)), selected: point.key === chosen?.key
  }));
}

/** A click this close to a marker, in CSS pixels, chooses its point. */
const HIT_PX = 10;

/** The listed point whose marker is nearest the plot-area pixel (px, py), if one is within `HIT_PX`. */
function nearestPoint(points: readonly GraphPoint[], view: Viewport, rect: { width: number; height: number }, px: number, py: number): GraphPoint | null {
  let best: GraphPoint | null = null;
  let distance = HIT_PX;
  for (const point of points) {
    if (point.y < view.yMin || point.y > view.yMax) continue;
    const away = Math.hypot(xToPx(view, rect, point.x) - px, yToPx(view, rect, point.y) - py);
    if (away <= distance) { best = point; distance = away; }
  }
  return best;
}

interface PointListProps {
  readonly id: string;
  readonly label: string;
  readonly points: readonly GraphPoint[];
  readonly chosen: GraphPoint | null;
  readonly busy: boolean;
  readonly nameOf: (point: GraphPoint) => string;
  readonly whereOf: (point: GraphPoint) => string;
  readonly styleOf: (point: GraphPoint) => { readonly colour: string };
  readonly onChoose: (point: GraphPoint) => void;
}

/**
 * The points as a single-select list box: one tab stop, Up and Down (and Home and End) choose the next point and the
 * choice follows them, as does the trace; a click chooses too. The chosen option is the list's active descendant and is
 * kept scrolled into view.
 */
function PointList({ id, label, points, chosen, busy, nameOf, whereOf, styleOf, onChoose }: PointListProps) {
  const list = useRef<HTMLUListElement>(null);
  const index = chosen ? points.findIndex(point => point.key === chosen.key) : -1;
  useLayoutEffect(() => {
    if (index < 0) return;
    list.current?.querySelector<HTMLElement>(`#${CSS.escape(`${id}-${index}`)}`)?.scrollIntoView?.({ block: 'nearest' });
  }, [index, id]);
  const onKeyDown = (event: KeyboardEvent): void => {
    if (event.altKey || event.ctrlKey || event.metaKey) return;
    const last = points.length - 1;
    let next: number;
    switch (event.key) {
      case 'ArrowDown': next = index < 0 ? 0 : Math.min(last, index + 1); break;
      case 'ArrowUp': next = index < 0 ? last : Math.max(0, index - 1); break;
      case 'Home': next = 0; break;
      case 'End': next = last; break;
      case 'Enter': case ' ': next = index < 0 ? 0 : index; break;
      default: return;
    }
    event.preventDefault();
    onChoose(points[next]!);
  };
  return <ul
    ref={list} class="Graph__pointList" role="listbox" tabIndex={0} aria-label={label} aria-busy={busy}
    aria-activedescendant={index >= 0 ? `${id}-${index}` : undefined} onKeyDown={onKeyDown}
  >
    {points.map((point, at) => {
      const where = whereOf(point);
      return <li
        key={point.key} id={`${id}-${at}`} class="Graph__point" role="option" aria-selected={at === index}
        data-kind={point.kinds[0]} onClick={() => onChoose(point)}
      >
        <span class="Graph__pointMark" aria-hidden="true" style={{ borderColor: styleOf(point).colour }} />
        <span class="Graph__pointName">{nameOf(point)}</span>
        <span class="Graph__pointAt">{pointCoordinates(point)}{where ? <span class="Graph__pointWhere">{`, ${where}`}</span> : null}</span>
      </li>;
    })}
  </ul>;
}

// Re-exported so the harness and the workspace can size things from the same constants.
export { CURVE_STYLES, DEFAULT_VIEWPORT, TABLE_LIMIT, TABLE_MIN_STEP, TABLE_ROWS };

const PROBLEM_TEXT: Record<ParameterProblem, 'parameterBound' | 'parameterOrder' | 'parameterBadStep' | 'parameterPositions'> = {
  bound: 'parameterBound', order: 'parameterOrder', step: 'parameterBadStep', positions: 'parameterPositions'
};

interface RangeDraft { readonly key: string; readonly values: { readonly min: string; readonly max: string; readonly step: string }; readonly errors: readonly string[] }

/**
 * One parameter (#363): a slider over its range, a field for an exact value, and the range and step as fields. All of it is
 * native controls, so the keyboard works as it does everywhere: Left and Right (or Down and Up) move one step, Page Up and Page
 * Down ten, Home and End go to the ends. Moving the slider writes the number into the parameter's row; changing the range or step
 * is saved with the graph. A value the row holds outside the range is kept, said so, and shown at the nearest end.
 */
function ParameterControl({ row, spec, onValue, onRange }: {
  readonly row: ParameterRow;
  readonly spec: ParameterSpec;
  readonly onValue: (text: string) => void;
  readonly onRange: (spec: ParameterSpec) => void;
}) {
  const uid = useId();
  const name = row.name;
  const outside = row.value < spec.min || row.value > spec.max;
  const key = `${spec.min}|${spec.max}|${spec.step}`;
  const texts = { min: String(spec.min), max: String(spec.max), step: String(spec.step) };
  const [draftState, setDraftState] = useState<RangeDraft | null>(null);
  const drafts = draftState && draftState.key === key ? draftState.values : texts;
  const errors = draftState && draftState.key === key ? draftState.errors : NO_TABLE_ERRORS;
  const [valueDraft, setValueDraft] = useState<string | null>(null);
  const [valueError, setValueError] = useState('');
  const [applied, setApplied] = useState('');
  const apply = (event: Event): void => {
    event.preventDefault();
    const messages: string[] = [];
    const next = { name, min: spec.min, max: spec.max, step: spec.step };
    for (const field of ['min', 'max', 'step'] as const) {
      if (drafts[field] === texts[field]) continue;
      const parsed = parseNumber(drafts[field]);
      if (parsed.ok) next[field] = tidyFine(parsed.value);
      else messages.push(graphLine('parameterBadNumber', { field: graphText[FIELD_WORD[field]], name, reason: parsed.reason }).trim());
    }
    const problem = messages.length ? null : parameterProblem(next);
    if (problem) messages.push(graphLine(PROBLEM_TEXT[problem], { name }));
    if (messages.length) {
      setDraftState({ key, values: drafts, errors: messages });
      setApplied('');
      return;
    }
    onRange(next);
    setDraftState(null);
    setApplied(graphLine('parameterApplied', { name, min: formatNumber(next.min), max: formatNumber(next.max), step: formatNumber(next.step) }));
  };
  const field = (which: 'min' | 'max' | 'step', label: string) => <label class="Graph__field">
    <span class="Graph__fieldLabel">{label}</span>
    <input
      class="Graph__input" type="text" {...NUMERIC_FIELD} value={drafts[which]}
      aria-invalid={errors.length > 0 ? 'true' : undefined}
      onInput={event => setDraftState({ key, values: { ...drafts, [which]: event.currentTarget.value }, errors })}
    />
  </label>;
  return <div class="Graph__parameter" role="group" aria-label={graphLine('parameterRange', { name })}>
    <label class="Graph__field Graph__field--wide">
      <span class="Graph__fieldLabel">{graphLine('parameterSlider', { name })}: <span class="Graph__parameterValue">{numberText(row.value)}</span></span>
      <input
        class="Graph__range" type="range" min={spec.min} max={spec.max} step={spec.step}
        value={clamp(row.value, spec.min, spec.max)}
        aria-valuetext={graphLine('parameterValue', { name, value: numberText(row.value) })}
        onInput={event => onValue(rowText(name, Number(event.currentTarget.value), spec))}
        onKeyDown={event => {
          // Page Up and Down move ten steps in every browser (the native amount differs between them).
          if (event.key !== 'PageUp' && event.key !== 'PageDown') return;
          event.preventDefault();
          const moved = row.value + (event.key === 'PageUp' ? 10 : -10) * spec.step;
          onValue(rowText(name, clamp(moved, spec.min, spec.max), spec));
        }}
      />
    </label>
    {outside && <p class="Graph__hint" role="status">{graphLine('parameterOutside', { name, value: numberText(row.value) })}</p>}
    <label class="Graph__field">
      <span class="Graph__fieldLabel">{graphLine('parameterField', { name })}</span>
      <input
        class="Graph__input" type="text" {...NUMERIC_FIELD} value={valueDraft ?? numberText(row.value)}
        onInput={event => setValueDraft(event.currentTarget.value)}
        onChange={event => {
          const parsed = parseNumber(event.currentTarget.value);
          if (parsed.ok) { onValue(`${name} = ${parsed.value}`); setValueError(''); }
          else setValueError(graphLine('parameterBadValue', { name, reason: parsed.reason }).trim());
          setValueDraft(null);
        }}
      />
    </label>
    <p class="Graph__errors" role="alert">{valueError}</p>
    <form class="Graph__parameterRange" onSubmit={apply} noValidate>
      {field('min', graphText.parameterMin)}
      {field('max', graphText.parameterMax)}
      {field('step', graphText.parameterStep)}
      <button type="submit" class="Graph__button">{graphText.parameterApply}</button>
    </form>
    <ul class="Graph__errors" role="alert">{errors.map(message => <li key={message}>{message}</li>)}</ul>
    <p class="Graph__notice" role="status">{applied}</p>
  </div>;
}

const FIELD_WORD = { min: 'parameterMin', max: 'parameterMax', step: 'parameterStep' } as const;

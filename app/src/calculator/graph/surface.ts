import { graphLine, graphText } from '../../text/graph';
import type { CompiledFunction, PlottableFunction } from '../plot/compile';
import { traceJob, type PlotEntry } from '../plot/jobs';
import { digitsFor, formatNumber, niceStep, snapToStep } from '../plot/numbers';
import type { GraphPoint } from '../plot/points';
import { pointName } from '../plot/points-text';
import { panByFraction, pxToX, sameViewport, zoomAt, type PlotRect, type Viewport } from '../plot/viewport';
import { followsX, linesOf, nearestOn, nearestRow, placeAbove } from './hit';
import { ease, SpeedMeter, throwOf, type Throw } from './motion';
import { paint, readColour, type DashMemory, type Rgb, type Scene, type SceneDot, type SceneLabel, type SceneNote, type SceneRow, type SceneTable } from './paint';
import { Pacer, Sampling, Turns } from './sampling';
import { written } from './ticks';
import type { GraphSurfaceProps } from './types';
import { homeView, mixView, movedView, nearView, resizedView, stretchedView, viewAround, viewKey, widerView } from './view';

/**
 * The graph as a thing that is touched (#716): it owns the canvas, the view of the moment, the fingers on it and the
 * frames. The component (`GraphSurface.tsx`) hands it the props at every render and shows the little it says back
 * (`Face`). Nothing here is drawn unless something changed; while the view moves, what was sampled last is drawn at
 * the view of the frame and the sampling follows (`sampling.ts`).
 */

/** What the component shows around the canvas. */
export interface Face {
  /** The view is not the home view: the Home button is there. */
  readonly moved: boolean;
  /** The description of the graph, for a screen reader. */
  readonly label: string;
  /** The last thing said: a point, a traced place, the view after a key. */
  readonly live: string;
}

/** How near a finger or the mouse must be, in pixels: to a curve, and to a dot. */
const REACH = { touch: { curve: 16, dot: 22 }, mouse: { curve: 7, dot: 9 } } as const;
/** A pointer that moved less than this, in pixels, has not moved. */
const SLOP = { touch: 7, mouse: 3 } as const;
/** Two taps this near in time and place are a double tap. */
const DOUBLE = { ms: 320, px: 28 } as const;
/** A touch that begins this near the left or right edge of the window is the system's (its Back gesture). */
const EDGE_PX = 20;
/** The keys that move the view. */
const VIEW_KEYS: ReadonlySet<string> = new Set(['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown', '+', '=', '-', '_', '0']);
/** The view is sampled this much wider on every side while it moves, so that a pan uncovers curve and not page. */
const WIDER = 0.3;
const MS = { key: 140, zoom: 220, home: 280, wheel: 130, wheelRest: 160 } as const;
const ZOOM_KEY = 1.5;
const PAN_KEY = 0.1;
const TRIG = /(?<![a-z])(sin|cos|tan|sec|csc|cot)\s*\(/i;
const FALLBACK = { page: [255, 255, 255] as Rgb, ink: [28, 28, 28] as Rgb };

interface Pointer { x: number; y: number; readonly touch: boolean }

/** A dot that can be tapped: a point of the chosen curve, of a table or a sequence, or the end of a piece. */
interface Dot {
  readonly key: string;
  readonly x: number;
  readonly y: number;
  readonly text: string;
  /** The row or table it belongs to. */
  readonly owner: string;
  /** What a screen reader hears. */
  readonly say: string;
}

type Gesture =
  | { readonly kind: 'none' }
  /** A pointer is down and has not moved: a tap in the making. */
  | { readonly kind: 'press'; readonly id: number; readonly x: number; readonly y: number; readonly dot: Dot | null; readonly caught: boolean; readonly shift: boolean }
  | { readonly kind: 'trace'; readonly id: number; readonly x: number; readonly y: number; moved: boolean }
  | { readonly kind: 'pan'; readonly from: Viewport; readonly x: number; readonly y: number }
  | { readonly kind: 'pinch'; readonly from: Viewport; readonly x: number; readonly y: number; readonly spread: number }
  | { readonly kind: 'stretch'; readonly from: Viewport; readonly x: number; readonly y: number; axis: 'x' | 'y' | null };

interface Traced {
  readonly id: string;
  readonly x: number;
  readonly y: number;
  readonly text: string;
  /** Under a finger now. */
  readonly lift: boolean;
}

/** A number with the digits that tell two places `resolution` apart, and no more. */
/** `value` to the power of ten at or below `resolution`. */
function roundAt(value: number, resolution: number): number {
  if (!(resolution > 0) || !Number.isFinite(resolution) || !Number.isFinite(value)) return value;
  const unit = 10 ** Math.floor(Math.log10(resolution));
  return Math.round(value / unit) * unit;
}

function readAt(value: number, resolution: number): string {
  if (!(resolution > 0) || !Number.isFinite(resolution) || !Number.isFinite(value)) return written(formatNumber(value));
  return written(formatNumber(roundAt(value, resolution), 15));
}

/** A coordinate of a dot as people read it: at most five significant digits; a whole number as it is. */
function short(value: number): string {
  if (!Number.isFinite(value) || Number.isInteger(value)) return formatNumber(value, 15);
  const whole = Math.abs(value) >= 1 ? Math.floor(Math.log10(Math.abs(value))) + 1 : 0;
  return formatNumber(value, Math.max(5, whole));
}

/** The engine's own text of a coordinate where it is no longer than that. */
function brief(text: string, value: number): string {
  const cut = short(value);
  return written(cut.length < text.length ? cut : text);
}

const pair = (x: string, y: string): string => graphLine('pointCoordinates', { x, y });

export class Surface {
  private props: GraphSurfaceProps;
  private compiled: readonly CompiledFunction[] = [];
  private signature = '';
  private readonly ctx: CanvasRenderingContext2D | null;
  private readonly pacer: Pacer | null;
  private readonly sampling: Sampling;
  private readonly turns: Turns;
  private readonly observer: ResizeObserver | null;
  private readonly queries: MediaQueryList[];

  /** Size in CSS pixels, and device pixels a CSS pixel. Nothing is drawn before the first measure. */
  private size: PlotRect = { width: 0, height: 0 };
  private dpr = 1;
  private sized = false;
  private view: Viewport = { xMin: -10, xMax: 10, yMin: -10, yMax: 10 };
  /** The view is the home view and follows the size of the graph. */
  private atHome = true;
  /** The view that was last given to the caller, to know its echo from a view of the caller's own. */
  private emitted: Viewport | null | undefined = undefined;

  private readonly pointers = new Map<number, Pointer>();
  private gesture: Gesture = { kind: 'none' };
  private readonly meter = new SpeedMeter();
  private fling: { readonly from: Viewport; readonly start: number; readonly thrown: Throw } | null = null;
  private glide: { readonly from: Viewport; readonly to: Viewport; readonly start: number; readonly ms: number; readonly home: boolean } | null = null;
  private wheelTimer = 0;
  private moving = false;
  private lastTap: { readonly time: number; readonly x: number; readonly y: number } | null = null;

  private trace: Traced | null = null;
  private readonly labels = new Map<string, Dot>();
  private readonly dashes = new Map<string, DashMemory>();
  /** A key moved the view, which is said once it rests. */
  private viewKeyed = false;
  /** The point the keyboard is on. */
  private keyed: string | null = null;
  private live = '';
  private inks = FALLBACK;
  private family = 'sans-serif';
  private type = 12;

  private raf = 0;
  private dirty = false;
  private sampledFor = '';
  private closed = false;

  constructor(private readonly canvas: HTMLCanvasElement, private readonly wrap: HTMLElement, props: GraphSurfaceProps, private readonly onFace: (face: Face) => void) {
    this.props = props;
    this.ctx = canvas.getContext('2d');
    this.pacer = props.schedule ? null : new Pacer();
    const clock = { schedule: props.schedule ?? this.pacer!.schedule, now: props.now ?? this.pacer!.now };
    this.sampling = new Sampling(clock, () => this.sampled());
    this.turns = new Turns(clock);
    canvas.addEventListener('pointerdown', this.down);
    canvas.addEventListener('pointermove', this.move);
    canvas.addEventListener('pointerup', this.up);
    canvas.addEventListener('pointercancel', this.cancel);
    canvas.addEventListener('pointerleave', this.leave);
    canvas.addEventListener('wheel', this.wheel, { passive: false });
    canvas.addEventListener('keydown', this.key);
    this.queries = typeof matchMedia === 'function' ? [matchMedia('(forced-colors: active)'), matchMedia('(prefers-contrast: more)'), matchMedia('(prefers-reduced-motion: reduce)')] : [];
    for (const query of this.queries) query.addEventListener?.('change', this.repaint);
    this.observer = typeof ResizeObserver === 'undefined' ? null : new ResizeObserver(entries => this.measure(entries[entries.length - 1]));
    if (this.observer) {
      // Device pixels where the browser tells them: the canvas then has exactly as many as the screen, at any ratio.
      try { this.observer.observe(wrap, { box: 'device-pixel-content-box' }); } catch { this.observer.observe(wrap); }
    }
    window.addEventListener('resize', this.remeasure);
    this.measure();
  }

  close(): void {
    this.closed = true;
    cancelAnimationFrame(this.raf);
    clearTimeout(this.wheelTimer);
    this.sampling.stop();
    this.turns.cancel();
    this.pacer?.close();
    this.observer?.disconnect();
    window.removeEventListener('resize', this.remeasure);
    for (const query of this.queries) query.removeEventListener?.('change', this.repaint);
    const { canvas } = this;
    canvas.removeEventListener('pointerdown', this.down);
    canvas.removeEventListener('pointermove', this.move);
    canvas.removeEventListener('pointerup', this.up);
    canvas.removeEventListener('pointercancel', this.cancel);
    canvas.removeEventListener('pointerleave', this.leave);
    canvas.removeEventListener('wheel', this.wheel);
    canvas.removeEventListener('keydown', this.key);
  }

  /** The props of a render, and the rows as the engine reads them (`signature` changes when they do). */
  update(props: GraphSurfaceProps, compiled: readonly CompiledFunction[], signature: string): void {
    const before = this.props;
    this.props = props;
    const rowsChanged = signature !== this.signature;
    this.compiled = compiled;
    this.signature = signature;
    const given = props.view, was = before.view;
    const viewChanged = given === null || was === null ? given !== was : !sameViewport(given, was);
    // A view of the caller's own (the edges typed in a menu, a stored view): not the echo of what was just given out.
    const echo = this.emitted !== undefined && (given === null || this.emitted === null ? given === this.emitted : sameViewport(given, this.emitted));
    if (viewChanged && !echo) this.adopt(given);
    if (rowsChanged) {
      // What was read off the old rows is gone; a traced point of a function stays at its x and is read again.
      for (const key of [...this.labels.keys()]) if (!key.startsWith('t:')) this.labels.delete(key);
      this.keyed = null;
      if (this.trace && !compiled.some(row => row.id === this.trace!.id)) this.trace = null;
    }
    if (props.active === false) {
      this.sampling.stop();
      this.turns.cancel();
      this.stopMotion();
    } else this.want();
    this.dirty = true;
    this.ask();
    this.say();
  }

  home(): void {
    if (!this.sized) return;
    const target = this.props.home ?? homeView(this.size);
    this.glideTo(target, MS.home, true);
  }

  fit(): void {
    const places: { x: number; y: number }[] = [];
    for (const table of this.props.points ?? []) if (table.visible) places.push(...table.points);
    for (const point of this.sampling.found?.result.points ?? []) places.push(point);
    for (const row of this.props.rows) {
      const entry = row.visible ? this.sampling.entries.get(row.id) : undefined;
      for (const term of entry?.sequence?.terms ?? []) places.push({ x: term.n, y: term.y });
    }
    const target = viewAround(places);
    if (target && this.sized) this.glideTo(target, MS.home, false);
  }

  /** Goes to where all the points of a table are, if none of them is in the view. The view it goes to, or null. */
  reach(id: string): Viewport | null {
    const table = this.props.points?.find(candidate => candidate.id === id);
    if (!table?.visible || !this.sized) return null;
    const view = this.glide ? this.glide.to : this.view;
    const seen = (point: { readonly x: number; readonly y: number }): boolean =>
      point.x >= view.xMin && point.x <= view.xMax && point.y >= view.yMin && point.y <= view.yMax;
    const target = table.points.some(seen) ? null : viewAround(table.points);
    if (target) this.glideTo(target, MS.home, false);
    return target;
  }

  // Size

  private readonly remeasure = (): void => this.measure();
  private readonly repaint = (): void => { this.dirty = true; this.ask(); };

  private measure(entry?: ResizeObserverEntry): void {
    if (this.closed) return;
    const box = this.wrap.getBoundingClientRect();
    const width = box.width, height = box.height;
    if (!(width >= 8 && height >= 8)) return;
    const ratio = window.devicePixelRatio || 1;
    // The browser's own count of device pixels, when it has one that agrees with its ratio (an emulated ratio gives CSS pixels here).
    const box0 = entry?.devicePixelContentBoxSize?.[0];
    const device = box0 && Math.abs(box0.inlineSize - width * ratio) <= 1.5 && Math.abs(box0.blockSize - height * ratio) <= 1.5 ? box0 : null;
    const wide = device ? device.inlineSize : Math.round(width * ratio), tall = device ? device.blockSize : Math.round(height * ratio);
    const next = { width, height };
    const same = this.sized && next.width === this.size.width && next.height === this.size.height && this.canvas.width === wide && this.canvas.height === tall;
    if (same) return;
    const before = this.size;
    this.size = next;
    this.dpr = wide / width;
    if (this.canvas.width !== wide) this.canvas.width = wide;
    if (this.canvas.height !== tall) this.canvas.height = tall;
    if (!this.sized) {
      this.sized = true;
      this.atHome = this.props.view === null;
      this.view = this.props.view ?? homeView(next);
    } else if (before.width !== next.width || before.height !== next.height) {
      this.stopMotion();
      if (this.atHome && !this.props.home) this.view = homeView(next);
      else {
        this.view = resizedView(this.view, before, next);
        this.emit();
      }
    }
    this.want();
    // Drawn at once: a canvas that changed its size is empty, and must not be seen so.
    this.draw();
    this.say();
  }

  // The view

  private adopt(view: Viewport | null): void {
    this.stopMotion();
    this.emitted = undefined;
    this.atHome = view === null;
    if (this.sized) this.view = view ?? homeView(this.size);
    else if (view) this.view = view;
  }

  private homeTarget(): Viewport { return this.props.home ?? homeView(this.size); }

  /** Gives the caller the view it should keep: null for the home view. */
  private emit(): void {
    if (!this.sized) return;
    this.atHome = !this.props.home && nearView(this.view, homeView(this.size), this.size);
    const next = this.atHome ? null : this.view;
    const given = this.props.view;
    const same = next === null || given === null ? next === given : sameViewport(next, given);
    this.emitted = next;
    if (!same) this.props.onView(next);
  }

  private setView(view: Viewport): void {
    if (sameViewport(view, this.view)) return;
    this.view = view;
    this.dirty = true;
    this.ask();
  }

  private reduced(): boolean { return this.queries[2]?.matches === true; }

  private glideTo(to: Viewport, ms: number, home: boolean): void {
    this.fling = null;
    if (this.reduced() || ms <= 0) {
      this.glide = null;
      this.setView(to);
      if (home) this.atHome = !this.props.home;
      this.restIfStill();
      return;
    }
    this.glide = { from: this.view, to, start: performance.now(), ms, home };
    this.setMoving();
    this.ask();
  }

  private stopMotion(): void {
    this.fling = null;
    this.glide = null;
    clearTimeout(this.wheelTimer);
    this.wheelTimer = 0;
    if (this.gesture.kind === 'pan' || this.gesture.kind === 'pinch' || this.gesture.kind === 'stretch') this.gesture = { kind: 'none' };
    if (this.moving) {
      this.moving = false;
      if (this.pacer) this.pacer.moving = false;
    }
  }

  private isMoving(): boolean {
    const kind = this.gesture.kind;
    return kind === 'pan' || kind === 'pinch' || kind === 'stretch' || this.fling !== null || this.glide !== null || this.wheelTimer !== 0;
  }

  /** Keeps the pace of the sampling with whether the view moves; when it comes to rest, the caller hears of the view. */
  private setMoving(): void {
    const moving = this.isMoving();
    if (moving === this.moving) return;
    this.moving = moving;
    if (this.pacer) this.pacer.moving = moving;
    if (!moving) this.rest();
    this.mark();
  }

  private restIfStill(): void {
    if (this.isMoving()) { this.setMoving(); return; }
    if (this.moving) this.setMoving(); else this.rest();
  }

  private rest(): void {
    this.emit();
    this.want();
    // After a key the new view is said: there was no hand on the picture to feel it move.
    if (this.viewKeyed) {
      this.viewKeyed = false;
      this.live = graphLine('surfaceView', this.boundsText());
    }
    this.say();
    this.dirty = true;
    this.ask();
  }

  // Sampling

  private want(): void {
    if (!this.sized || this.props.active === false) return;
    const key = `${this.signature}|${viewKey(this.view)}|${this.size.width}|${this.size.height}|${this.moving ? 1 : 0}`;
    if (key === this.sampledFor) return;
    this.sampledFor = key;
    const columns = Math.max(1, Math.floor(this.size.width)), height = Math.max(1, this.size.height);
    this.sampling.want({ rows: this.compiled, signature: this.signature, spec: { view: this.moving ? widerView(this.view, WIDER) : this.view, columns, height }, moving: this.moving });
    this.mark();
  }

  /** Something was sampled: a row, or the points. */
  private sampled(): void {
    if (this.closed) return;
    if (this.trace) this.retrace();
    this.dirty = true;
    this.ask();
    this.mark();
    if (!this.sampling.busy) this.say();
  }

  /** For the browser tests: whether everything is drawn, and which rows have a line or dots on the picture. */
  private mark(): void {
    this.canvas.dataset.render = this.moving || this.sampling.busy ? 'pending' : 'done';
    this.canvas.dataset.drawn = this.drawnEntries().filter(entry => (entry.curve && !entry.curve.coarse) || (entry.relation && !entry.relation.coarse)
      || (entry.path && !entry.path.coarse) || entry.sequence).map(entry => entry.id).join(' ');
  }

  // Frames

  private ask(): void {
    if (!this.raf && !this.closed) this.raf = requestAnimationFrame(this.frame);
  }

  private readonly frame = (): void => {
    this.raf = 0;
    const now = performance.now();
    if (this.fling) {
      const { dx, dy, done } = this.fling.thrown.at(now - this.fling.start);
      this.setView(movedView(this.fling.from, this.size, 0, 0, dx, dy));
      if (done) this.fling = null;
    }
    if (this.glide) {
      const share = (now - this.glide.start) / this.glide.ms;
      this.setView(share >= 1 ? this.glide.to : mixView(this.glide.from, this.glide.to, ease(share)));
      if (share >= 1) this.glide = null;
    }
    this.want();
    if (this.dirty) this.draw();
    if (this.moving) this.say();
    if (this.fling || this.glide) this.ask();
    else this.setMoving();
  };

  private draw(): void {
    const { ctx } = this;
    if (!ctx || !this.sized) return;
    this.dirty = false;
    if (!this.moving) this.look();
    paint(ctx, this.scene(), this.dpr);
  }

  /** The colours and the type around the graph, as the styles give them. */
  private look(): void {
    const style = getComputedStyle(this.canvas);
    this.inks = { page: readColour(style.backgroundColor) ?? FALLBACK.page, ink: readColour(style.color) ?? FALLBACK.ink };
    this.family = style.fontFamily || 'sans-serif';
    const size = parseFloat(style.fontSize);
    this.type = Number.isFinite(size) ? Math.max(11, size) : 12;
  }

  private colourOf(id: string): number {
    return this.props.rows.find(row => row.id === id)?.colour ?? this.props.points?.find(table => table.id === id)?.colour ?? 0;
  }

  private drawnEntries(): PlotEntry[] {
    const entries: PlotEntry[] = [];
    for (const row of this.props.rows) {
      const entry = row.visible ? this.sampling.entries.get(row.id) : undefined;
      if (entry) entries.push(entry);
    }
    return entries;
  }

  private scene(): Scene {
    const { props } = this;
    const rows: SceneRow[] = [];
    const notes: SceneNote[] = [];
    for (const row of props.rows) {
      const entry = row.visible ? this.sampling.entries.get(row.id) : undefined;
      if (!entry) continue;
      if (entry.curve?.coarse || entry.relation?.coarse || entry.path?.coarse) notes.push({ text: graphText.surfaceTooFine, colour: row.colour });
      else if (entry.failure?.code === 'budgetExceeded') notes.push({ text: graphText.surfaceTooLong, colour: row.colour });
      else rows.push({ entry, colour: row.colour, chosen: row.id === props.chosen });
    }
    const tables: SceneTable[] = (props.points ?? []).filter(table => table.visible).map(table => ({ points: table.points, colour: table.colour, chosen: table.id === props.chosen }));
    const dots: SceneDot[] = this.pointDots().map(dot => ({ x: dot.x, y: dot.y, colour: this.colourOf(dot.owner), open: this.labels.has(dot.key) }));
    const labels: SceneLabel[] = [...this.labels.values()].map(dot => ({ x: dot.x, y: dot.y, text: dot.text }));
    const trace = this.trace;
    const contrast = this.queries[0]?.matches ? 'forced' : this.queries[1]?.matches ? 'more' : 'normal';
    return {
      width: this.size.width, height: this.size.height, view: this.view, theme: props.theme, page: this.inks.page, ink: this.inks.ink,
      family: this.family, type: this.type, contrast, angles: this.angleAxis(), rows, tables, dots, labels,
      trace: trace ? { x: trace.x, y: trace.y, text: trace.text, colour: this.colourOf(trace.id), lift: trace.lift } : null, notes, dashes: this.dashes
    };
  }

  /** Angles along x, in multiples of pi or of 90 degrees: when every row that is drawn is a trigonometric function of x, and no table is. */
  private angleAxis(): 'pi' | 'degrees' | null {
    if (this.props.points?.some(table => table.visible && table.points.length)) return null;
    const drawn = this.compiled.filter(row => row.ok || row.relation || row.path || row.sequence);
    if (!drawn.length || !drawn.every(row => row.ok && !row.region && TRIG.test(row.text))) return null;
    return this.props.angle === 'radians' ? 'pi' : 'degrees';
  }

  // Points

  /** The points found on the curves that are shown as dots: those of the chosen row, and any with its label open or the keyboard on it. */
  private shownPoints(): GraphPoint[] {
    const chosen = this.props.chosen;
    return (this.sampling.found?.result.points ?? []).filter(point => (chosen !== null && point.ids.includes(chosen)) || this.labels.has(`p:${point.key}`));
  }

  /** A row as it is said: the name it gives itself (`f(x)`), or else what is written in it. */
  private labelOf = (id: string): string => {
    const row = this.compiled.find(candidate => candidate.id === id);
    if (!row) return id;
    const bare = (text: string): string => text.replace(/\s+/g, '');
    return bare(row.text).startsWith(bare(row.label)) ? row.label : row.text;
  };

  private dotOf(point: GraphPoint): Dot {
    const chosen = this.props.chosen;
    const x = brief(point.xText, point.x), y = brief(point.yText, point.y);
    return {
      key: `p:${point.key}`, x: point.x, y: point.y, text: pair(x, y), owner: chosen !== null && point.ids.includes(chosen) ? chosen : point.ids[0]!,
      say: graphLine('surfacePoint', { what: pointName(point, this.labelOf), x, y })
    };
  }

  private pointDots(): Dot[] { return this.shownPoints().map(point => this.dotOf(point)); }

  /** Everything that a tap can open, the points of the curves first. */
  private dots(): Dot[] {
    const dots = this.pointDots();
    const xUnit = (this.view.xMax - this.view.xMin) / this.size.width / 10, yUnit = (this.view.yMax - this.view.yMin) / this.size.height / 10;
    const plain = (key: string, owner: string, x: number, y: number, exact: boolean): Dot => {
      const text = exact ? pair(written(short(x)), written(short(y))) : pair(written(short(roundAt(x, xUnit))), written(short(roundAt(y, yUnit))));
      return { key, x, y, text, owner, say: graphLine('surfacePlace', { row: this.labelOf(owner), x: text.slice(1, text.indexOf(',')), y: text.slice(text.indexOf(',') + 2, -1) }) };
    };
    for (const table of this.props.points ?? []) {
      if (!table.visible) continue;
      for (const [index, point] of table.points.entries()) dots.push(plain(`t:${table.id}:${index}:${point.x}:${point.y}`, table.id, point.x, point.y, true));
    }
    for (const entry of this.drawnEntries()) {
      for (const term of entry.sequence?.terms ?? []) dots.push(plain(`s:${entry.id}:${term.n}`, entry.id, term.n, term.y, true));
      for (const mark of [...(entry.marks?.marks ?? []), ...(entry.path?.ends ?? [])]) dots.push(plain(`e:${entry.id}:${mark.x}:${mark.y}`, entry.id, mark.x, mark.y, false));
    }
    return dots;
  }

  private dotAt(x: number, y: number, reach: number): Dot | null {
    let best: Dot | null = null;
    let least = reach;
    const sx = this.size.width / (this.view.xMax - this.view.xMin), sy = this.size.height / (this.view.yMax - this.view.yMin);
    for (const dot of this.dots()) {
      const away = Math.hypot((dot.x - this.view.xMin) * sx - x, (this.view.yMax - dot.y) * sy - y);
      if (away <= least) { best = dot; least = away; }
    }
    return best;
  }

  private toggle(dot: Dot): void {
    if (this.labels.has(dot.key)) this.labels.delete(dot.key);
    else {
      this.labels.set(dot.key, dot);
      this.tell(dot.say);
    }
    if (dot.owner !== this.props.chosen) this.props.onChoose(dot.owner);
    this.dirty = true;
    this.ask();
  }

  // Tracing

  private traceAt(id: string, px: number, py: number, lift: boolean): void {
    const entry = this.sampling.entries.get(id);
    if (!entry) return;
    const xUnit = (this.view.xMax - this.view.xMin) / this.size.width, yUnit = (this.view.yMax - this.view.yMin) / this.size.height;
    if (!followsX(entry)) {
      const near = nearestOn(entry, this.view, this.size, px, py);
      if (near) this.trace = { id, x: near.x, y: near.y, text: pair(readAt(near.x, xUnit), readAt(near.y, yUnit)), lift };
      return;
    }
    // A point of the curve that is under the finger takes it: the root itself, not a place beside it.
    const snap = (this.sampling.found?.result.points ?? []).filter(point => point.ids.includes(id))
      .map(point => ({ point, away: Math.abs((point.x - this.view.xMin) / xUnit - px) })).filter(({ away }) => away <= 8).sort((a, b) => a.away - b.away)[0];
    if (snap) {
      this.trace = { id, x: snap.point.x, y: snap.point.y, text: pair(brief(snap.point.xText, snap.point.x), brief(snap.point.yText, snap.point.y)), lift };
      return;
    }
    const step = niceStep(xUnit, 'down');
    const place = placeAbove(entry, snapToStep(pxToX(this.view, this.size, px), step));
    if (!place) return;
    this.trace = { id, x: place.x, y: place.y, text: pair(readAt(place.x, xUnit), readAt(place.y, yUnit)), lift };
    this.readExactly(id, place.x, step, yUnit);
  }

  /** The value of the function itself at the traced x replaces the one read off the sampled curve, when it is in. */
  private readExactly(id: string, x: number, step: number, yUnit: number): void {
    const fn = this.compiled.find((row): row is PlottableFunction => row.ok && row.id === id);
    if (!fn) return;
    const xUnit = (this.view.xMax - this.view.xMin) / this.size.width;
    this.turns.run(() => traceJob(fn, x, step), result => {
      const trace = this.trace;
      if (!trace || trace.id !== id || trace.x !== x || typeof result.value !== 'number') return;
      const text = pair(readAt(x, xUnit), readAt(result.value, yUnit));
      if (text === trace.text) return;
      this.trace = { ...trace, text };
      this.dirty = true;
      this.ask();
    });
  }

  /** After the rows were sampled again: the traced point of a function is on the new curve, at the x it had. */
  private retrace(): void {
    const trace = this.trace;
    if (!trace || this.gesture.kind === 'trace') return;
    const entry = this.sampling.entries.get(trace.id);
    if (!entry || !followsX(entry)) return;
    const place = placeAbove(entry, trace.x);
    if (!place || place.x !== trace.x) { this.trace = null; return; }
    if (place.y === trace.y) return;
    const xUnit = (this.view.xMax - this.view.xMin) / this.size.width, yUnit = (this.view.yMax - this.view.yMin) / this.size.height;
    this.trace = { ...trace, y: place.y, text: pair(readAt(place.x, xUnit), readAt(place.y, yUnit)) };
    this.readExactly(trace.id, place.x, niceStep(xUnit, 'down'), yUnit);
  }

  // Pointers

  private at(event: { readonly clientX: number; readonly clientY: number }): { x: number; y: number } {
    const box = this.canvas.getBoundingClientRect();
    return { x: event.clientX - box.left, y: event.clientY - box.top };
  }

  private two(): [Pointer, Pointer] | null {
    const [first, second] = [...this.pointers.values()];
    return first && second ? [first, second] : null;
  }

  private startPinch(): void {
    const pair = this.two();
    if (!pair) return;
    const [a, b] = pair;
    this.fling = null;
    this.glide = null;
    // A first finger that came down on a curve was the first of two, not a trace.
    if (this.gesture.kind === 'trace') {
      this.trace = null;
      this.dirty = true;
    }
    this.gesture = { kind: 'pinch', from: this.view, x: (a.x + b.x) / 2, y: (a.y + b.y) / 2, spread: Math.hypot(a.x - b.x, a.y - b.y) };
    this.setMoving();
  }

  private startPan(x: number, y: number): void {
    this.meter.reset();
    this.meter.add(performance.now(), x, y);
    this.gesture = { kind: 'pan', from: this.view, x, y };
    this.canvas.dataset.hand = 'hold';
    this.setMoving();
  }

  private readonly down = (event: PointerEvent): void => {
    if (!this.sized || (event.pointerType === 'mouse' && event.button !== 0)) return;
    const touch = event.pointerType !== 'mouse';
    if (event.pointerType === 'touch' && (event.clientX < EDGE_PX || event.clientX > window.innerWidth - EDGE_PX)) return;
    if (this.pointers.size >= 2) return;
    const { x, y } = this.at(event);
    try { this.canvas.setPointerCapture(event.pointerId); } catch { /* a pointer that is already gone */ }
    this.pointers.set(event.pointerId, { x, y, touch });
    const caught = this.fling !== null || this.glide !== null;
    this.viewKeyed = false;
    this.fling = null;
    this.glide = null;
    if (this.pointers.size === 2) { this.startPinch(); return; }
    const reach = touch ? REACH.touch : REACH.mouse;
    const dot = this.dotAt(x, y, reach.dot);
    const near = dot || caught ? null : nearestRow(this.drawnEntries(), this.view, this.size, x, y, reach.curve, this.props.chosen);
    if (near && !event.shiftKey) {
      this.gesture = { kind: 'trace', id: event.pointerId, x, y, moved: false };
      if (near.id !== this.props.chosen) this.props.onChoose(near.id);
      this.traceAt(near.id, x, y, touch);
      this.dirty = true;
      this.ask();
    } else this.gesture = { kind: 'press', id: event.pointerId, x, y, dot, caught, shift: event.shiftKey && !touch };
    this.setMoving();
  };

  private readonly move = (event: PointerEvent): void => {
    const pointer = this.pointers.get(event.pointerId);
    const { x, y } = this.at(event);
    if (!pointer) {
      if (event.pointerType === 'mouse' && this.gesture.kind === 'none' && this.sized) this.hover(x, y);
      return;
    }
    pointer.x = x;
    pointer.y = y;
    const gesture = this.gesture;
    const slop = pointer.touch ? SLOP.touch : SLOP.mouse;
    switch (gesture.kind) {
      case 'press':
        if (Math.hypot(x - gesture.x, y - gesture.y) < slop) return;
        if (gesture.shift) {
          this.gesture = { kind: 'stretch', from: this.view, x: gesture.x, y: gesture.y, axis: null };
          this.setMoving();
        } else if (gesture.dot && !gesture.caught && linesOf(this.sampling.entries.get(gesture.dot.owner) ?? null).length > 0) {
          // A dot is on its curve: a finger that begins on it and moves on traces that curve.
          const id = gesture.dot.owner;
          this.gesture = { kind: 'trace', id: gesture.id, x: gesture.x, y: gesture.y, moved: true };
          if (id !== this.props.chosen) this.props.onChoose(id);
          this.traceAt(id, x, y, pointer.touch);
          this.dirty = true;
          this.ask();
        } else this.startPan(x, y);
        return;
      case 'trace': {
        if (!gesture.moved && Math.hypot(x - gesture.x, y - gesture.y) < slop) return;
        gesture.moved = true;
        if (this.trace) this.traceAt(this.trace.id, x, y, pointer.touch);
        this.dirty = true;
        this.ask();
        return;
      }
      case 'pan':
        this.meter.add(performance.now(), x, y);
        this.setView(movedView(gesture.from, this.size, gesture.x, gesture.y, x, y));
        return;
      case 'pinch': {
        const pair = this.two();
        if (!pair) return;
        const [a, b] = pair;
        const spread = Math.hypot(a.x - b.x, a.y - b.y);
        const scale = gesture.spread > 12 && spread > 12 ? spread / gesture.spread : 1;
        this.setView(movedView(gesture.from, this.size, gesture.x, gesture.y, (a.x + b.x) / 2, (a.y + b.y) / 2, scale));
        return;
      }
      case 'stretch': {
        const dx = x - gesture.x, dy = y - gesture.y;
        gesture.axis ??= Math.abs(dx) >= Math.abs(dy) ? 'x' : 'y';
        // To the right or up pulls the axis apart.
        const factor = Math.exp((gesture.axis === 'x' ? dx : -dy) / 160);
        this.setView(stretchedView(gesture.from, this.size, gesture.axis, factor, gesture.x, gesture.y));
        return;
      }
      default:
    }
  };

  private readonly up = (event: PointerEvent): void => this.lift(event, false);
  private readonly cancel = (event: PointerEvent): void => this.lift(event, true);
  private readonly leave = (): void => { if (this.gesture.kind === 'none') delete this.canvas.dataset.hand; };

  private lift(event: PointerEvent, cancelled: boolean): void {
    const pointer = this.pointers.get(event.pointerId);
    if (!pointer) return;
    this.pointers.delete(event.pointerId);
    const gesture = this.gesture;
    const now = performance.now();
    const { x, y } = this.at(event);
    delete this.canvas.dataset.hand;
    if (gesture.kind === 'pinch') {
      // The finger that stays goes on as a pan, from the view as it is: nothing jumps, and a finger that lands again pinches from here.
      const [rest] = [...this.pointers.values()];
      if (rest) this.startPan(rest.x, rest.y);
      else this.gesture = { kind: 'none' };
      this.setMoving();
      return;
    }
    this.gesture = { kind: 'none' };
    if (gesture.kind === 'pan') {
      const thrown = cancelled || this.reduced() ? null : throwOf(this.meter.at(now));
      if (thrown) {
        this.fling = { from: this.view, start: now, thrown };
        this.ask();
      }
    } else if (gesture.kind === 'press') {
      if (!cancelled && !gesture.caught) this.tap(x, y, now, gesture.dot);
    } else if (gesture.kind === 'trace') {
      if (this.trace) {
        this.trace = { ...this.trace, lift: false };
        this.tell(graphLine('surfacePlace', { row: this.labelOf(this.trace.id), x: this.trace.text.slice(1, this.trace.text.indexOf(',')), y: this.trace.text.slice(this.trace.text.indexOf(',') + 2, -1) }));
      }
      if (!cancelled && !gesture.moved) this.tap(x, y, now, null, true);
      this.dirty = true;
      this.ask();
    }
    this.setMoving();
  }

  /** A pointer came down and went up where it was. `onCurve`: it had touched a curve, whose traced point stays. */
  private tap(x: number, y: number, time: number, dot: Dot | null, onCurve = false): void {
    const last = this.lastTap;
    if (last && time - last.time < DOUBLE.ms && Math.hypot(x - last.x, y - last.y) < DOUBLE.px) {
      this.lastTap = null;
      this.glideTo(zoomAt(this.view, 2, x / this.size.width, y / this.size.height).viewport, MS.zoom, false);
      return;
    }
    this.lastTap = { time, x, y };
    if (dot) { this.toggle(dot); return; }
    if (onCurve) return;
    if (this.trace || this.labels.size) {
      this.trace = null;
      this.labels.clear();
      this.keyed = null;
      this.dirty = true;
      this.ask();
    }
  }

  private hover(x: number, y: number): void {
    const over = this.dotAt(x, y, REACH.mouse.dot) ?? nearestRow(this.drawnEntries(), this.view, this.size, x, y, REACH.mouse.curve);
    if (over) this.canvas.dataset.hand = 'point'; else delete this.canvas.dataset.hand;
  }

  private readonly wheel = (event: WheelEvent): void => {
    if (!this.sized) return;
    event.preventDefault();
    const { x, y } = this.at(event);
    const lines = event.deltaMode === 1 ? 33 : event.deltaMode === 2 ? this.size.height : 1;
    const delta = event.deltaY * lines;
    if (delta === 0) return;
    // A pinch on a trackpad comes as a wheel with Control held, in small steps; the wheel of a mouse in notches.
    const factor = Math.exp(-delta * (event.ctrlKey ? 0.01 : 0.0016));
    const from = this.glide ? this.glide.to : this.view;
    const target = zoomAt(from, factor, x / this.size.width, y / this.size.height).viewport;
    this.fling = null;
    clearTimeout(this.wheelTimer);
    this.wheelTimer = window.setTimeout(() => { this.wheelTimer = 0; this.setMoving(); }, MS.wheelRest);
    if (Math.abs(delta) >= 40 && !event.ctrlKey && !this.reduced()) this.glide = { from: this.view, to: target, start: performance.now(), ms: MS.wheel, home: false };
    else {
      this.glide = null;
      this.setView(target);
    }
    this.setMoving();
    this.ask();
  };

  // Keys

  private readonly key = (event: KeyboardEvent): void => {
    if (event.ctrlKey || event.metaKey || event.altKey || !this.sized) return;
    const from = this.glide ? this.glide.to : this.view;
    const pan = event.shiftKey ? 0.5 : PAN_KEY;
    if (VIEW_KEYS.has(event.key)) this.viewKeyed = true;
    switch (event.key) {
      case 'ArrowLeft': this.glideTo(panByFraction(from, -pan, 0), MS.key, false); break;
      case 'ArrowRight': this.glideTo(panByFraction(from, pan, 0), MS.key, false); break;
      case 'ArrowUp': this.glideTo(panByFraction(from, 0, pan), MS.key, false); break;
      case 'ArrowDown': this.glideTo(panByFraction(from, 0, -pan), MS.key, false); break;
      case '+': case '=': this.glideTo(zoomAt(from, ZOOM_KEY).viewport, MS.key, false); break;
      case '-': case '_': this.glideTo(zoomAt(from, 1 / ZOOM_KEY).viewport, MS.key, false); break;
      case '0': this.home(); break;
      case 'n': case 'N': case 'p': case 'P':
        this.step(event.key === 'n' ? 1 : -1, true);
        break;
      case 'Tab':
        // Through the points; past the last one, on to what comes after the graph.
        if (!this.step(event.shiftKey ? -1 : 1, false)) return;
        break;
      case 'Escape':
        if (!this.trace && !this.labels.size) return;
        this.trace = null;
        this.labels.clear();
        this.keyed = null;
        this.dirty = true;
        this.ask();
        break;
      default: return;
    }
    event.preventDefault();
  };

  /** Moves the keyboard to the next point along x, or the one before. False when there is none that way (`around`: then on from the other end). */
  private step(by: 1 | -1, around: boolean): boolean {
    const chosen = this.props.chosen;
    const found = this.sampling.found?.result.points ?? [];
    // The terms of a sequence and the points of a table are walked as the points of a curve are.
    const all = [...found.map(point => ({ dot: this.dotOf(point), ids: point.ids as readonly string[] })),
      ...this.dots().filter(dot => /^[st]:/.test(dot.key)).map(dot => ({ dot, ids: [dot.owner] as readonly string[] }))];
    const own = chosen === null ? [] : all.filter(({ ids }) => ids.includes(chosen));
    const list = (own.length ? own : all).map(({ dot }) => dot).sort((a, b) => a.x - b.x || a.y - b.y);
    if (!list.length) {
      if (around) this.tell(graphText.surfaceNoPoints);
      return false;
    }
    const at = list.findIndex(dot => dot.key === this.keyed);
    let next = at < 0 ? (by === 1 ? 0 : around ? list.length - 1 : -1) : at + by;
    if (next < 0 || next >= list.length) {
      if (!around) {
        if (this.keyed) this.labels.delete(this.keyed);
        this.keyed = null;
        this.dirty = true;
        this.ask();
        return false;
      }
      next = (next + list.length) % list.length;
    }
    const point = list[next]!, dot = point;
    this.viewKeyed = false;
    if (this.keyed) this.labels.delete(this.keyed);
    this.keyed = dot.key;
    this.labels.set(dot.key, dot);
    this.tell(dot.say);
    // A point that is out of sight is brought to the middle along the axis it is out of. The other axis stays: the walk
    // then ends with the points it began with, and does not go on along a curve that has no end.
    const outX = point.x < this.view.xMin || point.x > this.view.xMax, outY = point.y < this.view.yMin || point.y > this.view.yMax;
    if (outX || outY) {
      const dx = outX ? point.x - (this.view.xMin + this.view.xMax) / 2 : 0, dy = outY ? point.y - (this.view.yMin + this.view.yMax) / 2 : 0;
      this.glideTo({ xMin: this.view.xMin + dx, xMax: this.view.xMax + dx, yMin: this.view.yMin + dy, yMax: this.view.yMax + dy }, MS.key, false);
    }
    this.dirty = true;
    this.ask();
    return true;
  }

  // Words

  private tell(text: string): void {
    this.live = text;
    this.say();
  }

  private boundsText(): Record<string, string> {
    const { view } = this;
    const x = (value: number): string => written(formatNumber(value, digitsFor(value, (view.xMax - view.xMin) / 1000, 3)));
    const y = (value: number): string => written(formatNumber(value, digitsFor(value, (view.yMax - view.yMin) / 1000, 3)));
    return { xMin: x(view.xMin), xMax: x(view.xMax), yMin: y(view.yMin), yMax: y(view.yMax) };
  }

  private lastFace = '';
  private face: Face | null = null;

  private say(): void {
    if (!this.sized || this.closed) return;
    if (this.moving && this.face) {
      // While the view moves only Home comes and goes; the words wait until it rests.
      const moved = !nearView(this.view, this.homeTarget(), this.size);
      if (moved !== this.face.moved) { this.face = { ...this.face, moved }; this.lastFace = ''; this.onFace(this.face); }
      return;
    }
    const names = this.props.rows.filter(row => row.visible && this.compiled.some(fn => fn.id === row.id && (fn.ok || fn.relation || fn.path || fn.sequence))).map(row => row.text);
    const bounds = this.boundsText();
    const face: Face = {
      moved: !nearView(this.view, this.homeTarget(), this.size),
      label: names.length ? graphLine('surfaceLabel', { rows: names.join(', '), ...bounds }) : graphLine('surfaceLabelEmpty', bounds),
      live: this.live
    };
    this.canvas.dataset.view = JSON.stringify(this.view);
    const key = JSON.stringify(face);
    if (key === this.lastFace) return;
    this.lastFace = key;
    this.face = face;
    this.onFace(face);
  }
}

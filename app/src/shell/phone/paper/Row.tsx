// One line of the scratch paper (#721). The one being written has the caret, which a tap puts where the finger is. An
// older one gives its pieces to be written again by a tap; held, it is taken up again where the finger is.
import { useLayoutEffect, useMemo, useRef } from 'preact/hooks';
import { mathElement, speak } from '../../../render/math';
import { fill } from '../../../text/trainer';
import { paperText } from '../../../text/trainer-paper';
import { hiddenSides } from '../finish';
import { UNITS, Written } from './Ink';
import { drawn, last, read, ROOT, tall, type Line, type Piece } from './line';
import { aimAt, standOf, type Aim } from './places';

/** How far a finger may slip and still have tapped: farther, and the phone scrolls. */
export const SLIP_PX = 15;
/** How long a finger rests on a line before it is taken up, and how far it moves before it does not rest. After a finger, its click is nobody's. */
const HOLD_MS = 450, REST_PX = 8, CLICK_MS = 700;
/** What stays in sight beside the caret in a line that runs on past the screen. */
const BESIDE = 28;
const OVERFLOW = 'data-overflow';

/** Taller than a line of letters: a fraction, an integral, or ink that reaches as far. Its line has more room over and under it. */
const high = ({ node, ink }: Piece): boolean => node ? tall(node) : !!ink && ink.ink.some(stroke => stroke.some((value, at) => at % 2 === 1 && Math.abs(value) > 17 * UNITS));
export const said = (pieces: readonly Piece[]): string => pieces.map(piece => piece.node ? speak(piece.node) : paperText.ink).join(' ') || paperText.empty;

export function Drawn({ piece }: { piece: Piece }) {
  if (!piece.node) return piece.ink ? <Written ink={piece.ink} /> : null;
  return <span class="Math Math--inline">{mathElement(drawn(piece.node), { display: true, label: speak(piece.node) })}</span>;
}

/** Puts the caret at a point of the screen, for a touch that the paper hears of elsewhere. */
export type Aiming = (x: number, y: number) => void;

export function Row({ line, n, live, caret, aiming, onPiece, onAim, onTake }: {
  line: Line; n: number; live: boolean; caret: number | null;
  aiming: { current: Aiming | null };
  onPiece: (piece: Line) => void;
  /** The caret goes there. */
  onAim: (aim: Aim) => void;
  /** An older line is written in again, from there. */
  onTake: (aim: Aim) => void;
}) {
  const reading = useMemo(() => read(line), [line]), { pieces } = reading;
  const box = useRef<HTMLDivElement>(null), mark = useRef<HTMLSpanElement>(null);
  const press = useRef<{ x: number; y: number; timer: ReturnType<typeof setTimeout> | undefined } | null>(null);
  const touched = useRef(-CLICK_MS);

  const sides = () => {
    const row = box.current;
    if (!row) return;
    const cut = hiddenSides(row);
    if (cut) row.setAttribute(OVERFLOW, cut); else row.removeAttribute(OVERFLOW);
  };
  useLayoutEffect(() => {
    const row = box.current, bar = mark.current;
    if (!row) return;
    // An older line is read from its beginning.
    if (!bar) { row.scrollLeft = 0; return; }
    const stand = standOf(row, line, reading, caret), full = parseFloat(getComputedStyle(row).fontSize);
    // At the end of the line the caret stands behind all of it, but for what is still open there.
    if (!stand || (caret === null && !reading.inside.length && last(line) !== ROOT && stand.size >= full * 0.98)) {
      bar.style.cssText = '';
      row.scrollLeft = row.scrollWidth;
      return;
    }
    const high = Math.max(12, stand.size * 1.15);
    bar.style.cssText = `position:absolute;margin:0;left:${stand.left}px;top:${stand.middle - high / 2}px;height:${high}px`;
    if (stand.left < row.scrollLeft + BESIDE) row.scrollLeft = stand.left - BESIDE;
    else if (stand.left > row.scrollLeft + row.clientWidth - BESIDE) row.scrollLeft = stand.left - row.clientWidth + BESIDE;
  }, [line, live, caret]);
  useLayoutEffect(sides);
  useLayoutEffect(() => {
    if (typeof ResizeObserver === 'undefined' || !box.current) return undefined;
    const sizes = new ResizeObserver(sides);
    sizes.observe(box.current);
    return () => { sizes.disconnect(); clearTimeout(press.current?.timer); };
  }, []);

  const aim = (x: number, y: number): Aim => aimAt(box.current!, line, reading, x, y);
  useLayoutEffect(() => {
    if (!live) return undefined;
    const here: Aiming = (x, y) => onAim(aim(x, y));
    aiming.current = here;
    return () => { if (aiming.current === here) aiming.current = null; };
  });
  const lift = () => { clearTimeout(press.current?.timer); press.current = null; };
  const fingers = {
    onPointerDown(event: PointerEvent) {
      lift();
      touched.current = performance.now();
      const { clientX: x, clientY: y } = event;
      press.current = { x, y, timer: live ? undefined : setTimeout(() => { press.current = null; onTake(aim(x, y)); }, HOLD_MS) };
    },
    onPointerMove(event: PointerEvent) {
      const held = press.current, by = held ? Math.hypot(event.clientX - held.x, event.clientY - held.y) : 0;
      if (by > REST_PX) clearTimeout(held!.timer);
      if (by > SLIP_PX) lift();
    },
    onPointerUp() {
      const held = press.current;
      lift();
      touched.current = performance.now();
      if (!held) return;
      if (live) { onAim(aim(held.x, held.y)); return; }
      const at = document.elementFromPoint(held.x, held.y)?.closest<HTMLElement>('[data-piece]')?.dataset.piece, piece = at === undefined ? undefined : pieces[Number(at)];
      if (piece) onPiece(line.slice(piece.from, piece.to));
    },
    onPointerCancel: lift,
    onContextMenu(event: Event) { event.preventDefault(); },
    onScroll: sides,
  };
  /** A screen reader and a keyboard press a piece with a click, which no finger made here. */
  const clicked = (act: () => void) => () => { if (performance.now() - touched.current >= CLICK_MS) act(); };

  const words = said(pieces), look = `PaperLine${pieces.some(high) ? ' PaperLine--tall' : ''}`;
  if (live) return <div ref={box} class={`${look} PaperLine--live`} role="math" aria-label={fill(paperText.writing, { line: words })} {...fingers}>
    {pieces.map((piece, at) => <span key={at} class={`PaperPiece${piece.operator ? ' PaperPiece--sign' : ''}`} aria-hidden="true"><Drawn piece={piece} /></span>)}
    <span ref={mark} class="PaperCaret" aria-hidden="true" />
  </div>;
  return <div ref={box} class={look} role="group" aria-label={fill(paperText.line, { n, line: words })} {...fingers}>
    {pieces.map((piece, at) => <button key={at} type="button" class={`PaperPiece${piece.operator ? ' PaperPiece--sign' : ''}`} data-piece={at}
      aria-label={fill(paperText.repeat, { piece: piece.node ? speak(piece.node) : paperText.ink })}
      onClick={clicked(() => onPiece(line.slice(piece.from, piece.to)))}><Drawn piece={piece} /></button>)}
    <button type="button" class="PaperLine__mend" tabIndex={-1} aria-label={fill(paperText.mend, { n })} onClick={clicked(() => onTake({ offset: line.length, on: null }))} />
  </div>;
}

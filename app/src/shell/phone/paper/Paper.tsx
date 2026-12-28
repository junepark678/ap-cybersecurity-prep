// The scratch paper of a question on the phone (#721): the learner's own lines over the keys, with the question as
// one line between them. It lies over the question's page and is worked with one thumb. It writes down, and nothing
// else: no line is ever computed, checked, completed or corrected, and nothing comes from the calculator by itself.
import type { ComponentChildren } from 'preact';
import { useLayoutEffect, useMemo, useRef, useState } from 'preact/hooks';
import { Icon } from '../../../components';
import { ATOM_ATTRIBUTE } from '../../../render/dom-contract';
import { mathElement, speak } from '../../../render/math';
import { fill } from '../../../text/trainer';
import { paperText } from '../../../text/trainer-paper';
import { setText } from '../../../text/trainer-set';
import { Keys, useTextZoom, type Key } from '../Keys';
import './paper.css';
import { givens, lastFormula, type Block, type Given } from './given';
import { calculatorStore, useCalculator } from './Calculator';
import { InkArea, Written, type Pending } from './Ink';
import { INK_KEYS, letters, ON_KEYS, paperKeys, SIGNS, type Program, type Stroke } from './keys';
import { back, bracket, drawn, OUT, put, raise, raising, read, repeat, same, UP, type Ink, type Line, type Piece } from './line';

export interface PaperProps {
  /** Whose question it is: three of the keys are the program's own. */
  program: Program;
  /** The question's own words, for its line. */
  stem: readonly Block[];
  /** Those words as the question's page draws them. They stand at the top of the paper while the lines leave them room. */
  asked: ComponentChildren;
  /** What was written before. The last line is the one being written. */
  lines: readonly Line[];
  onLines: (lines: readonly Line[]) => void;
  /** The exam gives a calculator with this question. */
  calculator: boolean;
  /** It lies over the keys. */
  calculating: boolean;
  /** Puts it there, or away. */
  onCalculator: () => void;
  /** The whole question, with its answers. */
  onWhole: () => void;
  onTick: () => void;
}

/** How long a finger rests on the question's line before the whole question shows under it. */
const PEEK_MS = 450;
/** What is kept free between the question's words and the first line under them. */
const CLEAR = 12;
/** Once the words have gone, this much more must be free before they come back: a line that grows and shrinks by a fraction does not make them come and go. */
const SPARE = 20;
/** The formula of the question that stands drawn in `drawn`: by its source, or by how it is read. */
const givenAt = (parts: readonly Given[], drawn: Element): Given | undefined => {
  const source = drawn.getAttribute(ATOM_ATTRIBUTE)?.replace(/\s+/g, ''), label = drawn.querySelector('math')?.getAttribute('aria-label');
  return parts.find(part => part.kind === 'formula' && (part.tex === source || (!!label && speak(part.node) === label)));
};
const said = (pieces: readonly Piece[]): string => pieces.map(piece => piece.node ? speak(piece.node) : paperText.ink).join(' ') || paperText.empty;

function Drawn({ piece }: { piece: Piece }) {
  if (!piece.node) return piece.ink ? <Written ink={piece.ink} /> : null;
  return <span class="Math Math--inline">{mathElement(drawn(piece.node), { display: true, label: speak(piece.node) })}</span>;
}

/** One line. An older one gives its pieces to be written again. */
function Row({ line, n, live, onPiece }: { line: Line; n: number; live: boolean; onPiece: (piece: Line) => void }) {
  const { pieces, inside } = useMemo(() => read(line, live), [line, live]);
  const box = useRef<HTMLDivElement>(null), mark = useRef<HTMLSpanElement>(null);
  const pointerTook = useRef(false);
  // Inside something raised or lowered the caret stands where the next key goes: the renderer left a space of no width there.
  useLayoutEffect(() => {
    const row = box.current, caret = mark.current;
    if (!row || !caret) return;
    const place = inside.length ? row.querySelector('mspace[width="0em"]') : null;
    if (place) {
      const at = place.getBoundingClientRect(), from = row.getBoundingClientRect(), size = parseFloat(getComputedStyle(place).fontSize) || 16;
      caret.style.cssText = `position:absolute;left:${at.left - from.left + row.scrollLeft}px;top:${at.top - from.top - size * 0.82}px;height:${size * 1.05}px`;
    } else caret.style.cssText = '';
    // The end of the line is what is being written.
    row.scrollLeft = row.scrollWidth;
  }, [line, live]);
  const words = said(pieces);
  if (live) return <div ref={box} class="PaperLine PaperLine--live" role="math" aria-label={fill(paperText.writing, { line: words })}>
    {pieces.map((piece, at) => <span key={at} class={`PaperPiece${piece.operator ? ' PaperPiece--sign' : ''}`} aria-hidden="true"><Drawn piece={piece} /></span>)}
    <span ref={mark} class="PaperCaret" aria-hidden="true" />
  </div>;
  return <div ref={box} class="PaperLine" role="group" aria-label={fill(paperText.line, { n, line: words })}>
    {pieces.map((piece, at) => <button key={at} type="button" class={`PaperPiece${piece.operator ? ' PaperPiece--sign' : ''}`}
      aria-label={fill(paperText.repeat, { piece: piece.node ? speak(piece.node) : paperText.ink })}
      onPointerUp={event => { event.preventDefault(); pointerTook.current = true; setTimeout(() => { pointerTook.current = false; }, 0); onPiece(line.slice(piece.from, piece.to)); }}
      onClick={() => { if (pointerTook.current) { pointerTook.current = false; return; } onPiece(line.slice(piece.from, piece.to)); }}><Drawn piece={piece} /></button>)}
  </div>;
}

/** The question as one line: what it gives can be tapped to write it. Held, the whole question shows; a tap beside what it gives opens it. */
function Asked({ parts, zoom, onPut, onWhole, onPeek }: { parts: readonly Given[]; zoom: number; onPut: (part: Given) => void; onWhole: () => void; onPeek: (on: boolean) => void }) {
  const hold = useRef<{ timer: ReturnType<typeof setTimeout>; x: number; peeked: boolean; moved: boolean } | null>(null);
  const done = () => {
    const held = hold.current;
    hold.current = null;
    if (!held) return false;
    clearTimeout(held.timer);
    if (held.peeked) onPeek(false);
    return held.peeked;
  };
  /** A finger that looked at the question meant no tap. */
  const looked = useRef(false);
  const pointerTook = useRef(false);
  const box = useRef<HTMLDivElement>(null);
  // A formula taller than the line is drawn smaller and whole: a cut one is never shown. Fitted again with the text size.
  useLayoutEffect(() => {
    const line = box.current;
    if (!line) return;
    for (const chip of line.querySelectorAll<HTMLElement>('.PaperGiven__chip')) {
      chip.style.removeProperty('zoom');
      const high = chip.querySelector('math')?.getBoundingClientRect().height ?? 0, room = line.clientHeight - 6;
      if (high > room) chip.style.setProperty('zoom', String(Math.max(0.55, Math.floor(room / high * 100) / 100)));
    }
  }, [parts, zoom]);
  return <div ref={box} class="PaperGiven" role="group" aria-label={paperText.given}
    onPointerDown={event => {
      done();
      const held = { timer: setTimeout(() => { held.peeked = true; onPeek(true); }, PEEK_MS), x: event.clientX, peeked: false, moved: false };
      hold.current = held;
      looked.current = false;
    }}
    onPointerMove={event => { const held = hold.current; if (held && Math.abs(event.clientX - held.x) > 8) { held.moved = true; clearTimeout(held.timer); } }}
    onPointerUp={event => {
      const held = hold.current, peeked = done();
      looked.current = peeked;
      if (peeked) return;
      if (held?.moved) { event.preventDefault(); event.stopPropagation(); pointerTook.current = true; setTimeout(() => { pointerTook.current = false; }, 0); return; }
      const chip = (event.target as Element).closest<HTMLElement>('[data-given]');
      const part = chip && parts[Number(chip.dataset.given)];
      if (part) { event.preventDefault(); event.stopPropagation(); pointerTook.current = true; setTimeout(() => { pointerTook.current = false; }, 0); onPut(part); }
    }} onPointerCancel={() => { looked.current = done(); }}
    onContextMenu={event => event.preventDefault()}
    onClick={event => {
      if (pointerTook.current) { pointerTook.current = false; event.preventDefault(); event.stopPropagation(); return; }
      if (looked.current) { looked.current = false; return; }
      const chip = (event.target as Element).closest<HTMLElement>('[data-given]');
      const part = chip && parts[Number(chip.dataset.given)];
      if (part) onPut(part); else if (!chip) onWhole();
    }}>
    <button type="button" class="PaperGiven__whole" aria-label={paperText.whole}><Icon icon="chevron-up" /></button>
    {parts.map((part, at) => part.kind === 'words' ? <span key={at} class="PaperGiven__words">{part.text}</span>
      : part.kind === 'number' ? <button key={at} type="button" class="PaperGiven__chip" data-given={at} aria-label={fill(paperText.repeat, { piece: part.text })}>{part.text}</button>
      : <button key={at} type="button" class={`PaperGiven__chip${part.line ? '' : ' PaperGiven__chip--shown'}`} data-given={at} aria-disabled={part.line ? undefined : true}
        aria-label={part.line ? fill(paperText.repeat, { piece: speak(part.node) }) : speak(part.node)}>
        <span class="Math Math--inline">{mathElement(part.node, { display: false, label: '' })}</span>
      </button>)}
  </div>;
}

/**
 * More of a key's kind, in the place of the question's line while it is wanted: any letter after `x` was held, the
 * relations after `=` was. A tap writes one and the question's line is back.
 */
function Strip({ kind, program, onPut }: { kind: 'letters' | 'signs'; program: Program; onPut: (sign: string) => void }) {
  const [capitals, setCapitals] = useState(false);
  const all = kind === 'signs' ? SIGNS : letters(program, capitals);
  return <div class={`PaperGiven PaperGiven--more${kind === 'signs' ? ' PaperGiven--signs' : ''}`} role="group" aria-label={kind === 'signs' ? paperText.signs : paperText.letters}>
    {kind === 'letters' ? <button type="button" class="PaperGiven__case" aria-label={paperText.capitals} aria-pressed={capitals} onClick={() => setCapitals(on => !on)}>{capitals ? paperText.lower : paperText.upper}</button> : null}
    {all.map(sign => <button key={sign} type="button" class="PaperGiven__chip PaperGiven__chip--one" aria-label={fill(paperText.repeat, { piece: sign })} onClick={() => onPut(sign)}>
      <span class="Math Math--inline" aria-hidden="true">{mathElement(kind === 'signs' ? { t: 'mo', text: sign, role: 'rel' } : { t: 'mi', text: sign }, { display: false, label: '' })}</span>
    </button>)}
  </div>;
}

export function Paper({ program, stem, asked, lines, onLines, calculator, calculating, onCalculator, onWhole, onTick }: PaperProps) {
  const [all, setAll] = useState<readonly Line[]>(() => lines.length ? lines : [[]]);
  const [peek, setPeek] = useState(false);
  /** Writing with a finger is on. */
  const [inking, setInking] = useState(false);
  /** What a held key shows in the place of the question's line. */
  const [more, setMore] = useState<'letters' | 'signs' | null>(null);
  const parts = useMemo(() => givens(stem, ON_KEYS[program]), [stem, program]);
  const first = useMemo(() => lastFormula(parts), [parts]);
  const sheet = useRef<HTMLDivElement>(null), root = useRef<HTMLDivElement>(null), page = useRef<HTMLDivElement>(null), words = useRef<HTMLDivElement>(null);
  const atEnd = useRef(true);
  const zoom = useTextZoom(root);
  const live = all[all.length - 1];

  /** What the finger wrote that is not on the line yet (`Ink.tsx`). */
  const unwritten = useRef<Pending | null>(null);
  /** The question's words stand over the lines: whole, or not at all. */
  const [room, setRoom] = useState(false);
  const fit = () => {
    const box = sheet.current, top = words.current, whole = page.current;
    if (!box || !top || !whole) return;
    const first = box.firstElementChild, last = box.lastElementChild;
    const written = first && last ? last.getBoundingClientRect().bottom - first.getBoundingClientRect().top : 0;
    const free = whole.clientHeight - top.offsetHeight - written - CLEAR;
    setRoom(was => top.offsetHeight > 0 && free >= (was ? 0 : SPARE));
  };
  const kept = useRef(all);
  useLayoutEffect(() => {
    if (kept.current !== all) { kept.current = all; onLines(all); }
    // What is being written stays in sight.
    const box = sheet.current;
    if (box) { box.scrollTop = box.scrollHeight; atEnd.current = true; }
    fit();
  }, [all]);
  // The room changes without a key: the calculator comes and goes, the phone is turned, a face arrives late.
  useLayoutEffect(() => {
    if (typeof ResizeObserver === 'undefined' || !page.current || !words.current) return undefined;
    const sizes = new ResizeObserver(() => {
      const box = sheet.current;
      if (box && atEnd.current) box.scrollTop = box.scrollHeight;
      fit();
    });
    sizes.observe(page.current);
    sizes.observe(words.current);
    return () => sizes.disconnect();
  }, []);

  const write = (change: (line: Line, above: Line | null) => Line) => setAll(now => {
    const line = now[now.length - 1], next = change(line, now.length > 1 ? now[now.length - 2] : first);
    return next === line ? now : [...now.slice(0, -1), next];
  });
  function stroke(key: Stroke, repeated = false) {
    // Any key ends what a held key showed.
    setMore(null);
    if ('put' in key) return write(line => put(line, ...key.put));
    if ('power' in key) return write(line => raising(line) === 'raise' ? put(line, UP, key.power, OUT) : line);
    switch (key.do) {
      case 'raise': return write(raise);
      case 'bracket': return write(bracket);
      case 'same': return write((line, above) => above ? same(above, line) : line);
      case 'enter':
        // What the finger wrote belongs to the line that ends here.
        unwritten.current?.land();
        return setAll(now => now[now.length - 1].length ? [...now, []] : now);
      // An empty line gives way to the one above it.
      case 'back':
        if (unwritten.current?.back()) return undefined;
        return setAll(now => {
          if (repeated && !now[now.length - 1]!.length) return now;
          const cut = back(now[now.length - 1]);
          if (cut) return [...now.slice(0, -1), cut];
          if (repeated && now.length > 1) return [...now.slice(0, -1), []];
          return now.length > 1 ? now.slice(0, -1) : now;
        });
      case 'ink': return setInking(on => !on);
    }
  }

  const desk = useCalculator(calculatorStore(), { open: calculating, onTick });
  const way = raising(live);
  const keys = useMemo<readonly Key<Stroke>[]>(() => paperKeys(program).map(key => key.id !== 'raise' ? key
    : { ...key, face: way === 'leave' ? '↘' : key.face, name: way === 'leave' ? paperText.leave : way === 'bounds' ? paperText.bounds : paperText.raise, idle: way === 'none' }), [way, program]);

  /** A touch of the writing finger that wrote nothing: a piece of an older line under it is written again. */
  const touched = (x: number, y: number): boolean => {
    const piece = document.elementsFromPoint(x, y).find(under => under.matches('button.PaperPiece, .Paper__asked .Math')) as HTMLElement | undefined;
    piece?.click();
    return !!piece;
  };
  /** A formula of the question, tapped where it stands in the words or in the line. */
  const take = (part: Given) => {
    if (part.kind === 'words' || !part.line) return;
    const line = part.line;
    onTick();
    if (!calculating) write(now => repeat(now, line)); else if (part.kind === 'number') desk.type(line.join(''));
  };
  return <div ref={root} class={`Paper${peek ? ' Paper--peek' : ''}${inking ? ' Paper--ink' : ''}${calculating ? ' Paper--calc' : ''}`}>
    <div ref={page} class="Paper__page">
      <div ref={words} class={`Paper__asked${room ? '' : ' Paper__asked--away'}`} onClick={event => {
        const drawn = (event.target as Element).closest('.Math'), part = drawn && givenAt(parts, drawn);
        if (part) take(part);
      }}>{asked}</div>
      <div ref={sheet} class="Paper__sheet" role="group" aria-label={paperText.sheet} onScroll={event => {
        const box = event.currentTarget;
        atEnd.current = box.scrollHeight - box.scrollTop - box.clientHeight <= 4;
      }}>
        {all.map((line, at) => <Row key={at} line={line} n={at + 1} live={at === all.length - 1} onPiece={piece => { onTick(); write(now => repeat(now, piece)); }} />)}
      </div>
      {calculating ? desk.graph : inking ? <InkArea pending={unwritten} caret={() => sheet.current?.querySelector('.PaperCaret')?.getBoundingClientRect() ?? null} onInk={(ink: Ink) => write(line => put(line, ink))}
        onTap={touched} onScroll={by => { if (sheet.current) sheet.current.scrollTop += by; }} /> : null}
    </div>
    <div class="Paper__given">
      {/* With the calculator on the desk a number of the question goes into it. Nothing but a number does. */}
      {more && !calculating && !inking ? <Strip kind={more} program={program} onPut={sign => { onTick(); write(line => put(line, sign)); setMore(null); }} />
        : <Asked parts={parts} zoom={zoom} onWhole={onWhole} onPeek={setPeek} onPut={take} />}
      {calculator ? <button type="button" class="Paper__tool" aria-label={setText.calculator} aria-pressed={calculating} onClick={onCalculator}><Icon icon="calculator" /></button> : null}
    </div>
    {calculating ? desk.panel : <Keys keys={inking ? INK_KEYS : keys} columns={6} label={paperText.keys} class="PaperKeys" onAct={stroke} onTick={onTick} onHold={id => setMore(now => { const kind = id === 'equals' ? 'signs' : 'letters'; return now === kind ? null : kind; })} />}
  </div>;
}

/** The last line of a paper that holds something, as the row under the answers shows it. */
export function LastLine({ lines }: { lines: readonly Line[] }) {
  const line = [...lines].reverse().find(held => held.length);
  if (!line) return null;
  const { pieces } = read(line);
  return <span class="PaperRow__line" aria-hidden="true">{pieces.map((piece, at) => <span key={at} class={`PaperPiece${piece.operator ? ' PaperPiece--sign' : ''}`}><Drawn piece={piece} /></span>)}</span>;
}
/** That line in words. */
export const lastWords = (lines: readonly Line[]): string | null => {
  const line = [...lines].reverse().find(held => held.length);
  return line ? said(read(line).pieces) : null;
};

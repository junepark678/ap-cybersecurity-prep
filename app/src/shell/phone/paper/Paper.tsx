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
import { useFinish } from '../finish';
import { Keys, useTextZoom, type Key } from '../Keys';
import './paper.css';
import { givens, lastFormula, type Block, type Given } from './given';
import { useCalculator } from './Calculator';
import { InkArea, type Pending } from './Ink';
import { functionItems, INK_KEYS, letterItems, ON_KEYS, paperKeys, signItems, type Program, type Stroke } from './keys';
import { drawn, put, read, type Ink, type Line } from './line';
import { again, bounded, bracketAt, change, leave, powerAt, powers, putAll, raiseAt, raisingAt, settle, type Place } from './mend';
import type { Aim } from './places';
import { Drawn, Row, said, SLIP_PX, type Aiming } from './Row';
import { copied, deleted, entered, opened, Past, placeOf, taken, written, type Sheet } from './sheet';
import { Strip } from './Strip';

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
  /** Writing with a finger is on. Back ends it before it ends the paper. */
  inking: boolean;
  onInking: (on: boolean) => void;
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
/** A question's drawing gets smaller before its words go, and stays when they have gone: in the largest of these heights that is free. */
const HIGHS = [248, 168, 124, 88], SMALL = 'Paper__asked--small', DRAWING = 'Paper__asked--drawing', FIGURE = ':is(.PlanFigure__image, .Figure__image)';
/** What of the question stands over the lines: its words or its drawing alone, and how high the drawing is. Null is as high as it is. */
interface Room { words: boolean; high: number | null }
/** The formula of the question that stands drawn in `drawn`: by its source, or by how it is read. */
const givenAt = (parts: readonly Given[], drawn: Element): Given | undefined => {
  const source = drawn.getAttribute(ATOM_ATTRIBUTE)?.replace(/\s+/g, ''), label = drawn.querySelector('math')?.getAttribute('aria-label');
  return parts.find(part => part.kind === 'formula' && (part.tex === source || (!!label && speak(part.node) === label)));
};
/** The question as one line: what it gives can be tapped to write it. Held, the whole question shows; a tap beside what it gives opens it. */
function Asked({ parts, letters, zoom, able, onPut, onWhole, onPeek }: { parts: readonly Given[]; /** What the calculator still holds. */ letters: ComponentChildren; zoom: number; /** Whether it can be written where the keys write now. */ able: (part: Given) => boolean; onPut: (part: Given) => void; onWhole: () => void; onPeek: (on: boolean) => void }) {
  const hold = useRef<{ timer: ReturnType<typeof setTimeout>; x: number; peeked: boolean; far: boolean } | null>(null);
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
      const held = { timer: setTimeout(() => { held.peeked = true; onPeek(true); }, PEEK_MS), x: event.clientX, peeked: false, far: false };
      hold.current = held;
      looked.current = pointerTook.current = false;
    }}
    onPointerMove={event => { const held = hold.current; if (!held) return; const by = Math.abs(event.clientX - held.x); if (by > 8) clearTimeout(held.timer); if (by > SLIP_PX) held.far = true; }}
    onPointerUp={event => {
      const held = hold.current, peeked = done();
      looked.current = peeked;
      if (peeked) return;
      if (held?.far) { event.preventDefault(); event.stopPropagation(); pointerTook.current = true; setTimeout(() => { pointerTook.current = false; }, 0); return; }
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
    {letters}
    {parts.map((part, at) => part.kind === 'words' ? <span key={at} class="PaperGiven__words">{part.text}</span>
      : part.kind === 'number' ? <button key={at} type="button" class="PaperGiven__chip" data-given={at} aria-disabled={!able(part) || undefined} aria-label={fill(paperText.repeat, { piece: part.text })}>{part.text}</button>
      : <button key={at} type="button" class={`PaperGiven__chip${part.line ? '' : ' PaperGiven__chip--shown'}`} data-given={at} aria-disabled={!able(part) || undefined}
        aria-label={part.line ? fill(paperText.repeat, { piece: speak(part.node) }) : speak(part.node)}>
        <span class="Math Math--inline">{mathElement(drawn(part.node), { display: false, label: '' })}</span>
      </button>)}
  </div>;
}

/** What a held key shows, by the key's id: the letters of `x` and `y`, the functions of `( )`, the signs of `=`. */
type Held = 'letters' | 'functions' | 'signs';
const HOLDS: Readonly<Record<string, Held>> = { bracket: 'functions', equals: 'signs' };

export function Paper({ program, stem, asked, lines, onLines, calculator, calculating, onCalculator, inking, onInking, onWhole, onTick }: PaperProps) {
  const [paper, setPaper] = useState<Sheet>(() => opened(lines));
  const { lines: all, at, caret } = paper;
  /** The paper as it is now: two keys may come before it is drawn again. */
  const now = useRef(paper);
  const past = useRef(new Past());
  /** What the last key wrote in one touch, more than one sign of it: delete takes it away in one touch. */
  const wrote = useRef<{ before: Sheet; after: Sheet } | null>(null);
  /** A finger rests on delete: all that it takes is one step back. */
  const resting = useRef(false);
  const [peek, setPeek] = useState(false);
  /** What a held key shows in the place of the question's line. */
  const [more, setMore] = useState<Held | null>(null);
  const parts = useMemo(() => givens(stem, ON_KEYS[program]), [stem, program]);
  const first = useMemo(() => lastFormula(parts), [parts]);
  const sheet = useRef<HTMLDivElement>(null), root = useRef<HTMLDivElement>(null), page = useRef<HTMLDivElement>(null), words = useRef<HTMLDivElement>(null);
  const atEnd = useRef(true);
  const zoom = useTextZoom(root);
  const place = placeOf(paper);
  const aiming = useRef<Aiming | null>(null);
  useFinish(words);

  /** What the finger wrote that is not on the line yet (`Ink.tsx`). */
  const unwritten = useRef<Pending | null>(null);
  const [room, setRoom] = useState<Room | null>(null);
  const fit = () => {
    const box = sheet.current, top = words.current, whole = page.current;
    if (!box || !top || !whole) return;
    const first = box.firstElementChild, last = box.lastElementChild;
    const written = first && last ? last.getBoundingClientRect().bottom - first.getBoundingClientRect().top : 0;
    const free = whole.clientHeight - written - CLEAR, look = top.className;
    // Measured as they are whole, and then with a smaller drawing.
    top.classList.remove(DRAWING, SMALL);
    const all = top.offsetHeight, drawing = top.querySelector(FIGURE), high = drawing?.getBoundingClientRect().height ?? 0;
    const ways: { room: Room; needs: number }[] = all ? [{ room: { words: true, high: null }, needs: all }] : [];
    if (all && high) {
      for (const size of HIGHS) if (size < high) ways.push({ room: { words: true, high: size }, needs: all - high + size });
      for (const size of HIGHS) ways.push({ room: { words: false, high: size }, needs: size });
    }
    top.className = look;
    setRoom(was => {
      const now = ways.findIndex(({ room }) => room.words === was?.words && room.high === was.high);
      // What is there stays while it fits, and what was larger comes back only with room to spare.
      const next = ways.find(({ needs }, at) => free >= needs + (now >= 0 && at >= now ? 0 : SPARE))?.room ?? null;
      return next && now >= 0 && next === ways[now].room ? was : next;
    });
  };
  /** The line being written is in sight: the last one at the paper's end, an older one where it stands. */
  const follow = () => {
    const { lines, at } = now.current, box = sheet.current, row = box?.children[at];
    if (!box || !row) return;
    if (at === lines.length - 1) { box.scrollTop = box.scrollHeight; atEnd.current = true; return; }
    const edge = box.getBoundingClientRect(), here = row.getBoundingClientRect();
    if (here.top < edge.top) box.scrollTop -= edge.top - here.top; else if (here.bottom > edge.bottom) box.scrollTop += here.bottom - edge.bottom;
  };
  const kept = useRef(all);
  useLayoutEffect(() => {
    if (kept.current !== all) { kept.current = all; onLines(all); }
    // What is being written stays in sight.
    follow();
    fit();
  }, [all, at]);
  // The room changes without a key: the calculator comes and goes, the phone is turned, a face arrives late.
  useLayoutEffect(() => {
    if (typeof ResizeObserver === 'undefined' || !page.current || !words.current) return undefined;
    const sizes = new ResizeObserver(() => {
      if (atEnd.current || now.current.at < now.current.lines.length - 1) follow();
      fit();
    });
    sizes.observe(page.current);
    sizes.observe(words.current);
    return () => sizes.disconnect();
  }, []);

  /** The paper is `next` from now on. `quiet`: nothing that is seen changed, or it belongs to the step before. */
  const make = (next: Sheet, quiet = false) => {
    const was = now.current;
    if (next === was) return;
    if (next.lines !== was.lines && !quiet) past.current.keep(was);
    now.current = next;
    setPaper(next);
  };
  const write = (how: (place: Place) => Place) => make(written(now.current, how));
  /** One key that writes several signs. */
  const writeAll = (how: (place: Place) => Place) => {
    const before = now.current;
    write(how);
    const after = now.current;
    if (after.lines[after.at].length > before.lines[before.at].length + 1) wrote.current = { before, after };
  };
  function remove(repeated: boolean) {
    // Held, it stops at the beginning of its line.
    if (repeated && !now.current.lines[now.current.at].length) return;
    if (!repeated) resting.current = false;
    if (unwritten.current?.back()) return;
    const last = wrote.current, was = now.current;
    make(!repeated && last?.after === was ? last.before : deleted(was), resting.current);
    if (now.current !== was) resting.current = true;
  }
  function stroke(key: Stroke, repeated = false) {
    // Any key ends what a held key showed.
    setMore(null);
    if ('put' in key) return writeAll(here => putAll(here, key.put));
    if ('bounds' in key) return writeAll(here => bounded(here, key.bounds));
    if ('power' in key) return writeAll(here => powerAt(here, key.power));
    switch (key.do) {
      case 'raise': return write(raiseAt);
      case 'bracket': return write(bracketAt);
      case 'same': return make(copied(now.current, first));
      case 'enter':
        // What the finger wrote belongs to the line that ends here.
        unwritten.current?.land();
        return make(entered(now.current));
      case 'back': return remove(repeated);
      case 'undo': {
        if (unwritten.current?.again()) return undefined;
        const before = past.current.back();
        if (before) { now.current = before; setPaper(before); }
        return undefined;
      }
      case 'ink': return onInking(!inking);
    }
  }
  /** The caret where the finger was, in a line. */
  const settled = (line: Line, { offset, on }: Aim): Place => !on && offset >= line.length ? leave(line) : settle(line, offset, on);
  const aim = (to: Aim) => { onTick(); make(written(now.current, here => settled(here.line, to)), true); };
  const take = (n: number, to: Aim) => { onTick(); make(taken(now.current, n, settled(now.current.lines[n], to)), true); };

  // The keys come up with the paper. After that one board stands where the other stood: what the thumb is on its way to stays where it is.
  const turned = useRef(false), board = useRef(calculating);
  if (board.current !== calculating) turned.current = true;
  const desk = useCalculator(program, { open: calculating, onTick });
  const way = raisingAt(place), power = powers(place);
  const keys = useMemo<readonly Key<Stroke>[]>(() => paperKeys(program).map(key => key.id === 'raise'
    ? { ...key, face: way === 'leave' ? '↘' : key.face, name: way === 'leave' ? paperText.leave : way === 'bounds' ? paperText.bounds : paperText.raise, idle: way === 'none' }
    : !power && key.up && 'power' in key.up.act ? { ...key, up: { ...key.up, idle: true } } : key), [way, power, program]);

  /** A touch of the writing finger that wrote nothing: a piece of an older line under it is written again, and one of the line being written takes the caret. */
  const touched = (x: number, y: number): boolean => {
    const piece = document.elementsFromPoint(x, y).find(under => under.matches('.PaperPiece, .Paper__asked .Math')) as HTMLElement | undefined;
    if (piece?.closest('.PaperLine--live')) aiming.current?.(x, y); else piece?.click();
    return !!piece;
  };
  /** Whether what the question gives can be written where the keys write: on the paper, or in the calculator while that lies on it. */
  const able = (part: Given): boolean => part.kind !== 'words' && (calculating ? desk.reads(part) : !!part.line);
  /** A formula of the question, tapped where it stands in the words or in the line. */
  const give = (part: Given) => {
    if (part.kind === 'words' || !able(part)) return;
    onTick();
    if (calculating) desk.take(part); else write(here => again(here, part.line!));
  };
  const items = more === 'signs' ? signItems(program) : more === 'functions' ? functionItems(program) : letterItems(program, false);
  return <div ref={root} class={`Paper${turned.current ? ' Paper--turned' : ''}${peek ? ' Paper--peek' : ''}${inking ? ' Paper--ink' : ''}${calculating ? ' Paper--calc' : ''}`}>
    <div ref={page} class="Paper__page">
      <div ref={words} class={`Paper__asked${!room ? ' Paper__asked--away' : room.high === null ? '' : ` ${room.words ? SMALL : DRAWING}`}`} style={room?.high ? { '--paper-drawing': `${room.high}px` } : undefined} onClick={event => {
        const drawn = (event.target as Element).closest('.Math'), part = drawn && givenAt(parts, drawn);
        if (part) give(part);
      }}>{asked}</div>
      <div ref={sheet} class="Paper__sheet" role="group" aria-label={paperText.sheet} onScroll={event => {
        const box = event.currentTarget;
        atEnd.current = box.scrollHeight - box.scrollTop - box.clientHeight <= 4;
      }}>
        {all.map((line, n) => <Row key={n} line={line} n={n + 1} live={n === at} caret={n === at ? caret : null} aiming={aiming}
          onPiece={piece => { onTick(); write(here => again(here, piece)); }} onAim={to => { if (!calculating) aim(to); }} onTake={to => { if (!calculating) take(n, to); }} />)}
      </div>
      {calculating ? desk.graph : inking ? <InkArea pending={unwritten} caret={() => sheet.current?.querySelector('.PaperCaret')?.getBoundingClientRect() ?? null} onInk={(ink: Ink) => write(here => change(here, line => put(line, ink)))}
        onTap={touched} onScroll={by => { if (sheet.current) sheet.current.scrollTop += by; }} /> : null}
    </div>
    <div class="Paper__given">
      {more && !calculating && !inking ? <Strip key={more} items={items} {...(more === 'letters' ? { capitals: letterItems(program, true) } : {})} label={paperText[more]} end={more !== 'letters'} onTake={key => { onTick(); stroke(key); }} />
        : <Asked parts={parts} letters={calculating ? desk.letters : null} zoom={zoom} able={able} onWhole={onWhole} onPeek={setPeek} onPut={give} />}
      {calculator ? <button type="button" class="Paper__tool" aria-label={setText.calculator} aria-pressed={calculating} onClick={onCalculator}><Icon icon="calculator" /></button> : null}
    </div>
    {calculating ? desk.panel : <Keys keys={inking ? INK_KEYS : keys} columns={6} label={paperText.keys} class="PaperKeys" onAct={stroke} onTick={onTick} onHold={id => setMore(shown => { const kind = HOLDS[id] ?? 'letters'; return shown === kind ? null : kind; })} />}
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

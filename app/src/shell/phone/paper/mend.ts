// Writing in the middle of a line of the paper (#721): the caret between two tokens, and what the keys do there. A key
// writes at the caret as it writes at the end of a line; what stands after the caret stays what it was.
import {
  APART, back, bracket, DOWN, ended, isDigit, isInk, isOperator, isSign, last, OPEN, OUT, OVER, put, raise, raising, read, repeat, ROOT, SHUT, standsAlone,
  takesBounds, UP, waits,
  type Line, type Origin, type Slot, type Token
} from './line';

/** A line and where the next key writes in it. Null is its end. */
export interface Place { readonly line: Line; readonly caret: number | null }

const at = (line: Line, caret: number): Place => ({ line, caret: caret >= line.length ? null : caret });
/** Something that a slash, a root or a raised place would take, if nothing kept it apart. */
const slips = (token: Token | undefined): boolean => token !== undefined && !isInk(token) && !isOperator(token) && ![OUT, SHUT, APART, UP, DOWN, OVER, ')', ']', '}'].includes(token);
/** The innermost slot that holds these tokens, or the caret. */
const around = (slots: readonly Slot[], [from, to]: Origin, only: (slot: Slot) => boolean = () => true): Slot | undefined =>
  slots.filter(slot => only(slot) && slot.from <= from && to <= slot.to).sort((a, b) => (a.to - a.from) - (b.to - b.from) || b.from - a.from)[0];

/** A change that is made at the caret as it would be at the end of a line. */
export function change(place: Place, how: (before: Line) => Line): Place {
  const { line, caret } = place;
  if (caret === null) { const next = how(line); return next === line ? place : { line: next, caret: null }; }
  const before = line.slice(0, caret);
  let next = how(before), rest = line.slice(caret);
  if (next === before) return place;
  // What the change opened is closed again behind the caret, and what it closed needs the end it had no more.
  let more = read(next).inside.length - read(before).inside.length;
  for (; more < 0 && rest[0] === OUT; more += 1) rest = rest.slice(1);
  if (more > 0) rest = [...Array.from({ length: more }, () => OUT), ...rest];
  const end = last(next);
  // What kept a sign out of an empty place under a line has nothing to keep it out of now.
  if (rest[0] === APART && isSign(rest[1]) && end !== OVER) rest = rest.slice(1);
  if ((end === OVER || end === ROOT) && slips(rest[0])) { next = [...next, OPEN]; rest = [SHUT, ...rest]; }
  return at([...next, ...rest], next.length);
}

/** A piece written again at the caret. */
export function again(place: Place, piece: Line): Place {
  const next = change(place, line => repeat(line, piece));
  // A number does not run into the one after it.
  if (next.caret === null || !isDigit(next.line[next.caret - 1]) || !isDigit(next.line[next.caret])) return next;
  return at([...next.line.slice(0, next.caret), APART, ...next.line.slice(next.caret)], next.caret);
}

const scripts = ({ kind }: Slot): boolean => kind === 'raised' || kind === 'lowered';
/** What the key for raising does at the caret. */
export function raisingAt({ line, caret }: Place): ReturnType<typeof raising> {
  if (caret === null) return raising(line);
  const way = raising(line.slice(0, caret));
  if (way !== 'none') return way;
  // At the beginning of what is raised there.
  const slot = around(read(line).slots, [caret, caret], scripts);
  return slot && (slot.from < slot.to || slot.bound) && slot.from === caret ? 'leave' : way;
}

/** The key for raising: it leads into what is raised already, and past the end of what the caret is in. */
export function raiseAt(place: Place): Place {
  const { line, caret } = place;
  if (caret === null) return change(place, raise);
  const before = line.slice(0, caret), way = raisingAt(place);
  if (way === 'none') return place;
  const mark = way === 'raise' ? UP : way === 'bounds' ? DOWN : null;
  if (mark) return line[caret] === mark ? at(line, caret + (line[caret + 1] === OPEN ? 2 : 1)) : change(place, raise);
  if (ended(before) !== before) return change(place, raise);
  const slot = around(read(line).slots, [caret, caret], scripts);
  if (!slot) return place;
  const whole = slot.ended ? line : [...line.slice(0, slot.to), OUT, ...line.slice(slot.to)];
  const next = slot.to + 1;
  // An upper bound that is left empty goes, and the lower one with it where that is empty too.
  if (slot.from === slot.to && slot.bound && slot.kind === 'raised') {
    const both = whole[slot.from - 2] === OUT && whole[slot.from - 3] === DOWN, from = slot.from - (both ? 3 : 1);
    return at([...whole.slice(0, from), ...whole.slice(next)], from);
  }
  if (!slot.more) return at(whole, next);
  return whole[next] === UP ? at(whole, next + 1) : at([...whole.slice(0, next), UP, OUT, ...whole.slice(next)], next + 1);
}

/** A sign with both its bounds, and the caret in the lower one. */
export function bounded(place: Place, sign: Token): Place {
  const { line, caret } = change(place, before => put(before, sign)), from = caret ?? line.length;
  return at([...line.slice(0, from), DOWN, OUT, UP, OUT, ...line.slice(from)], from + 1);
}

/** What has something to come after its bounds: Enter leads there. */
const LED = new Set<Token | undefined>(['∫', '∑', '∏']);
/** Enter in a bound of an integral that is still being written: to the upper one, and from there behind the sign. Null anywhere else. */
export function led(place: Place): Place | null {
  const { line, caret } = place, here = caret ?? line.length, { slots } = read(line);
  const slot = around(slots, [here, here], part => part.bound && (caret !== null || !part.ended));
  if (!slot) return null;
  const lower = slot.kind === 'raised' ? slots.find(part => part.bound && part.kind === 'lowered' && part.to === slot.from - 2) : slot;
  if (!LED.has(line[(lower ?? slot).from - 2])) return null;
  const upper = slot.kind === 'raised' ? slot : slots.find(part => part.bound && part.kind === 'raised' && part.from === slot.to + 2);
  // One that is finished, with what is integrated behind it, is only mended there.
  const finished = !upper || upper.from < upper.to || slot === upper;
  if (finished && line.slice((upper ?? slot).to).some(token => ![OUT, SHUT, APART].includes(token as string))) return null;
  if (caret === null && slot.from === slot.to && slot !== upper) return { line: [...line, OUT, UP], caret: null };
  let now = place;
  for (let k = 0; k < 9; k += 1) {
    const next = raiseAt(now), end = next.caret ?? next.line.length;
    if (next === now) return null;
    now = next;
    const still = read(now.line).slots.find(part => part.bound && part.kind === slot.kind && part.from === slot.from);
    if (!still || end > still.to || (now.caret === null && still.ended)) return now;
  }
  return null;
}

/** Whether `□²` has something to raise before the caret: also in an exponent, and in the one that e waits with. */
export function powers({ line, caret }: Place): boolean {
  const before = line.slice(0, caret ?? undefined);
  return waits(before) || (standsAlone(before) && !takesBounds(last(before)));
}
/** `□²`: it raises what stands before the caret and is out of it again. In an exponent all of it stays up there; a letter's index is left first. */
export function powerAt(place: Place, power: string): Place {
  if (!powers(place)) return place;
  const { line, caret } = place, here = caret ?? line.length;
  if (waits(line.slice(0, here))) return change(place, before => put(before, power));
  const slot = around(read(line).slots, [here, here], part => caret !== null || !part.ended);
  const raised = (from: Place): Place => change(from, before => [...before, UP, power, OUT]);
  if (!slot || slot.bound || !scripts(slot)) return raised(place);
  if (slot.kind === 'lowered') return raised(raiseAt(place));
  if (line[slot.from - 2] === 'e' || (line[slot.from] === OPEN && here < slot.to)) return raised(place);
  // Only one thing is raised after anything but e: the two are held together, and what follows stands beside them.
  const rest = line.slice(slot.ended ? slot.to + 1 : slot.to), made = [...line.slice(0, slot.from), OPEN, ...line.slice(slot.from, here), UP, power, OUT, ...line.slice(here, slot.to), SHUT, OUT];
  return at([...made, ...rest], made.length);
}
/** Several signs that one key writes, `x²`: in an exponent that is empty they are held together. */
export function putAll(place: Place, tokens: Line): Place {
  const { line, caret } = place, here = caret ?? line.length;
  const slot = tokens.length > 1 && last(tokens) === OUT ? around(read(line).slots, [here, here], part => scripts(part) && !part.bound && (caret !== null || !part.ended)) : undefined;
  if (!slot || slot.from !== slot.to || line[slot.from - 2] === 'e') return change(place, before => put(before, ...tokens));
  const made = [...line.slice(0, here), OPEN, ...tokens, SHUT, OUT];
  return at([...made, ...line.slice(slot.ended ? here + 1 : here)], made.length);
}

/** The key for parentheses: it goes past the one that closes here already. */
export function bracketAt(place: Place): Place {
  const { line, caret } = place;
  if (caret !== null && line[caret] === ')') {
    const written = bracket(line.slice(0, caret));
    if (written[written.length - 1] === ')') return at(line, caret + 1);
  }
  return change(place, bracket);
}

/** The line without the tokens at `places`, and where the caret is then. */
function without(line: Line, places: readonly number[], caret: number): Place {
  const gone = new Set(places);
  return { line: line.filter((_, k) => !gone.has(k)), caret: caret - places.filter(k => k < caret).length };
}
/** The parentheses of a slot that are not drawn, and the sign that ends it. */
const borders = (line: Line, slot: Slot | undefined): number[] => !slot ? []
  : [...(slot.grouped && line[slot.from] === OPEN ? [slot.from, slot.to - 1] : []), ...(slot.ended ? [slot.to] : [])];

/** Takes back what stands before the caret. Null at the beginning of a line, and in one that is empty. */
export function backAt(place: Place): Place | null {
  const { line } = place;
  if (!line.length || place.caret === 0) return null;
  if (place.caret === null && !line.includes(OPEN)) { const cut = back(line); return cut && { line: cut, caret: null }; }
  let caret = place.caret ?? line.length;
  // The end of a slot is no sign: what is in the slot goes.
  while (caret > 0 && [OUT, SHUT, APART].includes(line[caret - 1] as string)) caret -= 1;
  if (!caret) return null;
  const token = line[caret - 1], { slots } = read(line);
  const held = (kinds: readonly Slot['kind'][], from: number): Slot | undefined => slots.find(slot => kinds.includes(slot.kind) && slot.from === from);
  let next: Place;
  if (isInk(token)) {
    next = token.ink.length > 1 ? { line: [...line.slice(0, caret - 1), { ink: token.ink.slice(0, -1) }, ...line.slice(caret)], caret } : without(line, [caret - 1], caret);
  } else if (token === OPEN) {
    // The mark of its slot goes, or for what is over a fraction's line what stands before the fraction.
    return backAt({ line, caret: caret - 1 });
  } else if (token === UP || token === DOWN || token === ROOT || token === OVER) {
    // The two bounds that an integral came with go together while neither holds anything.
    if (token === DOWN && line[caret] === OUT && line[caret + 1] === UP && line[caret + 2] === OUT) return at([...line.slice(0, caret - 1), ...line.slice(caret + 3)], caret - 1);
    const slot = held(token === ROOT ? ['under'] : token === OVER ? ['low'] : ['raised', 'lowered'], caret);
    const top = token === OVER ? slots.find(({ kind, to }) => kind === 'top' && to === caret - 1) : undefined;
    // e came with its exponent.
    const alone = token === UP && line[caret - 2] === 'e' && (!slot || slot.from === slot.to || (line[slot.from] === OPEN && slot.to - slot.from === 2));
    next = without(line, [...new Set([caret - 1, ...(alone ? [caret - 2] : []), ...borders(line, slot), ...borders(line, top)])], caret);
  } else {
    // A pair with nothing in it goes together.
    next = without(line, token === '(' && line[caret] === ')' ? [caret - 1, caret] : [caret - 1], caret);
  }
  const { caret: here } = next, rest = next.line.slice(here!), end = next.line[here! - 1];
  // A slot that is empty now takes nothing in from behind the caret.
  if (rest.length && (end === UP || end === DOWN) && rest[0] !== OUT && rest[0] !== OPEN) next = { line: [...next.line.slice(0, here!), OUT, ...rest], caret: here };
  if (((end === OVER || end === ROOT) && slips(rest[0])) || (end === OVER && isSign(rest[0]))) next = { line: [...next.line.slice(0, here!), APART, ...rest], caret: here };
  // At the end of the line nothing has to say where a slot ends.
  if (next.line.slice(here!).every(left => left === OUT)) next = { line: next.line.slice(0, here!), caret: null };
  return at(next.line, next.caret ?? next.line.length);
}

/** An end that a slot is given. `holds`: the caret is in that slot. */
interface Border { readonly at: number; readonly token: Token; readonly holds: boolean }

/**
 * The caret at `offset`, put there by a tap on something in the line. The slot it is in is given its ends, so that what
 * is written there next stays there: `x + 1` over a line needs no parentheses that anybody typed. `on` is what was tapped:
 * before a fraction and at the beginning of its top the caret is between the same two tokens. Null is beside all of it.
 */
export function settle(line: Line, offset: number, on: Origin | null = [offset, offset]): Place {
  const { slots } = read(line), slot = on ? around(slots, on) : undefined;
  const borders: Border[] = [], cut: number[] = [], done = new Set<Slot>();
  const enclose = (part: Slot): void => {
    if (part.grouped || done.has(part) || (part !== slot && part.from === part.to)) return;
    done.add(part);
    borders.push({ at: part.from, token: OPEN, holds: part === slot }, { at: part.to, token: SHUT, holds: part === slot });
  };
  /** Over the line of a fraction and under it. */
  const fraction = (over: number): void => { for (const part of slots) if ((part.kind === 'top' && part.to === over) || (part.kind === 'low' && part.from === over + 1)) enclose(part); };
  if (slot?.kind === 'top' || slot?.kind === 'low') fraction(slot.kind === 'top' ? slot.to : slot.from - 1);
  else if (slot?.kind === 'under') {
    enclose(slot);
    if (slot.ended && !slot.grouped) cut.push(slot.to);
  } else if (slot) {
    if (!slot.bound) enclose(slot);
    if (!slot.ended) borders.push({ at: slot.to, token: OUT, holds: true });
  }
  // What ends right before the caret, or begins right behind it, is given its end as well: what is written there stands beside it.
  for (const near of slots) {
    if ((on && near.from <= on[0] && on[1] <= near.to) || (slot && !(slot.from <= near.from && near.to <= slot.to))) continue;
    if (near.kind === 'top') { if (near.from === offset) fraction(near.to); }
    else if (near.to !== offset || near.from === near.to) continue;
    else if (near.kind === 'low') fraction(near.from - 1);
    else if (!near.ended && !(near.kind === 'under' && near.grouped)) borders.push({ at: near.to, token: OUT, holds: false });
  }
  const made: Token[] = [];
  let caret = 0;
  for (let k = 0; k <= line.length; k += 1) {
    const here = (opens: boolean, holds: boolean): Token[] => borders.filter(mark => mark.at === k && (mark.token === OPEN) === opens && mark.holds === holds).map(({ token }) => token);
    // What stands before the caret ends, and the caret is in its own slot; what ends that slot and what begins next is behind it.
    made.push(...here(false, false), ...here(true, true));
    if (k === offset) caret = made.length;
    made.push(...here(false, true), ...here(true, false));
    if (k < line.length && !cut.includes(k)) made.push(line[k]);
  }
  return at(made, caret);
}

/** The end of the line, by a tap behind it: what is raised or under a root or a fraction's line there is left. */
export function leave(line: Line): Place {
  const plain = ended(line);
  return read(plain).inside.some(({ empty }) => empty) ? { line: plain, caret: null } : settle(plain, plain.length, null);
}

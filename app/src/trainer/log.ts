// The append-only progress log (ADR 0010 section 3.6). No globals of its own: the store, the clock, the random bytes and
// the device description are all passed in.
//
// A line is identified by its bytes, a record by its `id`: what is stored is decided by line, what counts and in which
// order is decided by id. A private file is only ever appended to. After a write fails, the file is read again before
// anything else is written to it: what did reach it is taken in, and an unfinished last line is ended with `\n`.
import {
  validateTrainerEvent_answer, validateTrainerEvent_device, validateTrainerEvent_evidence, validateTrainerEvent_flag,
  validateTrainerEvent_prefs, validateTrainerEvent_reset, validateTrainerEvent_set_end, validateTrainerEvent_set_start,
  validateTrainerEvent_sheet
} from '../content/generated/validators';
import type { FlagEvent } from '../content/generated/trainer-event';
import type { PrivateStore } from '../native/types';
import { joinPrefs, withoutPrefs, type NewPrefs, type PrefsChange } from './prefs';
import type { DeviceDescription, DeviceLog, Line, NewEvent, OpenEventLog, Segment } from './types';

const MAX_LINE = 4096;
const AHEAD = 5 * 60_000;
const CHUNK = 1 << 22;
const DEVICE_PATH = 'trainer/device.json';
/** The record types of version 1, each with the check of its own shape. */
const TYPES = new Map<string, (value: unknown) => boolean>(Object.entries({
  device: validateTrainerEvent_device, prefs: validateTrainerEvent_prefs, set_start: validateTrainerEvent_set_start,
  answer: validateTrainerEvent_answer, set_end: validateTrainerEvent_set_end, sheet: validateTrainerEvent_sheet,
  flag: validateTrainerEvent_flag, evidence: validateTrainerEvent_evidence, reset: validateTrainerEvent_reset
}));
/** What was submitted and is not saved yet: the body as it was then, its line once built, and the write that took it up. */
interface Pending { body: NewEvent; line?: Line; into?: Pending; parts?: Part[] }
/** One change of the goals in a write, and the stamp it had, or would have had, when it could not be saved. */
interface Part { change: NewPrefs; at?: number }
const pendingOf = (body: NewEvent): Pending => ({ body, ...(body.type === 'prefs' ? { parts: [{ change: body }] } : {}) });
const HEX16 = /^[0-9a-f]{16}$/;
const HEX32 = /^[0-9a-f]{32}$/;

/** JSON in ASCII: every other character is written as `\u`. */
export const asciiJson = (value: unknown): string =>
  JSON.stringify(value).replace(/[\u007f-\uffff]/g, c => `\\u${c.charCodeAt(0).toString(16).padStart(4, '0')}`);

const counts = (n: unknown): boolean => Number.isInteger(n) && (n as number) >= 1;
export const isNewer = (line: Line): boolean => line.v > 1 || !TYPES.has(line.type);

/** The line without its `\n`, or null when it cannot be read. */
function readLine(raw: string): Line | null {
  if (raw.length + 1 > MAX_LINE || /[^\x20-\x7e]/.test(raw)) return null;
  let value: unknown;
  try { value = JSON.parse(raw); } catch { return null; }
  if (typeof value !== 'object' || value === null) return null;
  const { v, id, dev, seq, t, type } = value as Record<string, unknown>;
  // The check of a known type covers the envelope too.
  const check = v === 1 ? TYPES.get(type as string) : undefined;
  if (check ? !check(value) : !counts(v) || !counts(seq) || !counts(t) || typeof type !== 'string'
    || typeof id !== 'string' || !HEX32.test(id) || typeof dev !== 'string' || !HEX16.test(dev)) return null;
  return { id, dev, seq, t, type, v, raw } as Line;
}

/** `held` are lines that have been read before, by their bytes: such a line is not read again. */
export function parseSegment(text: string, held?: ReadonlyMap<string, Line>): Segment {
  const parts = text.split('\n');
  const torn = parts.pop() !== '';
  const lines: Line[] = [];
  let bad = 0, newer = 0;
  for (const raw of parts) {
    const line = held?.get(raw) ?? readLine(raw);
    if (!line) bad++;
    else {
      lines.push(line);
      if (isNewer(line)) newer++;
    }
  }
  return { lines, torn, bad, newer };
}

const compare = <T extends string | number>(a: T, b: T): number => (a < b ? -1 : a > b ? 1 : 0);
const byTime = (a: Line, b: Line): number => a.t - b.t || compare(a.id, b.id);

/** Of the lines that share an id, the one with the smallest `(t, dev, line)` counts. */
function keep(best: Map<string, Line>, line: Line): void {
  const other = best.get(line.id);
  if (!other || (line.t - other.t || compare(line.dev, other.dev) || compare(line.raw, other.raw)) < 0) best.set(line.id, line);
}

export function mergeLines(groups: Iterable<readonly Line[]>): Line[] {
  const best = new Map<string, Line>();
  for (const group of groups) for (const line of group) keep(best, line);
  return [...best.values()].sort(byTime);
}

export const nextStamp = (now: number, last: number): number => Math.max(now, last + 1);

/** A private file from `from` to its end: all of it by default. No file is empty text. */
export async function readPrivate(store: PrivateStore, path: string, from = 0): Promise<string> {
  let text = '';
  try {
    for (;;) {
      const part = await store.read(path, from + text.length, CHUNK);
      text += part.text;
      if (part.eof) return text;
    }
  } catch (error) {
    if ((error as { code?: unknown }).code === 'missing') return text;
    throw error;
  }
}

export const openEventLog: OpenEventLog = async (store, clock, random, describe) => {
  /** The line that counts of each id, and by their bytes those that lost a merge, which are few. Together, all that is held. */
  const best = new Map<string, Line>();
  const beaten = new Map<string, Line>();
  const topSeq = new Map<string, number>();
  const sizes = new Map<string, number>();
  // Files that have to be read again before they are written.
  const dirty = new Set<string>();
  // Both by the caller's event object, which only says which write is meant: what is not saved yet, and the append now
  // running.
  const unsaved = new WeakMap<NewEvent, Pending>();
  const running = new Map<NewEvent, Promise<Line>>();
  /** The changes of the goals that could not be saved, oldest first. The next one that is saved holds them too [C34]. */
  let lost: Pending[] = [];
  const listeners = new Set<() => void>();
  let merged: Line[] | null = null, all: Line[] | null = null;
  let changed = false, described = false;
  const stored = (): Line[] => (all ??= [...best.values(), ...beaten.values()]);
  /** The latest description of this installation, also from before it took a new id. */
  let known: DeviceDescription | null = null;
  let dev = '';

  function holds({ id, raw }: Pick<Line, 'id' | 'raw'>): boolean {
    const other = best.get(id);
    return !!other && (other.raw === raw || beaten.has(raw));
  }
  function hold(line: Line): void {
    if (holds(line)) return;
    const other = best.get(line.id);
    keep(best, line);
    const loser = best.get(line.id) === line ? other : line;
    if (loser) beaten.set(loser.raw, loser);
    topSeq.set(line.dev, Math.max(topSeq.get(line.dev) ?? 0, line.seq));
    merged = all = null;
    changed = true;
  }

  async function refresh(path: string, sync: boolean): Promise<void> {
    const text = await readPrivate(store, path);
    const end = text && !text.endsWith('\n') ? '\n' : '';
    // After a failed write, an append (also of nothing) makes what did arrive durable before it is taken in.
    const size = end || sync ? await store.append(path, end, text.length) : text.length;
    for (const line of parseSegment(text + end).lines) hold(line);
    sizes.set(path, size);
    dirty.delete(path);
  }

  async function settle(prefix: string): Promise<void> {
    for (const path of dirty) if (path.startsWith(prefix)) await refresh(path, true);
  }

  async function write(path: string, text: string): Promise<void> {
    try {
      sizes.set(path, await store.append(path, text, sizes.get(path) ?? 0));
    } catch (error) {
      // `bad-path` wrote nothing, and reading such a path would be refused as well.
      if ((error as { code?: unknown }).code !== 'bad-path') dirty.add(path);
      throw error;
    }
  }

  const ownPath = (t: number): string => `trainer/own/${new Date(t).toISOString().slice(0, 7)}.jsonl`;

  async function put(line: Line): Promise<void> {
    await write(ownPath(line.t), `${line.raw}\n`);
    hold(line);
  }

  /**
   * Another window of this installation writes the same files and counts `seq` on its own. Where this log has written
   * to a month, the size of the file gives that away before a record is added. Before its first record of a month
   * nothing does, so the files are looked at, and what the other window wrote, in whichever month, is taken in. True
   * when this device's `seq` is higher for it.
   */
  async function caughtUp(month: string): Promise<boolean> {
    if (sizes.get(month)) return false;
    const top = topSeq.get(dev);
    for (const { path, size } of await store.list())
      if (path.startsWith('trainer/own/') && size !== (sizes.get(path) ?? 0)) await refresh(path, false);
    return topSeq.get(dev) !== top;
  }

  /** The `t` of the preferences or flag that `event` replaces, however far ahead that is. */
  function replaced(event: NewEvent): number {
    let t = 0;
    if (event.type !== 'prefs' && event.type !== 'flag') return t;
    for (const line of best.values()) {
      if (line.v !== 1 || line.type !== event.type || line.t <= t) continue;
      if (event.type === 'flag' && (JSON.parse(line.raw) as FlagEvent).item !== event.item) continue;
      t = line.t;
    }
    return t;
  }

  function stamp(event: NewEvent | { type: 'device' }): number {
    const now = clock();
    let last = 0;
    for (const line of stored()) if (line.t > last && line.t <= now + AHEAD) last = line.t;
    if (event.type !== 'device') last = Math.max(last, replaced(event));
    return nextStamp(now, last);
  }

  function build(event: NewEvent | ({ type: 'device' } & DeviceDescription), id?: string): Line {
    const envelope = {
      v: 1, id: event.type === 'evidence' ? event.id : id ?? random(16), dev, seq: (topSeq.get(dev) ?? 0) + 1, t: stamp(event)
    };
    // The envelope is named first and last: it leads the line, and nothing the caller passed along can replace it.
    const line = readLine(asciiJson({ ...envelope, ...event, ...envelope }));
    if (!line || isNewer(line)) throw new Error('invalid trainer event');
    return line;
  }

  /** Writes a `device` record when none is held for this id, or the latest one says something else. */
  async function announce(renamed?: string): Promise<void> {
    let latest: Line | undefined;
    for (const line of stored())
      if (line.dev === dev && line.v === 1 && line.type === 'device' && (!latest || line.seq > latest.seq)) latest = line;
    const was = latest && JSON.parse(latest.raw) as DeviceDescription;
    known = was ?? known;
    const { platform, app, tz, ...rest } = await describe();
    // What the learner chose outlives what the system calls the device.
    const name = renamed ?? known?.name ?? rest.name;
    if (!was || was.name !== name || was.platform !== platform || was.app !== app || was.tz !== tz)
      await put(build({ type: 'device', name, platform, app, tz }));
    known = { name, platform, app, tz };
    described = true;
  }

  async function takeNewId(): Promise<void> {
    const next = random(8);
    const text = `${asciiJson({ v: 1, dev: next })}\n`;
    try {
      await store.replace(DEVICE_PATH, text);
    } catch (error) {
      // The new file may be in place all the same, and the native side goes by what it says.
      if (await readPrivate(store, DEVICE_PATH).catch(() => '') !== text) throw error;
    }
    dev = next;
    described = false;
  }

  let tail: Promise<unknown> = Promise.resolve();
  /** One write at a time, in the order asked for. Listeners hear of it once, also when it failed part of the way. */
  function queue<T>(job: () => Promise<T>): Promise<T> {
    const run = tail.then(job).finally(() => {
      if (!changed) return;
      changed = false;
      // A listener that throws must not turn a saved record into a rejected append.
      for (const listener of listeners) {
        try { listener(); } catch (error) { queueMicrotask(() => { throw error; }); }
      }
    });
    tail = run.catch(() => {});
    return run;
  }

  /** The goals that records stamped after `at` name. They are later choices. */
  function namedAfter(at: number): PrefsChange {
    let named: PrefsChange = {};
    for (const line of best.values())
      if (line.v === 1 && line.type === 'prefs' && line.t > at) named = joinPrefs(named, JSON.parse(line.raw) as PrefsChange);
    return named;
  }

  /** Puts what was lost of the goals into one record with `write`, the later change last. False when nothing of it is left. */
  function takeUp(write: Pending): boolean {
    // One whose line did reach its file is not lost.
    const all = (lost.includes(write) ? lost : [...lost, write]).filter(other => other === write || !(other.line && holds(other.line)));
    // From here on, trying one of the others again means this write.
    for (const other of all) if (other !== write) other.into = write;
    lost = [];
    write.parts = all.flatMap(({ parts = [] }) => parts);
    const body = write.parts.map(({ change, at }) => at === undefined ? change : withoutPrefs(change, namedAfter(at))).reduce(joinPrefs);
    if (JSON.stringify(body) !== JSON.stringify(write.body)) write.line = undefined;
    write.body = body;
    return Object.keys(body).length > 1;
  }

  /** From when on a record of another device is a later choice than this one. */
  function date({ parts = [] }: Pending, at: () => number): void {
    for (const part of parts) part.at ??= at();
  }

  async function appendNow(event: NewEvent, write: Pending): Promise<Line> {
    // Preferences and flags are stamped after what they replace, which a failed import may have left in its file.
    await settle(event.type === 'prefs' || event.type === 'flag' ? 'trainer/' : 'trainer/own/');
    const month = ownPath(clock());
    await caughtUp(month);
    if (write.line && holds(write.line)) return best.get(write.line.id)!;
    // With later choices in every field it names, the latest record held says what counts.
    if (event.type === 'prefs' && !takeUp(write)) return log.lines().filter(({ type, v }) => type === 'prefs' && v === 1).pop()!;
    const { body, line: prior } = write;
    if (body.type === 'evidence') {
      const same = best.get(body.id);
      if (same) return same;
    }
    if (!described) await announce();
    // The same line again, unless its seq has been used since, the device has a new id, or newer preferences or a newer
    // flag have been imported since.
    let line = prior;
    if (!line || line.dev !== dev || line.seq <= (topSeq.get(dev) ?? 0) || line.t <= replaced(body)) {
      try {
        line = build(body, prior?.id);
      } catch (error) {
        // A refused record is not one to try again: the caller may correct the object and append it.
        unsaved.delete(event);
        throw error;
      }
    }
    // Stamped after a record that is ahead of the clock, the line may belong to a later month than the clock's.
    if (ownPath(line.t) !== month && await caughtUp(ownPath(line.t))) line = build(body, line.id);
    const { t } = write.line = line;
    date(write, () => t);
    await put(line);
    return line;
  }

  for (const { path } of await store.list()) if (/^trainer\/(?:own|seen)\//.test(path)) dirty.add(path);
  // A line the app wrote just before it was killed may not be on the disk yet. Every own file is synced before its lines
  // count: the newest name need not be the one written last.
  for (const path of dirty) await refresh(path, path.startsWith('trainer/own/'));
  try {
    const saved = JSON.parse(await readPrivate(store, DEVICE_PATH)) as { v?: unknown; dev?: unknown };
    if (saved.v === 1 && typeof saved.dev === 'string' && HEX16.test(saved.dev)) dev = saved.dev;
  } catch { /* It cannot be read, so the device takes a new id. */ }
  if (!dev) await takeNewId();
  await announce();
  changed = false;

  const log: DeviceLog = {
    get dev() { return dev; },
    lines: () => (merged ??= [...best.values()].sort(byTime)),
    stored,
    append(event) {
      let run = running.get(event);
      if (!run) {
        const submitted = unsaved.get(event) ?? pendingOf(JSON.parse(JSON.stringify(event)) as NewEvent);
        unsaved.set(event, submitted);
        run = queue(async () => {
          let pending: Pending = submitted;
          while (pending.into) pending = pending.into;
          try {
            const line = await appendNow(event, pending);
            unsaved.delete(event);
            lost = lost.filter(write => write !== pending);
            return line;
          } catch (error) {
            // A refused record is no longer in `unsaved`.
            if (event.type === 'prefs' && unsaved.has(event)) {
              date(pending, () => stamp(event));
              if (!lost.includes(pending)) lost.push(pending);
            }
            throw error;
          }
        }).finally(() => running.delete(event));
        running.set(event, run);
      }
      return run;
    },
    importLines(lines) {
      const given = lines.map(({ id, raw }) => ({ id, raw }));
      return queue(async () => {
        await settle('trainer/');
        const byDevice = new Map<string, Map<string, Line>>();
        for (const one of given) {
          // Read again from the bytes, so nothing unreadable can get into the private files.
          const line = holds(one) ? null : readLine(one.raw);
          if (!line || holds(line)) continue;
          const group = byDevice.get(line.dev) ?? new Map<string, Line>();
          byDevice.set(line.dev, group.set(line.raw, line));
        }
        let count = 0;
        for (const [from, group] of byDevice) {
          await write(`trainer/seen/${from}.jsonl`, [...group.keys()].map(raw => `${raw}\n`).join(''));
          for (const line of group.values()) hold(line);
          count += group.size;
        }
        return count;
      });
    },
    rotateDevice: () => queue(async () => {
      await settle('trainer/');
      await takeNewId();
      changed = true;
      await announce();
      return dev;
    }),
    rename: name => queue(async () => {
      await settle('trainer/own/');
      await announce(name);
    }),
    subscribe(listener) {
      listeners.add(listener);
      return () => { listeners.delete(listener); };
    }
  };
  return log;
};

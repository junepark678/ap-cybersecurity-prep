// In-memory stand-ins for the contracts in `types.ts` and `native/types.ts`, for tests, the gallery and browser builds
// that have no native side. They keep the promises the callers rely on and nothing more.
import {
  FOLDER_READ_PATH, PRIVATE_PATH, folderWritePath,
  type DeviceHost, type DeviceInfo, type Entry, type FolderState, type NativeError, type NativeFailure, type PrivateStore, type SyncFolder
} from '../native/types';
import type { DeviceDescription, DeviceLog, LearnerState, Line, NewEvent, NextPick, Pick, SkillState, TrainerIndex } from './types';

export const nativeFailure = (code: NativeError): NativeFailure => Object.assign(new Error(code), { code });

export type StoreCall = 'list' | 'read' | 'append' | 'replace' | 'status' | 'pick' | 'forget';
export interface Controls {
  /** The files by path. A test may write here to tear, shorten or replace one behind the caller's back. */
  readonly files: Map<string, string>;
  /** Every later `call` rejects with `code`, writing nothing, until it is set back to null. */
  fail(call: StoreCall, code: NativeError | null): void;
}

function files(store: Map<string, string>, readable: (path: string) => boolean, writable: (path: string) => boolean, clock: () => number) {
  const times = new Map<string, { text: string; mtime: number }>();
  const failures = new Map<StoreCall, NativeError>();
  const check = (call: StoreCall, path?: string): void => {
    const code = failures.get(call);
    if (code) throw nativeFailure(code);
    if (path !== undefined && !(call === 'read' ? readable : writable)(path)) throw nativeFailure('bad-path');
  };
  // The time moves when the text does, so a file changed through `files` shows up in `list` like any other change.
  const mtime = (path: string, text: string): number => {
    const known = times.get(path);
    if (known?.text === text) return known.mtime;
    const next = { text, mtime: clock() };
    times.set(path, next);
    return next.mtime;
  };
  const io: PrivateStore = {
    async list(): Promise<Entry[]> {
      check('list');
      return [...store].filter(([path]) => readable(path)).map(([path, text]) => ({ path, size: text.length, mtime: mtime(path, text) }));
    },
    async read(path, offset, max) {
      check('read', path);
      const text = store.get(path);
      if (text === undefined) throw nativeFailure('missing');
      return { text: text.slice(offset, offset + max), eof: offset + max >= text.length };
    },
    async append(path, text, expectedSize) {
      check('append', path);
      const old = store.get(path) ?? '';
      if (old.length !== expectedSize) throw nativeFailure('size-mismatch');
      store.set(path, old + text);
      return old.length + text.length;
    },
    async replace(path, text, expectedSize) {
      check('replace', path);
      if (expectedSize !== undefined && (store.get(path) ?? '').length !== expectedSize) throw nativeFailure('size-mismatch');
      store.set(path, text);
    }
  };
  const controls: Controls = {
    files: store,
    fail(call, code) { if (code) failures.set(call, code); else failures.delete(call); }
  };
  return { io, controls, check };
}

export function fakePrivateStore(clock: () => number = () => 0): PrivateStore & Controls {
  const allowed = (path: string) => PRIVATE_PATH.test(path);
  const { io, controls } = files(new Map(), allowed, allowed, clock);
  return { ...io, ...controls };
}

/** The folder as the installation whose id is `dev()` sees it. Two of them over one `shared` map play two devices. */
export function fakeSyncFolder(dev: () => string, shared = new Map<string, string>(), clock: () => number = () => 0): SyncFolder & Controls & { setState(next: FolderState): void } {
  const { io, controls, check } = files(shared, path => FOLDER_READ_PATH.test(path), path => folderWritePath(dev()).test(path), clock);
  let current: FolderState = 'ready';
  const reach = (write: boolean): void => {
    if (current === 'off' || current === 'missing') throw nativeFailure('missing');
    if (current === 'no-permission' || (write && current === 'read-only')) throw nativeFailure(current);
  };
  return {
    ...controls,
    setState(next) { current = next; },
    async status() { check('status'); return { state: current, label: current === 'off' ? null : 'Trainer folder' }; },
    async pick() { check('pick'); current = 'ready'; return 'picked'; },
    async forget() { check('forget'); current = 'off'; },
    async list() { reach(false); return io.list(); },
    async read(path, offset, max) { reach(false); return io.read(path, offset, max); },
    async append(path, text, expectedSize) { reach(true); return io.append(path, text, expectedSize); },
    async replace(path, text, expectedSize) { reach(true); return io.replace(path, text, expectedSize); }
  };
}

export function fakeDeviceHost(info: Partial<DeviceInfo> = {}): DeviceHost & { awake: boolean } {
  return {
    awake: false,
    async info() { return { name: 'Test device', platform: 'linux', app: '0.0.0', webview: '0', ...info }; },
    async keepAwake(on) { this.awake = on; }
  };
}

const beats = (a: Line, b: Line): boolean =>
  a.t !== b.t ? a.t < b.t : a.dev !== b.dev ? a.dev < b.dev : a.raw < b.raw;

export type FakeEventLog = DeviceLog & { dev: string; fail(code: NativeError | null): void };
const TEST_DEVICE: DeviceDescription = { name: 'Test device', platform: 'linux', app: '0.0.0', tz: 'UTC' };
/**
 * A log that lives in memory, open and holding its `device` record. It stamps plainly: `t` is the clock, or one more
 * than its own last stamp.
 */
export function fakeEventLog(clock: () => number = () => 1, dev = '00000000000000d1', device = TEST_DEVICE): FakeEventLog {
  const held = new Map<string, Line>();
  const listeners = new Set<() => void>();
  let failure: NativeError | null = null;
  let ids = 0, devices = 0, seq = 0, last = 0;
  const changed = () => { for (const listener of listeners) listener(); };
  const merged = (): Line[] => {
    const best = new Map<string, Line>();
    for (const line of held.values()) {
      const other = best.get(line.id);
      if (!other || beats(line, other)) best.set(line.id, line);
    }
    return [...best.values()].sort((a, b) => a.t - b.t || (a.id < b.id ? -1 : 1));
  };
  const write = (event: NewEvent | ({ type: 'device' } & DeviceDescription)): Line => {
    last = Math.max(clock(), last + 1);
    const record = { v: 1, id: `${log.dev}${(++ids).toString(16).padStart(16, '0')}`, dev: log.dev, seq: ++seq, t: last, ...event };
    const raw = JSON.stringify(record).replace(/[\u007f-\uffff]/g, c => `\\u${c.charCodeAt(0).toString(16).padStart(4, '0')}`);
    const line: Line = { id: record.id, dev: record.dev, seq: record.seq, t: record.t, type: record.type, v: 1, raw };
    held.set(raw, line);
    changed();
    return line;
  };
  const log: FakeEventLog = {
    dev,
    fail(code) { failure = code; },
    lines: merged,
    stored: () => [...held.values()],
    async append(event) {
      if (failure) throw nativeFailure(failure);
      return (event.type === 'evidence' && merged().find(line => line.id === event.id)) || write(event);
    },
    async importLines(lines) {
      if (failure) throw nativeFailure(failure);
      const before = held.size;
      for (const line of lines) if (!held.has(line.raw)) held.set(line.raw, line);
      if (held.size > before) changed();
      return held.size - before;
    },
    async rotateDevice() {
      if (failure) throw nativeFailure(failure);
      log.dev = `${log.dev.slice(0, 12)}${(++devices).toString(16).padStart(4, '0')}`;
      seq = 0;
      write({ type: 'device', ...device });
      return log.dev;
    },
    async rename(name) {
      if (failure) throw nativeFailure(failure);
      device = { ...device, name };
      write({ type: 'device', ...device });
    },
    subscribe(listener) { listeners.add(listener); return () => { listeners.delete(listener); }; }
  };
  write({ type: 'device', ...device });
  return log;
}

/** The learner of an empty log: every skill of the index new, or as `known` says. */
export function fakeLearner(index: TrainerIndex, known: Record<string, Partial<SkillState>> = {}): LearnerState {
  const program = () => ({ on: true, exam: null });
  return {
    skills: new Map(index.skills.map(({ id }) => [id, {
      skill: id, n: 0, strength: 0.5, band: 'new', step: 0, dueAt: null, lastT: null, misses: 0, ...known[id]
    }])),
    groupRate: new Map(index.skills.map(({ group }) => [group, 0.5])),
    seen: new Map(), flagged: new Set(), recent: [],
    prefs: { programs: { cy: program(), bc: program(), 'sat-rw': program(), 'sat-math': program() }, minutes: 5, stars: [] },
    openSets: new Map()
  };
}

/** Hands out `picks` in order by how many questions are done, then null. */
export const fakePicker = (picks: readonly Pick[]): NextPick => (_state, _index, _plan, done) => picks[done.length] ?? null;

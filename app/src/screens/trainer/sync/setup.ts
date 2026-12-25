import { mergeLines, parseSegment } from '../../../trainer/log';
import type { DeviceDescription, DeviceLog, EventLog, Line, NewEvent, OpenEventLog } from '../../../trainer/types';

/*
 * What stands between the screens and the sync pass (`sync/engine.ts`), and knows three things the pass cannot: that a
 * folder was chosen and not yet agreed to, which records are not saved, and which are saved but not in the folder yet.
 * The screens may not import `sync` or `native`, so the shapes below repeat theirs and the host passes `createSync` in.
 */
type PrivateStore = Parameters<OpenEventLog>[0];
export type FolderState = 'off' | 'ready' | 'missing' | 'no-permission' | 'read-only';
/** `SyncFolder` of `native/types.ts`. */
export interface Folder extends PrivateStore {
  status(): Promise<{ state: FolderState; label: string | null; nested?: string | null; marker?: boolean }>;
  pick(): Promise<'picked' | 'cancelled'>;
  forget(): Promise<void>;
}
/** `SyncState` of `sync/state.ts`. */
export interface PassState {
  folder: FolderState; label: string | null; error: string | null; passedAt: number | null; unsynced: boolean;
  devices: { dev: string; name: string | null; lastAnswer: number | null; gap: number }[]; newer: number;
}
/** `Sync` of `sync/engine.ts`. */
export interface Engine {
  readonly state: PassState;
  subscribe(listener: () => void): () => void;
  run(): Promise<void>; visible(on: boolean): void; answered(): void;
  folderChanged(): Promise<void>; writeEverything(): Promise<void>;
}

export interface Holding { dev: string; name: string | null; answers: number; lastAnswer: number | null }
/** What was found in a folder that was chosen and is not in use yet. */
export type Review =
  | { kind: 'holds'; label: string | null; devices: Holding[] }
  /** It is `v1` or a device's directory in it, or it holds the right folder. */
  | { kind: 'inside'; label: string | null }
  | { kind: 'above'; label: string | null; nested: string }
  /** Syncthing keeps it for itself in the folder `shared`. */
  | { kind: 'own'; label: string; shared: string }
  | { kind: 'unreadable'; label: string | null };

export interface SyncView {
  /** The last pass, or null while none has looked at the folder now in use. */
  pass: PassState | null;
  review: Review | null;
  /** From the tap until it is done, also while the system's folder chooser is open. `opening` is the look at launch. */
  busy: 'opening' | 'choosing' | 'writing' | 'stopping' | null;
  /** The last tap that led to nothing. */
  failed: 'choose' | 'stop' | null;
  /** A record of progress or settings could not be saved on this device. */
  unsaved: boolean;
  /** Something is saved, or being saved, that the folder does not have yet. */
  waiting: boolean;
  /** What failed in the last pass was this device's own storage, not the folder. */
  ownStorage: boolean;
  /** `t` of the last record made here. */
  lastOwn: number | null;
}

export interface SyncSetup {
  /** The log for every part of the Trainer to write to: it knows which records are not saved. */
  readonly log: DeviceLog;
  readonly platform: DeviceDescription['platform'];
  view(): SyncView;
  subscribe(listener: () => void): () => void;
  /** Opens the folder chooser. A folder that holds progress, or is the wrong level, waits in `review`. */
  choose(): Promise<void>;
  /** "Use this folder". */
  accept(): Promise<void>;
  /** Forgets the folder. Its files and the progress on this device stay. */
  stop(): Promise<void>;
  /** True when this device holds nothing that is not in the folder. */
  writeEverything(): Promise<boolean>;
  /** Tries again to save what could not be saved. */
  retry(): Promise<void>;
}

export interface SyncSetupOptions<F extends Folder> {
  log: DeviceLog; store: PrivateStore; folder: F; platform: DeviceDescription['platform']; clock: () => number;
  createSync(options: { log: EventLog; store: PrivateStore; folder: Folder; clock: () => number }): Engine;
}

const codeOf = (error: unknown): unknown => (error as { code?: unknown } | null)?.code;
/** The last part of a path, or of Android's `primary:Documents/apcy-sync/v1`. */
const INSIDE = /(?:^|[/:])(?:v1|[0-9a-f]{16})\/?$/;
/** What Syncthing keeps for itself in a shared folder, or something in there, after the path of that folder. */
const OWN = /^(?:(.*?)\/)?\.st(?:folder|versions)(?:\/|$)/;
/** How much a file may grow between being listed and being read. */
const GROWTH = 1 << 16;
/** These carry the `t` of what they replace, which another device's fast clock may have set. */
const REPLACES = new Set(['prefs', 'flag']);

/** Who made the answers in these lines, the most answers first. */
export function holdings(lines: readonly Line[]): Holding[] {
  const found = new Map<string, Holding>();
  const named = new Map<string, number>();
  for (const line of mergeLines([lines])) {
    const at = found.get(line.dev) ?? { dev: line.dev, name: null, answers: 0, lastAnswer: null };
    found.set(line.dev, at);
    if (line.v !== 1) continue;
    if (line.type === 'answer') {
      at.answers++;
      at.lastAnswer = Math.max(at.lastAnswer ?? 0, line.t);
    }
    if (line.type === 'device' && line.seq > (named.get(line.dev) ?? 0)) {
      named.set(line.dev, line.seq);
      at.name = (JSON.parse(line.raw) as DeviceDescription).name;
    }
  }
  return [...found.values()].sort((a, b) => b.answers - a.answers || (a.dev < b.dev ? -1 : 1));
}

/**
 * The devices to name in a list: without those that have no answers while another one of the same name has some. A
 * copied profile leaves such ids behind. This device is always named.
 */
export function listed<D extends { dev: string; name: string | null; lastAnswer: number | null }>(devices: readonly D[], own: string): D[] {
  const answered = new Set(devices.filter(({ lastAnswer }) => lastAnswer !== null).map(({ name }) => name));
  return devices.filter(({ dev, name, lastAnswer }) => dev === own || lastAnswer !== null || name === null || !answered.has(name));
}

export function openSyncSetup<F extends Folder>({ log, store, folder, platform, clock, createSync }: SyncSetupOptions<F>): SyncSetup {
  const listeners = new Set<() => void>();
  let view: SyncView = {
    pass: null, review: null, busy: null, failed: null, unsaved: false, waiting: false, ownStorage: false, lastOwn: lastMade()
  };
  const show = (next: Partial<SyncView>): void => {
    view = { ...view, ...next };
    for (const listener of [...listeners]) listener();
  };

  // ---- What is saved, and what of it is in the folder ---------------------------------------------------------------

  /** Records that hold progress or settings and are being saved (false) or could not be (true). */
  const open = new Map<NewEvent, boolean>();
  /** The line each event object was saved as. Both "Try again" buttons hold the same object, and it is written once (C4). */
  const saved = new WeakMap<NewEvent, Line>();
  /** Records saved here so far; how many there were when the running pass began; how many the folder is known to hold. */
  let written = 0, atStart = 0, mirrored = 0;
  /** A file of ours was left for the next pass, because it had changed. */
  let skipped = false;

  function lastMade(): number | null {
    let last: Line | null = null;
    for (const line of log.stored()) if (line.dev === log.dev && !REPLACES.has(line.type) && line.seq > (last?.seq ?? 0)) last = line;
    return last?.t ?? null;
  }
  const writes = (): Partial<SyncView> => {
    const states = [...open.values()];
    return { unsaved: states.includes(true), waiting: states.includes(false) || written > mirrored || skipped };
  };
  /** The log puts a change of the goals that was lost into the next one, so only that one is left to wait for. */
  const takenUp = (event: NewEvent): void => {
    if (event.type === 'prefs') for (const [other, lost] of open) if (lost && other !== event && other.type === 'prefs') open.delete(other);
  };
  async function append(event: NewEvent): Promise<Line> {
    const before = saved.get(event);
    if (before) return before;
    // A set that did not start, or a mock that is imported again next time, is nothing to lose.
    const matters = event.type !== 'set_start' && event.type !== 'evidence';
    if (matters) { open.set(event, false); show(writes()); }
    try {
      const line = await log.append(event);
      saved.set(event, line);
      written++;
      if (matters) open.delete(event);
      takenUp(event);
      show({ ...writes(), ...(REPLACES.has(line.type) ? {} : { lastOwn: line.t }) });
      engine.answered();
      return line;
    } catch (error) {
      takenUp(event);
      if (matters) { open.set(event, true); show(writes()); }
      throw error;
    }
  }
  /** The running pass could not save here what it found in the folder. */
  let ownFailed = false;
  const notTaken = (error: unknown): never => {
    ownFailed = true;
    throw error;
  };
  const watched: DeviceLog = {
    get dev() { return log.dev; },
    lines: () => log.lines(), stored: () => log.stored(), append, subscribe: listener => log.subscribe(listener),
    importLines: lines => log.importLines(lines).catch(notTaken), rotateDevice: () => log.rotateDevice().catch(notTaken),
    async rename(name) {
      await log.rename(name);
      written++;
      show(writes());
      engine.answered();
    }
  };

  // ---- The folder, closed to the pass while nobody has agreed to it ---------------------------------------------------

  let closed = true;
  /** The running pass met a closed folder, so what it reports says nothing. */
  let refused = false;
  const through = <A extends unknown[], T>(call: (...args: A) => Promise<T>) => async (...args: A): Promise<T> => {
    if (closed) {
      refused = true;
      throw Object.assign(new Error('the folder is not in use'), { code: 'missing' });
    }
    try {
      return await call(...args);
    } catch (error) {
      if (codeOf(error) === 'size-mismatch') skipped = true;
      throw error;
    }
  };
  const status = through(() => folder.status());
  const engine = createSync({
    log: watched, store, clock,
    folder: {
      status() {
        // Every pass begins here.
        refused = ownFailed = skipped = false;
        atStart = written;
        return status();
      },
      pick: () => folder.pick(), forget: () => folder.forget(),
      list: through(() => folder.list()), read: through((path, offset, max) => folder.read(path, offset, max)),
      append: through((path, text, size) => folder.append(path, text, size)),
      replace: through((path, text, size) => folder.replace(path, text, size))
    }
  });
  engine.subscribe(() => {
    if (closed || refused) return;
    const pass = engine.state;
    if (pass.folder === 'ready' && !pass.error) mirrored = atStart;
    show({ pass, ownStorage: !!pass.error && ownFailed, ...writes() });
  });

  /** Lets the pass at the folder as it now is. */
  async function use(): Promise<void> {
    closed = false;
    show({ review: null, pass: null });
    await engine.folderChanged();
  }

  /** Looks into the folder that was just chosen. One with nothing new to this device is used; anything else is shown first. */
  async function inspect(): Promise<void> {
    let label: string | null = null;
    try {
      const found = await folder.status();
      label = found.label;
      const own = OWN.exec(label ?? '');
      // With no path before it there is only the name that the steps give the shared folder.
      if (own) return show({ review: { kind: 'own', label: own.input, shared: own[1]?.split('/').pop() || 'apcy-sync' } });
      if (found.state !== 'ready') return await use();
      const files = (await folder.list()).filter(({ path }) => path.startsWith('v1/'));
      if (!files.length) {
        if (label && INSIDE.test(label)) return show({ review: { kind: 'inside', label } });
        if (found.nested) return show({ review: { kind: 'above', label, nested: found.nested } });
        return await use();
      }
      const lines: Line[] = [];
      for (const { path, size } of files) lines.push(...parseSegment((await folder.read(path, 0, size + GROWTH)).text).lines);
      const held = new Set(log.stored().map(({ raw }) => raw));
      if (lines.length && lines.every(({ raw }) => held.has(raw))) return await use();
      show({ review: { kind: 'holds', label, devices: holdings(lines) } });
    } catch {
      show({ review: { kind: 'unreadable', label } });
    }
  }

  /** One tap at a time: a second chooser must not open over the first. */
  async function busy(what: NonNullable<SyncView['busy']>, work: () => Promise<void>): Promise<void> {
    if (view.busy) return;
    show({ busy: what, failed: null });
    try { await work(); } finally { show({ busy: null }); }
  }

  /**
   * The app may have been killed with the question on screen, and the folder left that nobody agreed to: none of its
   * devices is known here, or it has none, as one of the wrong level. Nobody can agree to one of Syncthing's own.
   */
  async function neverAgreed(): Promise<boolean> {
    const { state, label } = await folder.status();
    if (OWN.test(label ?? '')) return true;
    if (state !== 'ready') return false;
    const devices = new Set((await folder.list()).flatMap(({ path }) => /^v1\/([0-9a-f]{16})\//.exec(path)?.[1] ?? []));
    return !devices.has(log.dev) && !log.stored().some(({ dev }) => devices.has(dev));
  }

  void busy('opening', async () => {
    // If this fails, the first pass meets the same failure and reports it.
    if (await neverAgreed().catch(() => false)) await inspect();
    else closed = false;
    const seen = (): void => engine.visible(document.visibilityState === 'visible');
    document.addEventListener('visibilitychange', seen);
    seen();
  });

  return {
    log: watched, platform,
    view: () => view,
    subscribe(listener) { listeners.add(listener); return () => { listeners.delete(listener); }; },
    choose: () => busy('choosing', async () => {
      const before = closed;
      closed = true;
      let chosen = false;
      try { chosen = await folder.pick() === 'picked'; } catch { show({ failed: 'choose' }); }
      if (chosen) return inspect();
      closed = before;
      if (!closed) void engine.run();
    }),
    accept: () => use(),
    stop: () => busy('stopping', async () => {
      const before = closed;
      closed = true;
      try {
        await folder.forget();
      } catch {
        closed = before;
        return show({ failed: 'stop' });
      }
      await use();
    }),
    async writeEverything() {
      await busy('writing', () => engine.writeEverything());
      return !!view.pass && view.pass.folder === 'ready' && !view.pass.error && !view.waiting && !view.unsaved;
    },
    async retry() {
      await Promise.allSettled([...open].filter(([, lost]) => lost).map(([event]) => append(event)));
      // What kept it from being saved may have stopped the last pass as well.
      if (!view.unsaved) await engine.run();
    }
  };
}

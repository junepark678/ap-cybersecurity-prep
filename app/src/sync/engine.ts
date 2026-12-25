// The sync pass of ADR 0010 section 3.7 and when it runs. The private log is the truth and the folder a mirror of it, so
// nothing here removes a line from the log, and a pass that stops anywhere is simply run again.
//
// A line is identified by its bytes. A folder file is written only when this pass knows what it holds, and only under
// this device's directory. Step 7, the report, comes with #539.
import { NATIVE_ERRORS, type NativeError, type PrivateStore, type SyncFolder } from '../native/types';
import type { EventLog, Line } from '../trainer/types';
import { WAIT, absentDevices, carry, noteMissing } from './carry';
import { mirror, type Pass } from './mirror';
import { codeOf, remember, scan, type FolderFile } from './scan';
import { readMissing, summarise, writeMissing, type SyncState } from './state';

export type { DeviceSummary, SyncState } from './state';

const AFTER_ANSWER = 5_000;
const PERIOD = 60_000;
/** The first wait after a failed pass. It doubles with each further one, up to the longest. */
const RETRY = 5_000;
const LONGEST_RETRY = 5 * 60_000;

export interface Sync {
  readonly state: SyncState;
  /** Called after every pass. */
  subscribe(listener: () => void): () => void;
  /** Runs a pass now, or joins the one that waits for the running one: passes never overlap. Failures are in `state`. */
  run(): Promise<void>;
  /** The app was started or came to the foreground (true), or left it (false). */
  visible(on: boolean): void;
  /** A question was answered. */
  answered(): void;
  /** Call after the folder's `pick` or `forget`: every file is read again, now. */
  folderChanged(): Promise<void>;
  /** "Write everything I have": lines missing from the folder are written now instead of after a day. */
  writeEverything(): Promise<void>;
  stop(): void;
}

export interface SyncOptions { log: EventLog; store: PrivateStore; folder: SyncFolder; clock: () => number }

export function createSync({ log, store, folder, clock }: SyncOptions): Sync {
  let state: SyncState = { folder: 'off', label: null, error: null, passedAt: null, devices: [], newer: 0 };
  const listeners = new Set<() => void>();
  let known = new Map<string, FolderFile>();
  let missing: Map<string, number> | null = null;
  let unsaved = false;
  let reread = false, everything = false;
  // Both only spare work on a pass with nothing new.
  let summarised: readonly Line[] | null = null;
  let presence: { stored: readonly Line[]; files: FolderFile[]; dev: string; absent: Set<string> } | null = null;

  async function missingLines(pass: Pass, force: boolean): Promise<void> {
    const stored = log.stored();
    const files = [...pass.files.values()];
    if (!presence || presence.stored !== stored || presence.dev !== log.dev
      || presence.files.length !== files.length || presence.files.some((file, i) => file !== files[i])) {
      presence = { stored, files, dev: log.dev, absent: absentDevices(pass.files, stored, log.dev) };
    }
    missing ??= await readMissing(store);
    const now = clock();
    if (noteMissing(missing, presence.absent, now)) unsaved = true;
    if (unsaved) await writeMissing(store, missing).then(() => { unsaved = false; }, pass.fail);
    const due = [...presence.absent].filter(dev => force || now - missing!.get(dev)! >= WAIT);
    await carry(pass, stored, due.sort());
  }

  async function sync(pass: Pass, force: boolean): Promise<void> {
    const scanned = await scan(folder, known, pass.fail);
    pass.files = scanned.files;
    // The log may still have a late write of its own to take in, which would otherwise pass for another device's.
    await log.importLines([]);
    // A line in this device's directory, or under its id, that it does not hold: another installation has the same id.
    // The new id comes before the import, after which the line would be held.
    const suspects = scanned.fresh.flatMap(([path, { lines }]) =>
      lines.filter(line => line.dev === log.dev || path.startsWith(`v1/${log.dev}/`)));
    if (suspects.length) {
      const held = new Set(log.stored().map(line => line.raw));
      if (suspects.some(line => !held.has(line.raw))) await log.rotateDevice();
    }
    await log.importLines(scanned.fresh.flatMap(([, file]) => file.lines));
    pass.known = known = remember(pass.files);
    await mirror(pass);
    await missingLines(pass, force);
  }

  async function runPass(): Promise<void> {
    clearTimeout(period);
    const failures: unknown[] = [];
    const force = everything;
    if (reread) known = new Map();
    reread = everything = false;
    let { folder: found, label } = state;
    try {
      ({ state: found, label } = await folder.status());
      if (found === 'ready') {
        await sync({ log, store, folder, files: new Map(), known, fail: error => { failures.push(error); } }, force);
      } else {
        known = new Map();
      }
    } catch (error) {
      failures.push(error);
    }
    const code = failures.length ? codeOf(failures[0]) : null;
    const error = code === null ? null : NATIVE_ERRORS.includes(code as NativeError) ? code as NativeError : 'io';
    failed = error ? failed + 1 : 0;
    const stored = log.stored();
    const summary = stored === summarised ? null : summarise(stored, log.dev);
    summarised = stored;
    state = {
      ...state, ...summary, folder: found, label, error,
      passedAt: found === 'ready' && !error ? clock() : state.passedAt
    };
    plan();
    for (const listener of listeners) listener();
  }

  let shown = false, failed = 0;
  let period: ReturnType<typeof setTimeout> | undefined, soon: ReturnType<typeof setTimeout> | undefined;
  let tail = Promise.resolve();
  let waiting: Promise<void> | null = null;

  function run(): Promise<void> {
    if (!waiting) {
      waiting = tail.then(() => {
        waiting = null;
        return runPass();
      });
      // A listener that throws must not stop later passes.
      tail = waiting.catch(() => {});
    }
    return waiting;
  }

  function plan(): void {
    clearTimeout(period);
    if (shown) period = setTimeout(() => void run(), failed ? Math.min(RETRY * 2 ** (failed - 1), LONGEST_RETRY) : PERIOD);
  }

  return {
    get state() { return state; },
    subscribe(listener) {
      listeners.add(listener);
      return () => { listeners.delete(listener); };
    },
    run,
    visible(on) {
      shown = on;
      if (on) void run();
      else clearTimeout(period);
    },
    answered() {
      // While passes fail, the retry that is planned stands.
      if (failed || soon !== undefined) return;
      soon = setTimeout(() => {
        soon = undefined;
        void run();
      }, AFTER_ANSWER);
    },
    folderChanged() {
      reread = true;
      return run();
    },
    writeEverything() {
      reread = everything = true;
      return run();
    },
    stop() {
      shown = false;
      clearTimeout(period);
      clearTimeout(soon);
      soon = undefined;
    }
  };
}

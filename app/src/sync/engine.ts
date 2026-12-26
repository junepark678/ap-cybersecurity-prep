// The sync pass of ADR 0010 section 3.7 and when it runs. The private log is the truth and the folder a mirror of it, so
// nothing here removes a line from the log, and a pass that stops anywhere is simply run again.
//
// A line is identified by its bytes. A folder file is written only when this pass knows what it holds, and only under
// this device's directory, but for its own report. The dropped packs are taken from the same list of the folder.
import { NATIVE_ERRORS, type NativeError, type PrivateStore, type SyncFolder } from '../native/types';
import type { EventLog, Line } from '../trainer/types';
import { WAIT, absentDevices, ask, carry, noteMissing } from './carry';
import { mirror, type Pass } from './mirror';
import type { Shelf } from './packs';
import type { Report } from './report';
import { codeOf, remember, scan, type FolderFile } from './scan';
import { readMissing, summarise, writeMissing, type SyncState } from './state';

export type { DeviceSummary, SyncState } from './state';

const AFTER_ANSWER = 5_000;
const PERIOD = 60_000;
/** The first wait after a failed pass. It doubles with each further one, up to the longest. */
const RETRY = 5_000;
const LONGEST_RETRY = 5 * 60_000;
/** How far the report may fall behind while the app is in use. Leaving the app writes it at once, and so does a start. */
const REPORT_EVERY = 10 * 60_000;

export interface Sync {
  readonly state: SyncState;
  /** Called after every pass. */
  subscribe(listener: () => void): () => void;
  /** Runs a pass now, or joins the one that waits for the running one: passes never overlap. Failures are in `state`. */
  run(): Promise<void>;
  /**
   * The app was started or came to the foreground (true), or left it (false). On leaving with an answer that no
   * successful pass has taken up, with a report that is behind, or after a failed pass, one runs at once.
   */
  visible(on: boolean): void;
  /** A question was answered. */
  answered(): void;
  /** Call after the folder's `pick` or `forget`: every file is read again, now. */
  folderChanged(): Promise<void>;
  /**
   * "Write everything I have": lines missing from the folder are written now instead of after a day, and until they are
   * seen there. A write that does not go through shows as an error.
   */
  writeEverything(): Promise<void>;
  stop(): void;
}

export interface SyncOptions {
  log: EventLog; store: PrivateStore; folder: SyncFolder; clock: () => number;
  /** Where the folder's packs go, and what writes this device's report. Without them neither is looked at. */
  packs?: Shelf; report?: Report;
}

export function createSync({ log, store, folder, clock, packs, report }: SyncOptions): Sync {
  let state: SyncState = { folder: 'off', label: null, error: null, passedAt: null, unsynced: false, devices: [], newer: 0, lacking: [] };
  const listeners = new Set<() => void>();
  let known = new Map<string, FolderFile>();
  let missing: Map<string, number> | null = null;
  let unsaved = false;
  let reread = false;
  // How often "Write everything I have" was pressed, and how many of those presses a pass has noted in `missing`.
  let pressed = 0, noted = 0;
  /** When every file was last read, so that a change that shows in neither size nor time is found within a day. */
  let readAll = 0;
  /** When the report was last brought up to date and of which lines, and whether the app has been left since. */
  let reported = -Infinity, told: readonly Line[] | null = null, left = false;
  const mismatched = new Set<string>();
  // Both only spare work on a pass with nothing new.
  let summarised: readonly Line[] | null = null;
  let presence: { stored: readonly Line[]; files: FolderFile[]; dev: string; absent: Set<string> } | null = null;

  /** Returns the devices whose lines the folder still lacks when this is done. */
  async function missingLines(pass: Pass, press: number): Promise<string[]> {
    const stored = log.stored();
    const files = [...pass.files.values()];
    if (!presence || presence.stored !== stored || presence.dev !== log.dev
      || presence.files.length !== files.length || presence.files.some((file, i) => file !== files[i])) {
      presence = { stored, files, dev: log.dev, absent: absentDevices(pass.files, stored, log.dev) };
    }
    missing ??= await readMissing(store);
    const now = clock();
    if (noteMissing(missing, presence.absent, now)) unsaved = true;
    if (pass.forced) {
      if (ask(missing, presence.absent)) unsaved = true;
      noted = press;
    }
    if (unsaved) await writeMissing(store, missing).then(() => { unsaved = false; }, pass.fail);
    const due = [...presence.absent].filter(dev => now - missing!.get(dev)! >= WAIT);
    const written = await carry(pass, stored, due.sort(), missing);
    return [...presence.absent].filter(dev => !written.includes(dev)).sort();
  }

  /** Returns what `missingLines` does. */
  async function sync(pass: Pass, press: number, leaving: boolean): Promise<string[]> {
    const now = clock();
    if (now < readAll || now - readAll >= WAIT) known = new Map();
    const all = !known.size;
    // A pass that reads everything meets mostly lines that are held already.
    const scanned = await scan(folder, known, pass.fail, all ? new Map(log.stored().map(line => [line.raw, line])) : undefined);
    pass.files = scanned.files;
    // Before the mirroring, so that new questions arrive also where the folder cannot be written.
    await packs?.update(folder, scanned.entries, all);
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
    if (all) readAll = now;
    await mirror(pass);
    const lacking = await missingLines(pass, press);
    // Step 7: after the import, so that it also covers what has just arrived. Not after each answer [C44]: its reader
    // is outside the app and makes packs from it, and each version of it is a file for the synchroniser to send.
    // A pass that reads everything writes it too: the first one after a start, and that of "Write everything I have".
    if (!report || !(all || leaving || now < reported || now - reported >= REPORT_EVERY)) return lacking;
    const lines = log.lines();
    await report.write(folder, scanned.entries, all).then(() => { reported = now; told = lines; }, (error: unknown) => {
      // The next pass tries again: it would otherwise say that all is well with the report still behind.
      reported = -Infinity;
      pass.fail(error);
    });
    return lacking;
  }

  async function runPass(): Promise<void> {
    clearTimeout(period);
    clearTimeout(soon);
    soon = undefined;
    const answers = answered;
    let behind = false;
    const failures: unknown[] = [];
    const press = pressed, forced = press > noted, leaving = left;
    left = false;
    if (reread || forced) known = new Map();
    reread = false;
    let { folder: found, label } = state;
    let unsynced = false;
    // A pass that does not get as far as looking says nothing new of it, and a folder that is not there lacks nothing.
    let { lacking } = state;
    try {
      const status = await folder.status();
      ({ state: found, label } = status);
      if (found === 'ready') {
        const fail = (error: unknown): void => { failures.push(error); };
        const pass: Pass = { log, store, folder, files: new Map(), known, fail, behind: () => { behind = true; }, forced, mismatched };
        lacking = await sync(pass, press, leaving);
        unsynced = status.marker === false && [...pass.files.keys()].every(path => path.startsWith(`v1/${log.dev}/`));
      } else {
        known = new Map();
        lacking = [];
        // With no folder chosen there are no packs. One that cannot be reached for a while keeps those it gave.
        if (found === 'off') packs?.clear();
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
    const done = found === 'ready' && !error && !behind;
    if (done) sent = answers;
    state = { ...state, ...summary, folder: found, label, error, unsynced, lacking, passedAt: done ? clock() : state.passedAt };
    plan();
    // The file is read again and written at once. A second mismatch is an error, which starts nothing.
    if (behind && !error) void run();
    for (const listener of listeners) listener();
  }

  let shown = false, failed = 0;
  // Answers so far, and how many of them a successful pass has taken up.
  let answered = 0, sent = 0;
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
      const leaving = shown && !on;
      shown = on;
      if (on) {
        void run();
        return;
      }
      clearTimeout(period);
      // A phone freezes a hidden app within seconds, so what has not gone out is tried once more now, and the report
      // is brought up to date. No retry follows while hidden.
      if (leaving && (answered > sent || failed || (report && told !== log.lines()))) {
        left = true;
        void run();
      }
    },
    answered() {
      answered++;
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
      pressed++;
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

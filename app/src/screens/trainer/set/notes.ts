// What the learner notes on a question while working on it: the choices struck out (#714) and, on the phone, the
// scratch paper (#721). It is kept for the questions that were last on the page, on this device only: it is written
// to no record, is never synced and leaves no trace in the log. It comes back with its question after a sheet, after
// the app was closed, and after the answer was checked; it goes with its set, and at the latest when eight questions
// have followed it.
const KEY = 'apcy:trainer-notes';
export const KEPT = 8;
/** As much as the papers may take together, in characters of what is stored: a long scribble does not fill the device. */
export const ROOM = 400_000;
const WRITE_MS = 250;

/** A scratch paper: its lines, each the keys that were typed and the strokes that were drawn (`shell/phone/paper/line.ts`). */
export type Scratch = readonly (readonly (string | { readonly ink: readonly (readonly number[])[] })[])[];
export interface Note { readonly struck?: readonly string[]; readonly paper?: Scratch }

const NONE: Note = {};
let open: Map<string, Note> | null = null;
let timer: ReturnType<typeof setTimeout> | undefined;
/** The question whose note changed last: it is the one being written, and is never the one that goes. */
let writing: string | null = null;

const isScratch = (value: unknown): value is Scratch => Array.isArray(value) && value.every(line => Array.isArray(line) && line.every(token => typeof token === 'string'
  || (typeof token === 'object' && token !== null && Array.isArray((token as { ink?: unknown }).ink) && (token as { ink: unknown[] }).ink.every(stroke => Array.isArray(stroke) && stroke.every(Number.isFinite)))));

function held(): Map<string, Note> {
  if (open) return open;
  open = new Map();
  try {
    const stored = JSON.parse(localStorage.getItem(KEY) ?? '[]') as unknown;
    if (Array.isArray(stored)) for (const entry of stored.slice(-KEPT) as unknown[]) {
      if (!Array.isArray(entry) || typeof entry[0] !== 'string' || typeof entry[1] !== 'object' || entry[1] === null) continue;
      const { struck, paper } = entry[1] as { struck?: unknown; paper?: unknown };
      const note: Note = { ...(Array.isArray(struck) && struck.every(id => typeof id === 'string') ? { struck: struck as string[] } : {}), ...(isScratch(paper) ? { paper } : {}) };
      if (note.struck?.length || note.paper?.length) open.set(entry[0], note);
    }
  } catch { /* Nothing kept, or nothing that can be read: the notes begin anew. */ }
  return open;
}

/** What is stored: all of it where it fits; else the oldest papers go first, and then the oldest lines of the one being written. */
export function stored(notes: ReadonlyMap<string, Note>, writing: string | null, room = ROOM): string {
  const entries = [...notes];
  let text = JSON.stringify(entries);
  for (let at = 0; text.length > room && at < entries.length; at += 1) {
    const [question, note] = entries[at];
    if (question === writing || !note.paper) continue;
    entries[at] = [question, { ...(note.struck ? { struck: note.struck } : {}) }];
    text = JSON.stringify(entries);
  }
  const mine = entries.findIndex(([question]) => question === writing);
  while (text.length > room && mine >= 0 && (entries[mine][1].paper?.length ?? 0) > 1) {
    const [question, note] = entries[mine];
    entries[mine] = [question, { ...note, paper: note.paper!.slice(Math.ceil(note.paper!.length / 4)) }];
    text = JSON.stringify(entries);
  }
  return text.length > room ? '[]' : text;
}

function write(): void {
  clearTimeout(timer);
  timer = undefined;
  if (!open) return;
  try { if (open.size) localStorage.setItem(KEY, stored(open, writing)); else localStorage.removeItem(KEY); } catch { /* They last as long as the app is open. */ }
}
// A closed app has written what it holds.
if (typeof addEventListener === 'function') {
  addEventListener('pagehide', write);
  if (typeof document !== 'undefined') document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'hidden') write(); });
}

export const notes = {
  of: (question: string): Note => held().get(question) ?? NONE,
  /** Changes a part of a question's note. An empty part is taken away, and a question with no note is forgotten. */
  keep(question: string, change: Note): void {
    const all = held(), { struck, paper } = { ...all.get(question), ...change };
    const note: Note = { ...(struck?.length ? { struck } : {}), ...(paper?.some(line => line.length) ? { paper } : {}) };
    all.delete(question);
    if (note.struck || note.paper) all.set(question, note);
    writing = question;
    for (const old of all.keys()) { if (all.size <= KEPT) break; all.delete(old); }
    timer ??= setTimeout(write, WRITE_MS);
  },
  /** The set is over: what was noted on its questions goes with it. A question's name begins with its set. */
  drop(set: string): void {
    const all = held();
    let gone = false;
    for (const question of [...all.keys()]) if (question.startsWith(`${set} `)) gone = all.delete(question) || gone;
    if (gone) write();
  },
  /** Writes what waits to be written. */
  flush: write,
  /** For tests: as after a start of the app. */
  forget(): void { clearTimeout(timer); timer = undefined; open = null; writing = null; },
};

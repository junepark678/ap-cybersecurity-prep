// The launch matrix's export check (#308), kept apart from probe.mjs so it can be tested without a display.
//
// The shell stages each download in a private `.practice-export-<nonce>/` directory inside Downloads and
// removes it right after it links the finished file to its public name (app/src-tauri/src/export.rs).
// A reader that lists Downloads can therefore see a name that is gone a moment later. The check must
// treat that as "not there yet", never as a failure, and it must still fail on anything the shell should
// never do: a public name with bytes other than the export, more than one new file, or a staging
// directory left behind.
import nodeFs from 'node:fs';
import path from 'node:path';

/** The only public names the shell creates: `practice-attempt-YYYYMMDD-HHMMSS[-N].json`. */
export const PUBLIC_NAME = /^practice-attempt-\d{8}-\d{6}(?:-\d+)?\.json$/;
export const STAGING_NAME = /^\.practice-export-[0-9a-f]{16}$/;

const gone = (error) => error?.code === 'ENOENT' || error?.code === 'ENOTDIR';

/** Names in `dir`, or none if it does not exist yet. */
export function list(dir, fs = nodeFs) {
  try {
    return fs.readdirSync(dir);
  } catch (error) {
    if (gone(error)) return [];
    throw error;
  }
}

/**
 * One look at Downloads: every entry that was not in `before`, read once. An entry that disappears
 * between the listing and the read is skipped (the shell's staging directory does exactly that).
 */
export function look(dir, before, fs = nodeFs) {
  const entries = [];
  for (const name of list(dir, fs)) {
    if (before.includes(name)) continue;
    const file = path.join(dir, name);
    try {
      const stat = fs.lstatSync(file);
      if (stat.isDirectory()) entries.push({ name, kind: 'directory' });
      else if (stat.isFile()) entries.push({ name, kind: 'file', bytes: fs.readFileSync(file), links: stat.nlink });
      else entries.push({ name, kind: 'other' });
    } catch (error) {
      if (!gone(error)) throw error;
    }
  }
  return entries;
}

/**
 * Folds one look into the running verdict. `state` starts as `{ wrong: [] }`; a public name is wrong if
 * any read of it ever differs from the payload, which is what a partial, stale or foreign write shows.
 */
export function judge(state, entries, payload) {
  const expected = Buffer.from(payload);
  for (const entry of entries) {
    if (entry.kind !== 'file' || !PUBLIC_NAME.test(entry.name)) continue;
    if (!entry.bytes.equals(expected) && !state.wrong.some((w) => w.name === entry.name && w.bytes.equals(entry.bytes))) {
      state.wrong.push({ name: entry.name, bytes: entry.bytes });
    }
  }
  const matched = entries.filter((e) => e.kind === 'file' && PUBLIC_NAME.test(e.name) && e.bytes.equals(expected));
  return { matched, entries };
}

/** The final verdict once the export has had time to settle; `detail` is what the matrix records. */
export function verdict(state, entries, payload) {
  const expected = Buffer.from(payload);
  const files = entries.filter((e) => e.kind === 'file');
  const problems = [];
  const good = files.filter((e) => PUBLIC_NAME.test(e.name) && e.bytes.equals(expected));
  if (good.length !== 1) problems.push(`${good.length} files with the exported bytes`);
  for (const e of files) if (!(PUBLIC_NAME.test(e.name) && e.bytes.equals(expected))) problems.push(`unexpected file ${e.name}`);
  for (const e of good) if (e.links !== 1) problems.push(`${e.name} has ${e.links} links`);
  for (const e of entries) if (e.kind !== 'file') problems.push(`left behind: ${e.name}${e.kind === 'directory' ? '/' : ''}`);
  for (const w of state.wrong) problems.push(`${w.name} was read with other bytes`);
  const show = (bytes) => JSON.stringify(bytes.subarray(0, 96).toString('latin1'));
  return {
    pass: problems.length === 0,
    detail: {
      problems,
      seen: entries.map((e) => (e.kind === 'file' ? `${e.name} (${e.bytes.length} bytes, links ${e.links}, ${show(e.bytes)})` : `${e.name} (${e.kind})`)),
      wrongReads: state.wrong.map((w) => `${w.name}: ${show(w.bytes)}`),
    },
  };
}

/**
 * Polls Downloads until a public file with the payload appears, then keeps polling for the whole of
 * `settleMs` and judges the last look. The shell removes its staging directory within that time, so
 * a staging directory, second copy or extra link still there at the end is a failure, and a public
 * name read with other bytes at any point during the interval stays one. Never throws for a vanished
 * entry. The interval also runs after a miss, so the caller can reuse it as a plain wait.
 */
export async function awaitExport({ dir, before, payload, timeoutMs = 20_000, settleMs = 2000, stepMs = 50, fs = nodeFs,
  sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms)), now = () => Date.now() }) {
  const state = { wrong: [] };
  const end = now() + timeoutMs;
  let found = false;
  for (;;) {
    const { matched } = judge(state, look(dir, before, fs), payload);
    if (matched.length > 0) { found = true; break; }
    if (now() > end) break;
    await sleep(stepMs);
  }
  // Never stop early: a change that lands after the staging directory has gone must still be seen.
  const settleEnd = now() + settleMs;
  let entries = look(dir, before, fs);
  judge(state, entries, payload);
  while (now() < settleEnd) {
    await sleep(Math.min(stepMs, Math.max(1, settleEnd - now())));
    entries = look(dir, before, fs);
    judge(state, entries, payload);
  }
  const result = { ...verdict(state, entries, payload), entries };
  if (!found) result.detail.problems.unshift(`no file with the exported bytes within ${timeoutMs} ms`);
  result.pass = result.pass && found;
  return result;
}

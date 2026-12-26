// Step 5 of the pass: this device's months in the folder, byte for byte as in the private log.
import type { PrivateStore, SyncFolder } from '../native/types';
import { parseSegment, readPrivate } from '../trainer/log';
import type { EventLog, Line } from '../trainer/types';
import { codeOf, type FolderFile } from './scan';

export interface Pass {
  log: EventLog;
  store: PrivateStore;
  folder: SyncFolder;
  /** The folder as this pass has it: what was examined, then what was written. */
  files: Map<string, FolderFile>;
  /** What the next pass need not read. */
  known: Map<string, FolderFile>;
  fail(error: unknown): void;
  /** A month of this device found another size, so what the folder was to get is not there yet. */
  behind(): void;
  /** "Write everything I have": a write that does not go through fails the pass. */
  forced: boolean;
  /** The paths whose last write found another size than the pass had seen. Kept from pass to pass. */
  mismatched: Set<string>;
}

/** Fails the pass over a write that did not happen. */
export const unwritten = (pass: Pass, path: string): void =>
  pass.fail(Object.assign(new Error(`not written: ${path}`), { code: 'io' }));

/**
 * Makes one write to a file of this device, which then holds `text`. On `size-mismatch` the file is left for the next
 * pass, which reads it first. That passes without a word once: not when it happens again, nor in a forced write. Any
 * other failure is reported and keeps the other files from nothing. True when the size was another. `lines` are those
 * of `text`, where the caller has them, and `mirrors` is what the file then says of its private month.
 */
export async function publish(
  pass: Pass, path: string, text: string, write: () => Promise<unknown>,
  { forced = pass.forced, lines, mirrors }: { forced?: boolean; lines?: Line[]; mirrors?: string } = {}
): Promise<boolean> {
  pass.known.delete(path);
  try {
    await write();
  } catch (error) {
    if (codeOf(error) !== 'size-mismatch') {
      pass.fail(error);
      return false;
    }
    if (forced || pass.mismatched.has(path)) unwritten(pass, path);
    pass.mismatched.add(path);
    return true;
  }
  pass.mismatched.delete(path);
  const file: FolderFile = { size: text.length, mtime: 0, text, lines: lines ?? parseSegment(text).lines, whole: true };
  if (mirrors !== undefined) file.mirrors = mirrors;
  pass.files.set(path, file);
  // The next pass reads the file all the same, as no listed time is this one. Its lines are known if it still holds this.
  pass.known.set(path, { ...file, mtime: NaN });
  return false;
}

const OWN = /^trainer\/own\/(\d{4}-\d{2}\.jsonl)$/;

export async function mirror(pass: Pass): Promise<void> {
  const { log, store, folder, files } = pass;
  for (const { path, size, mtime } of (await store.list()).sort((a, b) => (a.path < b.path ? -1 : 1))) {
    const month = OWN.exec(path)?.[1];
    if (!month || !size) continue;
    const target = `v1/${log.dev}/${month}`;
    const file = files.get(target);
    const stamp = `${size}:${mtime}`;
    if (file && !file.whole) {
      if (pass.forced) unwritten(pass, target);
      continue;
    }
    if (file && file.mirrors === stamp) continue;
    const theirs = file?.text ?? '';
    // What the folder holds was the beginning of this month when the two were last compared, and a private file is only
    // ever appended to. Then only what has come since is read, from the newline that ends what the folder holds.
    let from = file?.mirrors !== undefined && theirs && size >= theirs.length ? theirs.length - 1 : 0;
    let part = await readPrivate(store, path, from);
    if (from && part[0] !== '\n') part = await readPrivate(store, path, from = 0);
    part = part.slice(0, part.lastIndexOf('\n') + 1);
    const mine = from ? theirs + part.slice(1) : part;
    if (mine === theirs) {
      pass.mismatched.delete(target);
      if (file) file.mirrors = stamp;
      continue;
    }
    if (!mine) continue;
    // An append may have been under way. Once the log is done with it, what was read must still be there: a write that
    // failed and was taken back must not go out, or this device would later take its own line for another's.
    await log.importLines([]);
    if (!(await readPrivate(store, path, from)).startsWith(part)) {
      if (pass.forced) unwritten(pass, target);
      continue;
    }
    const grows = mine.startsWith(theirs);
    const write = grows
      ? () => folder.append(target, mine.slice(theirs.length), theirs.length)
      : () => folder.replace(target, mine, theirs.length);
    // Added after a whole line, the new lines follow the ones that are known.
    const lines = file && grows && theirs.endsWith('\n') ? [...file.lines, ...parseSegment(mine.slice(theirs.length)).lines] : undefined;
    if (await publish(pass, target, mine, write, { lines, mirrors: '' })) pass.behind();
  }
}

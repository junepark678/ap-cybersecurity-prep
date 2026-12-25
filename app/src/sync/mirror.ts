// Step 5 of the pass: this device's months in the folder, byte for byte as in the private log.
import type { PrivateStore, SyncFolder } from '../native/types';
import { parseSegment, readPrivate } from '../trainer/log';
import type { EventLog } from '../trainer/types';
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
}

/**
 * Makes one write to a file of this device, which then holds `text`. On `size-mismatch` the file is left for the next
 * pass, which reads it first. Any other failure is reported and keeps the other files from nothing.
 */
export async function publish(pass: Pass, path: string, text: string, write: () => Promise<unknown>): Promise<void> {
  pass.known.delete(path);
  try {
    await write();
  } catch (error) {
    if (codeOf(error) !== 'size-mismatch') pass.fail(error);
    return;
  }
  pass.files.set(path, { size: text.length, mtime: 0, text, lines: parseSegment(text).lines, whole: true });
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
    if (file && (!file.whole || file.mirrors === stamp)) continue;
    const text = await readPrivate(store, path);
    const mine = text.slice(0, text.lastIndexOf('\n') + 1);
    // An append may have been under way. Once the log is done with it, what was read must still be there: a write that
    // failed and was taken back must not go out, or this device would later take its own line for another's.
    await log.importLines([]);
    if (!(await readPrivate(store, path)).startsWith(mine)) continue;
    const theirs = file?.text ?? '';
    if (mine === theirs) {
      if (file) file.mirrors = stamp;
    } else if (mine.startsWith(theirs)) {
      await publish(pass, target, mine, () => folder.append(target, mine.slice(theirs.length), theirs.length));
    } else if (mine) {
      await publish(pass, target, mine, () => folder.replace(target, mine, theirs.length));
    }
  }
}

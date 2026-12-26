// Step 2 of the pass: what the folder holds. Only a file whose size or time changed is read.
import type { SyncFolder } from '../native/types';
import { parseSegment } from '../trainer/log';
import type { Line } from '../trainer/types';

/** What a pass knows of one folder file. */
export interface FolderFile {
  /** As listed. */
  size: number;
  mtime: number;
  /** As read, always in one call, so that it is one version of the file. */
  text: string;
  lines: Line[];
  /** False when `text` is not the whole file: it grew past what was asked for, or could not be read. It is not written. */
  whole: boolean;
  /**
   * For a month of this device: the private file's size and time when the two were last seen to be the same, or the
   * empty text when it was the same at some other time. Either way it is the beginning of the private file.
   */
  mirrors?: string;
}

/** How much a file may grow between being listed and being read and still arrive whole. */
const GROWTH = 1 << 16;

export const codeOf = (error: unknown): unknown => (error as { code?: unknown }).code;

/**
 * Every log file in the folder: from `known` where it has not changed, otherwise read and also in `fresh`. A file that
 * cannot be read is reported to `fail` and keeps the others from nothing.
 */
export async function scan(
  folder: SyncFolder, known: ReadonlyMap<string, FolderFile>, fail: (error: unknown) => void, held?: ReadonlyMap<string, Line>
) {
  const files = new Map<string, FolderFile>();
  const fresh: [string, FolderFile][] = [];
  const entries = await folder.list();
  for (const { path, size, mtime } of [...entries].sort((a, b) => (a.path < b.path ? -1 : 1))) {
    if (!path.startsWith('v1/')) continue;
    const old = known.get(path);
    if (old && old.size === size && old.mtime === mtime) {
      files.set(path, old);
      continue;
    }
    try {
      const { text, eof } = await folder.read(path, 0, size + GROWTH);
      // The same text again, as after this device's own write: its lines are known, and so is what it mirrors.
      const again = old?.text === text ? old : undefined;
      const file: FolderFile = { size, mtime, text: again?.text ?? text, lines: again?.lines ?? parseSegment(text, held).lines, whole: eof };
      if (again?.mirrors !== undefined) file.mirrors = again.mirrors;
      files.set(path, file);
      fresh.push([path, file]);
    } catch (error) {
      // Gone since it was listed: the synchroniser was at work.
      if (codeOf(error) === 'missing') continue;
      files.set(path, { size, mtime, text: '', lines: [], whole: false });
      fail(error);
    }
  }
  return { files, fresh, entries };
}

/** What need not be read again: a whole file whose text is as long as it was listed. Call once its lines are stored. */
export const remember = (files: ReadonlyMap<string, FolderFile>): Map<string, FolderFile> =>
  new Map([...files].filter(([, file]) => file.whole && file.text.length === file.size));

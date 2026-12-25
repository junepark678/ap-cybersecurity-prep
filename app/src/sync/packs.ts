// `packs/*.json` in the sync folder (ADR 0010 sections 2.9 and 3.7): which there are, and what each one gave. The pass
// hands in the folder's list; a file is read when its size or time changed. What a pack must be is the caller's: the
// app's validator is content's, which this module may not import.
import type { Entry, SyncFolder } from '../native/types';
import { fnv1a } from '../trainer/hash';
import type { TrainerPack } from '../trainer/types';
import { codeOf } from './scan';

export const PACK_BYTES = 1_000_000;
export const MOST_PACKS = 20;
/** How old a file that does not parse must be to be refused. A younger one is taken to be still arriving. */
export const UNFINISHED = 10 * 60_000;

export type PackReading = { pack: TrainerPack } | { refused: string } | 'unfinished';
/** `size`: over 1 MB. `count`: 20 others come before it. `unfinished`: cut short. `unreadable`: the folder gave no text. */
export type WhyNot = 'size' | 'count' | 'unfinished' | 'unreadable' | { reason: string };
export type ShelfPack = { name: string } & (
  | { pack: TrainerPack; refused?: undefined; arriving?: undefined }
  | { pack?: undefined; refused: WhyNot; arriving?: undefined }
  /** Cut short, and young enough that the rest may be on its way. */
  | { pack?: undefined; refused?: undefined; arriving: true });

export interface Shelf {
  /** By name. While a new version of a file is still arriving, the earlier one stands here. */
  readonly list: readonly ShelfPack[];
  /** Resolves, to true, once the folder's packs have been taken up, or there is known to be no folder. */
  readonly looked: Promise<true>;
  subscribe(listener: () => void): () => void;
  /** Takes the folder as it was listed. `reread` reads also what looks unchanged. It never throws for a file. */
  update(folder: SyncFolder, entries: readonly Entry[], reread: boolean): Promise<void>;
  /** No folder, no packs. */
  clear(): void;
}

const NAME = /^packs\/([a-z0-9]{1,24})\.json$/;
/** How much a file may grow between being listed and being read. */
const GROWTH = 1 << 16;

interface Seen {
  size: number;
  mtime: number;
  reading: PackReading | 'unreadable';
  /** Tells a file that was read again from one that changed. */
  text: string;
  /** The last whole version, which stands while the next one arrives. */
  last?: TrainerPack;
}

export function createShelf({ check, clock }: { check: (name: string, text: string) => PackReading; clock: () => number }): Shelf {
  let seen = new Map<string, Seen>();
  let list: readonly ShelfPack[] = [];
  const listeners = new Set<() => void>();
  let done = (): void => {};
  const looked = new Promise<true>(resolve => { done = () => resolve(true); });

  const same = (a: ShelfPack, b: ShelfPack): boolean =>
    a.name === b.name && a.pack === b.pack && a.arriving === b.arriving && JSON.stringify(a.refused) === JSON.stringify(b.refused);
  function show(next: readonly ShelfPack[]): void {
    if (next.length === list.length && next.every((pack, i) => same(pack, list[i]))) return;
    list = next;
    for (const listener of [...listeners]) listener();
  }

  /** What the file holds now, or null when it is gone. */
  async function read(folder: SyncFolder, name: string, { path, size, mtime }: Entry, reread: boolean): Promise<Seen | null> {
    const old = seen.get(name);
    const unchanged = old && old.size === size && old.mtime === mtime;
    if (unchanged && !reread && typeof old.reading === 'object') return old;
    const last = !old || typeof old.reading !== 'object' ? old?.last : 'pack' in old.reading ? old.reading.pack : undefined;
    try {
      const { text, eof } = await folder.read(path, 0, size + GROWTH);
      const mark = `${text.length} ${fnv1a(text)} ${eof}`;
      if (old?.text === mark) return { ...old, size, mtime };
      return { size, mtime, text: mark, last, reading: eof ? check(name, text) : 'unfinished' };
    } catch (error) {
      // Gone since it was listed: the synchroniser was at work.
      if (codeOf(error) === 'missing') return null;
      return { size, mtime, text: '', last, reading: 'unreadable' };
    }
  }

  return {
    get list() { return list; },
    looked,
    subscribe(listener) {
      listeners.add(listener);
      return () => { listeners.delete(listener); };
    },
    async update(folder, entries, reread) {
      const next = new Map<string, Seen>();
      const found: ShelfPack[] = [];
      let loaded = 0;
      const files = entries.flatMap(entry => {
        const name = NAME.exec(entry.path)?.[1];
        return name === undefined ? [] : [{ name, entry }];
      }).sort((a, b) => (a.name < b.name ? -1 : 1));
      for (const { name, entry } of files) {
        if (loaded >= MOST_PACKS) { found.push({ name, refused: 'count' }); continue; }
        if (entry.size > PACK_BYTES) { found.push({ name, refused: 'size' }); continue; }
        const now = await read(folder, name, entry, reread);
        if (!now) continue;
        next.set(name, now);
        const { reading } = now;
        let pack: TrainerPack | undefined;
        if (reading === 'unreadable') found.push({ name, refused: 'unreadable' });
        else if (reading === 'unfinished') {
          if (clock() - entry.mtime >= UNFINISHED) found.push({ name, refused: 'unfinished' });
          else if (now.last) pack = now.last;
          else found.push({ name, arriving: true });
        } else if ('refused' in reading) found.push({ name, refused: { reason: reading.refused } });
        else pack = reading.pack;
        if (pack) {
          found.push({ name, pack });
          loaded++;
        }
      }
      seen = next;
      show(found);
      done();
    },
    clear() {
      seen = new Map();
      show([]);
      done();
    },
  };
}

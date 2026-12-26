// What a pass reports (ADR 0010 section 3.7) and what it keeps between runs in `trainer/sync.json`.
import type { FolderState, NativeError, PrivateStore } from '../native/types';
import { asciiJson, isNewer, readPrivate } from '../trainer/log';
import type { Line } from '../trainer/types';

/** What the held lines say about another device. `gap` counts the records below its highest `seq` that are not here. */
export interface DeviceSummary { dev: string; name: string | null; lastAnswer: number | null; gap: number }

export interface SyncState {
  /** As the last pass found it. */
  folder: FolderState;
  label: string | null;
  /** Why the last pass did not finish everything, or null. */
  error: NativeError | null;
  /** When a pass with the folder last finished without an error. */
  passedAt: number | null;
  /** The folder holds neither Syncthing's marker nor a file of another device: nothing seems to copy it. */
  unsynced: boolean;
  devices: DeviceSummary[];
  /** Records kept but not counted, because a newer app version made them. */
  newer: number;
  /**
   * The other devices of which a line is held here that was nowhere in the folder when the last pass with it ended.
   * Each writes its own again when it next runs, and this device writes them after a day (step 6).
   */
  lacking: string[];
}

export function summarise(lines: readonly Line[], own: string): Pick<SyncState, 'devices' | 'newer'> {
  const seen = new Map<string, { seqs: Set<number>; top: number; named: number; name: string | null; lastAnswer: number | null }>();
  let newer = 0;
  for (const line of lines) {
    if (isNewer(line)) newer++;
    if (line.dev === own) continue;
    const at = seen.get(line.dev) ?? { seqs: new Set<number>(), top: 0, named: 0, name: null, lastAnswer: null };
    seen.set(line.dev, at);
    at.seqs.add(line.seq);
    at.top = Math.max(at.top, line.seq);
    if (line.v !== 1) continue;
    if (line.type === 'answer') at.lastAnswer = Math.max(at.lastAnswer ?? 0, line.t);
    if (line.type === 'device' && line.seq > at.named) {
      at.named = line.seq;
      at.name = (JSON.parse(line.raw) as { name: string }).name;
    }
  }
  return {
    devices: [...seen].map(([dev, { seqs, top, name, lastAnswer }]) => ({ dev, name, lastAnswer, gap: top - seqs.size })),
    newer
  };
}

const PATH = 'trainer/sync.json';

/** The time each device's lines were first missed in the folder. A file that cannot be read starts empty. */
export async function readMissing(store: PrivateStore): Promise<Map<string, number>> {
  try {
    const saved = JSON.parse(await readPrivate(store, PATH)) as { v?: unknown; missing?: Record<string, unknown> };
    if (saved.v !== 1) return new Map();
    return new Map(Object.entries(saved.missing ?? {}).filter((entry): entry is [string, number] => typeof entry[1] === 'number'));
  } catch {
    return new Map();
  }
}

export const writeMissing = (store: PrivateStore, missing: ReadonlyMap<string, number>): Promise<void> =>
  store.replace(PATH, `${asciiJson({ v: 1, missing: Object.fromEntries(missing) })}\n`);

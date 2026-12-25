// Step 6 of the pass: another device's lines that are no longer in the folder are written again, under this device.
import type { Line } from '../trainer/types';
import { publish, unwritten, type Pass } from './mirror';
import type { FolderFile } from './scan';

/** How long lines must have been missing, so that a half-copied folder does not set off copies. */
export const WAIT = 86_400_000;
/** The time noted instead for a device the learner asked to have written: due at once, until its lines are seen. */
export const ASKED = 0;

/** The other devices of which a held line is nowhere in the folder. */
export function absentDevices(files: ReadonlyMap<string, FolderFile>, stored: readonly Line[], own: string): Set<string> {
  const present = new Set<string>();
  for (const { lines } of files.values()) for (const { raw } of lines) present.add(raw);
  const absent = new Set<string>();
  for (const { dev, raw } of stored) if (dev !== own && !present.has(raw)) absent.add(dev);
  return absent;
}

/** Notes when each absent device was first missed and forgets those that are back. True when something changed. */
export function noteMissing(missing: Map<string, number>, absent: ReadonlySet<string>, now: number): boolean {
  let changed = false;
  for (const dev of missing.keys()) if (!absent.has(dev)) changed = missing.delete(dev);
  for (const dev of absent) {
    // A time in the future was noted by a clock that has since been set back.
    if ((missing.get(dev) ?? Infinity) <= now) continue;
    missing.set(dev, now);
    changed = true;
  }
  return changed;
}

/** Makes every absent device due now. True when something changed. */
export function ask(missing: Map<string, number>, absent: ReadonlySet<string>): boolean {
  let changed = false;
  for (const dev of absent) {
    if (missing.get(dev) === ASKED) continue;
    missing.set(dev, ASKED);
    changed = true;
  }
  return changed;
}

/** Puts every held line of each of `devs` into this device's carry file for it. */
export async function carry(
  pass: Pass, stored: readonly Line[], devs: readonly string[], missing: ReadonlyMap<string, number>
): Promise<void> {
  for (const dev of devs) {
    const path = `v1/${pass.log.dev}/carry-${dev}.jsonl`;
    const forced = pass.forced || missing.get(dev) === ASKED;
    const file = pass.files.get(path);
    if (file && !file.whole) {
      if (forced) unwritten(pass, path);
      continue;
    }
    const text = stored.filter(line => line.dev === dev)
      .sort((a, b) => a.seq - b.seq || (a.raw < b.raw ? -1 : 1))
      .map(line => `${line.raw}\n`).join('');
    await publish(pass, path, text, () => pass.folder.replace(path, text, file?.text.length ?? 0), forced);
  }
}

/** A carry file that is no longer wanted is as it should be, however its last write went. */
export function settleCarries(mismatched: Set<string>, absent: ReadonlySet<string>): void {
  for (const path of mismatched) {
    const dev = /\/carry-([0-9a-f]{16})\.jsonl$/.exec(path)?.[1];
    if (dev && !absent.has(dev)) mismatched.delete(path);
  }
}

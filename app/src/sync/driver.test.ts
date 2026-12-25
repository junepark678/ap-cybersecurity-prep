import { describe, expect, it } from 'vitest';
import { play, type Outcome } from './testing/driver';

/** `SYNC_SEED=123` replays one run. */
const only = Number(process.env.SYNC_SEED) || 0;
const RUNS = 2000, BATCH = 250;

describe('devices and a hostile synchroniser', () => {
  it.each(only ? [only] : Array.from({ length: RUNS / BATCH }, (_, i) => i * BATCH + 1))('runs from seed %i', async from => {
    const total = { records: 0, rotations: 0, kills: 0, clones: 0, departed: 0, carried: 0, asked: 0 };
    for (let seed = from; seed < from + (only ? 1 : BATCH); seed++) {
      // Every failure carries the seed, also one that the engine or the driver threw.
      const outcome: Outcome = await play(seed).catch((error: Error) => {
        throw error.message.startsWith('seed ') ? error : new Error(`seed ${seed}: ${error.stack}`);
      });
      for (const key of Object.keys(total) as (keyof Outcome)[]) total[key] += Number(outcome[key]);
    }
    // The runs do reach what they are meant to reach.
    if (!only) for (const value of Object.values(total)) expect(value).toBeGreaterThan(0);
  }, 600_000);
});

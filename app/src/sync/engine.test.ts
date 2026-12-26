import { afterEach, describe, expect, it, vi } from 'vitest';
import { NATIVE_ERRORS } from '../native/types';
import { asciiJson, openEventLog } from '../trainer/log';
import type { EventLog, NewEvent } from '../trainer/types';
import { createSync, type Sync } from './engine';
import { direct, failure, privateStore, syncFolder, type Disk, type FakeFolder, type Gate, type Op } from './testing/folder';

const DAY = 86_400_000;
let now = 1798163441379, written = now;
const tick = (): number => ++written;
let serial = 0;
const hex = (bytes: number): string => (++serial).toString(16).padStart(2 * bytes, '0');

const answer = (): NewEvent => ({
  type: 'answer', set: hex(16), n: 1, item: 'bc-u3-chain-s01', rev: 1, skill: 'bc-u3-chain',
  d: 'm', kind: 'choice', given: 'a', ok: true, ms: 1000, why: 'due'
});

interface Device {
  disk: Disk;
  replica: Disk;
  log: EventLog;
  sync: Sync;
  folder: FakeFolder;
  ops: Op[];
  refused: string[];
  /** A new run of the process over the same disks. */
  restart(): Promise<Device>;
  answer(): Promise<string>;
}

interface Setup { disk?: Disk; replica?: Disk; gate?: Gate; listed?: (mtime: number) => number }

async function device({ disk = new Map(), replica = new Map(), gate = direct, listed }: Setup = {}): Promise<Device> {
  const ops: Op[] = [], refused: string[] = [];
  const counted: Gate = (op, effect, tear) => {
    ops.push(op);
    return gate(op, effect, tear);
  };
  const clock = (): number => now;
  const store = privateStore(disk, tick, counted);
  const folder = syncFolder({ disk: replica, own: disk, clock: tick, gate: counted, listed, refused: path => refused.push(path) });
  const log = await openEventLog(store, clock, hex, async () => ({ name: 'Test device', platform: 'linux', app: '1', tz: 'UTC' }));
  return {
    disk, replica, log, folder, ops, refused,
    sync: createSync({ log, store, folder, clock }),
    restart: () => device({ disk, replica, gate, listed }),
    answer: async () => (await log.append(answer())).id
  };
}

/** The synchroniser brings one replica's files to another, as they are. */
const deliver = (from: Device, to: Device): void => {
  for (const [path, file] of from.replica) to.replica.set(path, file);
};
const ids = (of: Device): Set<string> => new Set(of.log.lines().map(line => line.id));
const dir = (of: Device): string => `v1/${of.log.dev}/`;
const month = (of: Device): string => `${dir(of)}${new Date(now).toISOString().slice(0, 7)}.jsonl`;
const carryOf = (by: Device, dev: string): string => `${dir(by)}carry-${dev}.jsonl`;
const writes = (of: Device): string[] => of.ops.filter(op => op.path.startsWith('folder/') && (op.call === 'append' || op.call === 'replace')).map(op => op.path);
const reads = (of: Device): Op[] => of.ops.filter(op => op.call === 'read');
const missingIn = (of: Device): unknown => (JSON.parse(of.disk.get('trainer/sync.json')!.text) as { missing: unknown }).missing;
/** Every line `of` holds from `dev` is in its carry file for it. */
const carried = (of: Device, dev: string): boolean => of.log.stored().filter(line => line.dev === dev)
  .every(({ raw }) => of.replica.get(carryOf(of, dev))?.text.includes(`${raw}\n`));

/** Two devices that have each answered once and hold each other's records. */
async function pair(): Promise<[Device, Device]> {
  const a = await device(), b = await device();
  await a.answer();
  await b.answer();
  await a.sync.run();
  deliver(a, b);
  await b.sync.run();
  deliver(b, a);
  await a.sync.run();
  return [a, b];
}

afterEach(() => {
  vi.useRealTimers();
});

describe('mirroring and importing', () => {
  it('publishes its months byte for byte and appends what is new', async () => {
    const a = await device();
    await a.answer();
    await a.sync.run();
    const own = [...a.disk].find(([path]) => path.startsWith('trainer/own/'))![1].text;
    expect(a.replica.get(month(a))!.text).toBe(own);
    await a.answer();
    a.ops.length = 0;
    await a.sync.run();
    expect(a.ops.filter(op => op.path.startsWith('folder/v1')).map(op => op.call)).toEqual(['read', 'append']);
    expect(a.replica.get(month(a))!.text.startsWith(own)).toBe(true);
    expect(a.sync.state).toMatchObject({ folder: 'ready', label: 'Trainer folder', error: null, passedAt: now });
  });

  it('reads only the end of its own month once the folder holds the rest', async () => {
    let read = 0;
    const counted: Gate = async (op, effect) => {
      const result = effect();
      if (op.call === 'read' && op.path.startsWith('private/trainer/own/')) read += (result as { text: string }).text.length;
      return result;
    };
    const a = await device({ gate: counted });
    for (let n = 0; n < 40; n++) await a.answer();
    await a.sync.run();
    await a.sync.run();
    const held = a.replica.get(month(a))!.text;
    const id = await a.answer();
    read = 0;
    await a.sync.run();
    const grown = a.replica.get(month(a))!.text;
    expect(grown).toBe([...a.disk].find(([path]) => path.startsWith('trainer/own/'))![1].text);
    expect(grown.slice(held.length)).toContain(id);
    // The new line with the newline before it, once before the log is asked to finish and once after.
    expect(read).toBe(2 * (grown.length - held.length + 1));
    read = 0;
    await a.sync.run();
    expect(read).toBe(1);
    // After a new start nothing is known of the folder, and each month is read whole, once.
    const again = await a.restart();
    read = 0;
    await again.sync.run();
    expect(read).toBe(grown.length);
  });

  it('reads the whole month when something else has changed it, at once where the folder\'s part no longer ends a line', async () => {
    const a = await device();
    for (let n = 0; n < 4; n++) await a.answer();
    await a.sync.run();
    await a.sync.run();
    const path = [...a.disk.keys()].find(name => name.startsWith('trainer/own/'))!;
    const held = a.replica.get(month(a))!.text;
    const folder = (): string => a.replica.get(month(a))!.text;
    const dev = a.log.dev;

    // The first record is gone from the private file and two have come: longer, and no line ends where the folder's part did.
    await a.answer();
    await a.answer();
    const rest = a.disk.get(path)!.text;
    const cut = rest.slice(rest.indexOf('\n') + 1);
    expect(cut.length).toBeGreaterThan(held.length);
    expect(cut[held.length - 1]).not.toBe('\n');
    a.disk.set(path, { text: cut, mtime: tick() });
    await a.sync.run();
    expect(folder()).toBe(cut);

    // Two lines change places: the same size, and a line ends where it did. The pass that reads everything finds it.
    await a.sync.run();
    const [one, two, ...others] = cut.split('\n');
    const turned = [two, one, ...others].join('\n');
    a.disk.set(path, { text: turned, mtime: tick() });
    await a.sync.run();
    expect(folder()).toBe(cut);
    now += DAY;
    await a.sync.run();
    expect(folder()).toBe(turned);
    expect([a.sync.state.error, a.log.dev]).toEqual([null, dev]);
  });

  it('reads the lines of a file anew when it comes back with the same size and another text', async () => {
    const [a, b] = await pair();
    const path = month(b), was = a.replica.get(path)!.text;
    const last = was.trimEnd().split('\n').pop()!;
    const id = '5'.repeat(32);
    a.replica.set(path, { text: was.replace(last, last.replace(/"id":"[0-9a-f]{32}"/, `"id":"${id}"`)), mtime: tick() });
    expect(a.replica.get(path)!.text).toHaveLength(was.length);
    await a.sync.run();
    expect(ids(a).has(id)).toBe(true);
    expect(a.sync.state.error).toBeNull();
  });

  it('reads its own month again after writing it, also where the folder gives no file times', async () => {
    const a = await device({ listed: () => 0 });
    await a.answer();
    await a.sync.run();
    const path = month(a), whole = a.replica.get(path)!.text;
    // Damaged at the same size before the next pass, so that nothing in the listing tells.
    a.replica.set(path, { text: `${'\0'.repeat(20)}${whole.slice(20)}`, mtime: tick() });
    await a.sync.run();
    expect(a.replica.get(path)!.text).toBe(whole);
  });

  it('takes a half-copied month now and the rest later, with no error', async () => {
    const a = await device(), b = await device();
    const sent = [await a.answer(), await a.answer(), await a.answer()];
    await a.sync.run();
    const file = a.replica.get(month(a))!;
    const cut = file.text.indexOf(sent[1]) + 40;
    b.replica.set(month(a), { text: file.text.slice(0, cut), mtime: tick() });
    await b.sync.run();
    expect(sent.map(id => ids(b).has(id))).toEqual([true, false, false]);
    expect(b.sync.state.error).toBeNull();
    deliver(a, b);
    await b.sync.run();
    expect(sent.every(id => ids(b).has(id))).toBe(true);
    expect(b.log.stored().filter(line => line.dev === a.log.dev)).toHaveLength(4);
    expect(b.sync.state).toMatchObject({ error: null, devices: [{ dev: a.log.dev, name: 'Test device', gap: 0 }] });
  });

  it('completes its own half-copied month and replaces a damaged one', async () => {
    const a = await device();
    await a.answer();
    await a.answer();
    await a.sync.run();
    const path = month(a), whole = a.replica.get(path)!.text;
    for (const damaged of [whole.slice(0, 100), `${whole.slice(0, 100)}${'\0'.repeat(50)}`, `${whole}\0\0`]) {
      a.replica.set(path, { text: damaged, mtime: tick() });
      await a.sync.run();
      expect(a.replica.get(path)!.text).toBe(whole);
    }
    expect(a.log.dev).toBe(path.split('/')[1]);
  });

  it('does not write over a file that changed while the pass ran', async () => {
    let meanwhile: (() => void) | null = null;
    const a = await device({
      // The synchroniser acts after the folder was examined, just before the write reaches it.
      gate: (op, effect, tear) => {
        if (op.call === 'replace' && op.path.startsWith('folder/')) { meanwhile?.(); meanwhile = null; }
        return direct(op, effect, tear);
      }
    });
    await a.answer();
    await a.sync.run();
    const path = month(a), whole = a.replica.get(path)!.text;
    a.replica.set(path, { text: '\0', mtime: tick() });
    const arrived = `${whole}{"from":"elsewhere"}\n`;
    meanwhile = () => a.replica.set(path, { text: arrived, mtime: tick() });
    await a.sync.run();
    expect(a.replica.get(path)!.text).toBe(arrived);
    expect(a.sync.state.error).toBeNull();
  });

  it('uses the complete lines of a file that grew too far while being read, and takes it up again', async () => {
    let grow: (() => void) | null = null;
    const a = await device();
    const b = await device({
      gate: (op, effect, tear) => {
        if (op.call === 'read' && op.path.startsWith('folder/')) { grow?.(); grow = null; }
        return direct(op, effect, tear);
      }
    });
    const first = await a.answer();
    await a.sync.run();
    deliver(a, b);
    const path = month(a), file = b.replica.get(path)!;
    const later = Array.from({ length: 400 }, (_, i) =>
      `${asciiJson({ v: 1, id: hex(16), dev: a.log.dev, seq: i + 3, t: now, ...answer() })}\n`).join('');
    // Same time, so that only the pass's own note of the file could skip it.
    grow = () => b.replica.set(path, { text: file.text + later, mtime: file.mtime });
    await b.sync.run();
    expect(ids(b).has(first)).toBe(true);
    const part = b.log.stored().filter(line => line.dev === a.log.dev).length;
    expect(part).toBeLessThan(402);
    await b.sync.run();
    expect(b.log.stored().filter(line => line.dev === a.log.dev)).toHaveLength(402);
    expect(b.sync.state.error).toBeNull();
  });

  it('has imported records in the private log before anything shows them', async () => {
    const a = await device(), b = await device();
    await a.answer();
    await a.sync.run();
    deliver(a, b);
    const onDisk = () => [...b.disk].filter(([path]) => path.endsWith('.jsonl')).map(([, file]) => file.text).join('');
    let shown = 0;
    const look = () => {
      shown++;
      for (const { raw } of b.log.stored()) expect(onDisk()).toContain(raw);
    };
    b.log.subscribe(look);
    b.sync.subscribe(look);
    await b.sync.run();
    expect(shown).toBeGreaterThan(1);
    expect(b.sync.state.devices).toHaveLength(1);
  });

  it('counts a mock that two devices imported once', async () => {
    const a = await device(), b = await device();
    const evidence: NewEvent = { type: 'evidence', id: 'e'.repeat(32), attempt: 'mock-1', form: 'mock', question: 'q1', skill: 'cy-1-1', d: 'm', ok: true, taken: null };
    await a.log.append(evidence);
    await b.log.append(evidence);
    await a.sync.run();
    deliver(a, b);
    await b.sync.run();
    expect(b.log.lines().filter(line => line.type === 'evidence')).toHaveLength(1);
    expect(b.log.stored().filter(line => line.type === 'evidence')).toHaveLength(2);
  });

  it('keeps a record of a newer version and says so', async () => {
    const a = await device();
    const raw = asciiJson({ v: 2, id: 'a'.repeat(32), dev: 'b'.repeat(16), seq: 3, t: now, type: 'answer' });
    a.replica.set(`v1/${'b'.repeat(16)}/2026-12.jsonl`, { text: `${raw}\n`, mtime: tick() });
    await a.sync.run();
    expect(a.sync.state).toMatchObject({ newer: 1, devices: [{ dev: 'b'.repeat(16), name: null, gap: 2 }] });
  });
});

describe('two installations with one id', () => {
  it.each(['the original', 'the copy'])('end with two ids and every record when %s starts first', async first => {
    const a = await device();
    await a.answer();
    await a.sync.run();
    const b = await device({ disk: new Map(a.disk), replica: new Map(a.replica) });
    const shared = a.log.dev;
    const mine = await a.answer(), theirs = await b.answer();
    const [early, late] = first === 'the original' ? [a, b] : [b, a];
    await early.sync.run();
    deliver(early, late);
    await late.sync.run();
    deliver(late, early);
    await early.sync.run();
    deliver(early, late);
    await late.sync.run();
    // The later one takes a new id. The earlier one does too if the later one had a line under the old id that it
    // had not sent yet, as here.
    expect(late.log.dev).not.toBe(shared);
    expect(early.log.dev).not.toBe(late.log.dev);
    for (const each of [a, b]) {
      expect(ids(each).has(mine) && ids(each).has(theirs)).toBe(true);
      expect(each.refused).toEqual([]);
    }
  });

  it('notices a line that only a conflict copy holds', async () => {
    const a = await device();
    await a.sync.run();
    const b = await device({ disk: new Map(a.disk) });
    const theirs = await b.answer();
    await b.sync.run();
    const shared = a.log.dev;
    a.replica.set(month(a).replace('.jsonl', '.sync-conflict-20261225-101500-ABCDEFG.jsonl'), b.replica.get(month(b))!);
    await a.sync.run();
    expect(a.log.dev).not.toBe(shared);
    expect(ids(a).has(theirs)).toBe(true);
  });
});

describe('repairing the folder', () => {
  it('rebuilds its own records at once and another device\'s after a day', async () => {
    const [a, b] = await pair();
    const all = ids(a);
    a.replica.clear();
    await a.sync.run();
    expect([...a.replica.keys()]).toEqual([month(a)]);
    now += DAY - 1;
    await a.sync.run();
    expect([...a.replica.keys()]).toEqual([month(a)]);
    now += 1;
    await a.sync.run();
    expect([...a.replica.keys()].sort()).toEqual([month(a), carryOf(a, b.log.dev)].sort());

    const fresh = await device();
    deliver(a, fresh);
    await fresh.sync.run();
    for (const id of all) expect(ids(fresh).has(id)).toBe(true);
  });

  it('names the devices whose records the folder lacks, until they are there again (#687)', async () => {
    const [a, b] = await pair();
    // The ordinary day: every device's file is in the folder, also when the synchroniser puts a longer one in its place.
    expect([a.sync.state.lacking, b.sync.state.lacking]).toEqual([[], []]);
    await b.answer();
    await b.sync.run();
    deliver(b, a);
    await a.sync.run();
    await a.answer();
    await a.sync.run();
    expect(a.sync.state.lacking).toEqual([]);

    const theirs = a.replica.get(month(b))!;
    a.replica.delete(month(b));
    await a.sync.run();
    expect(a.sync.state).toMatchObject({ lacking: [b.log.dev], error: null, passedAt: now });
    // Fewer than are held here is not all of them.
    a.replica.set(month(b), { ...theirs, text: theirs.text.slice(0, theirs.text.indexOf('\n') + 1) });
    await a.sync.run();
    expect(a.sync.state.lacking).toEqual([b.log.dev]);
    // The device writes its own part again.
    a.replica.set(month(b), theirs);
    await a.sync.run();
    expect(a.sync.state.lacking).toEqual([]);

    // Or this device does, after a day.
    a.replica.delete(month(b));
    await a.sync.run();
    now += DAY - 1;
    await a.sync.run();
    expect(a.sync.state.lacking).toEqual([b.log.dev]);
    now += 1;
    await a.sync.run();
    expect(a.sync.state.lacking).toEqual([]);
    await a.sync.run();
    expect(a.sync.state.lacking).toEqual([]);
    // A folder that is not there lacks nothing: what is wrong with it is said instead.
    a.replica.delete(carryOf(a, b.log.dev));
    await a.sync.run();
    expect(a.sync.state.lacking).toEqual([b.log.dev]);
    a.folder.state = 'missing';
    await a.sync.run();
    expect(a.sync.state).toMatchObject({ folder: 'missing', lacking: [] });
  });

  it.each(['its directory', 'one file'])('writes what a device that no longer exists had when %s is deleted', async what => {
    const [a, b] = await pair();
    const gone = b.log.dev;
    if (what === 'its directory') for (const path of [...a.replica.keys()]) { if (path.startsWith(`v1/${gone}/`)) a.replica.delete(path); }
    else a.replica.delete(month(b));
    await a.sync.run();
    now += DAY;
    await a.sync.run();
    expect(a.replica.get(carryOf(a, gone))!.text).toContain(b.log.lines().find(line => line.dev === gone)!.raw);
    // The carry file is gone too: it comes back, and nothing is counted twice.
    a.replica.delete(carryOf(a, gone));
    await a.sync.run();
    now += DAY;
    await a.sync.run();
    expect(a.replica.has(carryOf(a, gone))).toBe(true);
    expect(new Set(a.log.lines().map(line => line.id)).size).toBe(a.log.lines().length);
  });

  it('counts the day across restarts, and starts again at a time in the future', async () => {
    const [a, b] = await pair();
    a.replica.delete(month(b));
    now += 10 * DAY;
    await a.sync.run();
    now -= 5 * DAY;
    await a.sync.run();
    expect(JSON.parse(a.disk.get('trainer/sync.json')!.text)).toEqual({ v: 1, missing: { [b.log.dev]: now } });
    now += DAY;
    const later = await a.restart();
    await later.sync.run();
    expect(later.replica.has(carryOf(later, b.log.dev))).toBe(true);
    await later.sync.run();
    expect(JSON.parse(later.disk.get('trainer/sync.json')!.text)).toEqual({ v: 1, missing: {} });
  });

  it('writes everything at once when asked', async () => {
    const [a, b] = await pair();
    a.replica.clear();
    await a.sync.writeEverything();
    expect(a.replica.has(month(a)) && a.replica.has(carryOf(a, b.log.dev))).toBe(true);
  });

  it('writes under its own directory only', async () => {
    const [a, b] = await pair();
    a.replica.clear();
    b.replica.clear();
    a.ops.length = b.ops.length = 0;
    await a.sync.writeEverything();
    await b.sync.writeEverything();
    for (const each of [a, b]) {
      expect(writes(each).length).toBeGreaterThan(1);
      for (const path of writes(each)) expect(path.startsWith(`folder/${dir(each)}`)).toBe(true);
      expect(each.refused).toEqual([]);
    }
  });

  it('says that nothing copies the folder until there is a marker or a file of another device', async () => {
    const [a, b] = await pair();
    const { status } = a.folder;
    let marker = false;
    a.folder.status = async () => ({ ...await status(), marker });
    await a.sync.run();
    expect(a.sync.state.unsynced).toBe(false);
    // Deleted and made again: only what this device writes comes back, its copy of the other's records included.
    a.replica.clear();
    await a.sync.writeEverything();
    expect(a.replica.has(carryOf(a, b.log.dev))).toBe(true);
    expect(a.sync.state).toMatchObject({ unsynced: true, error: null });
    marker = true;
    await a.sync.run();
    expect(a.sync.state.unsynced).toBe(false);
    marker = false;
    deliver(b, a);
    await a.sync.run();
    expect(a.sync.state.unsynced).toBe(false);
  });

  it('reads every file again after the folder is chosen', async () => {
    const [a] = await pair();
    await a.sync.run();
    a.ops.length = 0;
    await a.folder.pick();
    await a.sync.folderChanged();
    expect(reads(a).filter(op => op.path.startsWith('folder/'))).toHaveLength(2);
  });
});

describe('"Write everything I have"', () => {
  /** Two devices, of which `a` has imported what `b` wrote and then lost it from its folder. */
  async function lost(setup: Setup): Promise<[Device, Device]> {
    const a = await device(setup), b = await device();
    await b.answer();
    await b.answer();
    await b.sync.run();
    deliver(b, a);
    await a.sync.run();
    a.replica.delete(month(b));
    return [a, b];
  }

  it('fails when an older carry file arrives before the write, and keeps the lines due until they are seen', async () => {
    let arrive: (() => void) | null = null;
    const [a, b] = await lost({
      // Between the scan and the replacement.
      gate: (op, effect, tear) => {
        if (op.call === 'replace' && op.path.includes('/carry-')) { arrive?.(); arrive = null; }
        return direct(op, effect, tear);
      }
    });
    const path = carryOf(a, b.log.dev), older = `${b.log.lines()[0].raw}\n`;
    arrive = () => a.replica.set(path, { text: older, mtime: tick() });
    const { passedAt } = a.sync.state;
    now += 1000;
    await a.sync.writeEverything();
    expect(a.replica.get(path)!.text).toBe(older);
    expect(a.sync.state).toMatchObject({ error: 'io', passedAt });
    expect(missingIn(a)).toEqual({ [b.log.dev]: 0 });
    // An ordinary pass, with no day gone by.
    await a.sync.run();
    expect(carried(a, b.log.dev)).toBe(true);
    expect(a.sync.state).toMatchObject({ error: null, passedAt: now });
    await a.sync.run();
    expect(missingIn(a)).toEqual({});
  });

  it('ends at once what the folder lacks, and not when the write did not go through (#687)', async () => {
    let broken = true;
    const [a, b] = await lost({
      gate: (op, effect, tear) => broken && op.call === 'replace' && op.path.includes('/carry-')
        ? Promise.reject(failure('io')) : direct(op, effect, tear)
    });
    await a.sync.run();
    expect(a.sync.state).toMatchObject({ lacking: [b.log.dev], error: null });
    await a.sync.writeEverything();
    expect(a.sync.state).toMatchObject({ lacking: [b.log.dev], error: 'io' });
    broken = false;
    await a.sync.writeEverything();
    expect(a.sync.state).toMatchObject({ lacking: [], error: null });
    expect(carried(a, b.log.dev)).toBe(true);
  });

  it.each(['io', 'size-mismatch'] as const)('is still owed after a write refused with %s, also across a restart', async code => {
    let broken = true;
    const [a, b] = await lost({
      gate: (op, effect, tear) => broken && op.call === 'replace' && op.path.includes('/carry-')
        ? Promise.reject(failure(code)) : direct(op, effect, tear)
    });
    await a.sync.writeEverything();
    expect(a.sync.state.error).toBe('io');
    const again = await a.restart();
    // Every retry of an asked-for write that does not go through shows too.
    await again.sync.run();
    expect(again.sync.state).toMatchObject({ error: 'io', passedAt: null });
    broken = false;
    await again.sync.run();
    expect(again.sync.state.error).toBeNull();
    expect(carried(again, b.log.dev)).toBe(true);
  });

  it('counts a month of its own that could not be written as a failure', async () => {
    let broken = false;
    const a = await device({
      gate: (op, effect, tear) => broken && op.call === 'append' && op.path.startsWith('folder/')
        ? Promise.reject(failure('size-mismatch')) : direct(op, effect, tear)
    });
    await a.sync.run();
    await a.answer();
    broken = true;
    await a.sync.writeEverything();
    expect(a.sync.state.error).toBe('io');
  });

  it('is not forgotten when the folder is away at the press', async () => {
    const [a, b] = await lost({});
    a.folder.state = 'missing';
    await a.sync.writeEverything();
    a.folder.state = 'ready';
    await a.sync.run();
    expect(carried(a, b.log.dev)).toBe(true);
  });
});

describe('a write that finds another size', () => {
  it('is quiet once and io when it happens again, until it goes through or the file is right', async () => {
    let refuse = false;
    const a = await device({
      gate: (op, effect, tear) => refuse && op.call === 'append' && op.path.startsWith('folder/')
        ? Promise.reject(failure('size-mismatch')) : direct(op, effect, tear)
    });
    const pass = async () => {
      await a.sync.run();
      return a.sync.state.error;
    };
    await a.sync.run();
    await a.answer();
    refuse = true;
    expect([await pass(), await pass(), await pass()]).toEqual([null, 'io', 'io']);
    refuse = false;
    expect(await pass()).toBeNull();
    await a.answer();
    refuse = true;
    expect(await pass()).toBeNull();
    // The synchroniser brings the file as it should be, so there is nothing left to write.
    const own = [...a.disk].find(([path]) => path.startsWith('trainer/own/'))![1].text;
    a.replica.set(month(a), { text: own, mtime: tick() });
    expect(await pass()).toBeNull();
    await a.answer();
    expect(await pass()).toBeNull();
  });
});

describe('a first size mismatch on a month of its own', () => {
  async function refusing() {
    vi.useFakeTimers();
    const left = { refusals: 0 };
    const a = await device({
      gate: (op, effect, tear) => {
        if (!left.refusals || op.call !== 'append' || !op.path.startsWith('folder/')) return direct(op, effect, tear);
        left.refusals--;
        return Promise.reject(failure('size-mismatch'));
      }
    });
    const wait = (ms: number) => vi.advanceTimersByTimeAsync(ms);
    a.sync.visible(true);
    await wait(0);
    const { passedAt } = a.sync.state;
    const shown: [string | null, number | null][] = [];
    a.sync.subscribe(() => shown.push([a.sync.state.error, a.sync.state.passedAt]));
    now += 1000;
    const id = await a.answer();
    a.sync.answered();
    return { a, id, left, wait, passedAt, shown };
  }

  it.each(['visible', 'hidden'])('is quiet, is no successful pass and is followed by one more at once, %s', async where => {
    const { a, id, left, wait, passedAt, shown } = await refusing();
    left.refusals = 1;
    if (where === 'hidden') a.sync.visible(false);
    await wait(where === 'hidden' ? 0 : 5_000);
    expect(shown).toEqual([[null, passedAt], [null, now]]);
    expect(a.replica.get(month(a))!.text).toContain(id);
    await wait(30_000);
    expect(shown).toHaveLength(2);
  });

  it.each(['visible', 'hidden'])('shows io when the one more finds another size too, %s', async where => {
    const { a, left, wait, passedAt, shown } = await refusing();
    left.refusals = 2;
    if (where === 'hidden') a.sync.visible(false);
    await wait(where === 'hidden' ? 0 : 5_000);
    expect(shown).toEqual([[null, passedAt], ['io', passedAt]]);
    // Hidden, nothing follows; visible, the retry comes after its delay.
    await wait(4_999);
    expect(shown).toHaveLength(2);
    await wait(600_000);
    expect(shown.length > 2).toBe(where === 'visible');
  });
});

describe('a change that shows in neither size nor time', () => {
  it.each(['a day has passed', 'the clock is set back'])('is found once %s', async when => {
    const a = await device(), b = await device({ listed: () => 0 });
    await a.answer();
    await a.sync.run();
    deliver(a, b);
    await b.sync.run();
    const path = month(a);
    const other = a.replica.get(path)!.text.replace('"ms":1000', '"ms":2000');
    b.replica.set(path, { text: other, mtime: tick() });
    const found = () => b.log.stored().some(line => line.raw.includes('"ms":2000'));
    if (when === 'a day has passed') now += DAY - 1;
    await b.sync.run();
    expect(found()).toBe(false);
    now += when === 'a day has passed' ? 1 : -DAY;
    await b.sync.run();
    expect(found()).toBe(true);
  });
});

describe('failures', () => {
  it.each(['off', 'missing', 'no-permission', 'read-only'] as const)('stops at a folder that is %s and shows it', async found => {
    const a = await device();
    a.folder.state = found;
    a.ops.length = 0;
    await a.sync.run();
    expect(a.ops.map(op => op.call)).toEqual(['status']);
    expect(a.sync.state).toMatchObject({ folder: found, error: null, passedAt: null });
  });

  it.each(NATIVE_ERRORS.filter(code => code !== 'size-mismatch'))('lets answering go on while folder writes fail with %s', async code => {
    let broken = true;
    const a = await device({
      gate: (op, effect, tear) => broken && op.path.startsWith('folder/') && (op.call === 'append' || op.call === 'replace')
        ? Promise.reject(failure(code)) : direct(op, effect, tear)
    });
    const id = await a.answer();
    await a.sync.run();
    expect(a.sync.state.error).toBe(code);
    await expect(a.answer()).resolves.toBeTruthy();
    broken = false;
    await a.sync.run();
    expect(a.sync.state).toMatchObject({ error: null, passedAt: now });
    expect(a.replica.get(month(a))!.text).toContain(id);
  });

  it('does not let one file that fails keep the others back', async () => {
    const a = await device(), b = await device(), c = await device();
    const fromB = await b.answer(), fromC = await c.answer(), own = await a.answer();
    await b.sync.run();
    await c.sync.run();
    deliver(b, a);
    deliver(c, a);
    const stuck = month(b);
    const d = await device({
      disk: a.disk, replica: a.replica,
      gate: (op, effect, tear) => op.call === 'read' && op.path === `folder/${stuck}` ? Promise.reject(failure('io')) : direct(op, effect, tear)
    });
    await d.sync.run();
    expect(d.sync.state.error).toBe('io');
    expect(ids(d).has(fromC)).toBe(true);
    expect(ids(d).has(fromB)).toBe(false);
    expect(d.replica.get(month(d))!.text).toContain(own);
  });

  it('leaves nothing half imported when the app closes in the middle of a pass', async () => {
    const a = await device(), b = await device();
    const sent = [await a.answer(), await a.answer()];
    await a.sync.run();
    let close = false;
    const dying = await device({
      gate: (op, effect, tear) => {
        if (!close || op.call !== 'append' || !op.path.startsWith('private/trainer/seen/')) return direct(op, effect, tear);
        tear(Math.floor(op.length / 2));
        return new Promise(() => {});
      }
    });
    deliver(a, dying);
    close = true;
    void dying.sync.run();
    await new Promise(resolve => setImmediate(resolve));
    close = false;
    const again = await dying.restart();
    await again.sync.run();
    expect(sent.every(id => ids(again).has(id))).toBe(true);
    expect(new Set(again.log.stored().map(line => line.raw)).size).toBe(again.log.stored().length);
    expect(again.sync.state.error).toBeNull();
    expect(b.refused).toEqual([]);
  });
});

describe('when passes run', () => {
  const passes = (of: Device): number => of.ops.filter(op => op.call === 'status').length;

  it('runs one at a time, and triggers during a pass share the next one', async () => {
    const release: (() => void)[] = [];
    const a = await device({
      gate: (op, effect, tear) => op.call === 'status'
        ? new Promise<void>(resolve => release.push(resolve)).then(() => direct(op, effect, tear)) : direct(op, effect, tear)
    });
    const first = a.sync.run();
    await new Promise(resolve => setImmediate(resolve));
    const second = a.sync.run(), third = a.sync.run();
    expect(third).toBe(second);
    await new Promise(resolve => setImmediate(resolve));
    expect(passes(a)).toBe(1);
    release.shift()!();
    await first;
    await new Promise(resolve => setImmediate(resolve));
    expect(passes(a)).toBe(2);
    release.shift()!();
    await third;
    expect(passes(a)).toBe(2);
  });

  it('runs on showing, each minute while visible, and five seconds after an answer', async () => {
    vi.useFakeTimers();
    const a = await device();
    const wait = (ms: number) => vi.advanceTimersByTimeAsync(ms);
    a.sync.visible(true);
    await wait(0);
    expect(passes(a)).toBe(1);
    await wait(59_999);
    expect(passes(a)).toBe(1);
    await wait(1);
    expect(passes(a)).toBe(2);
    a.sync.answered();
    await wait(3_000);
    // A second answer does not put the pass off.
    a.sync.answered();
    await wait(2_000);
    expect(passes(a)).toBe(3);
    a.sync.answered();
    a.sync.visible(false);
    await wait(0);
    expect(passes(a)).toBe(4);
    await wait(600_000);
    expect(passes(a)).toBe(4);
    a.sync.visible(true);
    await wait(0);
    expect(passes(a)).toBe(5);
    a.sync.stop();
    await wait(600_000);
    expect(passes(a)).toBe(5);
  });

  it('runs at once when hidden after an answer, also while passes fail, and does not retry', async () => {
    vi.useFakeTimers();
    const a = await device({
      gate: (op, effect, tear) => op.path.startsWith('folder/') && op.call === 'append'
        ? Promise.reject(failure('no-space')) : direct(op, effect, tear)
    });
    const wait = (ms: number) => vi.advanceTimersByTimeAsync(ms);
    a.sync.visible(true);
    await wait(0);
    expect(a.sync.state.error).toBe('no-space');
    a.sync.answered();
    a.sync.visible(false);
    await wait(0);
    expect(passes(a)).toBe(2);
    await wait(600_000);
    a.sync.visible(false);
    await wait(0);
    expect(passes(a)).toBe(2);
    // After a failed pass, hiding tries once more, also with no new answer.
    a.sync.visible(true);
    await wait(0);
    a.sync.visible(false);
    await wait(600_000);
    expect(passes(a)).toBe(4);
  });

  it('tries once more on hiding when the pass after an answer failed, and not when one succeeded', async () => {
    vi.useFakeTimers();
    let broken = false;
    const a = await device({
      gate: (op, effect, tear) => broken && op.path.startsWith('folder/') && op.call === 'append'
        ? Promise.reject(failure('io')) : direct(op, effect, tear)
    });
    const wait = (ms: number) => vi.advanceTimersByTimeAsync(ms);
    a.sync.visible(true);
    await wait(0);
    const id = await a.answer();
    a.sync.answered();
    broken = true;
    await wait(5_000);
    expect(a.sync.state.error).toBe('io');
    await wait(2_000);
    broken = false;
    a.sync.visible(false);
    await wait(0);
    expect(passes(a)).toBe(3);
    expect(a.replica.get(month(a))!.text).toContain(id);
    await wait(600_000);
    a.sync.visible(true);
    await wait(0);
    a.sync.visible(false);
    await wait(600_000);
    expect(passes(a)).toBe(4);
  });

  it('tries once more on hiding after a failed pass that had no answer to send', async () => {
    vi.useFakeTimers();
    let broken = false;
    const a = await device({
      gate: (op, effect, tear) => broken && op.call === 'status' ? Promise.reject(failure('io')) : direct(op, effect, tear)
    });
    const wait = (ms: number) => vi.advanceTimersByTimeAsync(ms);
    a.sync.visible(true);
    await wait(0);
    broken = true;
    await wait(60_000);
    a.sync.visible(false);
    await wait(600_000);
    expect(passes(a)).toBe(3);
  });

  it('tries once more when hidden during a pass that then fails', async () => {
    vi.useFakeTimers();
    let broken = false, hold: Promise<void> | null = null, release = (): void => {};
    const a = await device({
      gate: async (op, effect, tear) => {
        if (op.call === 'append' && op.path.startsWith('folder/')) {
          const fails = broken;
          broken = false;
          await hold;
          if (fails) throw failure('io');
        }
        return direct(op, effect, tear);
      }
    });
    const wait = (ms: number) => vi.advanceTimersByTimeAsync(ms);
    a.sync.visible(true);
    await wait(0);
    const id = await a.answer();
    a.sync.answered();
    broken = true;
    hold = new Promise(resolve => { release = resolve; });
    await wait(5_000);
    a.sync.visible(false);
    hold = null;
    release();
    await wait(600_000);
    expect(passes(a)).toBe(3);
    expect(a.replica.get(month(a))!.text).toContain(id);
  });

  it('retries a failed write with a delay that doubles, and goes back to a minute after success', async () => {
    vi.useFakeTimers();
    let broken = true;
    const a = await device({
      gate: (op, effect, tear) => broken && op.path.startsWith('folder/') && op.call === 'append'
        ? Promise.reject(failure('no-space')) : direct(op, effect, tear)
    });
    const wait = (ms: number) => vi.advanceTimersByTimeAsync(ms);
    a.sync.visible(true);
    await wait(0);
    let done = 1;
    for (const delay of [5_000, 10_000, 20_000, 40_000, 80_000, 160_000, 300_000, 300_000]) {
      a.sync.answered();
      await wait(delay - 1);
      expect(passes(a)).toBe(done);
      await wait(1);
      expect(passes(a)).toBe(++done);
      expect(a.sync.state.error).toBe('no-space');
    }
    broken = false;
    await wait(300_000);
    expect(a.sync.state.error).toBeNull();
    done = passes(a);
    await wait(60_000);
    expect(passes(a)).toBe(done + 1);
    a.sync.stop();
  });

  it('reads nothing and takes under 200 ms with nothing new, over 24 months from 4 devices', async () => {
    const own = 'f'.repeat(16);
    const months = Array.from({ length: 24 }, (_, i) => `${2025 + Math.floor(i / 12)}-${String(i % 12 + 1).padStart(2, '0')}`);
    let n = 0;
    const file = (dev: string) => Array.from({ length: 600 }, () => {
      n++;
      return `${asciiJson({ v: 1, id: n.toString(16).padStart(32, '0'), dev, seq: n, t: n, ...answer() })}\n`;
    }).join('');
    const disk: Disk = new Map([['trainer/device.json', { text: `{"v":1,"dev":"${own}"}\n`, mtime: tick() }]]);
    const replica: Disk = new Map();
    for (const name of months) {
      disk.set(`trainer/own/${name}.jsonl`, { text: file(own), mtime: tick() });
      for (const dev of ['1', '2', '3']) replica.set(`v1/${dev.repeat(16)}/${name}.jsonl`, { text: file(dev.repeat(16)), mtime: tick() });
    }
    const a = await device({ disk, replica });
    await a.sync.run();
    await a.sync.run();
    expect(a.replica.size).toBeGreaterThanOrEqual(96);
    expect(a.log.lines().length).toBeGreaterThanOrEqual(57_600);
    a.ops.length = 0;
    const start = performance.now();
    await a.sync.run();
    const took = performance.now() - start;
    console.log(`a pass with nothing new: ${took.toFixed(1)} ms`);
    expect(reads(a)).toEqual([]);
    expect(writes(a)).toEqual([]);
    expect(took).toBeLessThan(200);
  }, 120_000);
});

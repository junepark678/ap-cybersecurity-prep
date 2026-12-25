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

async function device({ disk = new Map(), replica = new Map(), gate = direct }: { disk?: Disk; replica?: Disk; gate?: Gate } = {}): Promise<Device> {
  const ops: Op[] = [], refused: string[] = [];
  const counted: Gate = (op, effect, tear) => {
    ops.push(op);
    return gate(op, effect, tear);
  };
  const clock = (): number => now;
  const store = privateStore(disk, tick, counted);
  const folder = syncFolder({ disk: replica, own: disk, clock: tick, gate: counted, refused: path => refused.push(path) });
  const log = await openEventLog(store, clock, hex, async () => ({ name: 'Test device', platform: 'linux', app: '1', tz: 'UTC' }));
  return {
    disk, replica, log, folder, ops, refused,
    sync: createSync({ log, store, folder, clock }),
    restart: () => device({ disk, replica, gate }),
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
    const evidence: NewEvent = { type: 'evidence', id: 'e'.repeat(32), attempt: 'mock-1', question: 'q1', skill: 'cy-1-1', d: 'm', ok: true };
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

  it('reads every file again after the folder is chosen', async () => {
    const [a] = await pair();
    await a.sync.run();
    a.ops.length = 0;
    await a.folder.pick();
    await a.sync.folderChanged();
    expect(reads(a).filter(op => op.path.startsWith('folder/'))).toHaveLength(2);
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
    await wait(600_000);
    expect(passes(a)).toBe(4);
    a.sync.visible(true);
    await wait(0);
    expect(passes(a)).toBe(5);
    a.sync.stop();
    await wait(600_000);
    expect(passes(a)).toBe(5);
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

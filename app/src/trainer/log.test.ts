import { readFileSync, readdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { describe, expect, it, vi } from 'vitest';
import { NATIVE_ERRORS, type NativeError, type PrivateStore } from '../native/types';
import { fakePrivateStore, nativeFailure } from './fakes';
import { asciiJson, mergeLines, nextStamp, openEventLog, parseSegment } from './log';
import { applyPrefs, defaultPrefs, latestPrefs, prefsChange, type NewPrefs } from './prefs';
import type { DeviceDescription, EventLog, Line, NewEvent } from './types';

const NOW = 1798163441379, DAY = 86_400_000;
const DEVICE: DeviceDescription = { name: 'Test laptop', platform: 'linux', app: '0.2.0', tz: 'UTC' };
const sheet = (rev = 1): NewEvent => ({ type: 'sheet', skill: 'cy-3-4', rev, ms: 1000 });
const answer = (n = 1): NewEvent => ({
  type: 'answer', set: '5e7000000000000000000000000000f1', n, item: `bc-u3-chain-t1m-00${n}`, rev: 1, skill: 'bc-u3-chain',
  d: 'm', kind: 'choice', given: 'a', ok: true, ms: 30_000, why: 'due'
});

/** A small seeded generator (mulberry32). */
function seeded(seed: number) {
  const next = (): number => {
    let x = (seed = (seed + 0x6d2b79f5) | 0);
    x = Math.imul(x ^ (x >>> 15), x | 1);
    x ^= x + Math.imul(x ^ (x >>> 7), x | 61);
    return ((x ^ (x >>> 14)) >>> 0) / 4294967296;
  };
  const below = (n: number): number => Math.floor(next() * n);
  return {
    below,
    hex: (bytes: number): string => Array.from({ length: bytes }, () => below(256).toString(16).padStart(2, '0')).join(''),
    shuffle<T>(items: T[]): T[] {
      for (let i = items.length - 1; i > 0; i--) {
        const j = below(i + 1);
        [items[i], items[j]] = [items[j], items[i]];
      }
      return items;
    }
  };
}

/**
 * A private store whose next `append` stops after `cut` bytes of its text (at most all of them) and rejects. That
 * covers a failure before the bytes reach the file, at every byte of the write, and after all of it.
 */
function faulty() {
  const base = fakePrivateStore();
  let fault: { cut: number; code: NativeError } | null = null;
  const store: PrivateStore = {
    ...base,
    async append(path, text, expectedSize) {
      if (!fault) return base.append(path, text, expectedSize);
      const { cut, code } = fault;
      fault = null;
      const old = base.files.get(path) ?? '';
      if (old.length !== expectedSize) throw nativeFailure('size-mismatch');
      if (cut > 0) base.files.set(path, old + text.slice(0, cut));
      throw nativeFailure(code);
    }
  };
  return { store, base, files: base.files, tear: (cut: number, code: NativeError = 'io') => { fault = { cut, code }; } };
}

interface Options { clock?: () => number; seed?: number; describe?: () => Promise<DeviceDescription> }
const open = (store: PrivateStore, { clock = () => NOW, seed = 1, describe: what = async () => DEVICE }: Options = {}) =>
  openEventLog(store, clock, seeded(seed).hex, what);

const ownText = (files: Map<string, string>): string =>
  [...files].filter(([path]) => path.startsWith('trainer/own/')).sort().map(([, text]) => text).join('');
const raws = (lines: readonly Line[]): string[] => lines.map(line => line.raw);
const ofType = (log: EventLog, type: string): Line[] => log.lines().filter(line => line.type === type);
const count = (text: string, part: string): number => text.split(part).length - 1;

/** No two records of one device share a seq, no line is in the own files twice, and at most `bad` lines are unreadable. */
function sound(files: Map<string, string>, bad: number): void {
  const segment = parseSegment(ownText(files));
  expect(segment.torn).toBe(false);
  expect(segment.bad).toBeLessThanOrEqual(bad);
  expect(new Set(raws(segment.lines)).size).toBe(segment.lines.length);
  expect(new Set(segment.lines.map(line => `${line.dev}:${line.seq}`)).size).toBe(segment.lines.length);
  expect(new Set(segment.lines.map(line => line.id)).size).toBe(segment.lines.length);
}

// ---- A new device id ----------------------------------------------------------------------------------------------

it('takes a new id whose file is in place although the replace failed, and not one whose file is not', async () => {
  const base = fakePrivateStore();
  let fault: 'after' | 'before' | null = null;
  const store: PrivateStore = {
    ...base,
    async replace(path, text, expectedSize) {
      if (fault !== 'before') await base.replace(path, text, expectedSize);
      if (fault) throw nativeFailure('io');
    }
  };
  const log = await open(store);
  const first = log.dev;
  fault = 'after';
  const second = await log.rotateDevice();
  expect(second).not.toBe(first);
  expect(base.files.get('trainer/device.json')).toContain(second);
  expect(ofType(log, 'device').some(line => line.dev === second)).toBe(true);
  fault = 'before';
  await expect(log.rotateDevice()).rejects.toMatchObject({ code: 'io' });
  expect(log.dev).toBe(second);
});

// ---- The fixtures of section 3.6 ----------------------------------------------------------------------------------

interface Expected {
  segments: Record<string, { lines: number; torn: boolean; bad: number; newer: number }>;
  stored: number;
  merged: string[];
  stamps?: { now: number; t: number }[];
}
const root = fileURLToPath(new URL('./fixtures/log/', import.meta.url));

describe.each(readdirSync(root))('fixture %s', name => {
  const expected = JSON.parse(readFileSync(`${root}${name}/expected.json`, 'utf8')) as Expected;
  const texts = Object.fromEntries(Object.keys(expected.segments).map(path => [path, readFileSync(`${root}${name}/${path}`, 'latin1')]));
  const segments = Object.fromEntries(Object.entries(texts).map(([path, text]) => [path, parseSegment(text)]));
  const all = Object.values(segments).flatMap(segment => segment.lines);
  const merged = expected.merged.map(place => {
    const [path, number] = place.split(':');
    return texts[path].split('\n')[Number(number) - 1];
  });

  it('reads and merges as written down', () => {
    for (const [path, segment] of Object.entries(segments)) expect({ ...segment, lines: segment.lines.length }, path).toEqual(expected.segments[path]);
    expect(new Set(raws(all)).size).toBe(expected.stored);
    expect(raws(mergeLines(Object.values(segments).map(segment => segment.lines)))).toEqual(merged);
  });

  it('is imported into a log, which holds the same after a restart', async () => {
    const store = fakePrivateStore();
    const log = await open(store);
    expect(await log.importLines(all)).toBe(expected.stored);
    expect(await log.importLines(all)).toBe(0);
    for (const again of [log, await open(store)]) {
      expect(again.stored()).toHaveLength(expected.stored + 1);
      expect(raws(again.lines().filter(line => line.dev !== log.dev))).toEqual(merged);
    }
  });

  it('is opened as private files, losing no readable line', async () => {
    const store = fakePrivateStore();
    Object.values(texts).forEach((text, i) => store.files.set(`trainer/own/2000-0${i + 1}.jsonl`, text));
    const log = await open(store);
    expect(log.stored()).toHaveLength(expected.stored + 1);
    expect(raws(log.lines().filter(line => line.dev !== log.dev))).toEqual(merged);
    for (const [path, text] of store.files) {
      if (path.startsWith('trainer/own/2000-')) expect(text.endsWith('\n'), path).toBe(true);
    }
  });

  it.runIf(expected.stamps)('stamps as written down', async () => {
    for (const { now, t } of expected.stamps ?? []) {
      expect(nextStamp(now, Math.max(0, ...all.map(line => line.t).filter(seen => seen <= now + 300_000)))).toBe(t);
      let time = 1;
      const log = await open(fakePrivateStore(), { clock: () => time });
      await log.importLines(all);
      time = now;
      expect((await log.append(sheet())).t).toBe(t);
    }
  });
});

// ---- Merging ------------------------------------------------------------------------------------------------------

describe('merging', () => {
  /** 5,000 lines of three devices, with shared times, records held twice under one id, and unknown types. */
  function manyLines(): Line[] {
    const random = seeded(7);
    const devices = ['a1a1a1a1a1a1a1a1', 'b2b2b2b2b2b2b2b2', 'c3c3c3c3c3c3c3c3'];
    const lines: Line[] = [];
    for (let i = 0; i < 5000; i++) {
      const twin = i > 0 && random.below(20) === 0 ? lines[random.below(lines.length)] : null;
      const dev = devices[random.below(3)];
      const raw = asciiJson({
        v: 1, id: twin?.id ?? random.hex(16), dev, seq: i + 1, t: twin && random.below(2) ? twin.t : NOW + random.below(2000),
        ...(random.below(30) === 0 ? { type: 'note', text: 'é' } : sheet(1 + random.below(9)))
      });
      lines.push(...parseSegment(`${raw}\n`).lines);
    }
    return lines;
  }

  it('gives the same result for 1,000 splits, orders and repeats of 5,000 lines', () => {
    const lines = manyLines(), random = seeded(8);
    expect(lines).toHaveLength(5000);
    const reference = mergeLines([lines]);
    expect(reference.length).toBeLessThan(5000);
    expect(new Set(reference.map(line => line.id)).size).toBe(reference.length);
    expect(reference.every((line, i) => !i || reference[i - 1].t < line.t || (reference[i - 1].t === line.t && reference[i - 1].id < line.id))).toBe(true);
    for (let round = 0; round < 1000; round++) {
      const mixed = lines.slice();
      for (let repeats = random.below(500); repeats > 0; repeats--) mixed.push(lines[random.below(lines.length)]);
      random.shuffle(mixed);
      const groups: Line[][] = Array.from({ length: 1 + random.below(8) }, () => []);
      for (const line of mixed) groups[random.below(groups.length)].push(line);
      const result = mergeLines(groups);
      expect(result.length === reference.length && result.every((line, i) => line === reference[i]), `round ${round}`).toBe(true);
    }
  }, 120_000);

  it('gives two logs the same records, whatever order their imports come in', async () => {
    const lines = manyLines().slice(0, 300), random = seeded(9);
    const reference = raws(mergeLines([lines]));
    for (let round = 0; round < 20; round++) {
      const store = fakePrivateStore(), log = await open(store);
      const mixed = random.shuffle(lines.slice());
      while (mixed.length) await log.importLines(mixed.splice(0, 1 + random.below(60)));
      await log.importLines(random.shuffle(lines.slice(0, 50)));
      for (const again of [log, await open(store)]) {
        expect(again.stored()).toHaveLength(301);
        expect(raws(again.lines().filter(line => line.dev !== log.dev))).toEqual(reference);
      }
    }
  });
});

// ---- Appending ----------------------------------------------------------------------------------------------------

describe('append', () => {
  it('writes one ASCII line to the month of its stamp, and resolves only once the store has confirmed it', async () => {
    const { store, files } = faulty();
    let release = (): void => {}, held = false;
    const slow: PrivateStore = {
      ...store,
      async append(path, text, size) {
        if (held) await new Promise<void>(resolve => { release = resolve; });
        return store.append(path, text, size);
      }
    };
    const log = await open(slow, { describe: async () => ({ ...DEVICE, name: 'Büro' }) });
    held = true;
    const done = vi.fn(), heard = vi.fn();
    log.subscribe(heard);
    const pending = log.append(answer()).then(done);
    await new Promise(resolve => setTimeout(resolve, 0));
    expect(done).not.toHaveBeenCalled();
    expect(heard).not.toHaveBeenCalled();
    expect(ofType(log, 'answer')).toEqual([]);
    release();
    await pending;
    expect(heard).toHaveBeenCalledTimes(1);
    expect(done.mock.calls[0][0]).toMatchObject({ dev: log.dev, seq: 2, t: NOW + 1, type: 'answer' });
    expect([...files.keys()].sort()).toEqual(['trainer/device.json', 'trainer/own/2026-12.jsonl']);
    expect(files.get('trainer/own/2026-12.jsonl')).toMatch(/^(?:[\x20-\x7e]+\n){2}$/);
    expect(JSON.parse(files.get('trainer/device.json') as string)).toEqual({ v: 1, dev: log.dev });
  });

  // The length of an answer line with these fixed inputs.
  const LENGTH = async (): Promise<number> => (await (await open(fakePrivateStore())).append(answer())).raw.length;

  it('loses at most the record being written when the app dies at any byte, and never joins two', async () => {
    const length = await LENGTH();
    for (let cut = 0; cut <= length + 1; cut++) {
      const { store, files, tear } = faulty();
      const log = await open(store);
      const before = await log.append(sheet());
      tear(cut);
      await expect(log.append(answer())).rejects.toMatchObject({ code: 'io' });
      // The app restarts.
      const next = await open(store, { seed: 2 });
      expect(raws(next.lines()), `cut ${cut}`).toContain(before.raw);
      expect(ofType(next, 'answer'), `cut ${cut}`).toHaveLength(cut >= length ? 1 : 0);
      const after = await next.append(sheet(2));
      expect(raws(next.lines())).toContain(after.raw);
      expect(ownText(files).endsWith(`\n${after.raw}\n`)).toBe(true);
      sound(files, cut > 0 && cut < length ? 1 : 0);
    }
  }, 60_000);

  it('writes a record once when it is retried after a failure at any byte', async () => {
    const length = await LENGTH();
    for (let cut = 0; cut <= length + 1; cut++) {
      const { store, files, tear } = faulty();
      const log = await open(store);
      const event = answer();
      tear(cut);
      await expect(log.append(event)).rejects.toMatchObject({ code: 'io' });
      expect(ofType(log, 'answer')).toEqual([]);
      const line = await log.append(event);
      expect(raws(ofType(log, 'answer')), `cut ${cut}`).toEqual([line.raw]);
      expect(count(ownText(files), `${line.raw}\n`)).toBe(1);
      expect(line.seq).toBe(2);
      sound(files, cut > 0 && cut < length ? 1 : 0);
      expect(raws((await open(store)).lines())).toEqual(raws(log.lines()));
    }
  }, 60_000);

  it('keeps both records in any order of failure, another append and retry', async () => {
    const length = await LENGTH();
    for (const cut of [0, 1, length >> 1, length - 1, length, length + 1]) {
      for (const laterMonth of [false, true]) {
        const { store, files, tear } = faulty();
        let now = NOW;
        const log = await open(store, { clock: () => now });
        const event = answer(1);
        tear(cut);
        await expect(log.append(event)).rejects.toMatchObject({ code: 'io' });
        if (laterMonth) now += 40 * DAY;
        const other = await log.append(answer(2));
        const line = await log.append(event);
        expect(raws(ofType(log, 'answer')).sort(), `cut ${cut}`).toEqual([line.raw, other.raw].sort());
        expect(count(ownText(files), `${line.raw}\n`)).toBe(1);
        sound(files, cut > 0 && cut < length ? 1 : 0);
      }
    }
  });

  it('keeps its id through several failures', async () => {
    const { store, files, tear } = faulty();
    const log = await open(store), event = answer();
    for (const cut of [30, 40, 0]) {
      tear(cut);
      await expect(log.append(event)).rejects.toMatchObject({ code: 'io' });
    }
    const line = await log.append(event);
    const fragments = ownText(files).split('\n').filter(text => text.includes(line.id.slice(0, 8)));
    expect(fragments.length).toBeGreaterThan(1);
    expect(ofType(log, 'answer')).toHaveLength(1);
    sound(files, 2);
  });

  // `bad-path` writes nothing and leaves nothing to read again; it has its own test below.
  it.each(NATIVE_ERRORS.filter(code => code !== 'bad-path'))('rejects with %s and saves the record on a later try', async code => {
    // `size-mismatch` writes nothing by contract; the others may leave part or all of the line.
    for (const cut of code === 'size-mismatch' ? [0] : [0, 50, 10_000]) {
      const { store, base, files, tear } = faulty();
      const log = await open(store), event = answer();
      tear(cut, code);
      await expect(log.append(event)).rejects.toMatchObject({ code });
      expect(ofType(log, 'answer')).toEqual([]);
      // The next try cannot even read the file.
      base.fail('read', code === 'missing' ? 'io' : code);
      await expect(log.append(event)).rejects.toMatchObject({ code: code === 'missing' ? 'io' : code });
      base.fail('read', null);
      base.fail('append', code);
      await expect(log.append(event)).rejects.toMatchObject({ code });
      base.fail('append', null);
      await log.append(event);
      expect(ofType(log, 'answer')).toHaveLength(1);
      sound(files, 1);
    }
  });

  it('confirms a line that reached the file with another append before saying it is saved', async () => {
    const { store, base, tear } = faulty();
    const log = await open(store), event = answer();
    tear(10_000);
    await expect(log.append(event)).rejects.toMatchObject({ code: 'io' });
    base.fail('append', 'io');
    await expect(log.append(event)).rejects.toMatchObject({ code: 'io' });
    base.fail('append', null);
    await log.append(event);
    expect(ofType(log, 'answer')).toHaveLength(1);
  });

  it('writes one record when the same event is appended again while it is being written', async () => {
    const log = await open(fakePrivateStore()), event = answer();
    const [first, second] = await Promise.all([log.append(event), log.append(event)]);
    expect(second).toBe(first);
    expect(ofType(log, 'answer')).toHaveLength(1);
  });

  it('takes the next seq when another process has added to the file', async () => {
    const { store, files } = faulty();
    const one = await open(store), two = await open(store, { seed: 2 });
    expect(two.dev).toBe(one.dev);
    await one.append(answer(1));
    const event = answer(2);
    await expect(two.append(event)).rejects.toMatchObject({ code: 'size-mismatch' });
    const line = await two.append(event);
    expect(line.seq).toBe(3);
    expect(ofType(two, 'answer')).toHaveLength(2);
    sound(files, 0);
  });

  it('takes the next seq in a new month when another process has added to the month before (#687)', async () => {
    let now = Date.UTC(2026, 11, 31, 23, 50);
    const store = fakePrivateStore(), clock = () => now;
    const one = await open(store, { clock }), two = await open(store, { clock, seed: 2 });
    await two.append(answer(1));
    await two.append(answer(2));
    expect(ofType(one, 'answer')).toHaveLength(0);
    now = Date.UTC(2027, 0, 1, 0, 1);
    // No size gives the other process away: the file of the new month is not there yet.
    const line = await one.append(answer(3));
    expect(line.seq).toBe(4);
    expect(new Set(one.lines().map(({ seq }) => seq)).size).toBe(one.lines().length);
    expect(ofType(one, 'answer')).toHaveLength(3);
    expect(ofType(one, 'device')).toHaveLength(1);
    // The month is this log's own from here on, and its size is watched as before.
    const lists = vi.spyOn(store, 'list');
    expect((await one.append(answer(4))).seq).toBe(5);
    expect(lists).not.toHaveBeenCalled();
  });

  it('does so too when the record is stamped into the next month, after one of a device whose clock is ahead (#687)', async () => {
    const now = Date.UTC(2026, 11, 31, 23, 59, 30);
    const store = fakePrivateStore(), clock = () => now;
    const one = await open(store, { clock });
    await one.append(answer(1));
    const two = await open(store, { clock, seed: 2 });
    const ahead = await open(fakePrivateStore(), { clock: () => now + 60_000, seed: 3 });
    await ahead.append(answer(2));
    await one.importLines(ahead.lines());
    await two.append(answer(3));
    // December is this log's own month and has grown, and the record goes to January, where no size says so.
    const line = await one.append(answer(4));
    expect(new Date(line.t).toISOString().slice(0, 7)).toBe('2027-01');
    expect(line.seq).toBe(4);
    expect(new Set(one.lines().filter(({ dev }) => dev === one.dev).map(({ seq }) => seq)).size).toBe(4);
  });

  it('rebuilds a failed line, under the same id, when its seq has gone to another process', async () => {
    const { store, files, tear } = faulty();
    const one = await open(store), two = await open(store, { seed: 2 });
    const event = answer(1);
    tear(0, 'no-space');
    await expect(one.append(event)).rejects.toMatchObject({ code: 'no-space' });
    const theirs = await two.append(answer(2));
    const mine = await one.append(event);
    expect([theirs.seq, mine.seq]).toEqual([2, 3]);
    sound(files, 0);
  });

  it('writes nothing for an evidence id it holds, and gives back the line that counts', async () => {
    const { store, files, tear } = faulty();
    const log = await open(store);
    const evidence: NewEvent = { type: 'evidence', id: 'e'.repeat(32), attempt: 'x', form: 'mock', question: 'q07', skill: 'cy-3-4', d: 'm', ok: true, taken: null };
    tear(10_000);
    await expect(log.append(evidence)).rejects.toMatchObject({ code: 'io' });
    const first = await log.append({ ...evidence });
    expect(await log.append({ ...evidence })).toBe(first);
    expect(await log.append(evidence)).toBe(first);
    expect(ofType(log, 'evidence')).toEqual([first]);
    expect(count(ownText(files), '"evidence"')).toBe(1);
  });

  it('refuses a record the schema does not allow, and writes nothing', async () => {
    const store = fakePrivateStore(), log = await open(store);
    const before = ownText(store.files);
    for (const bad of [{ ...sheet(), rev: 0 }, { ...sheet(), note: 'x' }, { ...answer(), given: 'x'.repeat(65) }])
      await expect(log.append(bad as NewEvent)).rejects.toThrow('invalid trainer event');
    expect(ownText(store.files)).toBe(before);
  });

  it('gives its own envelope to an event that carries another record\'s', async () => {
    const log = await open(fakePrivateStore());
    const first = await log.append(sheet());
    const again = await log.append(JSON.parse(first.raw) as NewEvent);
    expect(again.id).not.toBe(first.id);
    expect([again.seq, again.t]).toEqual([3, first.t + 1]);
  });

  it('stays saved when a listener throws', async () => {
    const thrown: (() => void)[] = [];
    vi.stubGlobal('queueMicrotask', (run: () => void) => { thrown.push(run); });
    try {
      const log = await open(fakePrivateStore()), heard = vi.fn();
      log.subscribe(() => { throw new Error('listener'); });
      const stop = log.subscribe(heard);
      await log.append(sheet());
      expect(heard).toHaveBeenCalledTimes(1);
      expect(thrown[0]).toThrow('listener');
      stop();
      await log.append(sheet());
      expect(heard).toHaveBeenCalledTimes(1);
    } finally {
      vi.unstubAllGlobals();
    }
  });
});

// ---- What a queued or interrupted write must not lose ---------------------------------------------------------------

describe('a write', () => {
  it('that was never synced is confirmed on start, before its lines count', async () => {
    const { store, base, files } = faulty();
    const log = await open(store);
    await log.append(sheet());
    const own = 'trainer/own/2026-12.jsonl';
    // A later month, as a record that replaced a far-ahead one leaves behind: the newest name is not the last written.
    files.set('trainer/own/2028-01.jsonl', '');
    const durable = new Map(files);
    // The app is killed between the write and the fsync: the line is there, but a power cut would still take it.
    const unsynced = `${asciiJson({ v: 1, id: 'd'.repeat(32), dev: log.dev, seq: 3, t: NOW + 5, ...answer() })}\n`;
    files.set(own, files.get(own) + unsynced);
    const disk: PrivateStore = {
      ...store,
      async append(path, text, size) {
        const next = await store.append(path, text, size);
        durable.set(path, files.get(path) as string);
        return next;
      }
    };
    base.fail('append', 'io');
    await expect(open(disk)).rejects.toMatchObject({ code: 'io' });
    base.fail('append', null);
    expect(ofType(await open(disk), 'answer')).toHaveLength(1);
    // Power cut.
    files.clear();
    for (const [path, text] of durable) files.set(path, text);
    expect(ofType(await open(disk), 'answer')).toHaveLength(1);
  });

  it('holds what was submitted, whatever the caller does with the object afterwards', async () => {
    const { store, tear } = faulty();
    const log = await open(store);
    const queued = { ...answer(1) } as Extract<NewEvent, { type: 'answer' }>;
    const first = log.append(queued);
    queued.given = 'b';
    expect((await first).raw).toContain('"given":"a"');

    const retried = { ...answer(2) } as Extract<NewEvent, { type: 'answer' }>;
    tear(0);
    await expect(log.append(retried)).rejects.toMatchObject({ code: 'io' });
    retried.given = 'c';
    // Its seq goes to another record, so the line is built again.
    await log.append(sheet());
    expect((await log.append(retried)).raw).toContain('"given":"a"');
    // Once saved, the object is free to be appended as a new record.
    expect((await log.append(retried)).raw).toContain('"given":"c"');

    const lines = parseSegment(`${asciiJson({ v: 1, id: 'c'.repeat(32), dev: 'b2b2b2b2b2b2b2b2', seq: 1, t: NOW, ...sheet() })}\n`).lines;
    const imported = log.importLines(lines);
    lines.length = 0;
    expect(await imported).toBe(1);
  });

  it('that was refused can be corrected and appended with the same object', async () => {
    const log = await open(fakePrivateStore()), event = { ...sheet(), rev: 0 } as Extract<NewEvent, { type: 'sheet' }>;
    await expect(log.append(event)).rejects.toThrow('invalid trainer event');
    event.rev = 1;
    await expect(log.append(event)).resolves.toMatchObject({ type: 'sheet' });
  });

  it('refused with bad-path leaves nothing to read again', async () => {
    const { store, base, tear } = faulty();
    const log = await open(store), event = answer();
    tear(0, 'bad-path');
    await expect(log.append(event)).rejects.toMatchObject({ code: 'bad-path' });
    base.fail('read', 'io');
    await log.append(sheet());
    await log.append(event);
    expect(ofType(log, 'answer')).toHaveLength(1);
  });
});

// ---- Clocks -------------------------------------------------------------------------------------------------------

describe('stamps', () => {
  const far = NOW + 400 * DAY;
  const line = (fields: object): Line => parseSegment(`${asciiJson({ v: 1, id: 'f'.repeat(32), dev: 'b2b2b2b2b2b2b2b2', seq: 1, t: far, ...fields })}\n`).lines[0];
  const prefs: NewPrefs = { type: 'prefs', minutes: 5 };

  it('keep a record 400 days ahead without following it', async () => {
    const log = await open(fakePrivateStore());
    await log.importLines([line(sheet())]);
    const next = await log.append(answer());
    expect(next.t - NOW).toBeLessThan(300_000);
    expect(log.lines()[log.lines().length - 1].t).toBe(far);
  });

  it('follow replaced preferences and flags, however far ahead, and nothing else', async () => {
    const log = await open(fakePrivateStore());
    const flag = { type: 'flag', item: 'bc-u3-chain-s01', rev: 1, reason: 'hide', on: true } as const;
    await log.importLines([line(prefs), line({ ...flag, id: 'e'.repeat(32), t: far + 10 })]);
    expect((await log.append({ ...prefs, minutes: 10 })).t).toBe(far + 1);
    expect((await log.append({ ...prefs, minutes: 20 })).t).toBe(far + 2);
    expect((await log.append({ ...flag, on: false })).t).toBe(far + 11);
    expect((await log.append({ ...flag, item: 'bc-u3-chain-s02' })).t).toBeLessThan(NOW + 300_000);
    expect((await log.append(sheet())).t).toBeLessThan(NOW + 300_000);
  });

  it('stamp preferences and flags after imported ones that reached the file although the import failed', async () => {
    const flag = { type: 'flag', item: 'bc-u3-chain-s01', rev: 1, reason: 'hide', on: true } as const;
    for (const [imported, mine] of [[prefs, { ...prefs, minutes: 10 }], [flag, { ...flag, on: false }]] as const) {
      const { store, tear } = faulty();
      const log = await open(store);
      tear(10_000);
      await expect(log.importLines([line(imported)])).rejects.toMatchObject({ code: 'io' });
      expect((await log.append(mine)).t, mine.type).toBe(far + 1);
    }
  });

  it('stamp a retried preference after one that was imported since it failed', async () => {
    const { store, tear } = faulty();
    const log = await open(store), mine: NewEvent = { type: 'prefs', stars: { 'cy-3-4': true } };
    tear(0);
    await expect(log.append(mine)).rejects.toMatchObject({ code: 'io' });
    await log.importLines([line(prefs)]);
    expect((await log.append(mine)).t).toBe(far + 1);
  });
});

// ---- Goals that could not be saved --------------------------------------------------------------------------------

describe('a change of the goals that fails', () => {
  const saved = (log: EventLog) => ofType(log, 'prefs').map(({ raw }) => { const { programs, minutes, stars } = JSON.parse(raw) as NewPrefs; return JSON.parse(JSON.stringify({ programs, minutes, stars })) as object; });
  const io = { code: 'io' };

  it('is in the next one that is saved, unless that names the same field', async () => {
    const { store, tear } = faulty(), log = await open(store);
    for (const change of [{ minutes: 10, programs: { cy: { on: false } } }, { stars: { 'cy-3-4': true } }] as const) {
      tear(20);
      await expect(log.append({ type: 'prefs', ...change })).rejects.toMatchObject(io);
    }
    await log.append(answer());
    expect(saved(log)).toEqual([]);
    await log.append({ type: 'prefs', minutes: 20, programs: { cy: { exam: '2027-05-12' } } });
    await log.append({ type: 'prefs', programs: { bc: { on: false } } });
    expect(saved(log)).toEqual([
      { minutes: 20, programs: { cy: { on: false, exam: '2027-05-12' } }, stars: { 'cy-3-4': true } }, { programs: { bc: { on: false } } }
    ]);
    expect(saved(await open(store))).toEqual(saved(log));
  });

  it('is not written twice when its line did reach the file, or when the later one is tried again', async () => {
    const { store, tear } = faulty(), log = await open(store);
    tear(10_000);
    await expect(log.append({ type: 'prefs', minutes: 10 })).rejects.toMatchObject(io);
    const star: NewPrefs = { type: 'prefs', stars: { 'cy-3-4': true } }, off: NewPrefs = { type: 'prefs', programs: { cy: { on: false } } };
    tear(0);
    await expect(log.append(star)).rejects.toMatchObject(io);
    tear(0);
    await expect(log.append(off)).rejects.toMatchObject(io);
    await log.append(off);
    expect(saved(log)).toEqual([{ minutes: 10 }, { stars: { 'cy-3-4': true }, programs: { cy: { on: false } } }]);
  });

  it('does not come back over a later choice of another device', async () => {
    const late = (t: number, n: number, change: Omit<NewPrefs, 'type'>) =>
      parseSegment(`${asciiJson({ v: 1, id: n.toString(16).repeat(32), dev: 'b2b2b2b2b2b2b2b2', seq: n, t, type: 'prefs', ...change })}\n`).lines;
    const { store, tear } = faulty(), log = await open(store);
    const fails = async (change: Omit<NewPrefs, 'type'>) => {
      const event: NewPrefs = { type: 'prefs', ...change };
      tear(0);
      await expect(log.append(event)).rejects.toMatchObject(io);
      return event;
    };
    await fails({ minutes: 10 });
    await log.importLines(late(NOW + 5, 5, { minutes: 20 }));
    await log.append({ type: 'prefs', stars: { 'cy-3-4': true } });
    expect(saved(log)).toEqual([{ minutes: 20 }, { stars: { 'cy-3-4': true } }]);
    expect(latestPrefs(log.lines()).minutes).toBe(20);

    // An older choice that arrives late gives way, and so does only the field that the later one names.
    const off = await fails({ minutes: 5, programs: { cy: { on: false, exam: '2027-05-12' } } });
    await log.importLines([...late(NOW - DAY, 6, { minutes: 10 }), ...late(NOW + DAY, 7, { programs: { cy: { on: true } } })]);
    // A second failure in between does not make the first change any later.
    await fails({ programs: { bc: { on: false } } });
    await log.append({ type: 'prefs', stars: { 'cy-3-1': true } });
    expect(saved(log).pop()).toEqual({ minutes: 5, programs: { cy: { exam: '2027-05-12' }, bc: { on: false } }, stars: { 'cy-3-1': true } });

    // With nothing left there is nothing to write, for the change itself as for the one that took it up.
    const lines = log.stored().length;
    await log.append(off);
    const last = await fails({ minutes: 10 });
    await log.importLines(late(NOW + 2 * DAY, 8, { minutes: 20 }));
    expect(JSON.parse((await log.append(last)).raw)).toMatchObject({ minutes: 20 });
    expect(log.stored()).toHaveLength(lines + 1);
    expect(latestPrefs(log.lines())).toMatchObject({ minutes: 20, programs: { cy: { on: true } } });
  });

  it('leaves the goals as they were chosen, whichever writes fail', async () => {
    for (let seed = 1; seed <= 150; seed++) {
      const { below } = seeded(seed), { store, tear } = faulty(), log = await open(store, { seed });
      let chosen = defaultPrefs(), taps = 0;
      const waiting: Promise<unknown>[] = [];
      for (let i = 0; i < 8; i++) {
        const next = applyPrefs(chosen, [
          { minutes: [5, 10, 20][below(3)] }, { programs: { [below(2) ? 'cy' : 'bc']: { on: below(2) > 0 } } }, { stars: { [`cy-3-${1 + below(3)}`]: below(2) > 0 } }
        ][below(3)]);
        const event = prefsChange(chosen, next);
        chosen = next;
        if (!event) continue;
        taps++;
        if (below(2)) tear(below(300));
        // Sometimes the next tap comes before this one is saved, and sometimes this one is tried again.
        const run = log.append(event).catch(() => below(2) ? log.append(event).catch(() => {}) : undefined);
        if (below(3)) await run; else waiting.push(run);
      }
      await Promise.all(waiting);
      tear(-1);
      const last: NewPrefs = { type: 'prefs', minutes: 7 };
      await log.append(last).catch(() => log.append(last));
      const { stars, ...rest } = latestPrefs(log.lines());
      expect({ ...rest, stars: [...stars].sort() }, `seed ${seed}`).toEqual({ ...chosen, minutes: 7, stars: [...chosen.stars].sort() });
      expect(saved(log).length, `seed ${seed}`).toBeLessThanOrEqual(taps + 1);
    }
  });
});

// ---- Devices and import -------------------------------------------------------------------------------------------

describe('the device', () => {
  it('is described once, and again when the description changes', async () => {
    const store = fakePrivateStore();
    await open(store);
    expect(ofType(await open(store), 'device')).toHaveLength(1);
    const moved = await open(store, { describe: async () => ({ ...DEVICE, tz: 'Asia/Seoul' }) });
    expect(ofType(moved, 'device').map(line => line.seq)).toEqual([1, 2]);
    // A clock set back does not make an older description the latest one.
    expect(ofType(await open(store, { clock: () => NOW - DAY, describe: async () => ({ ...DEVICE, tz: 'Asia/Seoul' }) }), 'device')).toHaveLength(2);
  });

  it('takes another name in a new record, keeps it when it opens again, and carries it over to a new id', async () => {
    const store = fakePrivateStore();
    const names = (log: EventLog) => ofType(log, 'device').map(line => [line.dev === log.dev, line.seq, (JSON.parse(line.raw) as DeviceDescription).name]);
    const log = await open(store);
    await log.rename('Study laptop');
    await log.rename('Study laptop');
    expect(names(log)).toEqual([[true, 1, 'Test laptop'], [true, 2, 'Study laptop']]);
    // What the system calls the device does not matter any more.
    const again = await open(store, { describe: async () => ({ ...DEVICE, name: 'localhost' }), seed: 2 });
    expect(names(again)).toHaveLength(2);
    await again.rotateDevice();
    expect(names(again).filter(([own]) => own)).toEqual([[true, 1, 'Study laptop']]);
  });

  it('says so when another name could not be written, and writes it on the next try', async () => {
    const { store, tear } = faulty();
    const log = await open(store);
    tear(0, 'no-space');
    await expect(log.rename('Study laptop')).rejects.toMatchObject({ code: 'no-space' });
    expect(ofType(log, 'device')).toHaveLength(1);
    await log.rename('Study laptop');
    expect(ofType(log, 'device').map(line => line.seq)).toEqual([1, 2]);
  });

  it.each(['', '{"v":1,"dev":"a1', '{"v":2,"dev":"a1a1a1a1a1a1a1a1"}', 'null'])('takes a new id when device.json reads %j', async text => {
    const store = fakePrivateStore();
    const first = await open(store);
    store.files.set('trainer/device.json', text);
    const next = await open(store, { seed: 2 });
    expect(next.dev).not.toBe(first.dev);
    expect(next.lines()).toHaveLength(2);
    expect((await open(store, { seed: 3 })).dev).toBe(next.dev);
  });

  it('rotates to a new id that starts at seq 1, keeping every record', async () => {
    const store = fakePrivateStore(), log = await open(store), heard = vi.fn();
    await log.append(sheet());
    const before = log.dev, kept = raws(log.lines());
    log.subscribe(heard);
    const next = await log.rotateDevice();
    expect([next === log.dev, next === before]).toEqual([true, false]);
    expect(heard).toHaveBeenCalledTimes(1);
    expect(await log.append(sheet(2))).toMatchObject({ dev: next, seq: 2 });
    for (const again of [log, await open(store)]) {
      expect(again.dev).toBe(next);
      expect(raws(again.lines())).toEqual(expect.arrayContaining(kept));
      expect(again.lines().filter(line => line.dev === next).map(line => [line.seq, line.type])).toEqual([[1, 'device'], [2, 'sheet']]);
    }
  });

  it.each(NATIVE_ERRORS)('keeps its id when saving a new one fails with %s, and describes the new one before anything else', async code => {
    const { store, base, tear } = faulty();
    const log = await open(store), before = log.dev;
    base.fail('replace', code);
    await expect(log.rotateDevice()).rejects.toMatchObject({ code });
    expect(log.dev).toBe(before);
    base.fail('replace', null);
    tear(0, code);
    await expect(log.rotateDevice()).rejects.toMatchObject({ code });
    expect(log.dev).not.toBe(before);
    await log.append(sheet());
    expect(log.lines().filter(line => line.dev === log.dev).map(line => [line.seq, line.type])).toEqual([[1, 'device'], [2, 'sheet']]);
  });

  it.each(NATIVE_ERRORS.filter(code => code !== 'missing'))('does not open, and writes nothing over its files, when they fail with %s', async code => {
    const store = fakePrivateStore();
    await (await open(store)).append(sheet());
    const files = [...store.files];
    for (const call of ['list', 'read'] as const) {
      store.fail(call, code);
      await expect(open(store)).rejects.toMatchObject({ code });
      store.fail(call, null);
      expect([...store.files]).toEqual(files);
    }
  });

  it('does not open while it cannot save its id, and opens afterwards', async () => {
    const store = fakePrivateStore();
    store.fail('replace', 'no-space');
    await expect(open(store)).rejects.toMatchObject({ code: 'no-space' });
    store.fail('replace', null);
    expect((await open(store)).lines()).toHaveLength(1);
  });
});

describe('import', () => {
  const newer = ['unknown-type', 'higher-version'].map(name => readFileSync(`${root}${name}/v1/a1a1a1a1a1a1a1a1/2026-12.jsonl`, 'latin1'));

  it('keeps newer and unknown records byte for byte through a store, a restart and another import', async () => {
    const lines = newer.flatMap(text => parseSegment(text).lines);
    const kept = lines.filter(line => line.type === 'note' || line.v === 2);
    expect(kept).toHaveLength(2);
    const store = fakePrivateStore();
    await (await open(store)).importLines(lines);
    const log = await open(store);
    const held = store.files.get('trainer/seen/a1a1a1a1a1a1a1a1.jsonl') as string;
    for (const { raw } of kept) {
      expect(raws(log.stored())).toContain(raw);
      expect(held).toContain(`${raw}\n`);
    }
    // What the sync pass would write out again is what it reads back.
    expect(parseSegment(held).lines).toEqual(log.stored().filter(line => line.dev === 'a1a1a1a1a1a1a1a1'));
    expect(await log.importLines(parseSegment(held).lines)).toBe(0);
    expect(store.files.get('trainer/seen/a1a1a1a1a1a1a1a1.jsonl')).toBe(held);
  });

  it('stores each line once after a failure at any byte', async () => {
    const lines = parseSegment(newer[0]).lines;
    const size = lines.reduce((sum, line) => sum + line.raw.length + 1, 0);
    for (let cut = 0; cut <= size; cut++) {
      const { store, files, tear } = faulty();
      const log = await open(store);
      tear(cut);
      await expect(log.importLines(lines)).rejects.toMatchObject({ code: 'io' });
      await log.importLines(lines);
      const held = parseSegment(files.get('trainer/seen/a1a1a1a1a1a1a1a1.jsonl') as string);
      expect(raws(held.lines).sort(), `cut ${cut}`).toEqual(raws(lines).sort());
      expect(held.bad).toBeLessThanOrEqual(1);
      expect((await open(store)).stored()).toHaveLength(lines.length + 1);
    }
  }, 60_000);

  it.each(NATIVE_ERRORS)('rejects with %s without holding what was not written', async code => {
    const { store, tear } = faulty();
    const log = await open(store), lines = parseSegment(newer[0]).lines;
    tear(0, code);
    await expect(log.importLines(lines)).rejects.toMatchObject({ code });
    expect(log.stored()).toHaveLength(1);
    expect(await log.importLines(lines)).toBe(lines.length);
  });

  it('never writes what it could not read back', async () => {
    const store = fakePrivateStore(), log = await open(store);
    const [good] = parseSegment(newer[0]).lines;
    expect(await log.importLines([{ ...good, raw: `${good.raw}\n${good.raw}` }, { ...good, raw: '{}' }, good, good])).toBe(1);
    expect(store.files.get('trainer/seen/a1a1a1a1a1a1a1a1.jsonl')).toBe(`${good.raw}\n`);
  });
});

// ---- Speed --------------------------------------------------------------------------------------------------------

it('opens and merges 100,000 records in under a second', async () => {
  const store = fakePrivateStore();
  const months = Array.from({ length: 12 }, () => [] as string[]);
  for (let i = 0; i < 100_000; i++) {
    months[i % 12].push(`${asciiJson({ v: 1, id: i.toString(16).padStart(32, '0'), dev: 'a1a1a1a1a1a1a1a1', seq: i + 1, t: NOW - DAY + i, ...answer() })}\n`);
  }
  months.forEach((lines, month) => store.files.set(`trainer/own/2026-${String(month + 1).padStart(2, '0')}.jsonl`, lines.join('')));
  store.files.set('trainer/device.json', '{"v":1,"dev":"a1a1a1a1a1a1a1a1"}\n');
  await open(store);
  // The best of up to five, so that another process on the machine does not decide it.
  let best = Infinity;
  for (let round = 0; round < 5 && best >= 1000; round++) {
    const start = performance.now();
    const log = await open(store);
    expect(log.lines()).toHaveLength(100_001);
    best = Math.min(best, performance.now() - start);
  }
  console.info(`open and merge of 100,000 records: ${best.toFixed(0)} ms`);
  expect(best).toBeLessThan(1000);
}, 60_000);

// Plays two to four devices and a hostile synchroniser, from a seed. Every I/O call of every device waits in one queue,
// and the seed picks what happens next: which call runs, an answer, a pass, what the synchroniser does, a failure, or a
// process that dies in a call and starts again. So a device can die at any await, and appends run through a pass. Some
// folders give file times in whole seconds or none at all, and clocks are now and then set back.
import { openEventLog } from '../../trainer/log';
import { foldLearner } from '../../trainer/model';
import type { EventLog, Line, NewEvent, TrainerIndex } from '../../trainer/types';
import { createSync, type Sync } from '../engine';
import { failure, privateStore, syncFolder, type Disk, type FakeFolder, type File, type Gate } from './folder';

const DAY = 86_400_000;
const START = 1798163441379;

const SKILLS = ['cy-1-1', 'cy-1-2', 'cy-2-1', 'bc-u3-chain', 'bc-u3-implicit', 'sat-m-a-01'];
const INDEX: TrainerIndex = {
  format: 1, content_version: 'synthetic', packs: [], pools: {}, sheets: [], voids: [],
  skills: SKILLS.map((id, i) => ({
    id, order: i + 1, title: id, group_title: 'Group', source: id, group: id.slice(0, 4),
    program: id.startsWith('cy') ? 'cy' : id.startsWith('bc') ? 'bc' : 'sat-math'
  }))
};

/** mulberry32. */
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
    chance: (p: number): boolean => next() < p,
    pick: <T>(from: readonly T[]): T => from[below(from.length)],
    hex: (bytes: number): string => Array.from({ length: bytes }, () => below(256).toString(16).padStart(2, '0')).join('')
  };
}

/** What a folder says a file's time is: exact, in whole seconds, or always the same. */
const TIMES: ((mtime: number) => number)[] = [
  mtime => mtime, mtime => mtime, mtime => Math.floor(mtime / 1000) * 1000, () => 0
];

interface Device {
  name: string;
  disk: Disk;
  replica: Disk;
  platform: 'linux' | 'android';
  /** The file time its folder reports. */
  listed(mtime: number): number;
  /** How far this device's clock is off. */
  skew: number;
  /** Which run of the process this is. A call of an earlier one never returns. */
  life: number;
  alive: boolean;
  gone: boolean;
  log?: EventLog;
  sync?: Sync;
  folder?: FakeFolder;
  appending: boolean;
  /** A record that was not saved: "Try again" submits the same object. */
  unsaved?: NewEvent;
  confirmed: Set<string>;
}

interface Pending { device: Device; length: number; writes: boolean; run(): void; die(cut: number): void; fail(cut: number): void }

export interface Outcome {
  records: number; rotations: number; kills: number; clones: number; departed: boolean; carried: boolean; asked: boolean;
}

export async function play(seed: number): Promise<Outcome> {
  const random = seeded(seed);
  let now = START, stamp = START;
  const tick = (): number => ++stamp;
  let queue: Pending[] = [];
  const devices: Device[] = [];
  const refused: string[] = [];
  /** Old versions of folder files, which the synchroniser may deliver again. */
  const versions: [string, File][] = [];
  let rotations = 0, kills = 0, clones = 0, serial = 0;
  const hostile = { faults: 0.025, kills: 0.008 };

  const check = (condition: boolean, what: string): void => {
    if (!condition) throw new Error(`seed ${seed}: ${what}`);
  };
  const settle = (): Promise<void> => new Promise(resolve => setImmediate(resolve));

  function gateFor(device: Device, life: number): Gate {
    return <T>(op: { call: string; length: number }, effect: () => T, tear: (cut: number) => void) =>
      new Promise<T>((resolve, reject) => {
        if (device.life !== life) return;
        const run = (): void => {
          try { resolve(effect()); } catch (error) { reject(error); }
        };
        queue.push({
          device, length: op.length, writes: op.call === 'append' || op.call === 'replace', run,
          die(cut) {
            // All of it: the write was made and the process died before it heard.
            if (cut > op.length) { try { effect(); } catch { /* It dies either way. */ } } else tear(cut);
          },
          fail(cut) {
            if (cut > op.length) { try { effect(); } catch (error) { reject(error); return; } } else tear(cut);
            reject(failure(random.pick(['io', 'io', 'no-space'] as const)));
          }
        });
      });
  }

  function boot(device: Device): void {
    const life = ++device.life;
    const gate = gateFor(device, life);
    const clock = (): number => now + device.skew;
    const store = privateStore(device.disk, tick, gate);
    const folder = syncFolder({
      disk: device.replica, own: device.disk, clock: tick, platform: device.platform, gate, listed: device.listed,
      refused: path => refused.push(`${device.name} ${path}`)
    });
    Object.assign(device, { alive: true, log: undefined, sync: undefined, folder, appending: false, unsaved: undefined });
    openEventLog(store, clock, random.hex, async () => ({ name: device.name, platform: device.platform, app: '1', tz: 'UTC' })).then(log => {
      const counted: EventLog = {
        get dev() { return log.dev; },
        lines: log.lines, stored: log.stored, append: log.append, importLines: log.importLines, subscribe: log.subscribe,
        rotateDevice() { rotations++; return log.rotateDevice(); }
      };
      device.log = counted;
      device.sync = createSync({ log: counted, store, folder, clock });
    }, () => { device.alive = false; });
  }

  function add(from?: Device): Device {
    const name = `device-${devices.length + 1}`;
    const copy = (disk?: Disk): Disk => new Map(disk);
    const device: Device = {
      name, disk: copy(from?.disk), replica: copy(from && random.chance(0.5) ? from.replica : undefined),
      platform: from?.platform ?? random.pick(['linux', 'android']),
      listed: random.pick(TIMES),
      skew: random.pick([0, 0, 0, -3_600_000, 400 * DAY]), life: 0, alive: false, gone: false, appending: false,
      confirmed: new Set(from?.confirmed)
    };
    devices.push(device);
    boot(device);
    return device;
  }

  function kill(device: Device): void {
    kills++;
    device.life++;
    device.alive = false;
    queue = queue.filter(pending => pending.device !== device);
  }

  /** Runs one waiting call, which may fail, or take its process with it. */
  async function step(index: number): Promise<void> {
    const [pending] = queue.splice(index, 1);
    // Often one of the ends: nothing written, all but the newline, all, or all of it and then the failure.
    const { length } = pending;
    const cut = (): number =>
      (random.chance(0.5) ? random.pick([0, Math.max(0, length - 1), length, length + 1]) : random.below(length + 2));
    if (random.chance(hostile.kills)) {
      pending.die(pending.writes ? cut() : 0);
      kill(pending.device);
    } else if (random.chance(hostile.faults)) {
      pending.fail(pending.writes ? cut() : 0);
    } else {
      pending.run();
    }
    await settle();
  }

  /** Lets every waiting call run, in the order asked for. */
  async function drain(): Promise<void> {
    await settle();
    for (let steps = 0; queue.length; steps++) {
      check(steps < 20_000, 'the calls never end');
      await step(0);
    }
  }

  const ready = (): Device[] => devices.filter(device => device.alive && !device.gone && device.log);

  function event(log: EventLog): NewEvent {
    const skill = random.pick(SKILLS);
    const item = `${skill}-s0${1 + random.below(4)}`;
    const roll = random.below(20);
    if (roll === 0) {
      const upto: Record<string, number> = {};
      for (const { dev, seq } of log.stored()) upto[dev] = Math.max(upto[dev] ?? 0, seq);
      return { type: 'reset', scope: random.pick(['all', skill]), upto };
    }
    if (roll === 1) return { type: 'flag', item, rev: 1, reason: 'wrong', on: random.chance(0.6) };
    if (roll === 2) {
      const program = random.pick(['cy', 'bc', 'sat-rw', 'sat-math'] as const);
      return random.pick<NewEvent>([
        { type: 'prefs', programs: { [program]: { on: random.chance(0.6) } } }, { type: 'prefs', stars: { [skill]: random.chance(0.6) } },
        { type: 'prefs', minutes: random.pick([5, 10, 20]), programs: { [program]: { exam: random.pick([null, '2027-05-12']) } } }
      ]);
    }
    // The same few mock questions, so that two devices often import the same one.
    if (roll < 5) {
      const question = random.below(5);
      return { type: 'evidence', id: `${'e'.repeat(31)}${question}`, attempt: 'mock-1', form: 'mock', question: `q${question}`, skill: SKILLS[question], d: 'm', ok: true, taken: null };
    }
    return {
      type: 'answer', set: (++serial).toString(16).padStart(32, '0'), n: 1, item, rev: 1, skill, d: random.pick(['e', 'm', 'h']),
      kind: 'choice', given: 'a', ok: random.chance(0.6), ms: 1000, why: 'due'
    };
  }

  function answer(device: Device): void {
    if (device.appending) return;
    const record = device.unsaved ?? event(device.log!);
    const life = device.life;
    device.appending = true;
    device.unsaved = undefined;
    device.log!.append(record).then(line => {
      if (device.life !== life) return;
      device.appending = false;
      device.confirmed.add(line.id);
    }, () => {
      device.appending = false;
      device.unsaved = record;
    });
  }

  const logFiles = (replica: Disk): string[] => [...replica.keys()].filter(path => path.startsWith('v1/'));
  const conflictName = (path: string): string => {
    const tag = Array.from({ length: 7 }, () => random.pick([...'ABCDEFGHJKLMNPQRSTUVWXYZ234567'])).join('');
    return path.replace(/\.jsonl$/, `.sync-conflict-20261225-1${String(random.below(100000)).padStart(5, '0')}-${tag}.jsonl`);
  };

  function synchronise(): void {
    const from = random.pick(devices), to = random.pick(devices);
    const paths = logFiles(from.replica);
    const roll = random.below(100);
    if (roll < 3) {
      to.replica.clear();
    } else if (roll < 7) {
      const all = logFiles(to.replica);
      if (!all.length) return;
      const directory = random.pick(all).split('/').slice(0, 2).join('/');
      for (const path of all) if (path.startsWith(`${directory}/`)) to.replica.delete(path);
    } else if (roll < 12) {
      const all = logFiles(to.replica);
      if (all.length) to.replica.delete(random.pick(all));
    } else if (roll < 17) {
      // A damaged file: zeros where bytes were or after them, as a power cut can leave.
      const all = logFiles(to.replica);
      if (!all.length) return;
      const path = random.pick(all);
      const { text } = to.replica.get(path)!;
      const at = random.below(text.length + 1), length = 1 + random.below(200);
      to.replica.set(path, { text: text.slice(0, at) + '\0'.repeat(length) + text.slice(at + length), mtime: tick() });
    } else if (roll < 19) {
      const name = random.pick(['.syncthing.2026-12.jsonl.tmp', '~syncthing~2026-12.jsonl.tmp']);
      to.replica.set(`v1/${random.hex(8)}/${name}`, { text: '{"v":1', mtime: tick() });
    } else if (roll < 24) {
      // An old version comes back, in place or beside the current one.
      if (!versions.length) return;
      const [path, file] = random.pick(versions);
      to.replica.set(random.chance(0.3) ? conflictName(path) : path, file);
    } else if (paths.length) {
      // Several files at a time, in any order, so that what arrives is often a mix of new and old.
      for (let n = 1 + random.below(4); n > 0; n--) {
        const path = random.pick(paths);
        const file = from.replica.get(path)!;
        const there = to.replica.get(path);
        versions.push([path, file]);
        if (roll < 35) {
          to.replica.set(path, { text: file.text.slice(0, random.below(file.text.length + 1)), mtime: tick() });
        } else if (roll < 45 && there && there.text !== file.text) {
          to.replica.set(conflictName(path), there);
          to.replica.set(path, file);
        } else {
          to.replica.set(path, file);
        }
      }
    }
  }

  async function act(): Promise<void> {
    await settle();
    const roll = random.below(100);
    const open = ready();
    if (roll < 55 && queue.length) {
      await step(random.below(queue.length));
    } else if (roll < 65 && open.length) {
      answer(random.pick(open));
    } else if (roll < 77 && open.length) {
      const device = random.pick(open);
      void (random.chance(0.04) ? device.sync!.writeEverything() : device.sync!.run());
    } else if (roll < 88) {
      synchronise();
    } else if (roll < 91) {
      now += random.pick([1000, 60_000, 3_600_000, 25 * 3_600_000, 25 * 3_600_000, -3_600_000, -25 * 3_600_000]);
    } else if (roll < 93 && open.length) {
      const device = random.pick(open);
      device.folder!.state = device.folder!.state === 'ready' ? random.pick(['missing', 'no-permission', 'read-only', 'off']) : 'ready';
    } else {
      const down = devices.filter(device => !device.alive && !device.gone);
      if (down.length) boot(random.pick(down));
      else if (queue.length) await step(random.below(queue.length));
    }
  }

  /** Every device starts if it is down, runs a pass and ends it. */
  async function passes(): Promise<void> {
    for (const device of devices) {
      if (device.gone) continue;
      if (!device.alive) boot(device);
      await drain();
      if (!device.alive || !device.log) continue;
      device.folder!.state = 'ready';
      if (device.unsaved) answer(device);
      void device.sync!.run();
      await drain();
    }
  }

  /** The synchroniser finishes: the newest version of every file reaches every device. */
  function converge(): void {
    const newest = new Map<string, File>();
    const present = devices.filter(device => !device.gone);
    for (const { replica } of present) {
      for (const [path, file] of replica) {
        const other = newest.get(path);
        if (!other || file.mtime > other.mtime) newest.set(path, file);
      }
    }
    for (const { replica } of present) for (const [path, file] of newest) replica.set(path, file);
  }

  async function heal(rounds: number): Promise<void> {
    for (let round = 0; round < rounds; round++) {
      await passes();
      converge();
      now += 25 * 3_600_000;
    }
  }

  /** Every line a device holds is in its replica of the folder. */
  const published = ({ log, replica }: Device): boolean => {
    const there = new Set(logFiles(replica).flatMap(path => replica.get(path)!.text.split('\n')));
    return log!.stored().every(({ raw }) => there.has(raw));
  };

  async function writeEverything(): Promise<void> {
    for (const device of devices) {
      if (device.gone) continue;
      const before = logFiles(device.replica).map(path => [path, device.replica.get(path)!.text] as const);
      const share = random.pick([0.5, 1]);
      for (const [path] of before) if (random.chance(share)) device.replica.delete(path);
      const passedAt = device.sync!.state.passedAt;
      now += 1000;
      hostile.faults = 0.04;
      void device.sync!.writeEverything();
      await settle();
      while (queue.length) {
        const gone = before.filter(([path]) => !device.replica.has(path));
        if (gone.length && random.chance(0.3)) {
          // Cut after a whole line, as an earlier version of the file would end.
          const [path, text] = random.pick(gone);
          const lines = text.split('\n').slice(0, -1);
          const older = lines.slice(0, random.below(lines.length + 1)).map(line => `${line}\n`).join('');
          device.replica.set(path, { text: older, mtime: tick() });
        } else {
          await step(random.below(queue.length));
        }
      }
      hostile.faults = 0;
      const after = device.sync!.state;
      check(after.error !== null || after.passedAt === passedAt || published(device), `${device.name} says everything was written, and it was not`);
      void device.sync!.run();
      await drain();
    }
  }

  // ---- The run ------------------------------------------------------------------------------------------------------

  const count = 2 + random.below(3);
  /** Some devices are copies of another installation, made at the start or on the way. */
  const copies = random.chance(0.4) ? 1 + random.below(count > 2 && random.chance(0.3) ? 2 : 1) : 0;
  for (let i = 0; i < count - copies; i++) {
    add();
    await drain();
  }
  const copyAt = Array.from({ length: copies }, () => (random.chance(0.3) ? 0 : random.below(250))).sort((a, b) => a - b);
  for (let turn = 0; turn < 400; turn++) {
    while (copyAt.length && copyAt[0] <= turn) {
      copyAt.shift();
      clones++;
      add(random.pick(devices));
    }
    await act();
  }

  // One device publishes a last time, its files arrive everywhere and it is never seen again. Where another file has the
  // name, Syncthing keeps one of the two as a conflict copy. The others may be in a pass, die and fail meanwhile.
  const departed = random.chance(0.5);
  const required = new Set<string>();
  hostile.faults = hostile.kills = 0;
  await drain();
  if (departed) {
    for (const device of devices) if (!device.alive) boot(device);
    await drain();
    const leaver = random.pick(devices);
    // A day on, so that its last passes read everything, also where the folder gives no file times.
    now += 25 * 3_600_000;
    for (let n = 1 + random.below(3); n > 0; n--) { answer(leaver); await drain(); }
    leaver.folder!.state = 'ready';
    for (let n = 0; n < 2; n++) { void leaver.sync!.run(); await drain(); }
    leaver.gone = true;
    leaver.life++;
    queue = queue.filter(pending => pending.device !== leaver);
    for (const id of leaver.confirmed) required.add(id);
    hostile.faults = 0.08;
    hostile.kills = 0.04;
    for (const device of devices) {
      if (device.gone || !device.alive || !device.log) continue;
      device.folder!.state = 'ready';
      void device.sync!.run();
    }
    // The files arrive at some point in those passes.
    await settle();
    for (let n = random.below(30); n > 0 && queue.length; n--) await step(random.below(queue.length));
    for (const { replica, gone } of devices) {
      if (gone) continue;
      for (const path of logFiles(leaver.replica)) {
        const file = leaver.replica.get(path)!;
        const there = replica.get(path);
        if (!there || there.text === file.text) replica.set(path, file);
        else if (random.chance(0.5)) replica.set(conflictName(path), file);
        else {
          replica.set(conflictName(path), there);
          replica.set(path, file);
        }
      }
    }
    await drain();
    for (let n = 0; n < 4; n++) {
      for (const device of devices) {
        if (device.gone) continue;
        if (!device.alive) boot(device);
        await drain();
        if (!device.alive || !device.log) continue;
        device.folder!.state = 'ready';
        if (random.chance(0.5)) answer(device);
        void device.sync!.run();
        await drain();
      }
    }
    hostile.faults = hostile.kills = 0;
  }
  await heal(4);
  if (departed) {
    // Its directory is deleted as well: what it wrote has to come back under the others.
    const survivors = devices.filter(device => !device.gone);
    const leaver = devices.find(device => device.gone)!;
    const own = (JSON.parse(leaver.disk.get('trainer/device.json')!.text) as { dev: string }).dev;
    if (!survivors.some(device => device.log!.dev === own)) {
      for (const { replica } of survivors) for (const path of logFiles(replica)) if (path.startsWith(`v1/${own}/`)) replica.delete(path);
    }
  }
  await heal(3);
  await passes();

  // In some runs files then vanish from the folders, and each learner presses "Write everything I have". Older versions
  // turn up again in the middle of that, and calls fail. One ordinary pass follows, and no day goes by.
  const asked = random.chance(0.5);
  if (asked) await writeEverything();

  // ---- What must hold -----------------------------------------------------------------------------------------------

  const survivors = devices.filter(device => !device.gone);
  for (const device of survivors) for (const id of device.confirmed) required.add(id);
  const raws = (lines: readonly Line[]): string => lines.map(line => line.raw).join('\n');
  const learner = (log: EventLog): string => {
    const state = foldLearner(log.lines(), INDEX);
    const sorted = <V>(map: Map<string, V>) => [...map].sort(([a], [b]) => (a < b ? -1 : 1));
    return JSON.stringify([
      sorted(state.skills), sorted(state.seen), [...state.flagged].sort(), state.recent, state.prefs, sorted(state.openSets)
    ]);
  };
  check(refused.length === 0, `wrote outside its own directory: ${refused[0]}`);
  const first = survivors[0].log!;
  for (const device of survivors) {
    const { name, log, sync } = device;
    check(sync!.state.error === null && sync!.state.folder === 'ready', `${name} ends in ${sync!.state.folder} ${sync!.state.error}`);
    const lines = log!.lines();
    const ids = new Set(lines.map(line => line.id));
    for (const id of required) check(ids.has(id), `${name} lost record ${id}`);
    const sets = lines.filter(line => line.type === 'answer').map(line => (JSON.parse(line.raw) as { set: string }).set);
    check(new Set(sets).size === sets.length, `${name} counts an answer twice`);
    check(raws(lines) === raws(first.lines()), `${name} and ${survivors[0].name} hold different records`);
    check(learner(log!) === learner(first), `${name} and ${survivors[0].name} show different learners`);
    check(published(device), `${name} holds a record that is nowhere in its folder`);
  }
  check(new Set(survivors.map(device => device.log!.dev)).size === survivors.length, 'two installations end with one id');
  check(clones > 0 || rotations === 0, 'a device changed its id although none was copied');
  const carried = survivors.some(({ replica }) => logFiles(replica).some(path => path.includes('/carry-')));
  return { records: first.lines().length, rotations, kills, clones, departed, carried, asked };
}

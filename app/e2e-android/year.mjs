// A year of a made-up learner, as the app itself would have written it: its own log and its own set controller, over
// the real bank, with a clock that is moved. Two devices take turns, a phone and a laptop, and hold each other's
// records, as after syncing. The same seed gives the same year, counted back from `now`.
//
// Usage: node e2e-android/year.mjs BANK OUT [DAYS]
// BANK is a compiled Trainer bank (index.js and packs/). OUT gets the phone's private files, below trainer/.
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

import * as esbuild from 'esbuild';

const app = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const DAY = 86_400_000;

/** The app's own engine, as one module. */
const { outputFiles: [{ text: bundled }] } = await esbuild.build({
  stdin: { contents: `export { foldLearner, dueReason } from './src/trainer/model.ts'; export { mergeLines, openEventLog, parseSegment } from './src/trainer/log.ts';
    export { fakePrivateStore } from './src/trainer/fakes.ts'; export { createSetController } from './src/trainer/set.ts';
    export { prng } from './src/trainer/simulate/learner.ts'; export { optionOrder } from './src/screens/trainer/set/question.ts';`, resolveDir: app, loader: 'ts' },
  bundle: true, format: 'esm', write: false, loader: { '.css': 'empty', '.svg': 'empty' }, logLevel: 'error',
});
export const engine = await import(`data:text/javascript;base64,${Buffer.from(bundled).toString('base64')}`);
/** The answers of a question in the order in which a set shows them. */
export const { optionOrder } = engine;

/** A compiled bank as the apps ship it: its index, and the questions of its packs as they are asked for. */
export function openBank(dir) {
  const registered = file => {
    const into = {};
    // A file calls a function with the object that it registers itself on.
    new Function('globalThis', 'window', 'self', readFileSync(join(dir, file), 'utf8'))(into, into, into);
    return Object.values(into.APCY_DATA ?? into)[0];
  };
  const index = registered('index.js'), packs = new Map();
  /** The question of that id, or undefined where the bank has none. */
  function item(id) {
    const [skill] = index.skills.map(one => one.id).filter(one => id.startsWith(`${one}-`)).sort((a, b) => b.length - a.length);
    const pack = index.packs.find(({ skills }) => skills.includes(skill));
    if (!pack) return undefined;
    if (!packs.has(pack.id)) packs.set(pack.id, new Map(registered(pack.file).items.map(one => [one.id, one])));
    return packs.get(pack.id).get(id);
  }
  return { index, item };
}

/** What a learner enters to be right or wrong at a question. */
export function entryFor({ answer }, right) {
  if (answer.kind === 'choice') return answer.options.find(({ correct }) => correct === right).id;
  if (right) return answer.accept[0];
  return answer.kind === 'short' ? 'zzz' : '-987';
}

/**
 * `days` days that end the evening before `now`. Gives the phone's id, its private files by path, and all lines.
 * Some days are left out, each program has its exam, and there are stars, sheets, flags and sets left in the middle.
 */
export async function yearRecord(bank, { now = Date.now(), days = 365, seed = 713, tz = 'Asia/Seoul' } = {}) {
  const { createSetController, fakePrivateStore, foldLearner, openEventLog, prng } = engine;
  const { index } = bank, random = prng(seed), ids = prng(seed * 65_537 + 1);
  let t = now - days * DAY;
  const clock = () => t, hex = bytes => Array.from({ length: bytes }, () => Math.floor(ids() * 256).toString(16).padStart(2, '0')).join('');
  async function device(name, platform) {
    const store = fakePrivateStore(clock);
    const log = await openEventLog(store, clock, hex, async () => ({ name, platform, app: '0.1.0', tz }));
    return { store, log, set: createSetController({ log, store, index, fold: foldLearner, clock, random: hex }) };
  }
  const phone = await device('Synthetic phone', 'android'), laptop = await device('Synthetic laptop', 'linux');
  const exam = after => new Date(now + after * DAY).toISOString().slice(0, 10);
  await phone.log.append({ type: 'prefs', minutes: 10, programs: { cy: { on: true, exam: exam(130) }, bc: { on: true, exam: exam(125) }, 'sat-rw': { on: true, exam: exam(75) }, 'sat-math': { on: true, exam: exam(75) } } });
  const ability = new Map(index.skills.map(({ id }) => [id, 0.35 + 0.35 * random()]));
  const begin = t;
  for (let day = 0; day < days; day += 1) {
    if (random() < 0.12) continue;
    const { log, set } = random() < 0.6 ? phone : laptop;
    // At eight in the evening, where the phone is.
    t = Math.max(t + 1, Math.floor((begin + day * DAY) / DAY) * DAY + 11 * 3_600_000 + Math.floor(random() * 3_600_000));
    if (t > now - 12 * 3_600_000) break;
    const mode = random();
    const skill = index.skills[Math.floor(random() * index.skills.length)].id;
    const choice = mode < 0.08 ? { mode: 'skill', minutes: 5, program: null, skills: [skill] } : { mode: 'quick', minutes: mode < 0.3 ? 20 : 10, program: null, skills: [] };
    if (mode > 0.9) await log.append({ type: 'sheet', skill, rev: 1, ms: 60_000 + Math.floor(random() * 120_000) });
    if (mode > 0.93) await log.append({ type: 'prefs', stars: { [skill]: true } });
    if (!await set.start(choice)) continue;
    const leave = random() < 0.1 ? 3 + Math.floor(random() * 5) : Infinity;
    let count = 0;
    for (let view = set.view(); view.phase === 'question'; view = set.view()) {
      if (count >= leave) { await set.end(); break; }
      const { pick } = view, question = bank.item(pick.item), able = ability.get(pick.skill);
      t += Math.round(20_000 + random() * 70_000);
      if (random() < 0.08) await set.dontKnow(question.answer.kind);
      else {
        const ok = random() < Math.min(0.97, able + { easy: 0.15, medium: 0, hard: -0.15 }[question.difficulty]);
        await set.check({ kind: question.answer.kind, given: entryFor(question, ok), ok });
      }
      ability.set(pick.skill, able + 0.01 * (1 - able));
      if (random() < 0.003) await log.append({ type: 'flag', item: pick.item, rev: pick.rev, reason: random() < 0.5 ? 'unclear' : 'hide', on: true });
      t += Math.round(4000 + random() * 15_000);
      count += 1;
      await set.next();
    }
    // The two agree every evening.
    await phone.log.importLines(laptop.log.stored());
    await laptop.log.importLines(phone.log.stored());
  }
  const files = new Map([...phone.store.files].filter(([path, text]) => text && path !== 'trainer/draft.json'));
  return { dev: phone.log.dev, files, lines: phone.log.stored() };
}

if (process.argv[1] && import.meta.url === pathToFileURL(resolve(process.argv[1])).href) {
  const [dir, out, days] = process.argv.slice(2);
  if (!out) throw new Error('usage: node e2e-android/year.mjs BANK OUT [DAYS]');
  const { files, lines } = await yearRecord(openBank(dir), days ? { days: Number(days) } : {});
  for (const [path, text] of files) {
    mkdirSync(dirname(join(out, path)), { recursive: true });
    writeFileSync(join(out, path), text);
  }
  const of = type => lines.filter(line => line.type === type).length;
  console.log(`year: ${lines.length} lines, ${of('answer')} answers, ${of('set_start')} sets, ${files.size} files, ${[...files.values()].reduce((sum, text) => sum + text.length, 0)} bytes`);
}

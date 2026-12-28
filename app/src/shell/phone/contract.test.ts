// Holds `contract.ts` and the part builders to the fixtures that `ContractTest.kt` reads too (#706). The snapshot is
// what the builders make of a made-up learner: a field that changes here changes the fixture, and the Kotlin test then
// says whether the phone still reads it. `UPDATE_FIXTURES=1` writes it anew.
import { readFileSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { runInNewContext } from 'node:vm';
import { afterAll, beforeAll, expect, it } from 'vitest';
import { DEVICE, NOW, PHONE } from '../../testing/trainer-learners';
import { lineWriter, syntheticLog } from '../../testing/trainer-log';
import { foldLearner } from '../../trainer/model';
import type { SetView } from '../../trainer/set';
import type { AnswerEvent, TrainerIndex } from '../../trainer/types';
import { CONTRACT_VERSION, FLAG_REASONS, LENGTHS, PAGES, PARTS, readIntent, type Intent, type Signal, type Snapshot } from './contract';
import { minutesOf } from './host';
import { levelPart, onboardingPart } from './first-run';
import { practicePart, questionPart, skillPart, skillsPart, type Learner } from './parts';
import { progressPart, recentHistory, type Found } from './progress';
import { settingsBase, syncPart } from './settings';
import { SYNC_READY } from '../../testing/phone-settings';
import { summaryPart } from './summary';

const fixture = (name: string) => resolve(import.meta.dirname, 'fixtures', name);
const read = (name: string): unknown => JSON.parse(readFileSync(fixture(name), 'utf8'));

const registry: Record<string, unknown> = {};
runInNewContext(readFileSync(resolve(import.meta.dirname, '../../../e2e/fixtures/trainer/compiled/index.js'), 'utf8'), { self: { APCY_DATA: registry } });
const index = registry['trainer/index'] as TrainerIndex;

// The days of the parts are the learner's own: the fixture is of one in UTC.
const zone = process.env.TZ;
beforeAll(() => { process.env.TZ = 'UTC'; });
afterAll(() => { if (zone === undefined) delete process.env.TZ; else process.env.TZ = zone; });

/** Nobody's progress: answers from a seed, over two months. */
function learner(): Learner {
  // Slow enough that some skills take longer than the exam gives.
  const lines = syntheticLog(index, { answers: 400, days: 60, seed: 706 })
    .map(line => line.type === 'answer' ? { ...line, raw: line.raw.replace(/"ms":(\d+)/, (_, ms: string) => `"ms":${2 * Number(ms)}`) } : line);
  return { index, state: foldLearner(lines, index), lines, now: NOW };
}

/** The same learner after a set that found the level. */
function placed(): Learner {
  const known = learner(), set = 'f'.repeat(32), write = lineWriter(1_000_000);
  const units = [...new Map(index.skills.filter(({ id }) => index.pools[id]?.length).map(skill => [skill.group, skill])).values()];
  const lines = [...known.lines, write(DEVICE, { type: 'set_start', t: NOW, set, mode: 'placement', minutes: 5, program: null, skills: [] }),
    ...units.map(({ id }, k) => write(DEVICE, { type: 'answer', t: NOW + k, set, n: k + 1, item: index.pools[id][0].id, rev: 1, skill: id, d: 'm', kind: 'choice', given: 'a', ok: k % 3 !== 1, ms: 1000, why: 'placement' }))];
  return { ...known, lines };
}

/** The end of a made-up set of three answers on one skill, the last of them in the learner's lines. */
function ended({ lines }: Learner, skill: string): Extract<SetView, { phase: 'ended' }> {
  const last = lines.filter(({ type, raw }) => type === 'answer' && raw.includes(`"${skill}"`)).map(({ raw }) => JSON.parse(raw) as AnswerEvent).pop()!;
  const answers = [true, false, true].map((ok, k) => ({ item: `${last.item}-${k}`, skill, d: last.d, ok, why: last.why }));
  return { phase: 'ended', plan: { set: last.set, mode: 'quick', minutes: 5, program: null, skills: [] }, reason: 'time', answers, ms: 300_000, saved: 'saved' };
}

/** Mistakes in the words of the bank's own sheets. The learner's answers are to invented questions, which have none. */
const mistakes: Found = {
  failed: false,
  traps: [
    { skill: 'bc-u3-chain', trap: 'outer-only', words: String.raw`Leave out \(\frac{du}{dx}\) after the outer derivative.`, fell: 4, chances: 9, last: NOW },
    { skill: 'sat-rw-c-01', trap: 'comma-splice', words: 'Join two sentences with a comma alone.', fell: 2, chances: 7, last: NOW },
  ],
};

function snapshot(): Snapshot {
  const known = learner(), { state } = known;
  // The weakest skill that this bank has a question for.
  const met = [...state.skills.values()].filter(({ skill, n }) => n > 0 && index.pools[skill]?.length).sort((a, b) => a.strength - b.strength)[0].skill;
  const [item] = index.pools[met];
  return {
    v: CONTRACT_VERSION,
    parts: {
      practice: practicePart(known, { next: met, open: false, length: 0, choice: { program: 'sat-rw', skills: [] } }),
      question: questionPart(known, { pick: { item: item.id, rev: 1, skill: met, why: 'weak' }, canPass: true, canFlag: true, unsaved: false, count: { n: 3, of: 12 }, strikeout: false }),
      summary: summaryPart(known, foldLearner, ended(known, met)),
      skills: skillsPart(known, { program: null, skills: [met] }),
      skill: skillPart(known, met),
      progress: progressPart(known, recentHistory(known), program => program === null ? mistakes : program === 'bc' ? null : { traps: [], failed: false }),
      settings: settingsBase(known, PHONE, syncPart(SYNC_READY, 'android', PHONE, known.lines, known.now), [], '0.1.0'),
      onboarding: { ...onboardingPart(known, null), join: { state: 'off', devices: [{ name: 'desk', answers: 512 }], title: null, words: null } },
      level: levelPart(placed(), DEVICE),
      document: { serial: 4, skill: null, title: null },
    },
  };
}

it('sends the snapshot of the fixture, every part of it', () => {
  // As it goes over the wire: what JSON leaves out is not there.
  const sent = JSON.parse(JSON.stringify(snapshot())) as Snapshot;
  if (process.env.UPDATE_FIXTURES) writeFileSync(fixture('snapshot.json'), `${JSON.stringify(sent, null, 1)}\n`);
  expect(Object.keys(sent.parts).sort()).toEqual([...PARTS].sort());
  expect(sent).toEqual(read('snapshot.json'));
});

it('fills the parts with what a page shows', () => {
  const { practice, skills, progress, settings, skill, summary } = snapshot().parts;
  expect(practice!.choice).toEqual({ program: { id: 'sat-rw', title: 'Reading and Writing' }, skills: 0 });
  expect(practice!.programs.map(({ title }) => title), 'the programs in the order of the phone').toEqual(['Reading and Writing', 'Math', 'Calculus BC', 'Cybersecurity']);
  // Under a shortcut of the launcher there is room for about ten letters: a longer name is cut.
  expect(practice!.programs.map(({ short }) => short)).toEqual(['Reading', 'Math', 'Calculus', 'Cyber']);
  for (const { short } of practice!.programs) expect(short.length).toBeLessThanOrEqual(10);
  expect(skills!.units.map(({ program }) => program).filter((program, k, all) => program !== all[k - 1])).toEqual(['sat-rw', 'sat-math', 'bc', 'cy']);
  expect(summary).toMatchObject({ answers: 3, right: 2, skills: [{ id: skill!.id, band: skill!.band, answers: 3, right: 2 }] });
  expect(practice!.week).toHaveLength(7);
  expect(practice!.week[practice!.weekday]).toBe(practice!.today.answers > 0);
  expect(practice!.programs.map(({ id }) => id)).toEqual(settings!.programs.filter(({ on }) => on).map(({ id }) => id));
  expect(skills!.units.flatMap(unit => unit.skills).map(({ id }) => id).sort()).toEqual(index.skills.map(({ id }) => id).sort());
  expect(skills!.chosen).toEqual([skill!.id]);
  expect(progress!.views.map(view => view.program)).toEqual([null, ...progress!.programs.map(({ id }) => id)]);
  for (const view of progress!.views) expect(view.weeks).toHaveLength(8);
  expect(skill!.last.length).toBeLessThanOrEqual(10);
  expect(skill!.right).toBeLessThanOrEqual(skill!.answers);
});

it('keeps to a length the phone offers', () => {
  const { state } = learner();
  for (const minutes of [5, 10, 20]) expect(minutesOf({ ...state, prefs: { ...state.prefs, minutes } })).toBe(minutes);
  // Two minutes is a length of the desktop alone.
  expect(minutesOf({ ...state, prefs: { ...state.prefs, minutes: 2 } })).toBe(5);
  expect(LENGTHS).toContain(0);
});

it('reads every intent as the phone writes it', () => {
  const written = read('intents.json') as Intent[];
  expect(new Set(written.map(({ type }) => type))).toEqual(new Set(['at', 'look', 'restored', 'length', 'start', 'start-in', 'retry', 'practise', 'drill', 'focus', 'clock', 'pass', 'flag', 'program', 'exam', 'placement', 'begin', 'strikeout', 'back']));
  for (const intent of written) expect(readIntent(JSON.stringify(intent))).toEqual(intent);
});

it.each([
  'not json', '7', 'null', '{}', '{"type":"go"}',
  '{"type":"at","page":"home","skill":null,"serial":1}', '{"type":"at","page":"skill","skill":7,"serial":1}', '{"type":"at","page":"skill","skill":"a","serial":1.5}',
  '{"type":"look","dark":true,"colors":{"primary":"red"},"insets":{"top":0,"right":0,"bottom":0,"left":0}}',
  '{"type":"look","dark":true,"colors":{},"insets":{"top":0,"right":0,"bottom":-1,"left":0}}',
  '{"type":"length","length":2}', '{"type":"start-in","program":null}', '{"type":"practise","program":"art","skills":[]}', '{"type":"practise","program":null,"skills":[1]}',
  '{"type":"at","page":"sheet","skill":"a","serial":1,"trap":7}', '{"type":"practise","program":null,"skills":[],"now":1}',
  '{"type":"drill"}', '{"type":"focus","skill":"a","minutes":0}', '{"type":"focus","skill":"a"}', '{"type":"clock","shown":"no"}',
  '{"type":"flag","reason":"boring","on":true}', '{"type":"program","program":"cy","on":"yes"}', '{"type":"exam","program":"cy","date":"13 March"}',
  '{"type":"placement","program":"art"}', '{"type":"back","move":"jump","by":0}', '{"type":"back","move":"pull","by":2}', '{"type":"back","move":"pull"}',
  '{"type":"begin","programs":["cy"],"exams":[{"program":"cy","date":"soon"}],"placement":true}',
])('acts on nothing it does not know: %s', message => {
  expect(readIntent(message)).toBeNull();
});

it('names in the fixtures every signal the engine sends', () => {
  const sent = read('signals.json') as Signal[];
  expect(new Set(sent.map(({ type }) => type))).toEqual(new Set(['haptic', 'drawn', 'leave', 'begun', 'placed', 'ended', 'fault', 'open']));
  expect(sent.flatMap(signal => signal.type === 'haptic' ? [signal.kind] : [])).toEqual(['choose', 'right', 'wrong', 'key']);
  expect(sent.flatMap(signal => signal.type === 'fault' ? [signal.kind] : [])).toEqual(['open', 'start', 'save']);
});

it('names its pages and reasons once', () => {
  expect(new Set(PAGES).size).toBe(PAGES.length);
  expect(FLAG_REASONS).toEqual(['wrong', 'unclear', 'hide']);
});

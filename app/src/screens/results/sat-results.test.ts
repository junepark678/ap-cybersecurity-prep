import { describe, expect, it } from 'vitest';
import { EXAM_PROFILES } from '../../content/generated/profiles';
import { numericGraderOf, type PlanOptions } from '../../engine/plan-session';
import { minute } from '../../engine/time';
import { finishPart, planFixture, readRepoJson } from '../../testing/plan-fixture';
import { t, text } from '../../text/catalogue';
import { planBreakdown, type BreakdownTable, type ScoreBreakdown } from './breakdown';
import { planResultsModel, type PlanResultsData } from './plan-results';

/**
 * #373: the results of each routing path of fx-sat-routing match the hand-counted fixture
 * (app/e2e/fixtures/sat-routing-results.json), whose figures were counted from the item map and the keys, not by the
 * app. A real plan session sits each path from its answer scripts; the results model and the raw-tallies provider then
 * report the routes, every module's counts, the domain and skill table with its Unclassified buckets, the subjects
 * and the total, counting only the modules on the path.
 */

const FORM = 'fx-sat-routing';
type Tally = [number, number];
interface Expected {
  scripts: Record<string, string>;
  routes: Record<string, { branch: 'lower' | 'upper'; correct: number; scorable: number }>;
  modules: Record<string, { correct: number; incorrect: number; omitted: number; scored: number; unscored: number }>;
  subjects: Record<string, Tally>;
  domains: Record<string, Tally>;
  skills: Record<string, Tally>;
  unclassified: Tally | null;
  total: Tally;
  incorrect: number;
  omitted: number;
}
const fixture = readRepoJson('app/e2e/fixtures/sat-routing-results.json') as { paths: Record<string, Expected> };
const item = (mid: string, number: number) => `${FORM}-${mid}-q${String(number).padStart(2, '0')}`;
const MODULES = ['r1', 'r2-lower', 'r2-upper', 'm1', 'm2-lower', 'm2-upper'];

/**
 * Sit one path from its scripts on the standard clock: the first module of each section is finished early (20 and 30
 * minutes in), and the second runs out of time, so both ways a module ends are recorded.
 */
async function sit(scripts: Record<string, string>, options: Partial<PlanOptions> = {}, allowed = { reading: 32, maths: 35 }) {
  const { start, exam, setTime } = planFixture(FORM, options);
  exam.manifest = { ...exam.manifest, profile: EXAM_PROFILES['sat/1'] } as typeof exam.manifest;
  const session = start();
  expect(await session.ready).toBe(true);
  const dispatch = async (command: Parameters<typeof session.dispatch>[0]) => expect(await session.dispatch(command)).toBe(true);
  let now = 0;
  const sitModule = async (mid: string, minutes: number, expire: boolean) => {
    expect(session.getState().active).toBe(mid);
    const begun = now;
    await dispatch({ type: 'begin' });
    const tokens = scripts[mid].split(' ');
    for (const [index, token] of tokens.entries()) {
      const id = item(mid, index + 1);
      if (index) await dispatch({ type: 'go', id });
      if (token !== '.') await dispatch({ type: 'respond', id, value: token });
    }
    now = begun + minutes * minute;
    setTime(now);
    // An untimed module has no clock to run out: it is finished instead.
    if (expire && options.timing !== 'untimed') await dispatch({ type: 'tick' });
    else await finishPart(session);
  };
  const [reading, maths] = [Object.keys(scripts)[1], Object.keys(scripts)[3]];
  await sitModule('r1', 20, false);
  await sitModule(reading, allowed.reading, true);
  await dispatch({ type: 'skipBreak' });
  await sitModule('m1', 30, false);
  await sitModule(maths, allowed.maths, true);
  expect(session.getState().phase.kind).toBe('finished');
  const state = session.getState();
  const data: PlanResultsData = {
    manifest: session.manifest, answers: new Map((await session.results())!), questions: new Map((await session.reviewQuestions())!),
    visited: state.visited, routes: state.routes, items: state.items, decisions: state.decisions,
    numericGrader: numericGraderOf(state), options: session.options, times: state.times
  };
  const model = planResultsModel(data);
  return { state, data, model, breakdown: planBreakdown(model.input) };
}

const table = (breakdown: ScoreBreakdown, id: string) => breakdown.tables.find(entry => entry.id === id)!;
const tallyOf = (row: { correct: number; total: number }): Tally => [row.correct, row.total];
const figures = (breakdown: ScoreBreakdown) => Object.fromEntries(breakdown.cards.flatMap(card =>
  [card.figure, ...card.facts, ...card.notes].flatMap(entry => entry.name === null ? [] : [[entry.name, entry.text] as const])));

describe.each(Object.entries(fixture.paths))('the %s path', (_name, expected) => {
  it('matches the hand-counted fixture', async () => {
    const { state, model, breakdown } = await sit(expected.scripts);
    const path = Object.keys(expected.scripts);

    // The routes the session decided, with the counts each was decided on.
    expect(Object.fromEntries(Object.entries(state.routes).map(([source, decision]) =>
      [source, { branch: decision.branch, ...decision.counts }]))).toEqual(expected.routes);
    expect(state.visited).toEqual(path);

    // Unseen modules are left out: every result belongs to a module on the path, and every item on the path has one.
    const results = [...model.input.results.values()];
    const moduleOf = (id: string) => MODULES.find(mid => id.startsWith(`${FORM}-${mid}-q`))!;
    expect(new Set(results.map(result => moduleOf(result.item.id)))).toEqual(new Set(path));
    expect(results).toHaveLength(27 + 27 + 22 + 22);

    // Every module's counts, from the model and on its card.
    const cards = figures(breakdown);
    for (const [index, mid] of path.entries()) {
      const own = results.filter(result => moduleOf(result.item.id) === mid);
      const scored = own.filter(result => !result.item.pretest);
      const counts = {
        correct: scored.filter(result => result.outcome === 'correct').length,
        incorrect: scored.filter(result => result.outcome === 'incorrect').length,
        omitted: scored.filter(result => result.outcome === 'blank').length,
        scored: scored.length, unscored: own.length - scored.length,
      };
      expect(counts, mid).toEqual(expected.modules[mid]);
      const id = `section-${index + 1}`;
      expect(cards[`${id}-correct`]).toBe(t('summaryCorrect', { correct: counts.correct, total: counts.scored }));
      expect(cards[`${id}-blank`]).toBe(t('summaryBlank', { count: counts.omitted }));
      expect(cards[`${id}-unscored`]).toBe(t('summaryUnscored', { count: counts.unscored }));
    }
    // Each route's note says how it was decided, on its source's card, and which module it chose, on that module's card.
    for (const [source, route] of Object.entries(expected.routes)) {
      const at = path.indexOf(source) + 1;
      expect(cards[`section-${at}-route`]).toBe(t(route.branch === 'upper' ? 'summaryRouteUpper' : 'summaryRouteLower',
        { correct: route.correct, total: route.scorable, threshold: source === 'r1' ? 15 : 12, section: at + 1 }));
      expect(cards[`section-${at + 1}-routed`]).toBe(t(route.branch === 'upper' ? 'summaryRoutedUpper' : 'summaryRoutedLower', { section: at }));
    }

    // Domains and skills, with Unclassified rows where an item names no domain or no skill.
    const domains = table(breakdown, 'domains');
    const rows = domains.rows.filter(row => row.id !== '');
    expect(Object.fromEntries(rows.map(row => [row.id, tallyOf(row)]))).toEqual(expected.domains);
    expect(Object.fromEntries(rows.flatMap(row => row.children.map(child => [child.id, tallyOf(child)])))).toEqual(expected.skills);
    const unclassified = domains.rows.find(row => row.id === '');
    expect(unclassified ? tallyOf(unclassified) : null).toEqual(expected.unclassified);
    if (unclassified) expect(unclassified.label).toBe(text.summaryNoDomain);
    expect(rows.map(row => row.id)).toEqual(Object.keys(expected.domains));
    expect(rows.find(row => row.id === 'RW-I')?.label).toBe('Information and Ideas');
    expect(rows.find(row => row.id === 'M-AM')?.label).toBe('Advanced Math');

    // Subjects, sections and the total all add up to the same keyed count.
    const subjects = table(breakdown, 'subjects');
    expect(Object.fromEntries(subjects.rows.map(row => [row.id, tallyOf(row)]))).toEqual(expected.subjects);
    for (const id of ['sections', 'domains', 'subjects']) expect(tallyOf(table(breakdown, id).total), id).toEqual(expected.total);
    const sum = (entries: BreakdownTable['rows']) => entries.reduce((total, row) => total + row.correct, 0);
    expect(sum(domains.rows)).toBe(expected.total[0]);
    const scored = results.filter(result => !result.item.pretest);
    expect(scored.filter(result => result.outcome === 'incorrect')).toHaveLength(expected.incorrect);
    expect(scored.filter(result => result.outcome === 'blank')).toHaveLength(expected.omitted);

    // Raw counts only: the notes say a scaled score cannot be worked out, and name the path and pretest rules.
    expect(breakdown.notes).toEqual([text.summaryRawCounts, text.summaryPathOnly, text.summaryPretestUnscored]);

    // Time used: the first module of each section finished early, the second ran out of time.
    expect(breakdown.times.map(time => [time.id, time.text, time.how])).toEqual([
      ['1', t('summaryTimeUsed', { used: '20:00', allowed: '32:00' }), text.summaryEndedEarly],
      ['2', t('summaryTimeUsed', { used: '32:00', allowed: '32:00' }), text.summaryTimeUp],
      ['3', t('summaryTimeUsed', { used: '30:00', allowed: '35:00' }), text.summaryEndedEarly],
      ['4', t('summaryTimeUsed', { used: '35:00', allowed: '35:00' }), text.summaryTimeUp],
    ]);
    expect(state.times).toEqual({
      r1: { used: 20 * minute, endedBy: 'student' }, [path[1]]: { used: 32 * minute, endedBy: 'timeUp' },
      m1: { used: 30 * minute, endedBy: 'student' }, [path[3]]: { used: 35 * minute, endedBy: 'timeUp' },
    });

    // The question review lists every question of the path in order, with its outcome and worked explanation.
    expect(model.review.map(part => part.module)).toEqual(path);
    const reviewed = model.review.flatMap(part => part.items);
    expect(reviewed).toHaveLength(results.length);
    expect(reviewed.filter(entry => entry.outcome === null)).toHaveLength(8);
    expect(reviewed.every(entry => entry.outcome === null ? entry.key === null : entry.worked !== null)).toBe(true);
  });
});

describe('time used', () => {
  const scripts = fixture.paths['lower-lower'].scripts;

  it('reads as untimed for an untimed sitting, which records no times', async () => {
    const { state, breakdown } = await sit(scripts, { timing: 'untimed' });
    expect(state.times).toEqual({});
    expect(breakdown.times.map(time => time.text)).toEqual(Array(4).fill(text.summaryTimeUntimed));
  });

  it('measures against the extended allowance under extended timing', async () => {
    // Extended time is one and a half times each module's minutes, rounded up: 48 and 53.
    const { state, breakdown } = await sit(scripts, { timing: 'extended' }, { reading: 48, maths: 53 });
    expect(breakdown.times.map(time => time.text)).toEqual([
      t('summaryTimeUsed', { used: '20:00', allowed: '48:00' }), t('summaryTimeUsed', { used: '48:00', allowed: '48:00' }),
      t('summaryTimeUsed', { used: '30:00', allowed: '53:00' }), t('summaryTimeUsed', { used: '53:00', allowed: '53:00' }),
    ]);
    expect(state.times?.r1).toEqual({ used: 20 * minute, endedBy: 'student' });
  });

  it('says it was not recorded for an attempt saved before times were kept', async () => {
    const { data } = await sit(scripts);
    // The same sitting read as an attempt with no `times`: every timed part's use is unknown, not zero.
    const before = planBreakdown(planResultsModel({ ...data, times: undefined }).input);
    expect(before.times.map(time => time.text)).toEqual(Array(4).fill(text.summaryTimeNotRecorded));
    // Without the attempt's options nothing about time is shown.
    expect(planBreakdown(planResultsModel({ ...data, options: undefined }).input).times).toEqual([]);
  });
});

// @vitest-environment jsdom
import { h, render } from 'preact';
import { act } from 'preact/test-utils';
import { afterEach, describe, expect, it } from 'vitest';
import { EXAM_PROFILES } from '../../content/generated/profiles';
import { readRepoJson } from '../../content/test-support';
import type { OpenVersionedExam } from '../../engine/plan';
import { createPlanSession, numericGraderOf, type PlanOptions } from '../../engine/plan-session';
import { fitsPlanSnapshot, inspectPlanSnapshot, planIdentity, validPlanSnapshot } from '../../engine/plan-snapshot';
import { createPlanAttempts, parsePlanFile, serializePlanAttempt } from '../../storage/plan-attempts';
import { local } from '../../testing/local-storage';
import { t, text } from '../../text/catalogue';
import { planBreakdown, type ScoreBreakdown } from './breakdown';
import { PlanResults } from './PlanResults';
import { planResultsModel } from './plan-results';

// Six independently scored written questions and 42 keyed ones (#361), over the synthetic fx-bc-score form.
// Its 16 criteria are worth 19 points: a-q01 1+1+2, a-q02 1+1, b-q01 1+1+1, b-q02 2+1, b-q03 1+1+1+1, b-q04 1+2.
const FORM = 'fx-bc-score';
// The authored plan carries each item's prompt beside its summary, so its modules also serve as the question assets.
const plan = readRepoJson(`exams/fixtures/${FORM}/plan.json`) as OpenVersionedExam['manifest']['plan'] & { modules: { items: never[] }[] };
const keys = (module: string) => readRepoJson(`exams/fixtures/${FORM}/keys/${module}.json`) as Record<string, { key?: string }>;
const options: PlanOptions = { timing: 'standard', allowEarlyEnd: true, clockOnExit: 'runs' };
const snapshotValidation = { inspect: inspectPlanSnapshot, fits: fitsPlanSnapshot };
const clock = { now: () => 1000 };
const MCQ = ['mcq-a', 'mcq-b'];
const item = (suffix: string) => `${FORM}-${suffix}`;
const A = item('frq-a-q01'), B = item('frq-a-q02'), C = item('frq-b-q01'), D = item('frq-b-q02'), E = item('frq-b-q03'), F = item('frq-b-q04');
const WRITTEN = [A, B, C, D, E, F];
const POINTS: Record<string, Record<string, number>> = {
  [A]: { 'point-a': 1, 'point-b': 1, 'point-c': 2 }, [B]: { 'point-a': 1, 'point-b': 1 },
  [C]: { 'point-a': 1, 'point-b': 1, 'point-c': 1 }, [D]: { 'point-a': 2, 'point-b': 1 },
  [E]: { 'point-a': 1, 'point-b': 1, 'point-c': 1, 'point-d': 1 }, [F]: { 'point-a': 1, 'point-b': 2 },
};

/** The form as authored, or with its answers changed by `alter` (a module's id and its answers, which it may edit). */
function exam(alter?: (module: string, answers: Record<string, any>) => void): OpenVersionedExam {
  return {
    manifest: { plan, plan_hash: 'bc-score-hash', profile: EXAM_PROFILES['calculus-bc/1'] } as unknown as OpenVersionedExam['manifest'],
    questions: async module => ({ items: plan.modules.find(entry => entry.id === module)!.items }) as never,
    answers: async module => {
      const items = readRepoJson(`exams/fixtures/${FORM}/keys/${module}.json`);
      alter?.(module, items);
      return { items } as never;
    },
    routeKeys: async () => { throw new Error('This form has no route'); },
  };
}

type Store = ReturnType<typeof createPlanAttempts>;
const header = (open: OpenVersionedExam, id: string) => ({ id, examId: planIdentity(open), examHash: open.manifest.plan_hash, options });
const start = (open: OpenVersionedExam, store: Store, id = 'first') =>
  createPlanSession({ exam: open, id, options, clock, persistence: store.start(open, header(open, id)) });
async function restore(open: OpenVersionedExam, store: Store, id = 'first') {
  const persistence = await store.open(open, id);
  return createPlanSession({ exam: open, id, options: persistence.options, clock, persistence });
}

/** Sit all four parts. `answer` gives a letter for a keyed item (its key, or something else); null leaves it blank. */
async function sit(session: ReturnType<typeof start>, answer: (id: string, key: string) => string | null) {
  expect(await session.ready).toBe(true);
  for (const module of plan.modules) {
    expect(await session.dispatch({ type: 'begin' })).toBe(true);
    for (const { id, kind } of module.items) {
      if (kind === 'choice') {
        const given = answer(id, keys(module.id)[id].key!);
        if (given) expect(await session.dispatch({ type: 'respond', id, value: given })).toBe(true);
        expect(await session.dispatch({ type: 'next' })).toBe(true);
      } else {
        expect(await session.dispatch({ type: 'respond', id, value: true })).toBe(true);
        await session.dispatch({ type: 'next' });
      }
    }
    expect(await session.dispatch({ type: 'review' }) || session.getState().phase.kind === 'review').toBe(true);
    expect(await session.dispatch({ type: 'finish', confirmed: true })).toBe(true);
    if (session.getState().phase.kind === 'break') expect(await session.dispatch({ type: 'skipBreak' })).toBe(true);
  }
  expect(session.getState().phase.kind).toBe('finished');
}
const everyKey = (_id: string, key: string) => key;
const nothing = () => null;

async function load(session: ReturnType<typeof start>) {
  const [answers, questions] = await Promise.all([session.results(), session.reviewQuestions()]);
  return { answers: new Map(answers!), questions: new Map(questions!) };
}
async function modelOf(session: ReturnType<typeof start>) {
  const { visited, routes, items, decisions } = session.getState();
  const model = planResultsModel({ manifest: session.manifest, ...(await load(session)), visited, routes, items, decisions,
    numericGrader: numericGraderOf(session.getState()) });
  return { model, breakdown: planBreakdown(model.input) };
}
const card = (breakdown: ScoreBreakdown, id: string) => breakdown.cards.find(entry => entry.id === id)!;
const table = (breakdown: ScoreBreakdown, id: string) => breakdown.tables.find(entry => entry.id === id)!;
const rowText = (breakdown: ScoreBreakdown, id: string, row: string) => table(breakdown, id).rows.find(entry => entry.id === row)!.shown;
const judge = (session: ReturnType<typeof start>, id: string, criterion: string, value: 0 | 1 | null) =>
  session.dispatch({ type: 'judge', id, criterion, value });
async function judgeAll(session: ReturnType<typeof start>, earned: (id: string, criterion: string) => 0 | 1) {
  for (const id of WRITTEN) for (const criterion of Object.keys(POINTS[id])) expect(await judge(session, id, criterion, earned(id, criterion))).toBe(true);
}

describe('six rubrics and the practice composite, checked by hand', () => {
  it('all zero: nothing answered, every criterion judged not earned', async () => {
    const session = start(exam(), createPlanAttempts(snapshotValidation, local()));
    await sit(session, nothing);
    await load(session);
    await judgeAll(session, () => 0);
    const { model, breakdown } = await modelOf(session);
    expect(model.frqs).toHaveLength(6);
    expect(card(breakdown, 'keyed').figure.text).toBe('0/42 correct');
    expect(card(breakdown, 'rubric').figure).toMatchObject({ name: 'rubric-points', text: '0/19 points' });
    expect(card(breakdown, 'composite').figure).toMatchObject({ name: 'composite', pending: false, text: '0.0%' });
    expect(WRITTEN.map(id => rowText(breakdown, 'frq', id))).toEqual(['0/4', '0/2', '0/3', '0/3', '0/4', '0/3']);
    expect(table(breakdown, 'frq').totalShown).toBeUndefined();
    expect(table(breakdown, 'frq').total).toEqual({ correct: 0, total: 19 });
  });

  it('all correct: every key and every criterion earned', async () => {
    const session = start(exam(), createPlanAttempts(snapshotValidation, local()));
    await sit(session, everyKey);
    await load(session);
    await judgeAll(session, () => 1);
    const { breakdown } = await modelOf(session);
    expect(card(breakdown, 'keyed').figure.text).toBe('42/42 correct');
    expect(card(breakdown, 'rubric').figure.text).toBe('19/19 points');
    expect(card(breakdown, 'composite').figure.text).toBe('100.0%');
    expect(WRITTEN.map(id => rowText(breakdown, 'frq', id))).toEqual(['4/4', '2/2', '3/3', '3/3', '4/4', '3/3']);
    expect(card(breakdown, 'composite').notes.map(note => note.text)).toContain(text.summaryEstimate);
  });

  it('partial: 21 of 42 right and 12 of 19 points is 56.6%, withheld until the last criterion is judged', async () => {
    const session = start(exam(), createPlanAttempts(snapshotValidation, local()));
    // The first 21 questions of the first part are right and the other 21 are left blank.
    await sit(session, (id, key) => id.includes('mcq-a') && Number(id.slice(-2)) <= 21 ? key : null);
    await load(session);
    // Earned: a 1+1 of 4, a 1 of 2, c 3 of 3, d 2 of 3, e 2 of 4, f 2 of 3, which is 12 of 19.
    const earned: Record<string, string[]> = {
      [A]: ['point-a', 'point-b'], [B]: ['point-a'], [C]: ['point-a', 'point-b', 'point-c'], [D]: ['point-a'],
      [E]: ['point-a', 'point-b'], [F]: ['point-b'],
    };
    // Judge everything but the last criterion of the last question.
    for (const id of WRITTEN) for (const criterion of Object.keys(POINTS[id])) {
      if (id === F && criterion === 'point-b') continue;
      expect(await judge(session, id, criterion, earned[id].includes(criterion) ? 1 : 0)).toBe(true);
    }
    let { breakdown } = await modelOf(session);
    expect(card(breakdown, 'keyed').figure.text).toBe('21/42 correct');
    expect(card(breakdown, 'rubric').figure).toMatchObject({ name: 'rubric-scored', pending: true, text: '15/16 criteria scored' });
    // The composite and the total are withheld, but each question that is fully judged shows its own points.
    expect(card(breakdown, 'composite').figure).toMatchObject({ name: 'composite-withheld', pending: true });
    expect(JSON.stringify(breakdown)).not.toContain('"name":"composite"');
    expect([A, B, C, D, E].map(id => rowText(breakdown, 'frq', id))).toEqual(['2/4', '1/2', '3/3', '2/3', '2/4']);
    expect(rowText(breakdown, 'frq', F)).toBe('1/2 judged');
    expect(table(breakdown, 'frq').totalShown).toBe('15/16 judged');
    // By subject, the five fully judged questions that name one show 10/16; the last, which names none, is still judging.
    expect(rowText(breakdown, 'frq-subjects', 'synthetic')).toBe('10/16');
    expect(rowText(breakdown, 'frq-subjects', '')).toBe('1/2 judged');
    expect(await judge(session, F, 'point-b', 1)).toBe(true);
    ({ breakdown } = await modelOf(session));
    expect(rowText(breakdown, 'frq', F)).toBe('2/3');
    expect(card(breakdown, 'rubric').figure.text).toBe('12/19 points');
    // 50 × 21/42 + 50 × 12/19 = 25 + 31.578… = 56.578…
    expect(card(breakdown, 'composite').figure).toMatchObject({ name: 'composite', text: '56.6%' });
  });

  it('rounds the displayed composite after a decision changes: 12 → 11 points moves 56.6% to 53.9%', async () => {
    const open = exam();
    const store = createPlanAttempts(snapshotValidation, local());
    const session = start(open, store);
    await sit(session, (id, key) => id.includes('mcq-a') && Number(id.slice(-2)) <= 21 ? key : null);
    await load(session);
    const earned = new Set([`${A}/point-a`, `${A}/point-b`, `${B}/point-a`, `${C}/point-a`, `${C}/point-b`, `${C}/point-c`, `${D}/point-a`,
      `${E}/point-a`, `${E}/point-b`, `${F}/point-b`]);
    await judgeAll(session, (id, criterion) => earned.has(`${id}/${criterion}`) ? 1 : 0);
    expect(card((await modelOf(session)).breakdown, 'composite').figure.text).toBe('56.6%');
    // Restore the attempt, then change one decision: F point-b was 2 points, so 10/19 gives 25 + 26.315… = 51.3.
    const restored = await restore(open, store);
    await load(restored);
    expect(restored.getState().decisions).toEqual(session.getState().decisions);
    expect(card((await modelOf(restored)).breakdown, 'composite').figure.text).toBe('56.6%');
    expect(await judge(restored, F, 'point-b', 0)).toBe(true);
    expect(card((await modelOf(restored)).breakdown, 'composite').figure.text).toBe('51.3%');
    expect(await judge(restored, F, 'point-a', 1)).toBe(true);
    // 11/19: 25 + 28.947… = 53.947…
    expect(card((await modelOf(restored)).breakdown, 'composite').figure.text).toBe('53.9%');
    // Clearing a judgment makes it unjudged again, not zero, and withholds the totals.
    expect(await judge(restored, F, 'point-a', null)).toBe(true);
    const cleared = (await modelOf(restored)).breakdown;
    expect(card(cleared, 'composite').figure.name).toBe('composite-withheld');
    expect(restored.getState().decisions[F]).toEqual({ 'point-b': 0 });
  });

  it('weighs a criterion by its own points: a 2-point criterion earns both of them or none', async () => {
    const session = start(exam(), createPlanAttempts(snapshotValidation, local()));
    await sit(session, everyKey);
    await load(session);
    await judgeAll(session, (id, criterion) => POINTS[id][criterion] === 2 ? 0 : 1);
    // The three 2-point criteria are the ones left out: 19 − 6 = 13 points. 50 + 50 × 13/19 = 84.210…
    const { breakdown } = await modelOf(session);
    expect(card(breakdown, 'rubric').figure.text).toBe('13/19 points');
    expect(card(breakdown, 'composite').figure.text).toBe('84.2%');
  });

  it('gives feedback by subject, with a written question that names none in its own row', async () => {
    const session = start(exam(), createPlanAttempts(snapshotValidation, local()));
    await sit(session, everyKey);
    await load(session);
    await judgeAll(session, () => 1);
    const { breakdown } = await modelOf(session);
    expect(table(breakdown, 'frq-subjects').rows.map(row => [row.label, row.shown])).toEqual([
      ['synthetic', '16/16'], [text.summaryUnclassified, '3/3']]);
    expect(table(breakdown, 'frq-subjects').rows.map(row => row.figure ?? `frq-subject-${row.id}`)).toEqual(['frq-subject-synthetic', 'frq-subjects-unclassified']);
  });
});

describe('judgments are part of the attempt', () => {
  it('refuses a judgment the sitting cannot take, and a criterion the rubric does not have', async () => {
    const open = exam();
    const session = start(open, createPlanAttempts(snapshotValidation, local()));
    expect(await session.ready).toBe(true);
    expect(await judge(session, A, 'point-a', 1)).toBe(false);
    await sit(session, nothing);
    // Nothing is known about the rubrics until results are read.
    expect(await judge(session, A, 'point-a', 1)).toBe(false);
    await load(session);
    expect(await judge(session, A, 'point-z', 1)).toBe(false);
    expect(await judge(session, item('mcq-a-q01'), 'point-a', 1)).toBe(false);
    expect(await judge(session, 'nobody-q01', 'point-a', 1)).toBe(false);
    expect(await judge(session, A, 'point-a', 2 as never)).toBe(false);
    expect(await session.dispatch({ type: 'judge', id: A, criterion: 'point-a', value: undefined as never })).toBe(false);
    expect(session.getState().decisions).toEqual({});
    expect(await judge(session, A, 'point-a', 1)).toBe(true);
    expect(session.getState().decisions).toEqual({ [A]: { 'point-a': 1 } });
  });

  it('survives leaving and reopening, and a restored attempt starts from exactly what was saved', async () => {
    const open = exam();
    const source = local();
    const store = createPlanAttempts(snapshotValidation, source);
    const session = start(open, store);
    await sit(session, everyKey);
    await load(session);
    await judge(session, A, 'point-a', 1);
    await judge(session, A, 'point-c', 0);
    expect(await session.dispatch({ type: 'leave' })).toBe(true);
    const before = session.getState().decisions;
    const restored = await restore(open, createPlanAttempts(snapshotValidation, source));
    expect(await restored.ready).toBe(true);
    expect(restored.getState().left).toBe(true);
    expect(await restored.dispatch({ type: 'reopen' })).toBe(true);
    expect(restored.getState().phase.kind).toBe('finished');
    expect(restored.getState().decisions).toEqual(before);
    expect(restored.getState().decisions).toEqual({ [A]: { 'point-a': 1, 'point-c': 0 } });
    await load(restored);
    expect(await judge(restored, A, 'point-b', 1)).toBe(true);
    const again = await restore(open, createPlanAttempts(snapshotValidation, source));
    expect(again.getState().decisions[A]).toEqual({ 'point-a': 1, 'point-c': 0, 'point-b': 1 });
  });

  it('travels through export and import, and a changed decision after import is saved to the imported attempt only', async () => {
    const open = exam();
    const source = local();
    const store = createPlanAttempts(snapshotValidation, source);
    const session = start(open, store, 'original');
    await sit(session, everyKey);
    await load(session);
    await judgeAll(session, () => 1);
    const exported = store.export(open, 'original');
    expect(parsePlanFile(exported).state.decisions[F]).toEqual({ 'point-a': 1, 'point-b': 1 });

    const elsewhere = createPlanAttempts(snapshotValidation, local());
    const file = parsePlanFile(exported);
    await elsewhere.import(open, file);
    expect(elsewhere.export(open, 'original')).toBe(exported);
    const imported = await restore(open, elsewhere, 'original');
    await imported.dispatch({ type: 'tick' });
    await load(imported);
    expect(imported.getState().decisions).toEqual(session.getState().decisions);
    expect(card((await modelOf(imported)).breakdown, 'composite').figure.text).toBe('100.0%');
    expect(await judge(imported, F, 'point-b', 0)).toBe(true);
    expect(card((await modelOf(imported)).breakdown, 'composite').figure.text).toBe('94.7%');
    expect(parsePlanFile(elsewhere.export(open, 'original')).state.decisions[F]).toEqual({ 'point-a': 1, 'point-b': 0 });
    // The attempt it came from is untouched.
    expect(parsePlanFile(store.export(open, 'original')).state.decisions[F]).toEqual({ 'point-a': 1, 'point-b': 1 });
  });

  it('never leaks across attempts of the same form', async () => {
    const open = exam();
    const store = createPlanAttempts(snapshotValidation, local());
    const first = start(open, store, 'one');
    const second = start(open, store, 'two');
    await sit(first, everyKey);
    await sit(second, nothing);
    await load(first);
    await load(second);
    await judgeAll(first, () => 1);
    expect(second.getState().decisions).toEqual({});
    expect(parsePlanFile(store.export(open, 'two')).state.decisions).toEqual({});
    await judge(second, C, 'point-b', 0);
    expect(first.getState().decisions[C]).toEqual({ 'point-a': 1, 'point-b': 1, 'point-c': 1 });
    expect((await restore(open, store, 'one')).getState().decisions[C]).toEqual({ 'point-a': 1, 'point-b': 1, 'point-c': 1 });
    expect((await restore(open, store, 'two')).getState().decisions).toEqual({ [C]: { 'point-b': 0 } });
  });

  it('reads a sitting saved before judgments existed as nothing judged, and refuses judgments that cannot belong', async () => {
    const open = exam();
    const store = createPlanAttempts(snapshotValidation, local());
    const session = start(open, store);
    await sit(session, nothing);
    const good = parsePlanFile(store.export(open, 'first'));
    const check = (change: (file: ReturnType<typeof parsePlanFile>) => void) => {
      const file = structuredClone(good);
      change(file);
      return () => inspectPlanSnapshot(open, file);
    };
    expect(check(file => { delete (file.state as { decisions?: unknown }).decisions; })().snapshot.state.decisions).toEqual({});
    expect(check(file => { file.state.decisions = { [A]: { 'point-a': 1 } }; })().snapshot.state.decisions).toEqual({ [A]: { 'point-a': 1 } });
    for (const bad of [
      { [item('mcq-a-q01')]: { 'point-a': 1 } }, { nobody: { 'point-a': 1 } }, { [A]: {} }, { [A]: { 'point-a': 2 } },
      { [A]: { 'Point A': 1 } }, { [A]: 1 }, [] as never,
    ]) expect(check(file => { file.state.decisions = bad as never; })).toThrow('Invalid attempt file');
    expect(check(file => { (file.state as { decisions?: unknown }).decisions = null; })).toThrow('Invalid attempt file');
    // A judgment belongs to a finished sitting.
    const unfinished = start(open, createPlanAttempts(snapshotValidation, local()), 'early');
    await unfinished.ready;
    const early = parsePlanFile(serializePlanAttempt({ ...good, id: 'early', state: { ...unfinished.getState(), decisions: { [A]: { 'point-a': 1 } } } as never }));
    expect(() => inspectPlanSnapshot(open, early)).toThrow('Invalid attempt file');
  });

  it('answers false, and does not throw, for a snapshot whose state is not an object', async () => {
    const open = exam();
    const store = createPlanAttempts(snapshotValidation, local());
    const session = start(open, store);
    await sit(session, nothing);
    const good = parsePlanFile(store.export(open, 'first'));
    expect(validPlanSnapshot({ ...good }, open)).toBe(true);
    for (const state of [null, undefined, [], 'finished', 7, true]) {
      expect(() => validPlanSnapshot({ ...good, state }, open)).not.toThrow();
      expect(validPlanSnapshot({ ...good, state }, open)).toBe(false);
    }
  });

  it('refuses results that contradict the answers: a judgment on a criterion the rubric lacks, or a keyed item with no key', async () => {
    const open = exam();
    const session = start(open, createPlanAttempts(snapshotValidation, local()));
    await sit(session, everyKey);
    const data = { manifest: session.manifest, ...(await load(session)), visited: session.getState().visited,
      routes: session.getState().routes, items: session.getState().items, numericGrader: numericGraderOf(session.getState()) };
    expect(() => planResultsModel({ ...data, decisions: { [A]: { 'point-z': 1 } } })).toThrow(/names a criterion/);
    expect(() => planResultsModel({ ...data, decisions: { [item('mcq-a-q01')]: { 'point-a': 1 } } })).toThrow(/names a criterion/);
    const answers = new Map(data.answers);
    answers.set('mcq-a', { items: {} });
    expect(() => planResultsModel({ ...data, answers, decisions: {} })).toThrow(/No key/);
  });

  it('takes judgments only where the results would show them: a usable rubric on a written question', async () => {
    // A rubric whose points do not add up is no rubric to results, so a judgment on it is refused as well (it was once
    // accepted, saved, and then failed the next time results were built).
    const open = exam((module, answers) => {
      if (module === 'frq-b') answers[F].scoring.points = 99;
      // A keyed question that carries scoring metadata is still a keyed question.
      if (module === 'mcq-a') answers[item('mcq-a-q01')].scoring = { points: 1, criteria: [{ id: 'point-a', text: 'Synthetic.', points: 1 }] };
    });
    const store = createPlanAttempts(snapshotValidation, local());
    const session = start(open, store);
    await sit(session, everyKey);
    await load(session);
    expect(await judge(session, F, 'point-a', 1)).toBe(false);
    expect(await judge(session, item('mcq-a-q01'), 'point-a', 1)).toBe(false);
    expect(await judge(session, E, 'point-a', 1)).toBe(true);
    // What was refused left no trace, so the results still open and the saved attempt still restores.
    expect(session.getState().decisions).toEqual({ [E]: { 'point-a': 1 } });
    const { model, breakdown } = await modelOf(session);
    expect(model.frqs.find(frq => frq.item.id === F)!.criteria).toBeNull();
    expect(card(breakdown, 'composite').figure.name).toBe('composite-withheld');
    const restored = await restore(open, store);
    expect(await restored.ready).toBe(true);
    expect(restored.getState().decisions).toEqual({ [E]: { 'point-a': 1 } });
    expect((await modelOf(restored)).model.frqs).toHaveLength(6);
  });

  it('takes a judgment on nothing until the answers have been loaded, and on no item the sitting did not visit', async () => {
    const open = exam();
    const session = start(open, createPlanAttempts(snapshotValidation, local()));
    await sit(session, everyKey);
    expect(await judge(session, A, 'point-a', 1)).toBe(false);
    await load(session);
    expect(await judge(session, A, 'point-a', 1)).toBe(true);
    expect(await judge(session, 'fx-bc-score-nowhere', 'point-a', 1)).toBe(false);
    expect(await judge(session, A, 'point-a', 2 as never)).toBe(false);
  });

  it('names a question with no usable rubric rather than counting it as zero', async () => {
    const session = start(exam(), createPlanAttempts(snapshotValidation, local()));
    await sit(session, everyKey);
    const data = { manifest: session.manifest, ...(await load(session)), visited: session.getState().visited,
      routes: session.getState().routes, items: session.getState().items, decisions: {}, numericGrader: numericGraderOf(session.getState()) };
    const answers = new Map(data.answers);
    const frqB = structuredClone(answers.get('frq-b')!);
    frqB.items[F].scoring!.points = 99;
    answers.set('frq-b', frqB);
    const model = planResultsModel({ ...data, answers });
    expect(model.frqs.find(frq => frq.item.id === F)!.criteria).toBeNull();
    const breakdown = planBreakdown(model.input);
    expect(rowText(breakdown, 'frq', F)).toBe(text.summaryNoRubricShort);
    expect(card(breakdown, 'composite').figure.name).toBe('composite-withheld');
    expect(card(breakdown, 'rubric').notes.map(note => note.text)).toContain(t('summaryRubricMissingOne'));
  });
});

describe('the totals while a judgment is still being saved', () => {
  let host: HTMLElement | null = null;
  afterEach(() => { if (host) render(null, host); host?.remove(); host = null; });

  /** The results view over a sitting whose judgments are saved only when the test says so. */
  async function show(session: ReturnType<typeof start>) {
    host = document.body.appendChild(document.createElement('div'));
    const held: { run: () => Promise<boolean>; resolve: (done: boolean) => void }[] = [];
    const onJudge = (id: string, criterion: string, value: 0 | 1 | null) => new Promise<boolean>(resolve => {
      held.push({ run: () => judge(session, id, criterion, value), resolve });
    });
    const paint = () => act(() => { render(h(PlanResults, { session, state: session.getState(), onJudge }), host!); });
    await act(async () => { await paint(); });
    for (let wait = 0; wait < 5; wait++) await act(async () => { await new Promise(done => setTimeout(done, 0)); });
    return { held, paint };
  }
  const tab = (name: string) => [...host!.querySelectorAll<HTMLElement>('[role=tab]')].find(entry => entry.textContent!.startsWith(name))!;
  const figure = (name: string) => host!.querySelector(`[data-figure="${name}"]`)?.textContent ?? null;
  const settle = () => act(async () => { await new Promise(done => setTimeout(done, 0)); });
  /** Choose a judgment for a criterion by its radio, as a student would. */
  const choose = (question: string, criterion: string, value: 'earned' | 'not' | 'unjudged') => act(() => {
    host!.querySelector<HTMLInputElement>(`[data-question="${question}"] [data-criterion="${criterion}"] input[value="${value}"]`)!.click();
  });

  async function fullyEarned() {
    const session = start(exam(), createPlanAttempts(snapshotValidation, local()));
    await sit(session, everyKey);
    await load(session);
    await judgeAll(session, () => 1);
    return session;
  }

  it.each([
    ['clearing an earned decision', 'unjudged', 'composite-withheld', null],
    ['changing an earned decision to not earned', 'not', 'composite', '97.4%'],
  ] as const)('hides the composite and the totals from the moment of %s, and shows what was accepted after it', async (_name, next, after, composite) => {
    const session = await fullyEarned();
    const { held, paint } = await show(session);
    expect(figure('composite')).toBe('100.0%');
    await act(() => { tab('Mark').click(); });
    await choose(A, 'point-a', next);
    expect(held).toHaveLength(1);
    // Nothing has been accepted yet, so the session still says 100.0%: and the summary must not say so.
    expect(session.getState().decisions[A]['point-a']).toBe(1);
    await act(() => { tab('Summary').click(); });
    for (const name of ['composite', 'composite-withheld', 'rubric-points', 'keyed-correct', 'rubric-scored']) expect(figure(name)).toBeNull();
    expect(figure('summary-pending')).toBe(text.planResultsPending);
    expect(host!.textContent).not.toContain('100.0%');

    // The session accepts the command; the totals come back from the state it now holds.
    held[0].resolve(await held[0].run());
    await settle();
    await paint();
    await settle();
    expect(figure('summary-pending')).toBeNull();
    expect(figure(after)).not.toBeNull();
    if (composite) expect(figure('composite')).toBe(composite);
  });

  /** What the Mark view claims: the open question's subtotal, every tab's count, and the overall progress. */
  const marked = () => ({
    subtotal: figure('question-points'), progress: figure('mark-progress'),
    tabs: [...host!.querySelectorAll('[role=tab]')].map(entry => entry.textContent!),
    names: [...host!.querySelectorAll('[role=tab]')].map(entry => entry.getAttribute('aria-label') ?? entry.textContent!),
    live: [...host!.querySelectorAll('[role=status]')].map(entry => entry.textContent),
  });

  it.each([
    ['clearing', 'unjudged'], ['changing', 'not'],
  ] as const)('claims no subtotal, tab count or completion on the Mark view while %s an earned decision is being saved', async (_name, next) => {
    const session = await fullyEarned();
    const { held, paint } = await show(session);
    await act(() => { tab('Mark').click(); });
    // Before: all 16 criteria are judged, so the question shows its points and the view says it is done.
    expect(marked().subtotal).toBe('Question points: 4/4');
    expect(marked().progress).toContain('16/16 criteria judged overall');
    expect(marked().progress).toContain(text.planMarkDone);
    expect(marked().tabs.slice(2)).toEqual(expect.arrayContaining([expect.stringContaining('3/3')]));
    expect(host!.textContent).toContain(text.planMarkSummary);
    expect(marked().live.filter(entry => entry)).toEqual([]);

    await choose(A, 'point-a', next);
    expect(held).toHaveLength(1);
    // The radio follows the student, but nothing the session has not accepted is claimed in its place.
    expect(host!.querySelector<HTMLInputElement>(`[data-question="${A}"] [data-criterion="point-a"] input[value="${next}"]`)!.checked).toBe(true);
    for (const view of [() => undefined, async () => { await act(() => { tab('Summary').click(); }); await act(() => { tab('Mark').click(); }); }]) {
      await view();
      const during = marked();
      expect(during.subtotal).toBe(text.planMarkSavingFigure);
      expect(during.progress).toBe(text.planMarkSavingFigure);
      expect(host!.textContent).not.toContain(text.planMarkDone);
      expect(host!.textContent).not.toContain(text.planMarkSummary);
      expect(host!.textContent).not.toMatch(/\d+\/\d+ criteria judged/);
      expect(host!.textContent).not.toMatch(/Question points: \d/);
      for (const entry of during.tabs.slice(2)) expect(entry).toContain(text.planMarkSavingCount);
      for (const entry of during.tabs.slice(2)) expect(entry).not.toMatch(/\d\/\d/);
      // One live region, present on either view, says a judgment is being saved.
      expect(figure('saving')).toBe(text.planResultsPending);
      expect(host!.querySelector('[data-figure="saving"]')!.getAttribute('role')).toBe('status');
    }

    // Once the session has accepted it, everything comes from the state it holds.
    held[0].resolve(await held[0].run());
    await settle();
    await paint();
    await settle();
    // The save was accepted: the region now says where the marking stands, rather than that it was saving.
    expect(figure('saving')).toBe(next === 'not' ? `${t('planMarkProgress', { decided: 16, total: 16 })}. ${text.planMarkDone}` : `${t('planMarkProgress', { decided: 15, total: 16 })}.`);
    expect(marked().subtotal).toBe(next === 'not' ? 'Question points: 3/4' : t('planMarkQuestionProgress', { decided: 2, total: 3 }));
    expect(marked().progress).toContain(next === 'not' ? '16/16 criteria judged overall' : '15/16 criteria judged overall');
  });

  describe('the live region after a judgment settles', () => {
    const live = () => figure('saving');
    const COMPLETE = `${t('planMarkProgress', { decided: 16, total: 16 })}. ${text.planMarkDone}`;
    /** A sitting with every criterion judged earned but F's last one, left unjudged, so that one judgment completes it. */
    async function oneLeft() {
      const session = start(exam(), createPlanAttempts(snapshotValidation, local()));
      await sit(session, everyKey);
      await load(session);
      await judgeAll(session, (id, criterion) => (id === F && criterion === 'point-b' ? 0 : 1) as 0 | 1);
      expect(await judge(session, F, 'point-b', null)).toBe(true);
      return session;
    }

    it('says every criterion is judged when the final judgment is accepted, in the region that said it was saving', async () => {
      const session = await oneLeft();
      const { held, paint } = await show(session);
      await act(() => { tab('Mark').click(); });
      await act(() => { tab('Section 4, question 4').click(); });
      expect(live()).toBe('');
      await choose(F, 'point-b', 'earned');
      expect(live()).toBe(text.planResultsPending);
      // The session has the judgment before the promise settles, as the sitting screen's state does.
      const done = await held[0].run();
      await paint();
      held[0].resolve(done);
      await settle();
      expect(live()).toBe(COMPLETE);
      expect(host!.querySelector('[data-figure="saving"]')!.getAttribute('role')).toBe('status');
      // The question's own subtotal stays silent: only the one region is live.
      expect(host!.querySelector('[data-figure="question-points"]')!.getAttribute('role')).toBeNull();
      expect(host!.querySelector('[data-figure="mark-progress"]')!.getAttribute('role')).toBeNull();
    });

    it('says how many are judged when an accepted judgment leaves some unjudged, and does not say it is complete', async () => {
      const session = await fullyEarned();
      const { held, paint } = await show(session);
      await act(() => { tab('Mark').click(); });
      await choose(A, 'point-a', 'unjudged');
      const done = await held[0].run();
      await paint();
      held[0].resolve(done);
      await settle();
      expect(live()).toBe(`${t('planMarkProgress', { decided: 15, total: 16 })}.`);
      expect(live()).not.toContain(text.planMarkDone);
    });

    it('announces nothing when the session refuses the edit, and claims no completion beside the reverted radio', async () => {
      const session = await oneLeft();
      const { held, paint } = await show(session);
      await act(() => { tab('Mark').click(); });
      await act(() => { tab('Section 4, question 4').click(); });
      await choose(F, 'point-b', 'earned');
      expect(live()).toBe(text.planResultsPending);
      held[0].resolve(false);
      await settle();
      await paint();
      await settle();
      expect(live()).toBe('');
      expect(host!.textContent).not.toContain(text.planMarkDone);
      expect(session.getState().decisions[F]['point-b']).toBeUndefined();
    });

    it('exposes the retry warning to the shell without a live success when saving fails', async () => {
      const open = exam();
      const store = createPlanAttempts(snapshotValidation, local());
      const real = store.start(open, header(open, 'first'));
      let failing = false;
      const persistence = { ...real, save: (next: Parameters<typeof real.save>[0]) => { if (failing) throw new Error('The disk is full'); return real.save(next); } };
      const session = createPlanSession({ exam: open, id: 'first', options, clock, persistence });
      await sit(session, everyKey);
      await load(session);
      await judgeAll(session, (id, criterion) => (id === F && criterion === 'point-b' ? 0 : 1) as 0 | 1);
      expect(await judge(session, F, 'point-b', null)).toBe(true);
      const { held, paint } = await show(session);
      await act(() => { tab('Mark').click(); });
      await act(() => { tab('Section 4, question 4').click(); });
      failing = true;
      await choose(F, 'point-b', 'earned');
      const done = await held[0].run().catch(() => false);
      await paint();
      held[0].resolve(done);
      await settle();
      await paint();
      expect(session.getState().saveFailed).toBe(true);
      expect(live()).toBe('');
      expect(host!.querySelector('[data-figure="saving"]')!.getAttribute('data-save-error')).toBe(text.planSaveError);
    });

    it('announces nothing when one of several judgments is refused, though another was accepted', async () => {
      const session = await oneLeft();
      const { held, paint } = await show(session);
      await act(() => { tab('Mark').click(); });
      await act(() => { tab('Section 4, question 4').click(); });
      await choose(F, 'point-b', 'earned');
      await choose(F, 'point-a', 'not');
      expect(held).toHaveLength(2);
      held[0].resolve(await held[0].run());
      await paint();
      held[1].resolve(false);
      await settle();
      await paint();
      await settle();
      expect(live()).toBe('');
    });
  });

  it('keeps the totals hidden until every outstanding judgment has settled, and shows the old ones again if one is refused', async () => {
    const session = await fullyEarned();
    const { held, paint } = await show(session);
    await act(() => { tab('Mark').click(); });
    await choose(A, 'point-a', 'not');
    await choose(A, 'point-b', 'not');
    expect(held).toHaveLength(2);
    await act(() => { tab('Summary').click(); });
    held[0].resolve(await held[0].run());
    await settle();
    await paint();
    expect(figure('composite')).toBeNull();
    expect(figure('summary-pending')).not.toBeNull();
    held[1].resolve(false);
    await settle();
    await paint();
    await settle();
    expect(figure('summary-pending')).toBeNull();
    // 19 points less the one criterion that was accepted: 18/19 with all keyed right.
    expect(figure('composite')).toBe('97.4%');
  });
});

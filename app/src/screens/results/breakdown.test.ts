import type { VNode } from 'preact';
import { describe, expect, it } from 'vitest';
import { displayComposite, type OptionId } from '../../engine';
import { legacySubject, type SubjectItem } from '../../content/subject';
import { t, text } from '../../text/catalogue';
import { practice, response } from '../../testing/session-fixtures';
import { full, harness, mini } from '../../testing/session-support';
import { cyberBreakdown, planBreakdown, PLAN_PROVIDERS, rawTallies, weightedRubric, type PlanItemResult } from './breakdown';
import { summaryModel } from './model';
import { Summary } from './Summary';
import { EXAM_PROFILES } from '../../content/generated/profiles';
import { readRepoJson } from '../../content/test-support';
import type { OpenVersionedExam } from '../../engine/plan';
import { createPlanSession, numericGraderOf, type PlanOptions } from '../../engine/plan-session';
import { local } from '../../testing/local-storage';
import { createPlanAttempts } from '../../storage/plan-attempts';
import { fitsPlanSnapshot, inspectPlanSnapshot } from '../../engine/plan-snapshot';
import { planResultsModel } from './plan-results';

type Json = Record<string, any>;
/** The elements and strings a summary draws, without a DOM: a component is drawn by calling it, as Preact does. */
function walk(node: unknown, visit: (node: VNode<Json> | string) => void): void {
  if (Array.isArray(node)) { node.forEach(child => walk(child, visit)); return; }
  if (typeof node === 'string' || typeof node === 'number') { visit(String(node)); return; }
  if (!node || typeof node !== 'object') return;
  const vnode = node as VNode<Json>;
  if (typeof vnode.type === 'function') { walk((vnode.type as (props: Json) => unknown)(vnode.props), visit); return; }
  visit(vnode);
  walk(vnode.props?.children, visit);
}
/** Each `data-figure` the summary draws, with its text. */
function drawn(tree: unknown): Record<string, string> {
  const out: Record<string, string> = {};
  walk(tree, node => {
    if (typeof node === 'string' || !node.props?.['data-figure']) return;
    const words: string[] = [];
    walk(node.props.children, child => { if (typeof child === 'string') words.push(child); });
    out[node.props['data-figure']] = words.join('');
  });
  return out;
}

/** Each six fx-full questions key B C A B C A; this script answers B, C, blank, B, D, A: 40 right, 10 wrong, 10 blank. */
const SCRIPT = 'BC-BDA'.repeat(10);

function finished(pack = full.pack, answers = full.answers, script = SCRIPT) {
  const h = harness(pack);
  h.start('I', practice);
  for (const [index, option] of [...script].entries())
    if (option !== '-' && index < pack.section1.questions.length) h.send({ type: 'selectOption', question: index + 1, option: option as OptionId });
  h.end();
  h.send({ type: 'skipBreak' });
  h.send({ type: 'setResponse', part: 'A', doc: response('Our own words for part A.') });
  h.end();
  h.send({ type: 'openResults', answers });
  return h;
}
const breakdownOf = (h: ReturnType<typeof harness>, pack = full.pack) =>
  cyberBreakdown(summaryModel(h.attempt(), h.attempt().results!, pack));
const figures = (breakdown: ReturnType<typeof cyberBreakdown>) => Object.fromEntries(breakdown.cards.flatMap(card =>
  [card.figure, ...card.facts, ...card.notes].flatMap(entry => entry.name === null ? [] : [[entry.name, entry.text] as const])));

describe('the cyber-70-30 provider (the legacy lens)', () => {
  it('shows the engine\'s figures unchanged: C/60, W and B, then D/14 scored while the rubric is incomplete', () => {
    const h = finished();
    const breakdown = breakdownOf(h);
    expect(breakdown.scoring).toBe('cyber-70-30');
    expect(breakdown.cards.map(card => card.id)).toEqual(['section-1', 'section-2']);
    expect(figures(breakdown)).toEqual({
      'mcq-correct': t('summaryCorrect', { correct: 40, total: 60 }),
      'mcq-incorrect': t('summaryIncorrect', { count: 10 }),
      'mcq-blank': t('summaryBlank', { count: 10 }),
      'frq-scored': t('summaryScored', { scored: 0, total: 14 }),
    });
    const pending = breakdown.cards[1];
    expect(pending).toMatchObject({ figure: { pending: true }, action: text.summaryOpenScoring });
    expect(pending.notes.map(note => note.text)).toEqual([text.summaryFinishScoring]);
    expect(breakdown.tables.map(table => [table.id, table.headingId, table.total])).toEqual([
      ['units', 'summary-units', { correct: 40, total: 60 }], ['categories', 'summary-skills', { correct: 40, total: 60 }]]);
    expect(breakdown.tables[0].rows.map(row => [row.label, row.correct, row.total])).toEqual([
      ['Unit 1', 20, 20], ['Unit 2', 0, 10], ['Unit 3', 10, 10], ['Unit 4', 0, 10], ['Unit 5', 10, 10]]);
    expect(breakdown.tables[1].rows.map(row => [row.label, row.children.map(child => child.id)])).toEqual([
      ['1 Analyze Risk', ['1.A', '1.B']], ['2 Mitigate Risk', ['2.A', '2.B']], ['3 Detect Attacks', ['3.A', '3.B']]]);
    expect(breakdown.times.map(time => time.id)).toEqual(['I', 'II']);
  });

  it('shows points and the composite, with the 70/30 formula, only once all 14 criteria are judged', () => {
    const h = finished();
    const ids = Object.keys(h.attempt().results!.criteria);
    ids.slice(0, 13).forEach(criterion => h.send({ type: 'scoreCriterion', criterion, value: 1 }));
    expect(breakdownOf(h).cards.map(card => card.id)).toEqual(['section-1', 'section-2']);
    h.send({ type: 'scoreCriterion', criterion: ids[13], value: 0 });
    const breakdown = breakdownOf(h);
    expect(breakdown.cards.map(card => card.id)).toEqual(['section-1', 'section-2', 'composite']);
    expect(figures(breakdown)).toMatchObject({
      'frq-points': t('summaryPoints', { points: 13, total: 14 }),
      'frq-scored': t('summaryScored', { scored: 14, total: 14 }),
      composite: t('summaryCompositeValue', { value: displayComposite(h.attempt().results!)! }),
      formula: t('summaryFormula', { correct: 40, mcq: 60, points: 13, criteria: 14 }),
    });
    expect(breakdown.cards[2].emphasis).toBe(true);
  });

  it('takes its denominators from the form, not from fixed numbers', () => {
    const h = finished(mini.pack, mini.answers);
    const breakdown = breakdownOf(h, mini.pack);
    const results = h.attempt().results!;
    expect(figures(breakdown)['mcq-correct']).toBe(t('summaryCorrect', { correct: results.mcq.correct, total: mini.pack.section1.questions.length }));
    expect(figures(breakdown)['frq-scored']).toBe(t('summaryScored', { scored: 0, total: Object.keys(results.criteria).length }));
    expect(breakdown.tables[0].total.total).toBe(mini.pack.section1.questions.length);
  });
});

describe('the plan providers', () => {
  const subject = legacySubject(full.pack);
  const item = (id: string, kind: SubjectItem['kind'], pretest = false, subjectId: string | null = 'synthetic'): SubjectItem =>
    ({ id, kind, number: 1, pretest, subject: subjectId, domain: null, skill: null });
  const input = (results: PlanItemResult[]) => {
    const part = { ...subject.parts.get('I')!, id: 'p', label: '1', items: results.map(result => result.item) };
    const view = { ...subject, scoring: 'raw-tallies' as const, subjects: ['synthetic'], parts: new Map([['p', part]]),
      steps: [{ kind: 'part' as const, label: '1', parts: [part] }] };
    return { subject: view, path: ['p'], results: new Map(results.map(result => [result.item.id, result])) };
  };

  it('raw-tallies counts keyed, non-pretest items by part and by subject', () => {
    const breakdown = rawTallies(input([
      { item: item('a', 'choice'), outcome: 'correct', rubric: null },
      { item: item('b', 'numeric'), outcome: 'blank', rubric: null },
      { item: item('c', 'choice', true), outcome: 'correct', rubric: null },
      { item: item('d', 'paper'), outcome: null, rubric: null },
    ]));
    // No route was taken, so only the raw-count and pretest statements (#373).
    expect(breakdown.notes).toEqual([text.summaryRawCounts, text.summaryPretest]);
    expect(breakdown.cards[0].figure.text).toBe(t('summaryCorrect', { correct: 1, total: 2 }));
    expect(figures(breakdown)['section-1-unscored']).toBe(text.summaryUnscoredOne);
    // A form with no domains, whose items name none, has no domain table and no times without the sitting's options.
    expect(breakdown.times).toEqual([]);
    expect(breakdown.tables.map(table => [table.id, table.rows.map(row => [row.id, row.correct, row.total])])).toEqual([
      ['sections', [['1', 1, 2]]], ['subjects', [['synthetic', 1, 2]]]]);
  });

  it('weighted-rubric withholds points until each criterion is judged and names work with no rubric', () => {
    const rubric = (decided: number) => ({ criteria: 2, decided, points: decided, possible: 3 });
    const pending = weightedRubric(input([
      { item: item('a', 'paper'), outcome: null, rubric: rubric(1) },
      { item: item('b', 'typed'), outcome: null, rubric: null },
    ]));
    const card = pending.cards.find(entry => entry.id === 'rubric')!;
    expect(card.figure).toMatchObject({ name: 'rubric-scored', pending: true, text: t('summaryScored', { scored: 1, total: 2 }) });
    expect(card.notes.map(note => note.text)).toEqual([text.summaryFinishRubric, text.summaryRubricMissingOne]);
    // With nothing keyed there are no keyed tables, only the written questions' points (and none of them is a total yet).
    expect(pending.tables.map(table => table.id)).toEqual(['frq', 'frq-subjects']);
    expect(pending.tables[0].totalShown).toBe(text.summaryNoRubricShort);
    const judged = weightedRubric(input([{ item: item('a', 'paper'), outcome: null, rubric: rubric(2) }]));
    expect(judged.cards[0].figure).toMatchObject({ name: 'rubric-points', pending: false, text: t('summaryPoints', { points: 2, total: 3 }) });
  });

  it('counts keyed items that name no subject in their own row, so the subject rows add up to the total (R5)', () => {
    const breakdown = rawTallies(input([
      { item: item('a', 'choice'), outcome: 'correct', rubric: null },
      { item: item('b', 'choice', false, null), outcome: 'correct', rubric: null },
      { item: item('c', 'numeric', false, null), outcome: 'incorrect', rubric: null },
    ]));
    const subjects = breakdown.tables.find(table => table.id === 'subjects')!;
    expect(subjects.rows.map(row => [row.label, row.correct, row.total, row.figure])).toEqual([
      ['synthetic', 1, 1, undefined], [text.summaryUnclassified, 1, 2, 'subjects-unclassified']]);
    expect(subjects.rows.reduce((sum, row) => sum + row.total, 0)).toBe(subjects.total.total);
    expect(drawn(Summary({ breakdown, onScoring: () => {} }))).toMatchObject({
      'subject-synthetic': '1/1', 'subjects-unclassified': '1/2', 'subjects-total': '2/3' });
  });

  it('refuses a result map that lacks an item on the path, rather than shrinking a denominator (R6)', () => {
    const complete = input([
      { item: item('a', 'choice'), outcome: 'correct', rubric: null },
      { item: item('b', 'paper'), outcome: null, rubric: { criteria: 1, decided: 1, points: 1, possible: 1 } },
    ]);
    const lacking = { ...complete, results: new Map([...complete.results].filter(([id]) => id !== 'b')) };
    expect(() => rawTallies(lacking)).toThrow(/No result for item b/);
    expect(() => weightedRubric(lacking)).toThrow(/No result for item b/);
    expect(() => planBreakdown(lacking)).toThrow(/No result for item b/);
    expect(() => rawTallies({ ...complete, path: ['p', 'gone'] })).toThrow(/part gone/);
  });

  it('shows a named subtotal, never the total, while a written response has no rubric, even with every criterion judged (R6)', () => {
    const judged = { criteria: 2, decided: 2, points: 2, possible: 3 };
    const breakdown = weightedRubric(input([
      { item: item('a', 'paper'), outcome: null, rubric: judged },
      { item: item('b', 'paper'), outcome: null, rubric: null },
    ]));
    const card = breakdown.cards.find(entry => entry.id === 'rubric')!;
    expect(card.figure).toMatchObject({ name: 'rubric-subtotal', pending: true, text: t('summaryRubricSubtotal', { points: 2, total: 3 }) });
    expect(card.notes.map(note => note.name)).toEqual(['rubric-scored', 'rubric-missing', null]);
    expect(card.notes.map(note => note.text)).toContain(text.summaryRubricWithheld);
    expect(JSON.stringify(breakdown)).not.toContain('rubric-points');
    const complete = weightedRubric(input([{ item: item('a', 'paper'), outcome: null, rubric: judged }]));
    expect(complete.cards[0].figure).toMatchObject({ name: 'rubric-points', pending: false, text: t('summaryPoints', { points: 2, total: 3 }) });
  });

  it('reports cyber-70-30 on a plan form as unsupported, with no counts under its name (R9)', () => {
    const plain = input([{ item: item('a', 'choice'), outcome: 'correct', rubric: null }]);
    const breakdown = planBreakdown({ ...plain, subject: { ...plain.subject, scoring: 'cyber-70-30' } });
    expect(breakdown.scoring).toBe('cyber-70-30');
    expect(breakdown.tables).toEqual([]);
    expect(breakdown.cards.map(card => [card.id, card.figure.name, card.figure.text, card.figure.pending])).toEqual([
      ['unsupported', 'scoring-unsupported', text.summaryUnsupported, true]]);
    expect(breakdown.cards[0].notes.map(note => note.text)).toEqual([text.summaryUnsupportedComposite]);
    expect(breakdown.cards[0].facts).toEqual([]);
    expect(JSON.stringify(breakdown)).not.toMatch(/correct|criteria|points/);
  });

  it('labels its tables as keyed-question counts and says "No keyed questions" in place of 0/0 (judgment call e)', () => {
    const results: PlanItemResult[] = [
      { item: item('a', 'choice'), outcome: 'correct', rubric: null },
      { item: item('b', 'paper'), outcome: null, rubric: null },
    ];
    const view = input(results);
    const written = { ...view.subject.parts.get('p')!, id: 'q', label: '2', items: [results[1].item] };
    const keyed = { ...view.subject.parts.get('p')!, items: [results[0].item] };
    const breakdown = rawTallies({ ...view, path: ['p', 'q'], subject: { ...view.subject, parts: new Map([['p', keyed], ['q', written]]) } });
    const sections = breakdown.tables.find(table => table.id === 'sections')!;
    expect([sections.heading, text.summaryBySubject]).toEqual(['Keyed questions by section', 'Keyed questions by subject']);
    expect(sections.empty).toBe(text.summaryNoKeyed);
    const figures = drawn(Summary({ breakdown, onScoring: () => {} }));
    expect(figures).toMatchObject({ 'section-1': '1/1', 'section-2': text.summaryNoKeyed, 'sections-total': '1/1' });
    expect(Object.values(figures)).not.toContain('0/0');
    expect(breakdown.cards[1].figure.text).toBe(text.summaryNoKeyed);
  });

  it('shows a practice composite only for a profile that weighs its keyed questions and rubric points, and withholds it until all is judged', () => {
    const rubric = (decided: number) => ({ criteria: 2, decided, points: decided, possible: 3 });
    const results = (decided: number): PlanItemResult[] => [
      { item: item('a', 'choice'), outcome: 'correct', rubric: null },
      { item: item('b', 'choice'), outcome: 'incorrect', rubric: null },
      { item: item('c', 'paper'), outcome: null, rubric: rubric(decided) },
    ];
    const bc = (decided: number) => {
      const view = input(results(decided));
      return weightedRubric({ ...view, subject: { ...view.subject, profile: 'calculus-bc/1', scoring: 'weighted-rubric' } });
    };
    expect(weightedRubric(input(results(2))).cards.map(card => card.id)).toEqual(['keyed', 'rubric']);
    expect(bc(1).cards.map(card => [card.id, card.figure.name, card.figure.pending])).toEqual([
      ['keyed', 'keyed-correct', false], ['rubric', 'rubric-scored', true], ['composite', 'composite-withheld', true]]);
    const done = bc(2).cards.find(card => card.id === 'composite')!;
    // 50 × 1/2 + 50 × 2/3 = 25 + 33.33…, with the formula and the estimate statement beside it and no 1–5 anywhere.
    expect(done.figure).toMatchObject({ name: 'composite', pending: false, text: '58.3%' });
    expect(done.title).toBe(text.summaryPracticeComposite);
    expect(done.notes.map(note => [note.name, note.text])).toEqual([
      ['formula', '50% × 1/2 correct + 50% × 2/3 rubric points, as a share of the practice composite.'],
      ['composite-estimate', text.summaryEstimate]]);
    expect(JSON.stringify(bc(2))).not.toMatch(/\b[1-5] ?(out of|\/) ?5\b|grade|cutoff|scale/i);
  });

  it('has a provider for each plan scoring, and none names a scale', () => {
    expect(Object.keys(PLAN_PROVIDERS).sort()).toEqual(['raw-tallies', 'weighted-rubric']);
    const breakdown = planBreakdown(input([{ item: item('a', 'choice'), outcome: 'incorrect', rubric: null }]));
    // Raw tallies say why no scaled score can be worked out from a count (#373); that statement aside, nothing names one.
    expect(breakdown.notes[0]).toBe(text.summaryRawCounts);
    expect(JSON.stringify({ ...breakdown, notes: breakdown.notes.slice(1) })).not.toMatch(/%|scale|grade/i);
  });
});

describe('the AB practice composite fixture', () => {
  const form = 'fx-ab-score';
  const plan = readRepoJson(`exams/fixtures/${form}/plan.json`) as OpenVersionedExam['manifest']['plan'] & { modules: { items: never[] }[] };
  const open = (): OpenVersionedExam => ({
    manifest: { plan, plan_hash: form, profile: EXAM_PROFILES['calculus-ab/1'] } as unknown as OpenVersionedExam['manifest'],
    questions: async module => ({ items: plan.modules.find(entry => entry.id === module)!.items }) as never,
    answers: async module => ({ items: readRepoJson(`exams/fixtures/${form}/keys/${module}.json`) }) as never,
    routeKeys: async () => { throw new Error('No routes in this fixture'); },
  });

  it('scores all 42 keyed questions and 19 rubric points across four modules, withholding the composite until complete', async () => {
    const exam = open();
    const session = createPlanSession({ exam, id: 'ab', options: { timing: 'standard', allowEarlyEnd: true, clockOnExit: 'runs' } satisfies PlanOptions,
      clock: { now: () => 1000 }, persistence: createPlanAttempts({ inspect: inspectPlanSnapshot, fits: fitsPlanSnapshot }, local()).start(exam,
        { id: 'ab', examId: 'calculus-ab/may-2027/fx-ab-score', examHash: form,
          options: { timing: 'standard', allowEarlyEnd: true, clockOnExit: 'runs' } }) });
    await session.ready;
    const expectedModes = ['off', 'graphing', 'graphing', 'off'];
    for (const [index, module] of plan.modules.entries()) {
      expect(await session.dispatch({ type: 'begin' })).toBe(true);
      expect(session.policy()?.tools.calculator.mode).toBe(expectedModes[index]);
      const keys = readRepoJson(`exams/fixtures/${form}/keys/${module.id}.json`) as Record<string, { key?: string }>;
      for (const item of module.items) {
        if (item.kind === 'choice') await session.dispatch({ type: 'respond', id: item.id, value: keys[item.id].key! });
        else await session.dispatch({ type: 'respond', id: item.id, value: true });
        await session.dispatch({ type: 'next' });
      }
      await session.dispatch({ type: 'review' });
      expect(await session.dispatch({ type: 'finish', confirmed: true })).toBe(true);
      if (session.getState().phase.kind === 'break') expect(await session.dispatch({ type: 'skipBreak' })).toBe(true);
    }
    const load = async () => {
      const model = planResultsModel({ manifest: session.manifest, answers: new Map((await session.results())!),
        questions: new Map((await session.reviewQuestions())!), visited: session.getState().visited, routes: session.getState().routes,
        items: session.getState().items, decisions: session.getState().decisions, numericGrader: numericGraderOf(session.getState()) });
      return planBreakdown(model.input);
    };
    const pending = await load();
    expect(pending.cards.find(entry => entry.id === 'keyed')?.figure.text).toBe('42/42 correct');
    expect(pending.cards.find(entry => entry.id === 'composite')?.figure).toMatchObject({ name: 'composite-withheld', pending: true });
    for (const module of plan.modules.filter(entry => entry.id.startsWith('frq-'))) {
      const keys = readRepoJson(`exams/fixtures/${form}/keys/${module.id}.json`) as Record<string, { scoring?: { criteria: { id: string }[] } }>;
      for (const item of module.items)
        for (const criterion of keys[item.id].scoring!.criteria)
          await session.dispatch({ type: 'judge', id: item.id, criterion: criterion.id, value: 1 });
    }
    const complete = await load();
    expect(complete.cards.find(entry => entry.id === 'rubric')?.figure.text).toBe('19/19 points');
    expect(complete.cards.find(entry => entry.id === 'composite')?.figure).toMatchObject({ name: 'composite', text: '100.0%' });
  });
});

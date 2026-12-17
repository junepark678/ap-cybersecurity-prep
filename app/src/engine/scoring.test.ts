import { expect, it } from 'vitest';
import { full, harness, mini } from '../testing/session-support';
import { createEngine, criterionId, displayComposite, type AnswersData, type OptionId } from './index';

function complete(answers: AnswersData, choices: string, pack = full.pack) {
  const h = harness(pack);
  h.start();
  for (const [index, option] of [...choices].entries()) {
    h.send({ type: 'goToQuestion', index });
    if (option !== '-') h.send({ type: 'selectOption', question: index + 1, option: option as OptionId });
  }
  h.end();
  h.send({ type: 'skipBreak' });
  h.end();
  h.track('scoreChanged');
  h.send({ type: 'openResults', answers });
  return h;
}

it('scores a scripted fixture by unit, skill and category, counting blanks and wrong answers', () => {
  // Each six questions key B C A B C A. Choose B, C, blank, B, D, A in each group.
  const h = complete(full.answers, 'BC-BDA'.repeat(10));
  const result = h.attempt().results!;
  const all = { correct: 10, total: 10 }, none = { correct: 0, total: 10 };
  expect(result.mcq).toEqual({ correct: 40, total: 60 });
  expect(result.byUnit).toEqual({ '1': { correct: 20, total: 20 }, '2': none, '3': all, '4': none, '5': all });
  expect(result.bySkill).toEqual({ '1.A': all, '1.B': all, '2.A': none, '2.B': all, '3.A': none, '3.B': all });
  expect(result.bySkillCategory).toEqual({
    '1': { correct: 20, total: 20 }, '2': { correct: 10, total: 20 }, '3': { correct: 10, total: 20 }
  });
  expect(result.composite).toBeNull();
  expect(displayComposite(result)).toBeNull();
  expect(Object.values(result.criteria)).toEqual(Array(14).fill(null));
  expect(h.engine.dispatch({ type: 'scoreCriterion', criterion: 'unknown', value: 1 }))
    .toEqual({ ok: false, reason: 'outOfRange' });
  expect(h.engine.dispatch({ type: 'scoreCriterion', criterion: 'A.a-r1', value: 2 as 1 }))
    .toEqual({ ok: false, reason: 'invalidPayload' });
});

it.each([
  { script: 'DDDDDD', correct: 0, points: 0, expected: 0, display: '0.00' },
  { script: 'BCABCA', correct: 60, points: 14, expected: 100, display: '100.00' },
  // 40/60 and 9/14: 140/3 + 135/7 = 1385/21 percent.
  { script: 'BC-BDA', correct: 40, points: 9, expected: 1385 / 21, display: '65.95' }
])('withholds until 14 decisions and computes $correct/60 and $points/14', ({ script, correct, points, expected, display }) => {
  const h = complete(full.answers, script.repeat(10));
  const results = () => h.attempt().results!;
  const ids = Object.keys(results().criteria);
  expect(ids).toHaveLength(14);
  expect(results().mcq).toEqual({ correct, total: 60 });
  ids.forEach((criterion, i) => {
    expect(results().composite).toBeNull();
    h.send({ type: 'scoreCriterion', criterion, value: i < points ? 1 : 0 });
  });
  expect(h.events).toHaveLength(15);
  expect(results().frqPoints).toBe(points);
  expect(results().composite).toBeCloseTo(expected, 12);
  expect(displayComposite(results())).toBe(display);
  const reloaded = createEngine(h.deps);
  expect(reloaded.restore(JSON.parse(JSON.stringify(h.engine.snapshot())))).toEqual({ ok: true });
  expect(reloaded.getState().phase.kind).toBe('finished');
  expect(reloaded.getState().attempt!.results).toBeNull();
  expect(reloaded.dispatch({ type: 'openResults', answers: full.answers })).toEqual({ ok: true });
  expect(reloaded.getState().attempt!.results).toEqual(results());
  h.send({ type: 'scoreCriterion', criterion: ids[0], value: null });
  expect(results().composite).toBeNull();
  expect(results().criteria[ids[0]]).toBeNull();
});

it('namespaces identical ids in different subparts and ignores zero-point rules', () => {
  const answers = structuredClone(full.answers);
  const [, bi, bii] = answers.scoring.parts;
  for (const p of [bi, bii]) p.earn_rules[0].id = 'rule';
  bi.earn_rules.push({ id: 'comment', points: 0, text: 'Note' });
  const h = complete(answers, '');
  h.send({ type: 'scoreCriterion', criterion: criterionId(bi, 'rule'), value: 0 });
  const r = h.attempt().results!;
  expect(r.criteria['B.i.rule']).toBe(0);
  expect(r.criteria['B.ii.rule']).toBeNull();
  expect(r.criteria).not.toHaveProperty('B.i.comment');
  expect(Object.keys(r.criteria)).toHaveLength(14);
  const serialized = JSON.stringify(h.engine.snapshot());
  for (const key of ['"answers"', '"keys"', '"explanations"', '"earn_rules"', '"model_response"', '"alignment"']) {
    expect(serialized).not.toContain(key);
  }
});

it('scores the small fixture without offering a full-exam composite', () => {
  const h = complete(mini.answers, 'BDACBABC', mini.pack);
  expect(h.attempt().results!.mcq).toEqual({ correct: 8, total: 8 });
  for (const criterion of Object.keys(h.attempt().results!.criteria)) h.send({ type: 'scoreCriterion', criterion, value: 1 });
  expect(h.attempt().results!.composite).toBeNull();
});

const invalid: [string, (answers: AnswersData) => void][] = [
  ['null key row', a => { Object.assign(a.keys, { 0: null }); }],
  ['null alignment', a => { Object.assign(a.alignment, { 0: null }); }],
  ['object as key', a => { Object.assign(a.keys[0], { key: { toString: 1 } }); }],
  ['array as skill', a => { Object.assign(a.alignment[0], { skill: ['1.A'] }); }],
  ['missing subpart', a => { a.scoring.parts.splice(1, 1); }],
  ['wrong subpart', a => { a.scoring.parts[1].sub = 'iii'; }],
  ['null rule', a => { Object.assign(a.scoring.parts[0].earn_rules, { 0: null }); }],
  ['invalid rule id', a => { Object.assign(a.scoring.parts[0].earn_rules[0], { id: { toString: 1 } }); }],
  ['shortened scoring rubric', a => { a.scoring.parts[0].points--; a.scoring.parts[0].earn_rules.pop(); }],
  ['question number', answers => { answers.keys[0].number = 2; }],
  ['alignment', answers => { answers.alignment[0].skill_category = 2; }],
  ['scoring part', answers => { answers.scoring.parts[0].part = 'Z'; }],
  ['point count', answers => { answers.scoring.parts[0].earn_rules.pop(); }],
  ['duplicate criterion', answers => {
    const rules = answers.scoring.parts[0].earn_rules;
    rules[1].id = rules[0].id;
  }]
];
it.each(invalid)('T16 G13 refuses an inconsistent %s before publishing results', (_, mutate) => {
  const h = harness();
  h.start('II');
  h.end();
  const answers = structuredClone(full.answers);
  mutate(answers);
  expect(h.engine.dispatch({ type: 'openResults', answers })).toEqual({ ok: false, reason: 'invalidPayload' });
  expect(h.phase().kind).toBe('finished');
  expect(h.attempt().results).toBeNull();
});

it('E09 checks exact fractions, full precision and display rounding for all 915 count pairs', () => {
  for (let correct = 0; correct <= 60; correct++) {
    const h = complete(full.answers, 'BCA'.repeat(20).slice(0, correct));
    const ids = Object.keys(h.attempt().results!.criteria);
    for (const criterion of ids) h.send({ type: 'scoreCriterion', criterion, value: 0 });
    for (let earned = 0; earned <= 14; earned++) {
      if (earned) h.send({ type: 'scoreCriterion', criterion: ids[earned - 1], value: 1 });
      // Hand-reduced full-form percentage has denominator 42.
      const n = 49 * correct + 90 * earned;
      const result = h.attempt().results!;
      expect(result.fraction).toEqual({ numerator: 20 * n, denominator: 840 });
      expect(result.composite).toBe(n / 42);
      expect(displayComposite(result)).toBe((Math.floor((100 * n + 21) / 42) / 100).toFixed(2));
    }
  }
});

it('E09 retains only decisions and recomputes scores from newly supplied answers', () => {
  const answers = structuredClone(full.answers);
  const h = complete(answers, 'B');
  answers.keys[0].key = 'D';
  answers.alignment[0].unit = '5';
  answers.scoring.parts[0].earn_rules[0].id = 'renamed';
  h.send({ type: 'scoreCriterion', criterion: 'A.a-r1', value: 0 });
  expect(h.attempt().results!.mcq.correct).toBe(1);
  const snapshot = h.engine.snapshot();
  expect(snapshot.phase).toEqual({ kind: 'finished' });
  expect(snapshot.attempt).not.toHaveProperty('results');
  expect(snapshot.attempt!.decisions).toEqual({ 'A.a-r1': 0 });
  const other = createEngine(h.deps);
  expect(other.restore(snapshot)).toEqual({ ok: true });
  expect(other.dispatch({ type: 'openResults', answers })).toEqual({ ok: false, reason: 'invalidPayload' });
  expect(other.dispatch({ type: 'openResults', answers: full.answers })).toEqual({ ok: true });
  expect(other.getState().attempt!.results).toEqual(h.attempt().results);
  h.send({ type: 'scoreCriterion', criterion: 'A.a-r1', value: null });
  expect(h.engine.snapshot().attempt!.decisions).toEqual({});
});

it('T19 validates the owner’s decisions before publishing a Results takeover', () => {
  const h = complete(full.answers, 'B');
  const snapshot = h.engine.snapshot();
  h.send({ type: 'setReadOnly', readOnly: true });
  const locked = h.engine.getState();
  const claim = () => h.engine.dispatch({ type: 'continueHere', snapshot, answers: full.answers });
  // This looks like a valid rule ID until it is checked against the rubric.
  snapshot.attempt!.decisions = { 'A.unknown-rule': 1 };
  expect(claim()).toEqual({ ok: false, reason: 'invalidPayload' });
  expect(h.engine.getState()).toBe(locked);
  snapshot.attempt!.decisions = { 'A.a-r1': 0 };
  const phases: string[] = [];
  h.engine.on('phaseChanged', event => phases.push(event.to.kind));
  expect(claim()).toEqual({ ok: true });
  expect(phases).toEqual(['results']);
  expect(h.attempt().results!.criteria['A.a-r1']).toBe(0);
  expect(h.engine.snapshot()).toEqual(snapshot);
});

it('G14 refuses malformed criterion identifiers without coercion', () => {
  const h = complete(full.answers, '');
  const state = h.engine.getState();
  for (const criterion of [{ toString: 1 }, ['A.a-r1'], '__proto__']) {
    expect(h.engine.dispatch({ type: 'scoreCriterion', criterion: criterion as string, value: 1 }))
      .toEqual({ ok: false, reason: 'outOfRange' });
    expect(h.engine.getState()).toBe(state);
  }
});

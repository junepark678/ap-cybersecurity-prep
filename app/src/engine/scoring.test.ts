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
  ['question number', answers => { answers.keys[0].number = 2; }],
  ['alignment', answers => { answers.alignment[0].skill_category = 2; }],
  ['scoring part', answers => { answers.scoring.parts[0].part = 'Z'; }],
  ['point count', answers => { answers.scoring.parts[0].earn_rules.pop(); }],
  ['duplicate criterion', answers => {
    const rules = answers.scoring.parts[0].earn_rules;
    rules[1].id = rules[0].id;
  }]
];
it.each(invalid)('T13 refuses an inconsistent %s before publishing results', (_, mutate) => {
  const h = harness();
  h.start('II');
  h.end();
  const answers = structuredClone(full.answers);
  mutate(answers);
  expect(h.engine.dispatch({ type: 'openResults', answers })).toEqual({ ok: false, reason: 'invalidPayload' });
  expect(h.phase().kind).toBe('finished');
  expect(h.attempt().results).toBeNull();
});

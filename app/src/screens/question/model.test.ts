import { describe, expect, it } from 'vitest';
import { choiceCommand } from '../../engine';
import { full, harness, mini } from '../../testing/session-support';
import { isChooseKey, moveFocus, OPTION_IDS, questionModel, resolveStimulus, scopeId, setSpan } from './model';

describe('the question model (#78)', () => {
  it('has a question only on a Section I question screen', () => {
    const h = harness();
    expect(questionModel(h.engine.getState(), full.pack)).toBeNull();
    h.setup();
    expect(questionModel(h.engine.getState(), full.pack)).toBeNull();
    h.send({ type: 'beginSection' });
    expect(questionModel(h.engine.getState(), full.pack)?.question.number).toBe(1);
    h.send({ type: 'openReview' });
    expect(questionModel(h.engine.getState(), full.pack)).toBeNull();
    const two = harness();
    two.start('II');
    expect(questionModel(two.engine.getState(), full.pack)).toBeNull();
  });

  it('reads the open question, its answer, its mark and the eliminator mode from the engine', () => {
    const h = harness();
    h.start();
    h.send({ type: 'goToQuestion', index: 3 });
    h.send({ type: 'selectOption', question: 4, option: 'C' });
    h.send({ type: 'setMarked', question: 4, marked: true });
    const model = questionModel(h.engine.getState(), full.pack)!;
    expect(model).toMatchObject({
      exam: full.pack.exam, index: 3, selected: 'C', marked: true, eliminatorMode: false, eliminated: [],
      layout: 'single', stimulus: null, dividerRatio: 0.5,
    });
    expect(model.question).toBe(full.pack.section1.questions[3]);
  });

  it('selecting B then C leaves only C; choosing C again clears it (DEC-33)', () => {
    const h = harness();
    h.start();
    const choose = (option: 'A' | 'B' | 'C' | 'D') => h.send(choiceCommand(h.attempt(), 1, option));
    choose('B');
    choose('C');
    expect(h.attempt().questions[1].selected).toBe('C');
    expect(questionModel(h.engine.getState(), full.pack)!.selected).toBe('C');
    choose('C');
    expect(questionModel(h.engine.getState(), full.pack)!.selected).toBeNull();
  });

  it('keeps an answer across Next and Back and across a snapshot restore', () => {
    const h = harness();
    h.start();
    h.send(choiceCommand(h.attempt(), 1, 'D'));
    h.send({ type: 'next' });
    expect(questionModel(h.engine.getState(), full.pack)!.selected).toBeNull();
    h.send({ type: 'back' });
    expect(questionModel(h.engine.getState(), full.pack)!.selected).toBe('D');
    const again = harness();
    expect(again.engine.restore(h.engine.snapshot()).ok).toBe(true);
    expect(questionModel(again.engine.getState(), full.pack)!.selected).toBe('D');
  });

  it('reads this question’s struck choices in A to D order, whatever order they were struck in (#83)', () => {
    const h = harness();
    h.start();
    const model = () => questionModel(h.engine.getState(), full.pack)!;
    expect(model().eliminated).toEqual([]);
    h.send({ type: 'setEliminated', question: 1, option: 'D', eliminated: true });
    h.send({ type: 'setEliminated', question: 1, option: 'B', eliminated: true });
    expect(model().eliminated).toEqual(['B', 'D']);
    h.send({ type: 'setEliminated', question: 1, option: 'D', eliminated: false });
    expect(model().eliminated).toEqual(['B']);
  });

  it('keeps the eliminator mode across questions and each question’s strikes and mark to itself, through a restore (UI-QBAR-07, DEC-36, DEC-37)', () => {
    const h = harness();
    h.start();
    const model = () => questionModel(h.engine.getState(), full.pack)!;
    h.send({ type: 'setPref', key: 'eliminatorMode', value: true });
    h.send({ type: 'setEliminated', question: 1, option: 'B', eliminated: true });
    h.send({ type: 'next' });
    expect(model()).toMatchObject({ index: 1, eliminatorMode: true, eliminated: [], marked: false });
    h.send({ type: 'setMarked', question: 2, marked: true });
    h.send({ type: 'back' });
    expect(model()).toMatchObject({ index: 0, eliminatorMode: true, eliminated: ['B'], marked: false });
    const again = harness();
    expect(again.engine.restore(h.engine.snapshot()).ok).toBe(true);
    expect(questionModel(again.engine.getState(), full.pack)).toMatchObject({ index: 0, eliminatorMode: true, eliminated: ['B'] });
    again.send({ type: 'goToQuestion', index: 1 });
    expect(questionModel(again.engine.getState(), full.pack)).toMatchObject({ marked: true, eliminated: [] });
  });

  it('turning the mode off keeps the strikes; it starts off and ends with Section I (DEC-36)', () => {
    const h = harness();
    h.start();
    const model = () => questionModel(h.engine.getState(), full.pack)!;
    expect(model().eliminatorMode).toBe(false);
    h.send({ type: 'setPref', key: 'eliminatorMode', value: true });
    h.send({ type: 'setEliminated', question: 1, option: 'A', eliminated: true });
    h.send({ type: 'setPref', key: 'eliminatorMode', value: false });
    expect(model()).toMatchObject({ eliminatorMode: false, eliminated: ['A'] });
    h.send({ type: 'setPref', key: 'eliminatorMode', value: true });
    h.end();
    h.send({ type: 'skipBreak' });
    expect(h.attempt().prefs.eliminatorMode).toBe(false);
    expect(questionModel(h.engine.getState(), full.pack), 'Section II draws no question bar').toBeNull();
  });

  it('choosing a struck choice restores and selects it; striking the selected choice clears it (DEC-35)', () => {
    const h = harness();
    h.start();
    const model = () => questionModel(h.engine.getState(), full.pack)!;
    h.send({ type: 'setEliminated', question: 1, option: 'B', eliminated: true });
    h.send(choiceCommand(h.attempt(), 1, 'B'));
    expect(model()).toMatchObject({ selected: 'B', eliminated: [] });
    h.send({ type: 'setEliminated', question: 1, option: 'B', eliminated: true });
    expect(model()).toMatchObject({ selected: null, eliminated: ['B'] });
    // Striking another choice, or Undo, leaves the answer alone; all four may be struck.
    h.send(choiceCommand(h.attempt(), 1, 'C'));
    for (const option of ['A', 'B', 'D'] as const) h.send({ type: 'setEliminated', question: 1, option, eliminated: true });
    h.send({ type: 'setEliminated', question: 1, option: 'B', eliminated: false });
    expect(model()).toMatchObject({ selected: 'C', eliminated: ['A', 'D'] });
    h.send({ type: 'setEliminated', question: 1, option: 'C', eliminated: true });
    h.send({ type: 'setEliminated', question: 1, option: 'B', eliminated: true });
    expect(model()).toMatchObject({ selected: null, eliminated: ['A', 'B', 'C', 'D'] });
  });

  it('resolves an inline stimulus to its question’s scope and a shared one to the set’s scope, title and span (DEC-51)', () => {
    const inline = full.pack.section1.questions[4];
    expect(inline.layout).toBe('single');
    expect(resolveStimulus(inline, full.pack)).toEqual({ scope: 'q5-stimulus', blocks: (inline.stimulus as { blocks: unknown }).blocks, title: null, set: null });
    const set = full.pack.section1.questions[9];
    const ref = (set.stimulus as { ref: string }).ref;
    const shared = full.pack.section1.stimuli.find(s => s.id === ref)!;
    expect(resolveStimulus(set, full.pack)).toEqual({ scope: `stimulus-${ref}`, blocks: shared.blocks, title: shared.title, set: { first: 10, last: 11 } });
    // Every question of a set resolves to the same scope, so the set shares one set of text offsets.
    expect(resolveStimulus(full.pack.section1.questions[10], full.pack)!.scope).toBe(`stimulus-${ref}`);
    expect(resolveStimulus(full.pack.section1.questions[0], full.pack)).toBeNull();
    expect(resolveStimulus({ ...set, stimulus: { ref: 'no-such-set' } }, full.pack)).toBeNull();
    expect(mini.pack.section1.questions.every(q => q.stimulus === null || resolveStimulus(q, mini.pack) !== null)).toBe(true);
  });

  it('spans each set from its first to its last question', () => {
    expect(full.pack.section1.stimuli.map(s => setSpan(s.id, full.pack))).toEqual([{ first: 10, last: 11 }, { first: 20, last: 22 }, { first: 30, last: 33 }]);
    expect(setSpan(mini.pack.section1.stimuli[0].id, mini.pack)).toEqual({ first: 6, last: 8 });
    expect(setSpan('no-such-set', full.pack)).toBeNull();
  });

  it('draws a set question split and every other question single (UI-SPLIT-01)', () => {
    const h = harness();
    h.start();
    const at = (index: number) => { h.send({ type: 'goToQuestion', index }); return questionModel(h.engine.getState(), full.pack)!; };
    for (const question of full.pack.section1.questions) {
      const model = at(question.number - 1);
      const shared = question.stimulus !== null && 'ref' in question.stimulus;
      expect(model.layout, `question ${question.number}`).toBe(shared ? 'split' : 'single');
    }
    // A split question whose stimulus is inline keeps its own scope and has no set label; one whose shared stimulus
    // cannot be resolved falls back to the single column.
    const inline = full.pack.section1.questions[4];
    const pack = { ...full.pack, section1: { ...full.pack.section1, questions: full.pack.section1.questions.map((q, i) =>
      i === 4 ? { ...inline, layout: 'split' as const } : i === 10 ? { ...q, stimulus: { ref: 'no-such-set' } } : q) } } as typeof full.pack;
    h.send({ type: 'goToQuestion', index: 4 });
    expect(questionModel(h.engine.getState(), pack)).toMatchObject({ layout: 'split', stimulus: { scope: 'q5-stimulus', title: null, set: null } });
    h.send({ type: 'goToQuestion', index: 10 });
    expect(questionModel(h.engine.getState(), pack)).toMatchObject({ layout: 'single', stimulus: null });
  });

  it('reads the divider position from the engine: equal halves until moved, then the stored share (DEC-39, DEC-40)', () => {
    const h = harness();
    h.start();
    h.send({ type: 'goToQuestion', index: 9 });
    expect(questionModel(h.engine.getState(), full.pack)!.dividerRatio).toBe(0.5);
    h.send({ type: 'setPref', key: 'dividerRatio', value: 0.35 });
    expect(questionModel(h.engine.getState(), full.pack)!.dividerRatio).toBe(0.35);
    h.send({ type: 'next' });
    expect(questionModel(h.engine.getState(), full.pack)!.dividerRatio).toBe(0.35);
    const again = harness();
    expect(again.engine.restore(h.engine.snapshot()).ok).toBe(true);
    expect(questionModel(again.engine.getState(), full.pack)!.dividerRatio).toBe(0.35);
  });

  it('names every content scope uniquely per question', () => {
    expect(scopeId(12, 'stem')).toBe('q12-stem');
    const ids = full.pack.section1.questions.flatMap(q => ['stem', ...OPTION_IDS.map(o => `option-${o}`)].map(part => scopeId(q.number, part)));
    expect(new Set(ids).size).toBe(ids.length);
  });
});

describe('keyboard movement in the choice group (#78)', () => {
  it('moves with the arrow keys, wrapping at either end, and jumps with Home and End', () => {
    expect(moveFocus('ArrowDown', 0, 4)).toBe(1);
    expect(moveFocus('ArrowRight', 3, 4)).toBe(0);
    expect(moveFocus('ArrowUp', 0, 4)).toBe(3);
    expect(moveFocus('ArrowLeft', 2, 4)).toBe(1);
    expect(moveFocus('Home', 2, 4)).toBe(0);
    expect(moveFocus('End', 0, 4)).toBe(3);
  });

  it('leaves every other key to choosing or to the page', () => {
    for (const key of [' ', 'Enter', 'Tab', 'a', '1', 'Escape', 'PageDown', 'constructor', '__proto__']) expect(moveFocus(key, 1, 4)).toBeNull();
    expect(isChooseKey({ key: ' ', code: 'Space' })).toBe(true);
    expect(isChooseKey({ key: 'Enter', code: 'Enter' })).toBe(true);
    expect(isChooseKey({ key: 'Unidentified', code: 'Space' })).toBe(true);
    expect(isChooseKey({ key: 'ArrowDown', code: 'ArrowDown' })).toBe(false);
  });
});

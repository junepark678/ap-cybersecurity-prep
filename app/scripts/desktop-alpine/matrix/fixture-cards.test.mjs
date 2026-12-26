import assert from 'node:assert/strict';
import test from 'node:test';
import { runInNewContext } from 'node:vm';
import { checkFixtureCards } from './fixture-cards.mjs';

const fixtures = [
  { id: 'fx-mini', title: 'Fixture exam, mini' },
  { id: 'fx-full', title: 'Fixture exam, full' },
  { id: 'cyber/1/fx-paper4', title: 'Synthetic Paper Four' },
  { id: 'cyber/1/fx-branch', title: 'Synthetic Branching Plan' },
  { id: 'cyber/1/fx-math', title: 'Synthetic Math Notation' },
];

function clientFor(fixtures) {
  const cards = fixtures.map(({ id, title, rects = [{}], visible = true }) => ({
    dataset: { exam: id },
    querySelector(selector) {
      assert.equal(selector, '.ExamCard__title');
      return {
        innerText: title,
        getClientRects: () => rects,
        checkVisibility(options) {
          assert.equal(options.checkOpacity, true);
          assert.equal(options.checkVisibilityCSS, true);
          return visible;
        },
      };
    },
  }));
  const document = {
    querySelectorAll(selector) {
      assert.equal(selector, '.ExamList > li');
      return cards;
    },
  };
  return {
    execute(script) {
      const value = runInNewContext(`(function () { ${script} })()`, { document });
      return JSON.parse(JSON.stringify(value));
    },
  };
}

test('accepts the visible fixture cards in ID and title order', async () => {
  const result = await checkFixtureCards(clientFor(fixtures));
  assert.deepEqual(result, { pass: true, cards: fixtures.map(({ id, title }) => [id, title]) });
});

test('rejects a hidden heading even when it still returns the right title', async () => {
  for (const hidden of [{ rects: [] }, { visible: false }]) {
    const result = await checkFixtureCards(clientFor([{ ...fixtures[0], ...hidden }, ...fixtures.slice(1)]));
    assert.equal(result.pass, false);
    assert.equal(result.cards[0], null);
  }
});

test('rejects swapped fixture IDs with the correct titles', async () => {
  const cards = [{ ...fixtures[0], id: fixtures[1].id }, { ...fixtures[1], id: fixtures[0].id }, ...fixtures.slice(2)];
  assert.equal((await checkFixtureCards(clientFor(cards))).pass, false);
});

test('rejects an extra exam card', async () => {
  const cards = [...fixtures, { id: 'exam-1', title: 'Practice Exam 1' }];
  assert.equal((await checkFixtureCards(clientFor(cards))).pass, false);
});

test('rejects reversed fixture card order', async () => {
  assert.equal((await checkFixtureCards(clientFor([...fixtures].reverse()))).pass, false);
});

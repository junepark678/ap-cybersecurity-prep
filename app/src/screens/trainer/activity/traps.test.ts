import { readdirSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { runInNewContext } from 'node:vm';
import { describe, expect, it } from 'vitest';
import { NOW } from '../../../testing/trainer-learners';
import { givenFor } from '../../../testing/trainer-log';
import { prng } from '../../../trainer/simulate/learner';
import type { AnswerEvent, TrainerIndex, TrainerItem, TrainerPack } from '../../../trainer/types';
import type { Answered } from '../skills/history';
import { findTraps, trapsOf } from './traps';

const compiled = resolve(import.meta.dirname, '../../../../e2e/fixtures/trainer/compiled');
const registry: Record<string, unknown> = {};
for (const file of ['index.js', ...readdirSync(resolve(compiled, 'packs')).map(name => `packs/${name}`)]) runInNewContext(readFileSync(resolve(compiled, file), 'utf8'), { self: { APCY_DATA: registry } });
const index = registry['trainer/index'] as TrainerIndex;
const load = async (skill: string) => registry[`trainer/pack/${skill}`] as TrainerPack;
const items = index.packs.flatMap(({ id }) => (registry[`trainer/pack/${id}`] as TrainerPack).items);

const answer = ({ id: item, rev, skill, answer: { kind } }: Pick<TrainerItem, 'id' | 'rev' | 'skill' | 'answer'>, given: string | null, ok: boolean, k = 0): Answered => ({
  id: `${item} ${k}`, t: NOW - 1_000_000 + k, skill, d: 'm', ok, voided: false, repeated: false, reset: false, counts: true, first: true,
  answer: { type: 'answer', item, rev, skill, kind, given, ok, ms: 1000 } as AnswerEvent,
});

/** A question whose wrong options b, c and d have these traps. */
const question = (id: string, ...traps: (string | undefined)[]) => ({
  id, rev: 1, skill: 's', answer: { kind: 'choice', order: 'fixed', options: ['a', 'b', 'c', 'd'].map((option, k) => ({ id: option, correct: !k, content: [], feedback: '', ...k && traps[k - 1] ? { trap: traps[k - 1] } : {} })) },
}) as unknown as TrainerItem;
const sheet = { skill: 's', traps: ['x', 'y'].map(id => ({ id, wrong: `Do ${id}.`, right: '' })) } as unknown as TrainerPack['sheets'][number];
const traps = (questions: TrainerItem[], given: (string | null)[]) => trapsOf(given.map((option, k) => answer(questions[k % questions.length], option, option === 'a', k)), { items: questions as TrainerPack['items'], sheets: [sheet] }, 's');

describe('the mistakes that come back', () => {
  it('are counted as a second count finds them, over 1,000 random learners', async () => {
    let shown = 0;
    for (let seed = 1; seed <= 1000; seed += 1) {
      const random = prng(seed), pool = items.filter(({ skill }) => skill.startsWith(['cy', 'bc', 'sat'][seed % 3]));
      const answers = Array.from({ length: 5 + Math.floor(random() * 60) }, (_, k) => {
        const item = pool[Math.floor(random() * pool.length)], ok = random() < 0.4, counts = random() > 0.1;
        return { ...answer(random() < 0.05 ? { ...item, rev: item.rev + 1 } : item, givenFor(item, ok, random()), ok, k), counts };
      });
      const { traps: found } = await findTraps(answers, index, load);
      for (const { skill, trap, words, fell, chances, last } of found) {
        shown += 1;
        // Every answer that could have been this mistake, asked of the question's own text.
        const could = answers.filter(({ counts, answer: record }) => {
          const item = items.find(({ id, rev }) => id === record!.item && rev === record!.rev);
          return counts && record!.skill === skill && record!.given !== null && !!item && JSON.stringify(item.answer).includes(`"trap":"${trap}"`);
        });
        const made = could.filter(({ ok, answer: record }) => {
          const { answer: key } = items.find(({ id }) => id === record!.item)!;
          return !ok && (key.kind === 'choice' ? key.options.find(({ id }) => id === record!.given)!.trap : key.near.find(({ value }) => value === record!.given)?.trap) === trap;
        });
        expect([fell, chances, last], `seed ${seed} ${skill} ${trap}`).toEqual([made.length, could.length, made[made.length - 1].t]);
        expect(index.packs.some(({ id }) => (registry[`trainer/pack/${id}`] as TrainerPack).sheets.some(({ skill: of, traps: named }) => of === skill && named.some(({ id: name, wrong }) => name === trap && wrong === words)))).toBe(true);
        expect(fell).toBeGreaterThanOrEqual(2);
      }
    }
    expect(shown).toBeGreaterThan(100);
  }, 60_000);

  it('are shown only where a trap takes more than its part of the wrong options', () => {
    const plain = [question('1', 'x', 'y', undefined)];
    // Six wrong answers spread over three options say nothing; six on one of them do.
    expect(traps(plain, ['b', 'c', 'd', 'b', 'c', 'd'])).toEqual([]);
    expect(traps(plain, ['b', 'b', 'b', 'a', 'b', 'b', 'b'])).toEqual([expect.objectContaining({ trap: 'x', words: 'Do x.', fell: 6, chances: 7 })]);
    // Where every wrong option is the same trap, any mistake is that trap.
    expect(traps([question('1', 'x', 'x', 'x')], ['b', 'c', 'd', 'b', 'b', 'b'])).toEqual([]);
    expect(traps(plain, ['b', 'a', 'a'])).toEqual([]);
  });

  it('do not count "I don’t know", an option that is gone, or a question that has changed', () => {
    const plain = [question('1', 'x', 'y', undefined)];
    expect(traps(plain, ['b', 'b', 'b', null, null])).toEqual([expect.objectContaining({ fell: 3, chances: 3 })]);
    expect(traps(plain, ['b', 'b', 'b', 'z'])).toEqual([expect.objectContaining({ fell: 3, chances: 4 })]);
    const changed = plain.map(item => ({ ...item, rev: 2 })) as TrainerPack['items'];
    expect(trapsOf(['b', 'b', 'b'].map((option, k) => answer(plain[0], option, false, k)), { items: changed, sheets: [sheet] }, 's')).toEqual([]);
  });

  it('load only the packs of skills with two wrong answers, one after the other, and stop when the page is left', async () => {
    const wrong = (skill: string, count: number) => Array.from({ length: count }, (_, k) => { const item = items.find(of => of.skill === skill)!; return answer(item, givenFor(item, false, 0.5), false, k); });
    const answers = [...wrong('cy-3-4', 3), ...wrong('bc-u3-chain', 2), ...wrong('sat-m-a-01', 1)], asked: string[] = [];
    let open = 0;
    const slow = async (skill: string) => { asked.push(skill); open += 1; expect(open).toBe(1); await Promise.resolve(); open -= 1; return load(skill); };
    await findTraps(answers, index, slow);
    expect(asked).toEqual(['cy-3-4', 'bc-u3-chain']);
    asked.length = 0;
    await findTraps(answers, index, slow, () => asked.length === 0);
    expect(asked).toEqual(['cy-3-4']);
  });

  it('say so when a pack cannot be opened, and still give the rest', async () => {
    const item = items.find(({ skill }) => skill === 'cy-3-4')!, answers = [0, 1].map(k => answer(item, givenFor(item, false, 0.5), false, k));
    expect(await findTraps(answers, index, () => Promise.reject(new Error('gone')))).toEqual({ traps: [], failed: true });
  });
});

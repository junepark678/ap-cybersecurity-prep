import { describe, expect, it } from 'vitest';
import { CommitQueue, MAX_WAITING_COMMITS, type Inputs, type Outputs } from './evaluation';

/**
 * The commit queue on its own (#347, R13): the workspace's held evaluation is workspace.test.ts. Inputs here are keys
 * only; the queue never reads their rows.
 */
const inputs = (key: string): Inputs => ({ key, expressions: [], angle: 'radians' });
const answer = (label: string): Outputs => new Map([[label, { id: label, kind: 'expression', result: { value: 1 } }]]);

function queue() {
  const commits = new CommitQueue();
  const settled: string[] = [];
  const missed: string[] = [];
  const add = (key: string, row: string, known: Outputs | null = null) =>
    commits.add(inputs(key), row, known, outputs => settled.push(`${row}:${key}:${[...outputs.keys()].join()}`),
      reason => missed.push(`${row}:${key}:${reason}`));
  return { commits, settled, missed, add };
}

describe('the commit queue (#347)', () => {
  it('adds nothing for a repeat of the newest waiting commit, however often, so held Enters cannot pile up (R13)', () => {
    const { commits, settled, add } = queue();
    add('A', 'r1');
    for (let press = 0; press < 4000; press += 1) add('B', 'r2', answer('b'));
    expect(commits.size).toBe(2);
    // The same inputs from another row are another commit; then that row's repeats add nothing either.
    for (let press = 0; press < 4000; press += 1) add('B', 'r3', answer('b'));
    expect(commits.size).toBe(3);
    commits.resolve('A', answer('a'));
    expect(settled).toEqual(['r1:A:a', 'r2:B:b', 'r3:B:b']);
    expect(commits.size).toBe(0);
  });

  it('settles a known answer at once when nothing older waits, without queueing it', () => {
    const { commits, settled, add } = queue();
    add('A', 'r1', answer('a'));
    add('A', 'r1', answer('a'));
    expect(settled).toEqual(['r1:A:a', 'r1:A:a']);
    expect(commits.size).toBe(0);
  });

  it('shares one computation among commits of the same inputs and settles them in Enter order', () => {
    const { commits, settled, add } = queue();
    add('A', 'r1');
    add('B', 'r2');
    add('A', 'r3');
    expect(commits.next()?.key).toBe('A');
    commits.resolve('B', answer('b'));
    expect(settled).toEqual([]);
    expect(commits.next()?.key).toBe('A');
    commits.resolve('A', answer('a'));
    expect(settled).toEqual(['r1:A:a', 'r2:B:b', 'r3:A:a']);
    expect(commits.next()).toBeNull();
  });

  it('drops a failed commit in its turn, unsettled, without holding back the ones after it', () => {
    const { commits, settled, add } = queue();
    add('A', 'r1');
    add('B', 'r2');
    commits.resolve('B', answer('b'));
    commits.resolve('A', 'failed');
    expect(settled).toEqual(['r2:B:b']);
    expect(commits.size).toBe(0);
  });

  it.each([
    ['still computing', null],
    ['already answered', answer('retry')]
  ])('takes a repeat of a failed commit as a retry, settled in its turn, when the retry is %s (R15)', (_, known) => {
    const { commits, settled, add } = queue();
    add('A', 'r1');
    add('B', 'r1');
    commits.resolve('B', 'failed');
    expect(commits.size).toBe(2);
    add('B', 'r1', known);
    expect(commits.size).toBe(3);
    if (!known) {
      expect(commits.next()?.key).toBe('A');
      commits.resolve('B', answer('retry'));
    }
    commits.resolve('A', answer('a'));
    expect(settled).toEqual(['r1:A:a', 'r1:B:retry']);
    expect(commits.size).toBe(0);
  });

  it(`keeps at most ${MAX_WAITING_COMMITS} commits waiting: past that the oldest is dropped, and its inputs are not computed`, () => {
    const { commits, settled, add } = queue();
    for (let index = 0; index <= MAX_WAITING_COMMITS; index += 1) add(`K${index}`, `r${index}`);
    expect(commits.size).toBe(MAX_WAITING_COMMITS);
    expect(commits.next()?.key).toBe('K1');
    for (let index = 0; index <= MAX_WAITING_COMMITS; index += 1) commits.resolve(`K${index}`, answer('x'));
    expect(settled).toHaveLength(MAX_WAITING_COMMITS);
    expect(settled[0]).toBe('r1:K1:x');
    expect(commits.size).toBe(0);
    // A dropped commit's inputs stay computed when a later commit still needs them.
    add('S', 'r1');
    for (let index = 0; index < MAX_WAITING_COMMITS; index += 1) add('S', `s${index}`);
    expect(commits.next()?.key).toBe('S');
  });

  it('tells each commit that will never settle why, in its turn: a failed computation, or a drop past the cap (#350)', () => {
    const { commits, settled, missed, add } = queue();
    add('A', 'r1');
    add('B', 'r2');
    add('C', 'r3');
    commits.resolve('B', 'failed');
    // B waits behind A: it is said to have failed in its turn, not before.
    expect(missed).toEqual([]);
    commits.resolve('A', answer('a'));
    expect(settled).toEqual(['r1:A:a']);
    expect(missed).toEqual(['r2:B:failed']);
    for (let index = 0; index < MAX_WAITING_COMMITS; index += 1) add(`D${index}`, 'r4');
    // C and the sixteen after it: one past the cap, so the oldest, C, is dropped at once.
    expect(missed).toEqual(['r2:B:failed', 'r3:C:dropped']);
    // Clearing (the workspace unmounting) tells no one.
    commits.clear();
    expect(missed).toHaveLength(2);
  });

  it('says whether commits were waiting for inputs it resolves, settled at once or still behind older ones (#350)', () => {
    const { commits, missed, add } = queue();
    // Nothing committed these inputs: the failure is the rows' alone to say.
    expect(commits.resolve('X', 'failed')).toBe(false);
    add('A', 'r1');
    add('B', 'r2');
    // B waits behind A, and says its failure in its turn; A settles at once once answered.
    expect(commits.resolve('B', 'failed')).toBe(true);
    expect(missed).toEqual([]);
    expect(commits.resolve('A', answer('a'))).toBe(true);
    expect(missed).toEqual(['r2:B:failed']);
    // A commit at the head, failed, is told at once, and still counts.
    add('C', 'r3');
    expect(commits.resolve('C', 'failed')).toBe(true);
    expect(missed).toEqual(['r2:B:failed', 'r3:C:failed']);
    // Resolved already: nothing waits for it any longer.
    expect(commits.resolve('C', 'failed')).toBe(false);
  });
});

import type { NextPick, Pick } from '../../src/trainer/types';

export { findItem } from '../../src/trainer/picker';

// Stands in for the picker of the set controller, so that a test names the questions: `?ask=` lists their ids in order,
// and `why` gives the reason. When all are asked, nothing is left, as with the real one.
const params = new URLSearchParams(location.search);
const asked = (params.get('ask') ?? '').split(',');
const why = (params.get('why') ?? 'weak') as Pick['why'];

export const nextPick: NextPick = (_state, index, _plan, done) => {
  if (done.length >= asked.length) return null;
  const item = asked[done.length];
  const [skill, pool] = Object.entries(index.pools).find(([, entries]) => entries.some(({ id }) => id === item))!;
  return { item, rev: pool.find(({ id }) => id === item)!.rev, skill, why };
};

// Every message of the Sync page and the packs page has a row in the guide's troubleshooting tables (#557).
import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { packsText, refusalText } from './trainer-packs';
import { startText } from './trainer-start';
import { syncDetails, syncStates, syncText } from './trainer-sync';

/** Words of those pages that explain them or label a button, and report no state. Any other sentence needs a row. */
const EXPLAINS = new Set([
  'programsNote', 'programsAsk', 'datesNote', 'offHow', 'sharedText', 'notSharedText', 'apps', 'linux', 'android',
  'refusedText', 'chosen', 'readyMeans', 'writeAllText', 'stopText', 'lead', 'choosing', 'writingAll',
]);
const sentences = (text: object): string[] => Object.entries(text)
  .filter(([key, value]) => !EXPLAINS.has(key) && typeof value === 'string' && /[.…]$/.test(value))
  .map(([, value]) => value as string);

const messages = [
  ...Object.values(syncStates).map(({ words }) => words),
  ...Object.values(syncDetails),
  ...sentences(syncText),
  ...sentences(packsText),
  // The last two are not refusals: they word the `{where}` of one.
  ...Object.entries(refusalText).filter(([key]) => !key.startsWith('question')).map(([, value]) => value),
  startText.packMissing,
];

describe('the Trainer guide', () => {
  const guide = readFileSync(new URL('../../../docs/trainer.md', import.meta.url), 'utf8');
  const troubles = guide.split('\n## When something looks wrong\n')[1].split('\n## ')[0];
  const rows = new Set(troubles.split('\n').filter(line => line.startsWith('| ')).map(line => line.split(' | ')[0].slice(2)));

  it('has a troubleshooting row for every state message, in the app’s words', () => {
    expect(messages.map(message => message.replace(/\{\w+\}/g, '…')).filter(message => !rows.has(message))).toEqual([]);
  });
});

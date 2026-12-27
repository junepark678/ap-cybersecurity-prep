// Every message of the Trainer's pages that reports a state has a row in the guide's troubleshooting tables (#557).
import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { trainerText } from './trainer';
import { goalsText } from './trainer-goals';
import { licencesText } from './trainer-licences';
import { nextText } from './trainer-next';
import { packsText, refusalText } from './trainer-packs';
import { numbersText } from './trainer-progress';
import { setText } from './trainer-set';
import { sheetText } from './trainer-sheets';
import { skillsText } from './trainer-skills';
import { startText } from './trainer-start';
import { syncDetails, syncStates, syncText } from './trainer-sync';

/**
 * Sentences that need no row: they say how to answer, warn before something, or ask for a moment. Every other sentence of
 * these catalogues needs one, so a new message fails here until it has a row or is named below.
 */
const PLAIN: [text: object, keys: string][] = [
  [syncText, 'unsyncedHow choosing writingAll'],
  [packsText, ''],
  [trainerText, 'opening'],
  [setText, 'saving loading chooseFirst typeFirst notANumber tooLong'],
  [sheetText, 'loading starting'],
  [goalsText, 'noneOn mocksReading mocksUsing resetWill'],
  [skillsText, 'opening'],
  [numbersText, 'mistakesLooking'],
  [startText, 'resuming'],
  [nextText, ''],
  [licencesText, 'opening openingText'],
];
const sentences = PLAIN.flatMap(([text, keys]) => {
  const exempt = new Set(keys.split(' '));
  return Object.entries(text).filter(([key, value]) => !exempt.has(key) && typeof value === 'string' && /[.…]$/.test(value))
    .map(([, value]) => value as string);
});

const messages = [
  ...Object.values(syncStates).map(({ words }) => words),
  ...Object.values(syncDetails),
  ...sentences,
  // The last two are not refusals: they word the `{where}` of one.
  ...Object.entries(refusalText).filter(([key]) => !key.startsWith('question')).map(([, value]) => value),
];

const quoted = (message: string) => message.replace(/\{\w+\}/g, '…');
/** All that the pages can say, for the rows of messages that are gone. */
const everything = new Set([...messages, ...PLAIN.flatMap(([text]) => Object.values(text).filter(value => typeof value === 'string'))].map(quoted));

describe('the Trainer guide', () => {
  const guide = readFileSync(new URL('../../../docs/trainer.md', import.meta.url), 'utf8');
  const troubles = guide.split('\n## When something looks wrong\n')[1].split('\n## ')[0];
  // One row may answer several messages, with a line break between them.
  const rows = new Set(troubles.split('\n').filter(line => line.startsWith('| ')).flatMap(line => line.split(' | ')[0].slice(2).split('<br>')));

  it('has a troubleshooting row for every state message, in the app’s words', () => {
    expect(messages.map(quoted).filter(message => !rows.has(message))).toEqual([]);
  });

  it('has no row for a message that no page says', () => {
    expect([...rows].filter(row => !everything.has(row) && row !== 'The Trainer says' && row !== '---')).toEqual([]);
  });
});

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
 * Sentences that need no row: they explain a page, say how to answer, or tell the learner about their own work. Every
 * other sentence of these catalogues needs one, so a new message fails here until it has a row or is named below.
 */
const EXPLAINS: [text: object, keys: string][] = [
  [syncText, 'programsNote programsAsk datesNote offHow sharedText notSharedText apps linux android refusedText chosen readyMeans unsyncedHow writeAllText stopText lead choosing writingAll'],
  [packsText, 'lead'],
  [trainerText, 'opening homeLead'],
  [setText, 'saving loading formatPlain formatPlaces formatSat chooseFirst typeFirst notANumber tooLong flagged keys keysTyped'],
  [sheetText, 'loading tryFirst checksAbout checksDone sessionAbout pausedAbout soFar noMatch about yourTrap starting noSkill moreAbout spareAbout'],
  [goalsText, 'lead elsewhereWhy waiting waitingGoOn noneOn placementLead placementCounts placementMeans placementMeansNoMiss '
    + 'starsLead mocksWhy mocksLead mocksSafe mocksFor mocksReading mocksNone mocksUsing mocksDone resetLead resetKeeps '
    + 'resetMocks resetNone resetWill resetWillSkill resetDone resetDoneOne'],
  [skillsText, 'allNew noAnswers fewAnswers basis basisGroup dueMissed dueBreak dueClock nextToday nextTomorrow nextDays noQuestions '
    + 'opening gone stillCounts voided changed optionGone typed noneAnswered stillNew activityEmpty exportAbout exportSent'],
  [numbersText, 'empty noneRecent like likeSkill fewHelp firstDay periods periodsOneDay period weakNone weakUnknown gives timeBefore timeFew timeAbout '
    + 'mistakesLooking mistakesNone fell fellRecent keptAbout keptNone skillsAbout'],
  [startText, 'resuming firstSet nothingDue nothingDueOrWeak firstSetIn firstSetChosen nothingDueIn nothingDueOrWeakIn nextLater nextTomorrow nextDays'],
  [nextText, 'about news lead'],
  [licencesText, 'lead appImage opening openingText'],
];
const sentences = EXPLAINS.flatMap(([text, keys]) => {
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

describe('the Trainer guide', () => {
  const guide = readFileSync(new URL('../../../docs/trainer.md', import.meta.url), 'utf8');
  const troubles = guide.split('\n## When something looks wrong\n')[1].split('\n## ')[0];
  // One row may answer several messages, with a line break between them.
  const rows = new Set(troubles.split('\n').filter(line => line.startsWith('| ')).flatMap(line => line.split(' | ')[0].slice(2).split('<br>')));

  it('has a troubleshooting row for every state message, in the app’s words', () => {
    expect(messages.map(message => message.replace(/\{\w+\}/g, '…')).filter(message => !rows.has(message))).toEqual([]);
  });
});

import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { fill, programNames, trainerText } from './trainer';
import { chooseText, unitNames } from './trainer-choose';
import { goalsText } from './trainer-goals';
import { licencesText } from './trainer-licences';
import { comingText, nextText } from './trainer-next';
import { packsText } from './trainer-packs';
import { numbersText } from './trainer-progress';
import { reasonText, setText } from './trainer-set';
import { sheetText } from './trainer-sheets';
import { bandNames, levelNames, skillsText } from './trainer-skills';
import { startText } from './trainer-start';
import { syncDetails, syncStates, syncText } from './trainer-sync';

describe('the Trainer words (#531)', () => {
  const states = Object.values(syncStates).flatMap(state => Object.values<string>(state));
  const { flagReasons, ...set } = setText;
  const { needs, ...sheets } = sheetText;
  const { columns, ...numbers } = numbersText;
  const { other, ...next } = nextText;
  const words: string[] = [...Object.values({ ...trainerText, ...startText, ...set, ...flagReasons, ...reasonText, ...bandNames, ...levelNames, ...skillsText, ...goalsText, ...licencesText, ...packsText, ...chooseText, ...next, ...other, ...comingText }), ...Object.values(sheets), ...Object.values(numbers), ...Object.values(columns), ...Object.values(needs), ...Object.values(syncText).flat(), ...states, ...Object.values(syncDetails), ...Object.values(programNames), ...Object.values(unitNames)];

  it('carry no owner mark; `apcy guard` refuses the spelled-out ones', () => {
    expect(words.filter(value => /\b(?:AP|SAT|PSAT)\b/.test(value))).toEqual([]);
  });

  it('never call the area or a sitting "practice", which names another feature', () => {
    // The verb on a button is no name.
    expect(words.filter(value => /practi[cs]e/i.test(value))).toEqual([skillsText.practise, chooseText.goAll, chooseText.goOne, chooseText.go, numbersText.practiseOne, numbersText.practise]);
  });

  it('give no score, prediction or streak, and a percentage only of right answers', () => {
    expect(words.filter(value => /%/.test(value))).toEqual([numbersText.shareCount, numbersText.like, numbersText.likeSkill]);
    expect(words.filter(value => /\b(?:score|percent|predict|streak|grade|rank)/i.test(value))).toEqual([]);
  });

  it('name the numbered units as the study plan does, and no other', () => {
    const plan = readFileSync(new URL('../../../study-bc/plan.md', import.meta.url), 'utf8');
    expect(Object.entries(unitNames)).toEqual([...plan.matchAll(/^(\d+)\. \[(.+?)\]\(guides/gm)].map(([, n, name]) => [`bc-u${n}`, name]));
    const { skills } = JSON.parse(readFileSync(new URL('../../../trainer/skills.json', import.meta.url), 'utf8')) as { skills: { group: string; group_title: string }[] };
    expect([...new Set(skills.filter(({ group_title: title }) => /^Unit \d+$/.test(title)).map(({ group }) => group))]).toEqual(Object.keys(unitNames));
  });

  it('fill their places, and show a place that has no value', () => {
    expect(fill(startText.start, { minutes: 5 })).toBe('Start 5 minutes');
    expect(fill(startText.start, {})).toBe('Start {minutes} minutes');
  });
});

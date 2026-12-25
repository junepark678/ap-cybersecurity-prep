import { describe, expect, it } from 'vitest';
import { fill, trainerText } from './trainer';
import { bandNames, levelNames, programNames, skillsText } from './trainer-skills';
import { startText } from './trainer-start';

describe('the Trainer words (#531)', () => {
  const words = Object.values({ ...trainerText, ...startText, ...bandNames, ...levelNames, ...programNames, ...skillsText });

  it('carry no owner mark; `apcy guard` refuses the spelled-out ones', () => {
    expect(words.filter(value => /\b(?:AP|SAT|PSAT)\b/.test(value))).toEqual([]);
  });

  it('never call the area or a sitting "practice", which names another feature', () => {
    // The verb on a skill's button is no name.
    expect(words.filter(value => /practi[cs]e/i.test(value))).toEqual([skillsText.practise]);
  });

  it('give no score, percentage, prediction or streak', () => {
    expect(words.filter(value => /%|\b(?:score|percent|predict|streak|grade|rank)/i.test(value))).toEqual([]);
  });

  it('fill their places, and show a place that has no value', () => {
    expect(fill(startText.start, { minutes: 5 })).toBe('Start 5 minutes');
    expect(fill(startText.start, {})).toBe('Start {minutes} minutes');
  });
});

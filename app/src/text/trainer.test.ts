import { describe, expect, it } from 'vitest';
import { fill, trainerText } from './trainer';
import { reasonText, setText } from './trainer-set';
import { startText } from './trainer-start';
import { programNames, syncDetails, syncStates, syncText } from './trainer-sync';

describe('the Trainer words (#531)', () => {
  const states = Object.values(syncStates).flatMap(state => Object.values<string>(state));
  const { flagReasons, ...set } = setText;
  const words: string[] = [...Object.values({ ...trainerText, ...startText, ...set, ...flagReasons, ...reasonText }), ...Object.values(syncText).flat(), ...states, ...Object.values(syncDetails), ...Object.values(programNames)];

  it('carry no owner mark; `apcy guard` refuses the spelled-out ones', () => {
    expect(words.filter(value => /\b(?:AP|SAT|PSAT)\b/.test(value))).toEqual([]);
  });

  it('never call the area or a sitting "practice", which names another feature', () => {
    expect(words.filter(value => /practi[cs]e/i.test(value))).toEqual([]);
  });

  it('fill their places, and show a place that has no value', () => {
    expect(fill(startText.start, { minutes: 5 })).toBe('Start 5 minutes');
    expect(fill(startText.start, {})).toBe('Start {minutes} minutes');
  });
});

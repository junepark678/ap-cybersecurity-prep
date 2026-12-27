import { describe, expect, it } from 'vitest';
import { afterChoice, afterStrike, strikeKeys, strikeMode, strikes } from './strike';

describe('striking a choice out', () => {
  it('keeps to the exam’s rule: choosing brings a struck choice back, and striking the chosen one takes the choice back', () => {
    expect(afterChoice({ selected: 'a', struck: ['b', 'c'] }, 'b')).toEqual({ selected: 'b', struck: ['c'] });
    expect(afterChoice({ selected: null, struck: ['b'] }, 'a')).toEqual({ selected: 'a', struck: ['b'] });
    expect(afterStrike({ selected: 'a', struck: ['b'] }, 'a', true)).toEqual({ selected: null, struck: ['b', 'a'] });
    expect(afterStrike({ selected: 'a', struck: ['b'] }, 'c', true)).toEqual({ selected: 'a', struck: ['b', 'c'] });
    expect(afterStrike({ selected: 'a', struck: ['b', 'c'] }, 'b', false)).toEqual({ selected: 'a', struck: ['c'] });
    // Struck twice, it is struck once.
    expect(afterStrike({ selected: null, struck: ['b'] }, 'b', true)).toEqual({ selected: null, struck: ['b'] });
  });

  it('remembers what is struck in the questions that were last open, and no more', () => {
    strikes.keep('one', ['a']);
    strikes.keep('two', ['b', 'c']);
    expect(strikes.of('one')).toEqual(['a']);
    expect(strikes.of('other')).toEqual([]);
    strikes.keep('one', []);
    expect(strikes.of('one')).toEqual([]);
    for (let n = 0; n < 12; n++) strikes.keep(`q${n}`, ['a']);
    expect(strikes.of('two'), 'the oldest give way').toEqual([]);
    expect(strikes.of('q11')).toEqual(['a']);
    expect(strikes.of('q4')).toEqual(['a']);
    expect(strikes.of('q3')).toEqual([]);
  });

  it('holds the mode for as long as the app is open where the phone keeps nothing', () => {
    expect(strikeMode.on()).toBe(false);
    strikeMode.set(true);
    expect(strikeMode.on()).toBe(true);
    strikeMode.set(false);
    expect(strikeMode.on()).toBe(false);
  });

  it('hands the exam’s keys to the question that took them, and to none after it gave them back', () => {
    const pressed: unknown[] = [];
    expect(strikeKeys.question()).toBeNull();
    strikeKeys.press('mode');
    const first = strikeKeys.take('q1', press => pressed.push(['q1', press]));
    expect(strikeKeys.question()).toBe('q1');
    strikeKeys.press(2);
    // The next question takes them before the one that leaves gives them back: that must not take them from it.
    const second = strikeKeys.take('q2', press => pressed.push(['q2', press]));
    first();
    expect(strikeKeys.question()).toBe('q2');
    strikeKeys.press('mode');
    second();
    expect(strikeKeys.question()).toBeNull();
    strikeKeys.press(0);
    expect(pressed).toEqual([['q1', 2], ['q2', 'mode']]);
  });
});

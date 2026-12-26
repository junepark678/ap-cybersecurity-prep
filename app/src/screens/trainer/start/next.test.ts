import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { runInNewContext } from 'node:vm';
import { describe, expect, it } from 'vitest';
import { fakeEventLog, fakeLearner } from '../../../trainer/fakes';
import type { SetPlan, TrainerIndex } from '../../../trainer/types';
import { keepChoice, type Note } from './choice';
import { goOnWords, nextSet } from './next';

const registry: Record<string, unknown> = {};
runInNewContext(readFileSync(resolve(import.meta.dirname, '../../../../e2e/fixtures/trainer/compiled/index.js'), 'utf8'), { self: { APCY_DATA: registry } });
const index = registry['trainer/index'] as TrainerIndex;
const state = fakeLearner(index), log = fakeEventLog();
state.prefs.minutes = 10;
function memory(): Note { let held: string | null = null; return { read: () => held, write: text => { held = text; } }; }
const after = (plan: Partial<SetPlan>): SetPlan => ({ set: 'a'.repeat(32), mode: 'quick', minutes: 2, program: null, skills: [], ...plan });

describe('the set that is offered next', () => {
  it('is of what was chosen, at the length that is remembered or named', () => {
    const note = memory();
    expect(nextSet(state, index, log.lines(), note)).toEqual({ mode: 'quick', minutes: 10, program: null, skills: [] });
    keepChoice(note, log.lines(), 5, { program: 'sat-rw', skills: [] });
    expect(nextSet(state, index, log.lines(), note)).toEqual({ mode: 'quick', minutes: 10, program: 'sat-rw', skills: [] });
    expect(nextSet(state, index, log.lines(), note, { minutes: 20 })).toMatchObject({ minutes: 20, program: 'sat-rw' });
  });

  it('is what is chosen by the end of a set, not what that set began with', () => {
    const note = memory();
    expect(nextSet(state, index, log.lines(), note, { after: after({}) })).toEqual({ mode: 'quick', minutes: 2, program: null, skills: [] });
    keepChoice(note, log.lines(), 5, { program: null, skills: ['cy-3-4', 'bc-u3-chain'] });
    const then = nextSet(state, index, log.lines(), note, { after: after({}) });
    expect({ ...then, skills: [...then.skills].sort() }).toEqual({ mode: 'quick', minutes: 2, program: null, skills: ['bc-u3-chain', 'cy-3-4'] });
  });

  it('is another of the same kind after a set, and what was chosen after a placement', () => {
    const note = memory();
    keepChoice(note, log.lines(), 5, { program: 'sat-rw', skills: [] });
    const skill = after({ mode: 'skill', skills: ['cy-3-4'] }), placement = after({ mode: 'placement', program: 'cy' });
    const again = nextSet(state, index, log.lines(), note, { after: skill });
    expect(again).toEqual({ mode: 'skill', minutes: 2, program: null, skills: ['cy-3-4'] });
    expect(goOnWords(skill, again)).toBe('Another 2 minutes');
    const first = nextSet(state, index, log.lines(), note, { after: placement });
    expect(first).toEqual({ mode: 'quick', minutes: 10, program: 'sat-rw', skills: [] });
    expect(goOnWords(placement, first)).toBe('Start 10 minutes');
  });
});

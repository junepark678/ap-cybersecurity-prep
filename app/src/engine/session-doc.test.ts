import { readFileSync, readdirSync } from 'node:fs';
import { expect, expectTypeOf, it } from 'vitest';
import { full } from '../testing/session-support';
import { sessionFixtures } from '../testing/session-fixtures';
import type { Command, EngineEvent, Phase, RejectReason } from './index';

const doc = readFileSync(new URL('../../../docs/app/session.md', import.meta.url), 'utf8');
const table = doc.slice(doc.indexOf('## Transition'), doc.indexOf('## Clock'));
const named = (name: string) => doc.includes('`' + name + '`');
const rows = [...table.matchAll(/^\| ([TCEG]\d\d) \|/gm)].map(m => m[1]);

it('links each transition, clock, edit and guard row to a named test in both directions', () => {
  const files = readdirSync(new URL('.', import.meta.url)).filter(name => name.endsWith('.test.ts'));
  const tests = files.map(name => readFileSync(new URL(name, import.meta.url), 'utf8')).join('\n');
  const titles = [...tests.matchAll(/(?:\bit|\))\('((?:[TCEG]\d\d )+)/g)].map(m => m[1].trim());
  const ids = new Set(titles.flatMap(title => title.split(' ')));
  expect(rows.sort()).toEqual([...ids].sort());
  for (const prefix of ['T', 'C', 'E', 'G']) {
    const group = rows.filter(id => id[0] === prefix);
    expect(group.length).toBeGreaterThan(0);
    expect(group).toEqual(group.map((_, i) => prefix + String(i + 1).padStart(2, '0')));
  }
});

it('covers every command in the tables and lists all phases, events and refusals', () => {
  const commands = ['openSetup', 'cancelSetup', 'startAttempt', 'beginSection', 'goToQuestion', 'next', 'back', 'openReview',
    'endSection', 'selectOption', 'clearOption', 'setEliminated', 'setMarked', 'setAnnotations', 'setResponse', 'setTimerHidden',
    'dismissFiveMinuteNotice', 'setPref', 'startUnscheduledBreak', 'endUnscheduledBreak', 'skipBreak', 'resumeAfterBreak',
    'exitToHome', 'openResults', 'scoreCriterion', 'tick', 'setReadOnly', 'continueHere'] as const;
  const phases = ['home', 'setup', 'sectionIntro', 'question', 'review', 'unscheduledBreak', 'break', 'finished', 'results'] as const;
  const events = ['changed', 'phaseChanged', 'positionChanged', 'answerChanged', 'eliminationChanged', 'markChanged',
    'annotationsChanged', 'responseChanged', 'timerChanged', 'fiveMinuteReached', 'timeUp', 'breakEnded', 'prefChanged',
    'scoreChanged', 'commandRejected'] as const;
  const reasons = ['wrongPhase', 'outOfRange', 'sectionLocked', 'notAllowedByOptions', 'needsConfirmation',
    'timeExpired', 'readOnly', 'invalidPayload'] as const;
  expectTypeOf<typeof commands[number]>().toEqualTypeOf<Command['type']>();
  expectTypeOf<typeof phases[number]>().toEqualTypeOf<Phase['kind']>();
  expectTypeOf<typeof events[number]>().toEqualTypeOf<EngineEvent['type']>();
  expectTypeOf<typeof reasons[number]>().toEqualTypeOf<RejectReason>();
  expect(commands.filter(name => !table.includes('`' + name + '`'))).toEqual([]);
  expect([...phases, ...events, ...reasons].filter(name => !named(name))).toEqual([]);
});

it('lists snapshot, section, question, editor, timer, break, preference and option fields', () => {
  const { fresh, sectionII } = sessionFixtures(full.pack);
  const a = sectionII.attempt!;
  const docB = a.responses.B;
  const fields = [sectionII, sectionII.phase, a, a.sections.I, a.sections.I.timer, fresh.attempt!.sections.I.timer,
    a.questions[1], a.break, a.prefs, a.options, docB, docB.paragraphs[0], docB.paragraphs[0].runs[0]];
  const names = new Set([...fields.flatMap(Object.keys), 'extendedMinutes', 'returnTo']);
  expect([...names].filter(name => !named(name))).toEqual([]);
});

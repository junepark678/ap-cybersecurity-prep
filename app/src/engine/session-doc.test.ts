// docs/app/session.md must list every state, command, event, refusal and snapshot field the engine
// has, and every transition and guard row must have a test named by its id.
import { readFileSync, readdirSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { EVENT_TYPES, harness } from '../testing/engine-harness';
import { DEFAULT_OPTIONS } from './validate';

const docPath = new URL('../../../docs/app/session.md', import.meta.url);
const doc = readFileSync(docPath, 'utf8');
const tests = readdirSync(new URL('.', import.meta.url)).filter((name) => name.endsWith('.test.ts'))
  .map((name) => readFileSync(new URL(name, import.meta.url), 'utf8')).join('\n');
const ticked = (name: string) => doc.includes(`\`${name}\``);

/** Ids in the first column of a table row, e.g. `| T07 |`. */
const rowIds = (prefix: string) => [...doc.matchAll(new RegExp(`^\\| (${prefix}\\d\\d) \\|`, 'gm'))].map((m) => m[1]);

const COMMANDS = ['openSetup', 'cancelSetup', 'startAttempt', 'beginSection', 'goToQuestion', 'next', 'back', 'openReview',
  'endSection', 'selectOption', 'clearOption', 'setEliminated', 'setMarked', 'setAnnotations', 'setResponse', 'setTimerHidden',
  'dismissFiveMinuteNotice', 'setPref', 'startUnscheduledBreak', 'endUnscheduledBreak', 'skipBreak', 'resumeAfterBreak',
  'exitToHome', 'openResults', 'scoreCriterion', 'tick', 'setReadOnly', 'continueHere'] as const;
const PHASES = ['home', 'setup', 'sectionIntro', 'question', 'review', 'unscheduledBreak', 'break', 'finished', 'results'];
const REASONS = ['wrongPhase', 'outOfRange', 'sectionLocked', 'notAllowedByOptions', 'needsConfirmation', 'timeExpired',
  'readOnly', 'invalidPayload', 'timerForcedVisible'];

describe('docs/app/session.md', () => {
  it('numbers transitions T01–T25 and guards G01–G49 without gaps', () => {
    expect(rowIds('T')).toEqual(Array.from({ length: 25 }, (_, i) => `T${String(i + 1).padStart(2, '0')}`));
    expect(rowIds('G')).toEqual(Array.from({ length: 49 }, (_, i) => `G${String(i + 1).padStart(2, '0')}`));
  });

  it('has a test named by each transition and guard id', () => {
    const missing = [...rowIds('T'), ...rowIds('G')].filter((id) => !new RegExp(`it\\('${id} `).test(tests));
    expect(missing).toEqual([]);
  });

  it('lists every phase, command, event and refusal', () => {
    expect(PHASES.filter((name) => !ticked(name))).toEqual([]);
    expect(COMMANDS.filter((name) => !ticked(name))).toEqual([]);
    expect(EVENT_TYPES.filter((name) => !ticked(name))).toEqual([]);
    expect(REASONS.filter((name) => !ticked(name))).toEqual([]);
  });

  it('lists every snapshot, section, break, preference and option field', () => {
    const h = harness().toSectionOne();
    const s = h.engine.snapshot()!;
    const fields = [...Object.keys(s), ...Object.keys(s.sections.I), ...Object.keys(s.break), ...Object.keys(s.prefs), ...Object.keys(DEFAULT_OPTIONS)];
    expect(fields.filter((name) => !ticked(name))).toEqual([]);
  });

  it('covers every command in the transition or guard tables', () => {
    const tables = doc.slice(doc.indexOf('## Transitions'), doc.indexOf('## Commands'));
    expect(COMMANDS.filter((name) => !tables.includes(`\`${name}`))).toEqual([]);
  });
});

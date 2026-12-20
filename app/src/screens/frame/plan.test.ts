import { describe, expect, it } from 'vitest';
import { legacySubject, pathParts } from '../../content/subject';
import { fixtureSubject } from '../../testing/plan-fixtures';
import { t, text } from '../../text/catalogue';
import { full } from '../../testing/session-support';
import { defaultDirections, planDirections } from './directions';
import { partTitle, partTools } from './model';
import { calculatorMode } from './ToolPanel';

const paper = fixtureSubject('fx-paper4');
const [m1, m2, , m4] = pathParts(paper);
const paragraphs = (blocks: { type: string; text?: unknown }[]) => blocks.map(block => block.text);

describe('the frame read from the profile (#341)', () => {
  it('titles a part by its own label', () => {
    expect(partTitle(pathParts(legacySubject(full.pack))[0])).toBe('Section I');
    expect(partTitle(m2)).toBe('Section 2');
  });

  it('offers only the tools the part\'s policy allows: none in a legacy section', () => {
    expect(pathParts(legacySubject(full.pack)).map(partTools)).toEqual([[], []]);
    expect(partTools(m1)).toEqual([]);
    expect(partTools(m2)).toEqual([{ id: 'calculator', mode: 'graphing' }]);
    expect(partTools({ calculator: 'off', reference: true })).toEqual([{ id: 'reference' }]);
    expect(calculatorMode('graphing')).toBe(text.calculatorGraphing);
  });

  it('writes a plan part\'s directions from its module text and policy', () => {
    expect(paragraphs(planDirections(m2, paper, { timed: true }))).toEqual([
      'Read each prompt carefully.', t('toolsCalculator', { mode: text.calculatorGraphing }), text.defaultTimer]);
    expect(paragraphs(planDirections(m4, paper, { timed: true }))).toEqual([
      'Read each prompt carefully.', text.toolsNoCalculator,
      t('toolsIncludes', { parts: t('listPair', { first: 'Section 1', second: 'Section 2' }) }), text.defaultTimer]);
  });

  it('says a permitted tool is not in this build yet, and gives timer guidance only to a timed part (R10)', () => {
    const untimed = paragraphs(planDirections(m2, paper, { timed: false }));
    expect(untimed).toEqual(['Read each prompt carefully.', t('toolsCalculator', { mode: text.calculatorGraphing })]);
    expect(untimed).not.toContain(text.defaultTimer);
    expect(t('toolsCalculator', { mode: text.calculatorGraphing })).toMatch(/permits a graphing calculator\. .*not part of this build/);
    expect(paragraphs(planDirections({ ...m1, reference: true }, paper, { timed: false }))).toEqual([
      'Read each prompt carefully.', text.toolsNoCalculator, text.toolsReference]);
    expect(text.toolsReference).toMatch(/not part of this build/);
    expect(JSON.stringify(untimed)).not.toMatch(/is available/);
  });

  it('keeps the legacy default directions as they were', () => {
    expect(paragraphs(defaultDirections('I', full.pack))[0]).toContain(String(full.pack.section1.questions.length));
  });
});

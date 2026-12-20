import { describe, expect, it } from 'vitest';
import { EXAM_PROFILES } from '../../content/generated/profiles';
import { legacySubject, pathParts, planSubject } from '../../content/subject';
import { readRepoJson } from '../../content/test-support';
import { t, text } from '../../text/catalogue';
import { full } from '../../testing/session-support';
import { defaultDirections, planDirections } from './directions';
import { partTitle, partTools } from './model';
import { calculatorMode } from './ToolPanel';

type PlanOf = Parameters<typeof planSubject>[0]['plan'];

const authored = readRepoJson('exams/fixtures/fx-paper4/plan.json');
const paper = planSubject({ plan: authored as PlanOf, profile: EXAM_PROFILES[authored.profile] });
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
    expect(paragraphs(planDirections(m2, paper))).toEqual([
      'Read each prompt carefully.', t('toolsCalculator', { mode: text.calculatorGraphing }), text.defaultTimer]);
    expect(paragraphs(planDirections(m4, paper))).toEqual([
      'Read each prompt carefully.', text.toolsNoCalculator,
      t('toolsIncludes', { parts: t('listPair', { first: 'Section 1', second: 'Section 2' }) }), text.defaultTimer]);
  });

  it('keeps the legacy default directions as they were', () => {
    expect(paragraphs(defaultDirections('I', full.pack))[0]).toContain(String(full.pack.section1.questions.length));
  });
});

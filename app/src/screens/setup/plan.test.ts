import { describe, expect, it } from 'vitest';
import { EXAM_PROFILES } from '../../content/generated/profiles';
import { legacySubject, pathParts, planSubject } from '../../content/subject';
import { readRepoJson } from '../../content/test-support';
import { t, text } from '../../text/catalogue';
import { full } from '../../testing/session-support';
import { partContents } from './model';

type PlanOf = Parameters<typeof planSubject>[0]['plan'];

describe('what setup says each part holds (#341)', () => {
  it('counts the legacy sections from the package', () => {
    const [one, two] = pathParts(legacySubject(full.pack));
    expect(partContents(one)).toBe(t('kindChoice', { count: full.pack.section1.questions.length }));
    expect(partContents(two)).toBe(t('kindParts', { count: two.items.length }));
  });

  it('names each response kind of a plan part, one by one or counted', () => {
    const authored = readRepoJson('exams/fixtures/fx-paper4/plan.json');
    const parts = pathParts(planSubject({ plan: authored as PlanOf, profile: EXAM_PROFILES[authored.profile] }));
    expect(parts.map(partContents)).toEqual([text.kindPaperOne, text.kindTypedOne, text.kindNumericOne, text.kindPaperOne]);
    const mixed = { ...parts[0], kinds: ['choice', 'numeric'] as const, items: [
      { id: 'a', kind: 'choice' as const, number: 1, pretest: false, subject: null },
      { id: 'b', kind: 'choice' as const, number: 2, pretest: false, subject: null },
      { id: 'c', kind: 'numeric' as const, number: 3, pretest: false, subject: null }] };
    expect(partContents({ ...mixed, kinds: [...mixed.kinds] }))
      .toBe(t('listPair', { first: t('kindChoice', { count: 2 }), second: text.kindNumericOne }));
  });
});

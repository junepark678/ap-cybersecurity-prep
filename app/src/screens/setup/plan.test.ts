import { describe, expect, it } from 'vitest';
import { legacySubject, pathParts } from '../../content/subject';
import { fixtureSubject } from '../../testing/plan-fixture';
import { t, text } from '../../text/catalogue';
import { full } from '../../testing/session-support';
import { partContents } from './model';

describe('what setup says each part holds (#341)', () => {
  it('counts the legacy sections from the package', () => {
    const [one, two] = pathParts(legacySubject(full.pack));
    expect(partContents(one)).toBe(t('kindChoice', { count: full.pack.section1.questions.length }));
    expect(partContents(two)).toBe(t('kindParts', { count: two.items.length }));
  });

  it('names each response kind of a plan part, one by one or counted', () => {
    const parts = pathParts(fixtureSubject('fx-paper4'));
    expect(parts.map(partContents)).toEqual([text.kindPaperOne, text.kindTypedOne, text.kindNumericOne, text.kindPaperOne]);
    const mixed = { ...parts[0], kinds: ['choice', 'numeric'] as const, items: [
      { id: 'a', kind: 'choice' as const, number: 1, pretest: false, subject: null, domain: null, skill: null },
      { id: 'b', kind: 'choice' as const, number: 2, pretest: false, subject: null, domain: null, skill: null },
      { id: 'c', kind: 'numeric' as const, number: 3, pretest: false, subject: null, domain: null, skill: null }] };
    expect(partContents({ ...mixed, kinds: [...mixed.kinds] }))
      .toBe(t('listPair', { first: t('kindChoice', { count: 2 }), second: text.kindNumericOne }));
  });
});

import { describe, expect, it } from 'vitest';
import { gradeEntry, keyApproximations, keyValue, readEntry } from '../../contracts/numeric-entry';
import { LEGACY_NUMERIC_GRADER, NUMERIC_GRADER } from '../../engine/plan';
import { t, text } from '../../text/catalogue';
import { approximationText, enteredApproximations, numericKeyText, shownEntry, spelling } from './numeric-review';

/**
 * The question review's words for a numeric question (#373, review of #462): the key names every value the grader
 * accepts, approximations included, and a refused entry shows what was typed and why. Each claim is checked against the
 * shared grader itself, so the review cannot say one thing while the outcome beside it says another.
 */

const rounded = (value: string, forms: string) => t('planReviewNumericRounded', { value, forms });

describe('the key', () => {
  it('names every distinct accepted value, and each one is graded correct', () => {
    expect(numericKeyText(['-2', '2'], NUMERIC_GRADER)).toEqual({
      accepts: t('planReviewNumericKeys', { values: '-2 or 2' }), rounding: []
    });
    for (const entry of ['-2', '2', '4/2', '-2.0']) expect(gradeEntry(entry, ['-2', '2']), entry).toBe('correct');
  });

  it('names a value listed in several equal forms once, by its first form that can be typed', () => {
    expect(numericKeyText(['0.5', '.5', '1/2'], NUMERIC_GRADER)).toEqual({ accepts: t('planReviewNumericKey', { value: '0.5' }), rounding: [] });
    expect(numericKeyText(['1/3', '2/6', '7'], NUMERIC_GRADER).accepts).toBe(t('planReviewNumericKeys', { values: '1/3 or 7' }));
  });

  it('names each value in a spelling the field accepts, even when the key lists a longer one', () => {
    expect(numericKeyText('0.4375', NUMERIC_GRADER).accepts).toBe(t('planReviewNumericKey', { value: '.4375' }));
    expect(numericKeyText('-0.4375', NUMERIC_GRADER).accepts).toBe(t('planReviewNumericKey', { value: '-.4375' }));
    expect(numericKeyText('0.00625', NUMERIC_GRADER).accepts).toBe(t('planReviewNumericKey', { value: '1/160' }));
    expect(numericKeyText('12.000', NUMERIC_GRADER).accepts).toBe(t('planReviewNumericKey', { value: '12' }));
    // A typeable listed form is the author's choice, and comes first.
    expect(numericKeyText(['0.4375', '7/16'], NUMERIC_GRADER).accepts).toBe(t('planReviewNumericKey', { value: '7/16' }));
    expect(numericKeyText(['0.4375', '2.0000'], NUMERIC_GRADER).accepts).toBe(t('planReviewNumericKeys', { values: '.4375 or 2' }));
    // With no exact spelling that fits, the listed form stays and the rounding sentence gives the entries.
    expect(numericKeyText('1234.56', NUMERIC_GRADER).accepts).toBe(t('planReviewNumericKey', { value: '1234.56' }));
    for (const entry of ['.4375', '-.4375', '1/160', '12']) expect(gradeEntry(entry, ['.4375', '-0.4375', '0.00625', '12']), entry).toBe('correct');
  });

  it('names a value whose lowest fraction fits in a typeable form, and the grader accepts it', () => {
    const gcd = (a: number, b: number): number => b === 0 ? a : gcd(b, a % b);
    for (let d = 1; d <= 120; d++) {
      for (let n = -400; n <= 400; n += 3) {
        // Listed as a fraction scaled out of reach of the field, so only the review's own spelling can be typed.
        const key = `${n * 1000}/${d * 1000}`;
        const named = spelling([key], keyValue(key)!);
        const lowest = `${n / gcd(Math.abs(n), d)}/${d / gcd(Math.abs(n), d)}`;
        if (readEntry(lowest).status !== 'valid') continue;
        expect(readEntry(named).status, `${key}: ${named}`).toBe('valid');
        expect(gradeEntry(named, key), `${key}: ${named}`).toBe('correct');
      }
    }
  });

  it.each([
    ['2/3', '.6666 or .6667, or 0.666 or 0.667 with the 0 before the point'],
    ['-5/7', '-.7142 or -.7143, or -0.714 with the 0 before the point'],
    ['0.40786', '.4078 or .4079, or 0.407 or 0.408 with the 0 before the point'],
    ['1234.56', '1234 or 1235'],
    // Rounding carries into the whole part: 10.000 does not fit, and is entered 10.00 with its value unchanged.
    ['9.99996', '9.999 or 10.00'],
  ])('spells out the cut-off and rounded forms a long decimal also accepts: %s', (key, forms) => {
    expect(numericKeyText(key, NUMERIC_GRADER).rounding).toEqual([rounded(key, forms)]);
  });

  it('says nothing about rounding when the exact decimal fits', () => {
    for (const key of ['.4375', '1/8', '-12.34', '99999']) expect(numericKeyText(key, NUMERIC_GRADER).rounding, key).toEqual([]);
  });

  it('writes only forms the grader accepts, for every approximation that can be entered', () => {
    for (const key of ['2/3', '-5/7', '0.40786', '1234.56', '9.99996', '-9.99996', '99999.5', '1/7', '0.00001', '22/7']) {
      const value = keyValue(key)!;
      const written = enteredApproximations(value);
      for (const { written: entry } of written) expect(gradeEntry(entry, key), `${key}: ${entry}`).toBe('correct');
      // Only a value no entry can hold is left out.
      const left = keyApproximations(value).map(({ value: approximation, lead }) => approximationText(approximation, lead))
        .filter(entry => !written.some(shown => shown.written === entry));
      for (const entry of left) expect(gradeEntry(entry, key), `${key}: ${entry}`).toBe('invalid');
    }
    expect(numericKeyText('99999.5', NUMERIC_GRADER).rounding).toEqual([rounded('99999.5', '99999')]);
  });

  it('keeps an attempt begun before #372 to the listed forms, which are all routing v1 accepts', () => {
    expect(numericKeyText(['0.5', '.5', '1/2'], LEGACY_NUMERIC_GRADER)).toEqual({
      accepts: t('planReviewListedKey', { forms: '0.5, .5, or 1/2' }), rounding: []
    });
  });
});

describe('the entry', () => {
  it('shows white space as typed and gives the grader\'s reason for refusing it', () => {
    const shown = shownEntry(' 0.5', NUMERIC_GRADER);
    expect(shown.runs).toEqual([{ text: ' ', space: true }, { text: '0.5', space: false }]);
    expect(shown.problem).toBe(t('planReviewInvalidEntry', { problem: text.numericProblemSpace }));
    expect(gradeEntry(' 0.5', ['0.5', '.5', '1/2'])).toBe('invalid');
    expect(shownEntry('0.5 ', NUMERIC_GRADER).runs).toEqual([{ text: '0.5', space: false }, { text: ' ', space: true }]);
  });

  it('uses the response field\'s own words for every other problem', () => {
    expect(shownEntry('1,000', NUMERIC_GRADER).problem).toBe(t('planReviewInvalidEntry', { problem: text.numericProblemComma }));
    expect(shownEntry('123456', NUMERIC_GRADER).problem)
      .toBe(t('planReviewInvalidEntry', { problem: t('numericProblemLong', { limit: 5 }) }));
    expect(shownEntry('3/', NUMERIC_GRADER).problem).toBe(t('planReviewInvalidEntry', { problem: text.numericProblemUnfinished }));
  });

  it('names no problem for a valid entry, or under routing v1, which trims and compares text', () => {
    expect(shownEntry('2/4', NUMERIC_GRADER)).toEqual({ runs: [{ text: '2/4', space: false }], problem: null });
    expect(shownEntry(' 0.5', LEGACY_NUMERIC_GRADER).problem).toBeNull();
  });

  it('leaves out the spaces routing v1 trimmed, so none is marked beside an answer it accepted', () => {
    expect(shownEntry(' 1/2 ', LEGACY_NUMERIC_GRADER)).toEqual({ runs: [{ text: '1/2', space: false }], problem: null });
    expect(shownEntry(' 1/2\t', LEGACY_NUMERIC_GRADER).runs).toEqual([{ text: '1/2', space: false }]);
    // A space inside the answer is compared as text, so it is still shown.
    expect(shownEntry(' 1 /2', LEGACY_NUMERIC_GRADER).runs)
      .toEqual([{ text: '1', space: false }, { text: ' ', space: true }, { text: '/2', space: false }]);
    // The shared grader reads the response as typed, so the same spaces are marked there.
    expect(shownEntry(' 1/2 ', NUMERIC_GRADER).runs.filter(run => run.space)).toHaveLength(2);
  });
});

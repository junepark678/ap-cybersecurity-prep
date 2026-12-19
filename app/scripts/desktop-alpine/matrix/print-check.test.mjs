// node --test app/scripts/desktop-alpine/matrix/  (#307)
import assert from 'node:assert/strict';
import { test } from 'node:test';
import { judgePrint, pdfPages, stampOf, SUMMARY_NAME } from './print-check.mjs';

const PDF = Buffer.from('%PDF-1.5\n1 0 obj << /Type /Pages /Kids [2 0 R] >> endobj\n2 0 obj << /Type /Page >> endobj\ntrailer\n%%EOF\n', 'latin1');
const NAME = 'practice-summary-20261220-093005.pdf';
const OPENED = Date.UTC(2026, 11, 20, 9, 30, 4, 700);
const PRINTED = Date.UTC(2026, 11, 20, 9, 30, 12);
const good = { before: ['practice-attempt-20261220-092900.json'], after: ['practice-attempt-20261220-092900.json', NAME], work: [], pdf: PDF, opened: OPENED, printed: PRINTED };

test('summary names are the stamp, then -2, -3 ...; never -1, -0 or another extension', () => {
  for (const name of [NAME, 'practice-summary-20261220-093005-2.pdf', 'practice-summary-20261220-093005-17.pdf']) assert.match(name, SUMMARY_NAME);
  for (const name of ['practice-summary-20261220-093005-1.pdf', 'practice-summary-20261220-093005-02.pdf', 'practice-summary-20261220-093005.ps', 'output.pdf', 'practice-attempt-20261220-093005.json']) {
    assert.doesNotMatch(name, SUMMARY_NAME);
  }
});

test('the stamp reads back as UTC and impossible dates are refused', () => {
  assert.equal(stampOf(NAME), Date.UTC(2026, 11, 20, 9, 30, 5));
  assert.equal(stampOf('practice-summary-20261231-235959-3.pdf'), Date.UTC(2026, 11, 31, 23, 59, 59));
  assert.equal(stampOf('practice-summary-20260230-120000.pdf'), null);
  assert.equal(stampOf('practice-summary-20261220-246000.pdf'), null);
});

test('a PDF counts only with its header, its end marker and a page', () => {
  assert.equal(pdfPages(PDF), 1);
  assert.equal(pdfPages(PDF.subarray(0, PDF.length - 7)), 0);
  assert.equal(pdfPages(Buffer.from('%!PS-Adobe-3.0\n%%EOF\n')), 0);
  assert.equal(pdfPages(null), 0);
});

test('the accepted defaults pass: one summary in Downloads, stamped during the print, nothing in the working directory', () => {
  const verdict = judgePrint(good);
  assert.deepEqual(verdict.reasons, []);
  assert.equal(verdict.ok, true);
  assert.equal(verdict.name, NAME);
});

test('GTK\'s own default, output.pdf in the working directory, fails', () => {
  const verdict = judgePrint({ ...good, after: good.before, work: ['output.pdf'], pdf: null });
  assert.equal(verdict.ok, false);
  assert.match(verdict.reasons.join('\n'), /found 0/);
  assert.match(verdict.reasons.join('\n'), /working directory is not empty: output\.pdf/);
});

test('extra files, two summaries, a stale stamp or a truncated PDF each fail', () => {
  const cases = [
    [{ after: [...good.after, 'output.pdf'] }, /other new entries in Downloads: output\.pdf/],
    [{ after: [...good.after, 'practice-summary-20261220-093005-2.pdf'] }, /found 2/],
    [{ opened: Date.UTC(2026, 11, 20, 9, 30, 6) }, /outside the print/],
    [{ printed: Date.UTC(2026, 11, 20, 9, 30, 4) }, /outside the print/],
    [{ pdf: PDF.subarray(0, 20) }, /not a complete PDF/],
    [{ after: [...good.before, 'practice-summary-20260230-093005.pdf'] }, /not a real UTC time/],
  ];
  for (const [change, reason] of cases) {
    const verdict = judgePrint({ ...good, ...change });
    assert.equal(verdict.ok, false, JSON.stringify(change));
    assert.match(verdict.reasons.join('\n'), reason);
  }
});

test('a name taken before the print is not counted as the new summary', () => {
  const verdict = judgePrint({ ...good, before: [...good.before, NAME], after: [...good.after, 'practice-summary-20261220-093005-2.pdf'] });
  assert.equal(verdict.ok, true, verdict.reasons.join('\n'));
  assert.equal(verdict.name, 'practice-summary-20261220-093005-2.pdf');
});

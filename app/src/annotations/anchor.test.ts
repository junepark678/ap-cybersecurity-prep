// @vitest-environment jsdom
// The anchor rules on hand-built DOM that follows the #77 contract, so the module is tested without Preact. The same
// rules on content drawn by the real renderer are in shell/annotations.test.ts.
import { afterEach, describe, expect, it } from 'vitest';
import { anchorFromRange, anchorText, findScope, insideEditable, NO_ANNOTATE_ATTRIBUTE, paintedText, rangeForAnchor } from './anchor';

/** One scope with runs "Alpha " (0), "beta" (6) and " gamma" (10), the middle one inside <mark data-apcy-mark="4">. */
function scope(id: string, extra?: (root: HTMLElement) => void): HTMLElement {
  const root = document.createElement('div');
  root.setAttribute('data-apcy-scope', id);
  const p = document.createElement('p');
  p.setAttribute('data-apcy-block', '0');
  const run = (start: number, text: string) => { const span = document.createElement('span'); span.setAttribute('data-apcy-o', String(start)); span.textContent = text; return span; };
  const mark = document.createElement('mark');
  mark.setAttribute('data-apcy-mark', '4');
  mark.append(run(6, 'beta'));
  p.append(run(0, 'Alpha '), mark, run(10, ' gamma'));
  root.append(p);
  extra?.(root);
  document.body.append(root);
  return root;
}
afterEach(() => { document.body.replaceChildren(); });

describe('anchors on contract DOM', () => {
  it('map a range over runs, marked or not, to offsets and back', () => {
    const root = scope('ex-q01.stem');
    const range = document.createRange();
    range.setStart(root.querySelector('[data-apcy-o="0"]')!.firstChild!, 2);
    range.setEnd(root.querySelector('[data-apcy-o="10"]')!.firstChild!, 3);
    const anchor = anchorFromRange(range)!;
    expect(anchor).toEqual({ scope: 'ex-q01.stem', start: 2, end: 13 });
    expect(anchorText(anchor, document)).toBe('pha beta ga');
    expect(rangeForAnchor(anchor, document)!.toString()).toBe('pha beta ga');
    expect(paintedText(root, '4')).toBe('beta');
    expect(anchorText({ ...anchor, end: 99 }, document)).toBeNull();
    expect(rangeForAnchor({ ...anchor, scope: 'ex-q02.stem' }, document)).toBeNull();
  });

  it('find a scope by exact id, whatever characters it holds', () => {
    scope('a"b]c.stem');
    expect(findScope(document, 'a"b]c.stem')).not.toBeNull();
    expect(findScope(document, 'a')).toBeNull();
  });

  it('honour the accept filter, falling back to the scope where the range ends', () => {
    const first = scope('ex.directions');
    const second = scope('ex-q01.stem');
    const range = document.createRange();
    range.setStart(first.querySelector('[data-apcy-o="10"]')!.firstChild!, 1);
    range.setEnd(second.querySelector('[data-apcy-o="0"]')!.firstChild!, 5);
    expect(anchorFromRange(range)).toEqual({ scope: 'ex.directions', start: 11, end: 16 });
    expect(anchorFromRange(range, { accept: (id) => id.endsWith('.stem') })).toEqual({ scope: 'ex-q01.stem', start: 0, end: 5 });
    expect(anchorFromRange(range, { accept: () => false })).toBeNull();
  });
});

describe('editable places', () => {
  it('are text fields, editing hosts and marked elements, decided by the nearest setting', () => {
    const host = document.createElement('div');
    host.setAttribute('contenteditable', '');
    const locked = document.createElement('span');
    locked.setAttribute('contenteditable', 'false');
    locked.textContent = 'fixed';
    const free = document.createElement('span');
    free.textContent = 'typed';
    host.append(locked, free);
    const field = document.createElement('input');
    const skip = document.createElement('div');
    skip.setAttribute(NO_ANNOTATE_ATTRIBUTE, '');
    skip.textContent = 'skip';
    document.body.append(host, field, skip);
    expect(insideEditable(free.firstChild)).toBe(true);
    expect(insideEditable(locked.firstChild)).toBe(false);
    expect(insideEditable(field)).toBe(true);
    expect(insideEditable(skip.firstChild)).toBe(true);
    expect(insideEditable(document.body)).toBe(false);
  });

  it('inside a scope still give no anchor', () => {
    const root = scope('ex-q01.stem', (element) => {
      const editor = document.createElement('div');
      editor.setAttribute('contenteditable', 'true');
      const run = document.createElement('span');
      run.setAttribute('data-apcy-o', '16');
      run.textContent = 'typed';
      editor.append(run);
      element.append(editor);
    });
    const range = document.createRange();
    range.selectNodeContents(root.querySelector('[data-apcy-o="16"]')!);
    expect(anchorFromRange(range)).toBeNull();
  });
});

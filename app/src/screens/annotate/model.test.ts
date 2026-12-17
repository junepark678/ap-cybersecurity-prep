// @vitest-environment jsdom
import { afterEach, describe, expect, it } from 'vitest';
import { ANNOTATION_LIMIT, annotationScope, annotationsFor, captureSelection, defaultStyle, type AnnotationStore } from '../../annotations';
import type { ContentBlock } from '../../content/types';
import { rangeFor, scopeText } from '../../render';
import { draw, unmount } from '../../testing/annotation-view';
import { full } from '../../testing/session-support';
import { deleteDraft, draftView, openSaved, openSelection, saveDraft, type Draft } from './model';

const question = full.pack.section1.questions[0];
const key = annotationScope.stem(question.number);
const host = document.body.appendChild(document.createElement('div'));
afterEach(() => { document.getSelection()?.removeAllRanges(); unmount(host); });

function target(store: AnnotationStore, start: number, end: number) {
  const root = draw(host, question.stem, annotationsFor(store, key), 'q1-stem');
  const selection = document.getSelection()!;
  selection.removeAllRanges();
  selection.addRange(rangeFor(root, start, end)!);
  return captureSelection(selection);
}
const stored = (draft: Draft, note = '') => {
  const change = saveDraft({}, { ...draft, note })!;
  return { [change.scope]: change.payload } as AnnotationStore;
};
const opened = (result: ReturnType<typeof openSelection>) => {
  if ('refused' in result) throw new Error('refused: ' + result.refused);
  return result.draft;
};

describe('opening a sheet (DEC-47, DEC-50)', () => {
  it('opens a provisional highlight in the default style, quoting the passage on one line', () => {
    const draft = opened(openSelection({}, target({}, 0, 11)));
    expect(draft).toMatchObject({ mode: 'new', scope: key, order: 1, style: defaultStyle, note: '' });
    expect(draft.quote).toBe(draft.quote.replace(/\s+/g, ' ').trim());
    expect(draft.quote.length).toBeGreaterThan(0);
  });

  it('separates structural units without splitting inline words, punctuation or painted runs', () => {
    const blocks: ContentBlock[] = [
      { type: 'paragraph', text: ['A pre', { em: 'fix' }, '(', { code: 'user' }, ')'] },
      { type: 'list', style: 'unordered', items: ['first', 'second'] },
      { type: 'message', headers: [{ name: 'From', value: 'Robin' }], body: [{ type: 'paragraph', text: 'Hello!' }] },
    ];
    const root = draw(host, blocks, annotationsFor({}, key));
    const raw = 'A prefix(user)firstsecondFromRobinHello!';
    expect(scopeText(root)).toBe(raw);
    const selection = document.getSelection()!;
    selection.addRange(rangeFor(root, 2, raw.length - 1)!);
    const draft = opened(openSelection({}, captureSelection(selection)));
    expect(draft.quote).toBe('prefix(user) first second From Robin Hello');
    const record = { order: 1, anchor: draft.anchor, style: defaultStyle, note: '' };
    const inside = { ...record, order: 2, anchor: { ...record.anchor, start: 3, end: 6, endBlock: '0' } };
    const store = { [key]: { v: 1, items: [record, inside] } };
    const marked = draw(host, blocks, annotationsFor(store, key));
    expect(scopeText(marked)).toBe(raw);
    expect(openSaved(store, marked, 1)?.quote).toBe(draft.quote);
    expect(openSaved(store, marked, 2)?.quote).toBe('ref');
    expect(marked.querySelector('[data-apcy-start="1"]')?.getAttribute('aria-label')).toContain(draft.quote);
  });

  it('edits the earliest saved highlight a new selection overlaps, keeping its endpoints and note', () => {
    const first = opened(openSelection({}, target({}, 0, 11)));
    const store = stored(first, 'Remember this');
    const draft = opened(openSelection(store, target(store, 5, 20)));
    expect(draft).toMatchObject({ mode: 'edit', order: 1, note: 'Remember this', anchor: first.anchor });
  });

  it('refuses no selection, and a new highlight once the attempt holds 400 (DEC-51)', () => {
    expect(openSelection({}, null)).toEqual({ refused: 'selection' });
    const item = (order: number) => ({ order, note: '', style: defaultStyle, anchor: { scope: key, start: 0, end: 1, startBlock: '0', endBlock: '0' } });
    const full400 = { [key]: { v: 1, items: Array.from({ length: ANNOTATION_LIMIT }, (_, index) => item(index + 1)) } };
    // Every stored record touches offset 0, so a selection that avoids it is new.
    expect(openSelection(full400, target(full400, 5, 9))).toEqual({ refused: 'limit' });
  });

  it('reopens a saved highlight by its order, and nothing for an unknown order or an unscoped element', () => {
    const store = stored(opened(openSelection({}, target({}, 0, 11))), 'n');
    const root = draw(host, question.stem, annotationsFor(store, key), 'q1-stem');
    expect(openSaved(store, root, 1)).toMatchObject({ mode: 'edit', note: 'n' });
    expect(openSaved(store, root, 2)).toBeNull();
    expect(openSaved(store, document.createElement('div'), 1)).toBeNull();
  });
});

describe('keyboard stops on saved highlights (DEC-50)', () => {
  it('makes the piece where each record starts a stop that names that record, unless the view cannot reopen', () => {
    const item = (order: number, start: number, end: number) => ({ order, note: '', style: defaultStyle, anchor: { scope: key, start, end, startBlock: '0', endBlock: '0' } });
    const store = { [key]: { v: 1, items: [item(1, 0, 20), item(2, 12, 29)] } };
    const root = draw(host, question.stem, annotationsFor(store, key), 'q1-stem');
    const stops = Array.from(root.querySelectorAll('mark[tabindex="0"]'));
    expect(stops.map(mark => [mark.getAttribute('data-apcy-start'), mark.getAttribute('data-apcy-mark'), mark.getAttribute('role')]))
      .toEqual([['1', '1', 'button'], ['2', '1 2', 'button']]);
    const still = draw(host, question.stem, { ...annotationsFor(store, key), reopen: false }, 'q1-stem');
    expect(still.querySelectorAll('mark')).toHaveLength(3);
    expect(still.querySelectorAll('mark[tabindex], mark[role], mark[data-apcy-start]')).toHaveLength(0);
  });
});

describe('drawing and committing a draft (DEC-48, DEC-52)', () => {
  it('draws a new draft as a provisional record with the editing order, without touching the stored scope', () => {
    const draft = opened(openSelection({}, target({}, 0, 11)));
    const view = draftView({}, { ...draft, style: { colour: 'pink', underline: true } });
    expect(view.editing).toBe(1);
    expect(annotationsFor(view.store, key).records).toEqual([{ anchor: draft.anchor, order: 1, note: '', style: { colour: 'pink', underline: true } }]);
    expect(draftView({}, null)).toEqual({ store: {} });
  });

  it('previews an edit of a saved record and saves style and note in place', () => {
    const store = stored(opened(openSelection({}, target({}, 0, 11))), 'old');
    const draft = { ...openSaved(store, draw(host, question.stem, annotationsFor(store, key), 'q1-stem'), 1)!, note: 'new', style: { colour: 'blue' as const, underline: true } };
    expect(annotationsFor(draftView(store, draft).store, key).records[0]).toMatchObject({ note: 'old', style: { colour: 'blue', underline: true } });
    const command = saveDraft(store, draft)!;
    expect(command.payload.items).toEqual([{ ...annotationsFor(store, key).records[0], note: 'new', style: { colour: 'blue', underline: true } }]);
    expect(deleteDraft(store, draft)).toEqual({ type: 'setAnnotations', scope: key, payload: { v: 1, items: [] } });
  });

  it('has nothing to delete for a new draft, and refuses a note over 250 characters', () => {
    const draft = opened(openSelection({}, target({}, 0, 11)));
    expect(deleteDraft({}, draft)).toBeNull();
    expect(saveDraft({}, { ...draft, note: 'x'.repeat(251) })).toBeNull();
    expect(saveDraft({}, { ...draft, note: 'x'.repeat(250) })?.payload.items[0].note).toHaveLength(250);
  });
});

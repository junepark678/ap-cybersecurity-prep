// @vitest-environment jsdom
import { afterEach, beforeAll, describe, expect, it, vi } from 'vitest';
import { attachStorage, createMemoryStorage } from '../../storage';
import { harness, mini } from '../../testing/session-support';
import { bindResponseEditor, canEditResponse, commitResponseInput, createSaveStatusStore } from './response-editor';

beforeAll(() => {
  const rect = { x: 0, y: 0, top: 0, left: 0, right: 0, bottom: 0, width: 0, height: 0, toJSON: () => ({}) } as DOMRect;
  Range.prototype.getClientRects = () => Object.assign([rect], { item: () => rect }) as unknown as DOMRectList;
  Range.prototype.getBoundingClientRect = () => rect;
});

const events = { onRequest: () => undefined, onRefused: () => undefined, onAccepted: () => undefined };
const names = { labelledBy: 'label', describedBy: 'caption' };
let host: HTMLElement;
afterEach(() => host?.remove());

function setup() {
  const run = harness(mini.pack);
  run.start('II');
  host = document.body.appendChild(document.createElement('div'));
  const flush = vi.fn();
  const handle = bindResponseEditor({ engine: run.engine, part: 'A', flush })(host, events, names);
  return { run, handle, flush };
}
const textOf = (run: ReturnType<typeof harness>) => run.attempt().responses.A.paragraphs.map(p => p.runs.map(r => r.text).join('')).join('\n');

describe('response editor binding', () => {
  it('stores every edit at once, formatting and undo included', () => {
    const { run, handle } = setup();
    // Two edits a second apart are two undo steps.
    let now = 1_000_000;
    const clock = vi.spyOn(Date, 'now').mockImplementation(() => (now += 1000));
    handle.insertText('deny 22');
    expect(textOf(run)).toBe('deny 22');
    handle.run('bold');
    handle.insertText('!');
    expect(run.attempt().responses.A.paragraphs[0].runs).toEqual([{ text: 'deny 22', marks: [] }, { text: '!', marks: ['bold'] }]);
    clock.mockRestore();
    handle.run('undo');
    expect(textOf(run)).toBe('deny 22');
    handle.destroy();
  });

  it('keeps input up to the deadline and locks the box at time-up', () => {
    const { run, handle } = setup();
    run.advance(run.attempt().sections.II.remainingSeconds! * 1000 - 1000);
    handle.insertText('last second');
    expect(textOf(run)).toBe('last second');
    run.advance(1000);
    expect(run.phase().kind).toBe('finished');
    expect(canEditResponse(run.engine.getState(), 'A')).toBe(false);
    expect(handle.status().editable).toBe(false);
    expect(handle.dom.getAttribute('contenteditable')).toBe('false');
    expect(handle.insertText('late')).toBe(false);
    expect(textOf(run)).toBe('last second');
    handle.destroy();
  });

  it.each([-1, 0])('reconciles an unreported DOM edit at deadline offset %i ms', offset => {
    const { run, handle } = setup();
    try {
      handle.insertText('kept');
      run.clock.advance(run.attempt().sections.II.remainingSeconds! * 1000 + offset);
      // Before MutationObserver has had a chance to deliver the last character.
      handle.dom.querySelector('p')!.firstChild!.textContent += '한';
      commitResponseInput();
      const expected = offset < 0 ? 'kept한' : 'kept';
      expect(textOf(run)).toBe(expected);
      run.advance(-offset);
      expect(run.phase().kind).toBe('finished');
      expect(handle.dom.textContent).toBe(expected);
      expect(textOf(run)).toBe(expected);
      expect(handle.status().editable).toBe(false);
    } finally { handle.destroy(); }
  });

  it('rolls an edit the engine refuses back to the stored response', () => {
    const { run, handle } = setup();
    handle.insertText('kept');
    // The deadline passes without a tick: the engine reconciles on the next command and refuses the edit.
    run.clock.advance(run.attempt().sections.II.remainingSeconds! * 1000 + 1);
    handle.insertText(' late');
    expect(handle.dom.textContent).toBe('kept');
    expect(textOf(run)).toBe('kept');
    expect(handle.status().editable).toBe(false);
    handle.destroy();
  });

  it('shows a restored response and flushes storage on blur', () => {
    const { run, handle, flush } = setup();
    handle.insertText('mine');
    const snapshot = run.engine.snapshot();
    snapshot.attempt!.responses.A = { v: 1, paragraphs: [{ indent: 1, runs: [{ text: 'restored', marks: ['italic'] }] }] };
    run.send({ type: 'setReadOnly', readOnly: true });
    expect(handle.status().editable).toBe(false);
    run.send({ type: 'continueHere', snapshot });
    expect(handle.status().editable).toBe(true);
    expect(handle.dom.querySelector('p[data-indent="1"] em')?.textContent).toBe('restored');
    handle.dom.dispatchEvent(new FocusEvent('blur'));
    expect(flush).toHaveBeenCalled();
    commitResponseInput();
    handle.destroy();
  });

  it('discards pending paste when reading changes the current part without moving focus', async () => {
    const { run, handle } = setup();
    let finish!: (text: string) => void;
    const clipboard = { readText: () => new Promise<string>(resolve => { finish = resolve; }) };
    const browser = vi.spyOn(window, 'navigator', 'get').mockReturnValue({ clipboard } as unknown as Navigator);
    try {
      handle.focus();
      const pending = handle.clipboard('paste');
      run.send({ type: 'goToQuestion', index: 1 });
      expect(document.activeElement).toBe(handle.dom);
      finish('late');
      expect(await pending).toBe('empty');
      expect(textOf(run)).toBe('');
      expect(run.phase()).toMatchObject({ index: 1 });
    } finally {
      browser.mockRestore();
      handle.destroy();
    }
  });

  it('reports the storage adapter status for the caption', () => {
    const run = harness(mini.pack);
    const status = createSaveStatusStore();
    const seen: unknown[] = [];
    status.subscribe(() => seen.push(status.get()));
    const storage = attachStorage(run.engine, createMemoryStorage(), status.report, { schedule: () => 1, cancel: () => undefined });
    run.start('II');
    storage.flush();
    expect(status.get()).toBe('saved');
    expect(seen).toContain('saved');
    storage.dispose();
  });
});

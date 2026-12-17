// @vitest-environment jsdom
import { afterEach, describe, expect, it } from 'vitest';
import { h, render } from 'preact';
import { act } from 'preact/test-utils';
import { ResponseEditor, type EditorHandle, type MountEditor, type SaveState } from './ResponseEditor';
import { text } from '../text/catalogue';

/** A box that records what the toolbar asks of it. */
function fakeMount(editable = true) {
  const calls: string[] = [];
  const mount: MountEditor = host => {
    const dom = host.appendChild(document.createElement('div'));
    const handle: EditorHandle = {
      dom,
      run: action => { calls.push(action); return true; },
      clipboard: async action => { calls.push(action); return action === 'paste' ? 'blocked' : 'done'; },
      insertText: value => { calls.push(`insert ${value}`); return true; },
      focus: () => { calls.push('focus'); },
      status: () => ({ editable, focused: false, marks: { bold: true, italic: false, underline: false, superscript: false, subscript: false },
        canUndo: true, canRedo: false, canIndent: true, hasSelection: true }),
      subscribe: () => () => undefined,
      destroy: () => { calls.push('destroy'); }
    };
    return handle;
  };
  return { mount, calls };
}

let host: HTMLElement;
function show(saveStatus: SaveState, editable = true) {
  const fake = fakeMount(editable);
  host = document.body.appendChild(document.createElement('div'));
  act(() => { render(h(ResponseEditor, { id: 'part-A', label: 'Part A response', mount: fake.mount, saveStatus, platform: 'other' }), host); });
  return fake;
}
afterEach(() => { act(() => render(null, host)); host.remove(); });

describe('ResponseEditor', () => {
  it.each([
    [null, text.saveCaption, 'ok'], ['pending', text.saveCaption, 'ok'], ['saved', text.saveCaption, 'ok'],
    ['failed', text.saveFailed, 'failed'], ['unavailable', text.saveUnavailable, 'unavailable'], ['superseded', text.saveSuperseded, 'superseded']
  ] as const)('captions storage status %s', (status, caption, state) => {
    show(status);
    const element = host.querySelector('#part-A-caption')!;
    expect(element.textContent).toBe(caption);
    expect(element.getAttribute('data-state')).toBe(state);
  });

  it('says the box is locked when it is read-only and storage is fine', () => {
    show('saved', false);
    expect(host.querySelector('#part-A-caption')!.textContent).toBe(text.editorReadOnly);
    const disabled = Array.from(host.querySelectorAll('.EditorToolbar__button[aria-disabled]'), b => b.getAttribute('data-function'));
    expect(disabled).toEqual(['bold', 'italic', 'underline', 'symbols', 'cut', 'paste', 'undo', 'redo', 'superscript', 'subscript', 'indent']);
  });

  it('puts the twelve functions in spec order with their chords, pressed state and one Tab stop', () => {
    show('saved');
    const buttons = Array.from(host.querySelectorAll<HTMLButtonElement>('.EditorToolbar__button'));
    expect(buttons.map(b => b.dataset.function)).toEqual(['bold', 'italic', 'underline', 'symbols', 'cut', 'copy', 'paste', 'undo', 'redo', 'superscript', 'subscript', 'indent']);
    expect(buttons.map(b => b.title)).toEqual(['Bold (Ctrl+B)', 'Italic (Ctrl+I)', 'Underline (Ctrl+U)', 'Special characters (Ctrl+Shift+Slash)',
      'Cut (Ctrl+X)', 'Copy (Ctrl+C)', 'Paste (Ctrl+V)', 'Undo (Ctrl+Z)', 'Redo (Ctrl+Y)', 'Superscript (Ctrl+Shift+Plus)', 'Subscript (Ctrl+Shift+Minus)', 'Indent']);
    expect(buttons.filter(b => b.tabIndex === 0)).toHaveLength(1);
    expect(buttons[0].getAttribute('aria-pressed')).toBe('true');
    expect(buttons[1].getAttribute('aria-pressed')).toBe('false');
  });

  it('names the chord when the clipboard is refused to the Paste button', async () => {
    const fake = show('saved');
    await act(async () => { host.querySelector<HTMLButtonElement>('[data-function="paste"]')!.click(); });
    expect(fake.calls).toContain('paste');
    expect(host.querySelector('#part-A-notice')!.textContent).toBe('The Paste button cannot reach the clipboard here. Press Ctrl+V instead.');
  });

  it('keeps plain Up and Down in the single toolbar row and leaves modified keys and composition alone', () => {
    show('saved');
    const button = host.querySelector<HTMLButtonElement>('[data-function="bold"]')!;
    act(() => { button.focus(); });
    for (const key of ['ArrowUp', 'ArrowDown']) {
      for (const modifiers of [{}, { ctrlKey: true }, { shiftKey: true }, { isComposing: true }]) {
        const event = new KeyboardEvent('keydown', { key, bubbles: true, cancelable: true, ...modifiers });
        act(() => { button.dispatchEvent(event); });
        expect(event.defaultPrevented).toBe(!Object.keys(modifiers).length);
        expect(document.activeElement).toBe(button);
      }
    }
  });

  it('shows Cmd chords on a Mac', () => {
    const fake = fakeMount();
    host = document.body.appendChild(document.createElement('div'));
    act(() => { render(h(ResponseEditor, { id: 'x', label: 'Part A response', mount: fake.mount, platform: 'mac' }), host); });
    const titles = Array.from(host.querySelectorAll<HTMLButtonElement>('.EditorToolbar__button'), b => b.title);
    expect(titles[0]).toBe('Bold (Cmd+B)');
    expect(titles[8]).toBe('Redo (Cmd+Shift+Z)');
    expect(host.querySelector('[data-function="redo"]')!.getAttribute('aria-keyshortcuts')).toBe('Meta+Shift+Z');
  });
});

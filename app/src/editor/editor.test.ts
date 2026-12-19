// @vitest-environment jsdom
import { afterEach, beforeAll, describe, expect, it, vi } from 'vitest';
import { DOMSerializer } from 'prosemirror-model';
import { h, render } from 'preact';
import type { ResponseDoc } from '../contracts/session';
import { harness } from '../testing/session-support';
import { clipboardParser, clipboardSerializer, parsePlainText, splitLines } from './clipboard';
import { createResponseEditor, EDITOR_SHORTCUT_EVENT, SHORTCUTS, type ResponseEditorHandle } from './controller';
import { emptyResponse, fromResponseDoc, responseLength, responseText, toResponseDoc } from './convert';
import { ResponseView } from './ResponseView';
import { MAX_INDENT, MAX_LENGTH, schema } from './schema';

beforeAll(() => {
  // jsdom has no layout. ProseMirror only needs these for scrolling the selection into view.
  const rect = { x: 0, y: 0, top: 0, left: 0, right: 0, bottom: 0, width: 0, height: 0, toJSON: () => ({}) } as DOMRect;
  const list = Object.assign([rect], { item: () => rect }) as unknown as DOMRectList;
  Range.prototype.getClientRects = () => list;
  Range.prototype.getBoundingClientRect = () => rect;
  Element.prototype.scrollIntoView = () => undefined;
});

const formatted: ResponseDoc = {
  v: 1,
  paragraphs: [
    { indent: 0, runs: [{ text: 'Rule 7 ', marks: [] }, { text: 'denies', marks: ['bold'] }, { text: ' SSH', marks: ['bold', 'italic', 'underline'] }] },
    { indent: 2, runs: [{ text: '2', marks: [] }, { text: '10', marks: ['superscript'] }, { text: ' and H', marks: ['italic'] }, { text: '2', marks: ['italic', 'subscript'] }] },
    { indent: 0, runs: [] },
    { indent: 1, runs: [{ text: '\tchmod 640 /etc/shadow', marks: [] }] }
  ]
};

// ProseMirror parses its own copies (marked with data-pm-slice) with whitespace kept, and foreign HTML without.
const parseHtml = (html: string, preserveWhitespace = false) => {
  const dom = new window.DOMParser().parseFromString(`<body>${html}</body>`, 'text/html').body;
  const slice = splitLines(clipboardParser.parseSlice(dom, { preserveWhitespace }));
  const doc = schema.node('doc', null, slice.content);
  return toResponseDoc(doc);
};

describe('ResponseDoc conversion', () => {
  it('round-trips every mark, mark combination and indent level unchanged', () => {
    expect(toResponseDoc(fromResponseDoc(formatted))).toEqual(formatted);
  });

  it('merges adjacent runs with equal marks and writes marks in contract order', () => {
    const doc = toResponseDoc(fromResponseDoc({ v: 1, paragraphs: [{ indent: 0, runs: [
      { text: 'a', marks: ['underline', 'bold'] }, { text: 'b', marks: ['bold', 'underline'] }, { text: '', marks: ['italic'] }
    ] }] }));
    expect(doc).toEqual({ v: 1, paragraphs: [{ indent: 0, runs: [{ text: 'ab', marks: ['bold', 'underline'] }] }] });
  });

  it('repairs damaged records instead of failing to open them', () => {
    const damaged = { v: 1, paragraphs: [{ indent: 99, runs: [{ text: 'x\u0007y', marks: ['superscript', 'subscript', 'strike'] }] }] } as unknown as ResponseDoc;
    expect(toResponseDoc(fromResponseDoc(damaged))).toEqual({ v: 1, paragraphs: [{ indent: MAX_INDENT, runs: [{ text: 'xy', marks: ['superscript'] }] }] });
    const invalid = { v: 1, paragraphs: [{ indent: { toString: null }, runs: [] }] } as unknown as ResponseDoc;
    expect(toResponseDoc(fromResponseDoc(invalid)).paragraphs[0].indent).toBe(0);
    expect(toResponseDoc(fromResponseDoc(null))).toEqual(emptyResponse());
  });

  it('counts characters as the engine does', () => {
    expect(responseLength(formatted)).toBe(responseText(formatted).length);
  });
});

describe('the engine stores what the editor produces', () => {
  it('accepts the response, and snapshot and restore keep marks and indent intact', () => {
    const run = harness();
    run.start('II');
    const part = Object.keys(run.attempt().responses)[0];
    run.send({ type: 'setResponse', part, doc: toResponseDoc(fromResponseDoc(formatted)) });
    const snapshot = JSON.parse(JSON.stringify(run.engine.snapshot()));
    const restored = harness(undefined, run.clock).engine;
    expect(restored.restore(snapshot)).toEqual({ ok: true });
    expect(restored.getState().attempt!.responses[part]).toEqual(formatted);
    expect(toResponseDoc(fromResponseDoc(restored.getState().attempt!.responses[part]))).toEqual(formatted);
  });
});

describe('paste keeps only text, the five marks and paragraphs', () => {
  it('drops foreign structure, styles, links, images and scripts', () => {
    const doc = parseHtml('<h1 style="color:red;font-size:40px">Title</h1>' +
      '<p class="x">a <b>bold</b> <span style="font-weight:700">heavy</span> <span style="font-weight:400">plain</span> ' +
      '<i>it</i> <u>u</u> <span style="text-decoration: underline">su</span> x<sup>2</sup> H<sub>2</sub>O ' +
      '<a href="https://example.invalid/">link</a><img src="x.png" alt="image"><script>bad()</script>' +
      '<s>strike</s> <code>ls -l</code> <mark>hi</mark></p>' +
      '<ul><li>one</li><li>two</li></ul><table><tr><td>cell</td></tr></table>');
    expect(doc).toEqual({ v: 1, paragraphs: [
      { indent: 0, runs: [{ text: 'Title', marks: [] }] },
      { indent: 0, runs: [
        { text: 'a ', marks: [] }, { text: 'bold', marks: ['bold'] }, { text: ' ', marks: [] }, { text: 'heavy', marks: ['bold'] },
        { text: ' plain ', marks: [] }, { text: 'it', marks: ['italic'] }, { text: ' ', marks: [] }, { text: 'u', marks: ['underline'] },
        { text: ' ', marks: [] }, { text: 'su', marks: ['underline'] }, { text: ' x', marks: [] }, { text: '2', marks: ['superscript'] },
        { text: ' H', marks: [] }, { text: '2', marks: ['subscript'] }, { text: 'O linkstrike ls -l hi', marks: [] }
      ] },
      { indent: 0, runs: [{ text: 'one', marks: [] }] },
      { indent: 0, runs: [{ text: 'two', marks: [] }] },
      { indent: 0, runs: [{ text: 'cell', marks: [] }] }
    ] });
  });

  it('reads marks from style attributes as text, so the page policy cannot hide them, and drops every style', () => {
    const doc = parseHtml('<b style="font-weight:normal" id="docs-internal"><span style="font-style: Italic">it</span> plain</b> ' +
      '<span style="vertical-align:super">up</span><span style="vertical-align:sub;color:red">down</span> ' +
      '<span style="FONT-WEIGHT:700;text-decoration-line:underline">bu</span><span style="font-weight:300">light</span>');
    expect(doc.paragraphs[0].runs).toEqual([
      { text: 'it', marks: ['italic'] }, { text: ' plain ', marks: [] }, { text: 'up', marks: ['superscript'] },
      { text: 'down', marks: ['subscript'] }, { text: ' ', marks: [] }, { text: 'bu', marks: ['bold', 'underline'] }, { text: 'light', marks: [] }
    ]);
  });

  it('turns line breaks inside a block into paragraphs and keeps our own indent levels', () => {
    const doc = parseHtml('<p data-indent="3">one<br>two<br><b>three</b><br></p><div>four<span><br></span>five</div>');
    expect(doc.paragraphs.map(p => [p.indent, responseText({ v: 1, paragraphs: [p] })])).toEqual([
      [3, 'one'], [3, 'two'], [3, 'three'], [0, 'four'], [0, 'five']
    ]);
  });

  it('keeps every plain-text line, blank ones included', () => {
    const $start = fromResponseDoc(emptyResponse()).resolve(1);
    const slice = parsePlainText('one\r\n\r\ntwo\rthree\u0000', $start);
    expect(toResponseDoc(schema.node('doc', null, slice.content)).paragraphs.map(p => p.runs.map(r => r.text).join(''))).toEqual(['one', '', 'two', 'three']);
  });

  it('copies out as the same reduced elements', () => {
    const fragment = DOMSerializer.fromSchema(schema).serializeFragment(fromResponseDoc(formatted).content, { document });
    const box = document.createElement('div');
    box.append(fragment);
    expect(box.querySelector('p[data-indent="2"] sup')?.textContent).toBe('10');
    expect(box.querySelector('strong em u')?.textContent).toBe(' SSH');
    expect(box.querySelectorAll('[style]')).toHaveLength(0);
    expect(parseHtml(new XMLSerializer().serializeToString(box).replace(/^<div[^>]*>|<\/div>$/g, ''), true)).toEqual(formatted);
  });

  it('protects ordinary spaces from WebKit clipboard normalization on every copied paragraph', () => {
    const doc = fromResponseDoc({ v: 1, paragraphs: [
      { indent: 0, runs: [{ text: 'A  B', marks: [] }] },
      { indent: 2, runs: [{ text: 'C   D', marks: ['bold'] }] }
    ] });
    const copy = clipboardSerializer.serializeFragment(doc.content, { document });
    expect(Array.from(copy.querySelectorAll('p'), p => [p.style.whiteSpace, p.textContent])).toEqual([
      ['pre-wrap', 'A  B'], ['pre-wrap', 'C   D']
    ]);
    expect(copy.querySelector('p[data-indent="2"] strong')?.textContent).toBe('C   D');
    expect(DOMSerializer.fromSchema(schema).serializeFragment(doc.content, { document }).querySelector('[style]')).toBeNull();
  });
});

describe('the editable box', () => {
  let host: HTMLElement;
  let editor: ResponseEditorHandle;
  const changes: ResponseDoc[] = [];
  const mount = (doc: ResponseDoc = emptyResponse(), extra = {}) => {
    host = document.body.appendChild(document.createElement('div'));
    changes.length = 0;
    editor = createResponseEditor(host, { doc, label: 'Part A response', onChange: d => changes.push(d), ...extra });
    return editor;
  };
  afterEach(() => { editor?.destroy(); host?.remove(); vi.restoreAllMocks(); vi.unstubAllGlobals(); });

  function delayClipboard() {
    let resolveRead!: (text: string) => void, resolveWrite!: () => void;
    const readText = () => new Promise<string>(resolve => { resolveRead = resolve; });
    const writeText = vi.fn(() => new Promise<void>(resolve => { resolveWrite = resolve; }));
    const clipboard = { readText, writeText };
    vi.stubGlobal('ClipboardEvent', Event); // jsdom lacks the event created by EditorView.pasteText.
    vi.spyOn(window, 'navigator', 'get').mockReturnValue({ clipboard } as unknown as Navigator);
    return { resolveRead: (text: string) => resolveRead(text), resolveWrite: () => resolveWrite(), writeText };
  }

  it.each(['unchanged', 'moved', 'replaced', 'blurred', 'locked', 'destroyed'])('only cuts the copied selection after permission (%s)', async scenario => {
    mount();
    editor.insertText('one two');
    editor.focus();
    const node = editor.dom.querySelector('p')!.firstChild!;
    const select = (from: number, to: number) => {
      window.getSelection()!.setBaseAndExtent(node, from, node, to);
      editor.commit();
    };
    select(4, 7);
    const { resolveWrite, writeText } = delayClipboard();
    const operation = editor.clipboard('cut');
    expect(writeText).toHaveBeenCalledWith('two');
    if (scenario === 'moved') select(0, 3);
    if (scenario === 'replaced') editor.setDoc(formatted);
    if (scenario === 'blurred') editor.dom.blur();
    if (scenario === 'locked') editor.setEditable(false);
    if (scenario === 'destroyed') editor.destroy();
    resolveWrite();
    await operation;
    expect(changes.map(responseText)).toEqual(scenario === 'unchanged' ? ['one two', 'one '] : ['one two']);
  });

  it.each(['unchanged', 'edited', 'refocused', 'locked', 'reopened', 'destroyed'])('discards stale toolbar Paste results (%s)', async scenario => {
    mount();
    editor.insertText('kept');
    const { resolveRead } = delayClipboard();
    const operation = editor.clipboard('paste');
    if (scenario === 'edited') editor.insertText('!');
    if (scenario === 'refocused') { editor.dom.blur(); editor.focus(); }
    if (scenario === 'locked' || scenario === 'reopened') editor.setEditable(false);
    if (scenario === 'reopened') editor.setEditable(true);
    if (scenario === 'destroyed') editor.destroy();
    resolveRead('paste');
    await operation;
    expect(changes.map(responseText)).toEqual(scenario === 'unchanged' ? ['kept', 'keptpaste'] :
      scenario === 'edited' ? ['kept', 'kept!'] : ['kept']);
  });

  it('switches off spell-check, autocorrect and automatic capitals, and names itself', () => {
    const dom = mount().dom;
    expect(dom.getAttribute('contenteditable')).toBe('true');
    expect(dom.getAttribute('spellcheck')).toBe('false');
    expect(dom.getAttribute('autocorrect')).toBe('off');
    expect(dom.getAttribute('autocapitalize')).toBe('off');
    expect(dom.getAttribute('aria-label')).toBe('Part A response');
    expect(dom.getAttribute('role')).toBe('textbox');
    expect(dom.getAttribute('aria-multiline')).toBe('true');
  });

  it('applies each mark, reports it and stores it on every edit', () => {
    mount({ v: 1, paragraphs: [{ indent: 0, runs: [{ text: 'abc', marks: [] }] }] });
    for (const mark of ['bold', 'italic', 'underline', 'superscript', 'subscript'] as const) {
      editor.insertText('x');
      expect(editor.run(mark)).toBe(true);
      expect(editor.status().marks[mark]).toBe(true);
      editor.insertText(mark[0]);
      expect(editor.run(mark)).toBe(true);
    }
    const doc = changes[changes.length - 1];
    expect(doc.paragraphs[0].runs.filter(run => run.marks.length).map(run => [run.text, run.marks])).toEqual([
      ['b', ['bold']], ['i', ['italic']], ['u', ['underline']], ['s', ['superscript']], ['s', ['subscript']]
    ]);
  });

  it('keeps superscript and subscript exclusive', () => {
    mount({ v: 1, paragraphs: [{ indent: 0, runs: [{ text: 'H2O', marks: [] }] }] });
    editor.focus();
    editor.run('superscript');
    editor.run('subscript');
    expect(editor.status().marks).toMatchObject({ superscript: false, subscript: true });
  });

  it('indents up to the limit, and undo and redo step through more than twenty edits', () => {
    mount();
    for (let level = 1; level <= MAX_INDENT; level++) expect(editor.run('indent')).toBe(true);
    expect(editor.run('indent')).toBe(false);
    expect(editor.getDoc().paragraphs[0].indent).toBe(MAX_INDENT);
    mount();
    let now = 1_000_000;
    const clock = vi.spyOn(Date, 'now').mockImplementation(() => (now += 1000));
    for (let i = 0; i < 25; i++) editor.insertText(String.fromCharCode(97 + i));
    clock.mockRestore();
    expect(responseText(editor.getDoc())).toBe('abcdefghijklmnopqrstuvwxy');
    for (let i = 0; i < 25; i++) expect(editor.run('undo'), `undo ${i + 1}`).toBe(true);
    expect(responseText(editor.getDoc())).toBe('');
    expect(editor.run('undo')).toBe(false);
    for (let i = 0; i < 25; i++) expect(editor.run('redo'), `redo ${i + 1}`).toBe(true);
    expect(responseText(editor.getDoc())).toBe('abcdefghijklmnopqrstuvwxy');
  });

  it('refuses input past the character limit and says so once', async () => {
    const refused = vi.fn();
    mount({ v: 1, paragraphs: [{ indent: 0, runs: [{ text: 'x'.repeat(MAX_LENGTH - 1), marks: [] }] }] }, { onRefused: refused });
    expect(editor.insertText('y')).toBe(true);
    expect(editor.insertText('z')).toBe(false);
    expect(editor.insertText('zz')).toBe(false);
    await Promise.resolve();
    expect(refused).toHaveBeenCalledTimes(1);
    expect(responseLength(editor.getDoc())).toBe(MAX_LENGTH);
  });

  it('becomes read-only: no edits, no formatting, the box says so', () => {
    mount();
    editor.insertText('kept');
    editor.setEditable(false);
    expect(editor.dom.getAttribute('contenteditable')).toBe('false');
    expect(editor.dom.getAttribute('aria-readonly')).toBe('true');
    expect(editor.insertText('lost')).toBe(false);
    expect(editor.run('bold')).toBe(false);
    expect(editor.status()).toMatchObject({ editable: false, canUndo: false, canRedo: false, canIndent: false });
    expect(responseText(editor.getDoc())).toBe('kept');
  });

  it('replaces its content on restore without an undo step back to the old text', () => {
    mount();
    editor.insertText('old');
    editor.setDoc(formatted);
    expect(editor.getDoc()).toEqual(formatted);
    expect(editor.run('undo')).toBe(false);
  });

  it('binds the spec table and asks its host for the picker and the toolbar', () => {
    const requests: string[] = [];
    mount(emptyResponse(), { onRequest: (r: string) => requests.push(r) });
    const press = (init: KeyboardEventInit) => editor.dom.dispatchEvent(new KeyboardEvent('keydown', { bubbles: true, cancelable: true, ...init }));
    press({ key: '?', code: 'Slash', keyCode: 191, ctrlKey: true, shiftKey: true });
    press({ key: 'F10', code: 'F10', keyCode: 121, altKey: true });
    expect(requests).toEqual(['symbols', 'toolbar']);
    expect(Object.keys(SHORTCUTS)).toEqual(['bold', 'italic', 'underline', 'superscript', 'subscript', 'undo', 'redo', 'symbols', 'toolbar']);
  });

  it.each([
    ['+', 'Equal', 'superscript'], ['=', 'Equal', 'superscript'],
    ['_', 'Minus', 'subscript'], ['-', 'Minus', 'subscript']
  ] as const)('formats with Ctrl+Shift+%s without bubbling the keydown to host zoom (UI-KEY-15)', (key, code, mark) => {
    mount({ v: 1, paragraphs: [{ indent: 0, runs: [{ text: 'Alpha', marks: [] }] }] }, { selection: { anchor: 1, head: 6 } });
    const bubbled = vi.fn();
    const held: string[] = [];
    host.addEventListener('keydown', bubbled);
    host.addEventListener(EDITOR_SHORTCUT_EVENT, event => held.push((event as CustomEvent<string>).detail));
    const event = new KeyboardEvent('keydown', { key, code, ctrlKey: true, shiftKey: true, bubbles: true, cancelable: true });
    editor.dom.dispatchEvent(event);
    expect(changes.map(doc => doc.paragraphs[0].runs)).toEqual([[{ text: 'Alpha', marks: [mark] }]]);
    expect(event.defaultPrevented).toBe(true);
    expect(bubbled).not.toHaveBeenCalled();
    expect(held).toEqual([code]);
  });

  it('leaves ordinary zoom and unhandled script chords to the host (UI-KEY-12)', () => {
    mount();
    const seen: string[] = [];
    host.addEventListener('keydown', event => seen.push(event.key));
    const press = (key: string, code: string, shiftKey = false) => {
      const event = new KeyboardEvent('keydown', { key, code, ctrlKey: true, shiftKey, bubbles: true, cancelable: true });
      expect(editor.dom.dispatchEvent(event)).toBe(true);
    };
    press('=', 'Equal');
    press('+', 'NumpadAdd');
    press('-', 'Minus');
    press('0', 'Digit0');
    editor.setEditable(false);
    press('+', 'Equal', true);
    press('-', 'Minus', true);
    expect(seen).toEqual(['=', '+', '-', '0', '+', '-']);
  });

  it('reports the actual key of an editor shortcut while leaving native clipboard defaults and ordinary repeats alone', () => {
    mount();
    const held: string[] = [];
    host.addEventListener(EDITOR_SHORTCUT_EVENT, event => held.push((event as CustomEvent<string>).detail));
    const press = (init: KeyboardEventInit) => editor.dom.dispatchEvent(new KeyboardEvent('keydown', { bubbles: true, cancelable: true, ...init }));
    // A layout can put the B character on a different physical key.
    expect(press({ key: 'b', code: 'KeyP', ctrlKey: true })).toBe(false);
    expect(editor.status().marks.bold).toBe(true);
    for (const key of ['c', 'v', 'x']) expect(press({ key, code: 'Key' + key.toUpperCase(), ctrlKey: true })).toBe(true);
    expect(held).toEqual(['KeyP', 'KeyC', 'KeyV', 'KeyX']);
    press({ key: 'Enter', code: 'Enter' });
    press({ key: 'Backspace', code: 'Backspace' });
    press({ key: 'i', code: 'KeyI', ctrlKey: true, isComposing: true });
    press({ key: 'i', code: 'KeyI', ctrlKey: true, modifierAltGraph: true });
    press({ key: 'q', code: 'KeyQ', ctrlKey: true });
    expect(press({ key: 'b', code: 'KeyB', repeat: true })).toBe(true);
    expect(held).toHaveLength(4);
  });
});

describe('the read-only view', () => {
  it('draws a stored response with the same elements, as text only', () => {
    const host = document.body.appendChild(document.createElement('div'));
    const hostile: ResponseDoc = { v: 1, paragraphs: [...formatted.paragraphs, { indent: 0, runs: [{ text: '<img src=x onerror=alert(1)>', marks: ['bold'] }] }] };
    render(h(ResponseView, { doc: hostile, label: 'Part A response' }), host);
    expect(host.querySelectorAll('p')).toHaveLength(5);
    expect(host.querySelector('p[data-indent="2"] sup')?.textContent).toBe('10');
    expect(host.querySelector('strong em u')?.textContent).toBe(' SSH');
    expect(host.querySelector('img')).toBeNull();
    expect(host.querySelectorAll('p')[4].textContent).toBe('<img src=x onerror=alert(1)>');
    render(null, host);
    host.remove();
  });
});

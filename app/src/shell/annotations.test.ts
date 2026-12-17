// @vitest-environment jsdom
// Annotation anchoring end to end in a DOM (#84): content drawn by the real renderer, a selection made of DOM ranges,
// the anchor through JSON and the engine snapshot, and the marks painted back onto freshly drawn content. The shell is
// where the engine, the renderer and the annotations module meet, so the test lives here (ADR 0001 section 12).
import { h, render } from 'preact';
import { afterEach, describe, expect, it } from 'vitest';
import {
  addAnnotation, anchorFromRange, anchorFromSelection, anchorText, annotationCommand, annotationsOf, findScope,
  isAnnotatableScope, marksFor, ownerOf, paintedText, questionScopes, rangeForAnchor, readAnnotations, removeAnnotation,
  type Annotation, type TextAnchor,
} from '../annotations';
import type { ContentBlock } from '../content/types';
import { createEngine } from '../engine';
import { Blocks, MARK_ATTRIBUTE, OFFSET_ATTRIBUTE, planBlocks, planText, runsOf, scopeText, type TextMark } from '../render';
import { fixtureScopes, fixturePackage, FIXTURES } from '../render/test-scopes';
import { full, harness } from '../testing/session-support';

type Drawn = { blocks: readonly ContentBlock[]; scope: string; marks?: readonly TextMark[] };

const hosts: HTMLElement[] = [];
/** Draws scopes into a fresh host, as a screen does after navigation. */
function draw(...scopes: Drawn[]): HTMLElement {
  const host = document.createElement('div');
  document.body.append(host);
  hosts.push(host);
  render(h('div', null, scopes.map((item) => h(Blocks, { key: item.scope, blocks: item.blocks, scope: item.scope, exam: 'fx-full', marks: item.marks }))), host);
  return host;
}
/** Draws again into the same host: Preact diffs its own DOM, nothing else touches it. */
const redraw = (host: HTMLElement, ...scopes: Drawn[]) =>
  render(h('div', null, scopes.map((item) => h(Blocks, { key: item.scope, blocks: item.blocks, scope: item.scope, exam: 'fx-full', marks: item.marks }))), host);
afterEach(() => { for (const host of hosts.splice(0)) { render(null, host); host.remove(); } document.getSelection()?.removeAllRanges(); });

/** Text nodes of an element in document order: the only way the tests find DOM points, independent of the contract. */
function textNodes(root: Node): Text[] {
  const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
  const out: Text[] = [];
  while (walker.nextNode()) out.push(walker.currentNode as Text);
  return out;
}
/** The DOM point at character `index` of an element's text, counting through its text nodes. */
function pointAtChar(root: Node, index: number, bias: 'start' | 'end'): [Text, number] {
  let at = 0;
  for (const node of textNodes(root)) {
    const length = node.data.length;
    if (bias === 'start' ? index < at + length : index <= at + length) return [node, index - at];
    at += length;
  }
  throw new Error(`No character ${index}`);
}
/** A DOM range over characters [from, to) of an element's text, as a pointer drag would leave it. */
function charRange(root: Node, from: number, to: number): Range {
  const range = document.createRange();
  range.setStart(...pointAtChar(root, from, 'start'));
  range.setEnd(...pointAtChar(root, to, 'end'));
  return range;
}
/** The `nth` occurrence (from 0) of a needle in an element's text. */
function occurrence(root: Node, needle: string, nth = 0): number {
  const text = root.textContent ?? '';
  let at = -1;
  for (let count = 0; count <= nth; count += 1) { at = text.indexOf(needle, at + 1); if (at < 0) throw new Error(`No ${needle} #${nth}`); }
  return at;
}
const scopeEl = (host: ParentNode, scope: string) => findScope(host, scope)!;
const mark = (anchor: TextAnchor, id = '1', rest: Partial<TextMark> = {}): TextMark =>
  ({ id, start: anchor.start, end: anchor.end, colour: 'yellow', underline: 'none', ...rest });

/** The contract of #77 holds with marks drawn: contiguous runs, each one element with one text node, no stray text. */
function expectContract(scope: Element, blocks: readonly ContentBlock[]) {
  const runs = runsOf(scope);
  let at = 0;
  for (const run of runs) { expect(run.start).toBe(at); at = run.end; }
  expect(scopeText(scope)).toBe(planText(planBlocks(blocks)));
  for (const node of textNodes(scope)) expect(node.parentElement!.hasAttribute(OFFSET_ATTRIBUTE)).toBe(true);
}

const STEM = 'fx-full-q01.stem';
const CONTENT: ContentBlock[] = [
  { type: 'paragraph', text: ['Run ', { code: 'netstat -an' }, ' then check the ', { em: 'listening' }, ' ports.'] },
  { type: 'list', style: 'unordered', items: ['First item', 'Second item'] },
  { type: 'table', columns: ['Host', 'Port'], rows: [['alpha', '22'], ['beta', [{ code: '443' }]]], row_numbers: true, caption: 'Open ports' },
  { type: 'log', caption: 'Auth log', rows: [{ n: 7, text: 'Jan 1 sshd: accepted key for ops' }, { n: 8, text: 'Jan 1 sshd: failed password for root' }] },
  { type: 'code', variant: 'terminal', text: 'chmod 600 key.pem' },
  { type: 'message', headers: [{ name: 'From', value: 'ops desk' }], body: [{ type: 'paragraph', text: 'Please rotate the key today.' }] },
];

describe('select, serialize, re-render and restore give the same text', () => {
  const text = planText(planBlocks(CONTENT));
  const cases: [string, number, number][] = [
    ['single block, plain text', text.indexOf('then'), text.indexOf('check') + 5],
    ['single block, across an inline code chip and emphasis', text.indexOf('stat'), text.indexOf('listen') + 6],
    ['across blocks: list into table', text.indexOf('cond item'), text.indexOf('alpha') + 3],
    ['in a table, across rows and their row numbers', text.indexOf('alpha'), text.indexOf('443') + 2],
    ['in a log, across rows and their row numbers', text.indexOf('accepted'), text.indexOf('failed') + 6],
    ['in a terminal block', text.indexOf('600'), text.indexOf('.pem')],
    ['in a message, header value into body', text.indexOf('desk'), text.indexOf('rotate') + 6],
    ['the whole scope', 0, text.length],
  ];
  it.each(cases)('%s', (_, from, to) => {
    const host = draw({ blocks: CONTENT, scope: STEM });
    const range = charRange(scopeEl(host, STEM), from, to);
    const selected = range.toString();
    expect(selected).toBe(text.slice(from, to));
    const anchor = anchorFromRange(range, { accept: isAnnotatableScope })!;
    expect(anchor).toEqual({ scope: STEM, start: from, end: to });

    const stored: TextAnchor = JSON.parse(JSON.stringify(anchor));
    // Navigation: the content is drawn afresh in a new host, with the mark as an input of the render.
    const fresh = draw({ blocks: CONTENT, scope: STEM, marks: [mark(stored)] });
    const scope = scopeEl(fresh, STEM);
    expect(paintedText(scope, '1')).toBe(selected);
    expect(anchorText(stored, fresh)).toBe(selected);
    expect(rangeForAnchor(stored, fresh)!.toString()).toBe(selected);
    expectContract(scope, CONTENT);
    // Selecting the painted text again gives the same anchor.
    expect(anchorFromRange(rangeForAnchor(stored, fresh)!)).toEqual(stored);
    // Re-render in place without the mark: the DOM returns to its unmarked shape.
    redraw(fresh, { blocks: CONTENT, scope: STEM });
    expect(scope.querySelector(`[${MARK_ATTRIBUTE}]`)).toBeNull();
    expectContract(scope, CONTENT);
  });

  it('ends placed on elements rather than text (a row number, a block edge) move to the nearest text inside', () => {
    const host = draw({ blocks: CONTENT, scope: STEM });
    const scope = scopeEl(host, STEM);
    const range = document.createRange();
    range.setStartBefore(scope.querySelector('.Log__n')!); // the gutter of row 7, drawn by CSS
    range.setEndAfter(scope.querySelectorAll('.Log__row')[1]);
    const anchor = anchorFromRange(range)!;
    expect(text.slice(anchor.start, anchor.end)).toBe('Jan 1 sshd: accepted key for opsJan 1 sshd: failed password for root');
  });

  it.each(FIXTURES)('every scope of %s round-trips its middle half', (id) => {
    let checked = 0;
    for (const { path, blocks } of fixtureScopes(fixturePackage(id))) {
      const full = planText(planBlocks(blocks));
      if (full.length < 4) continue;
      const scope = `${id}-${path.replace(/[^A-Za-z0-9]+/g, '-')}.stem`;
      const host = draw({ blocks, scope });
      const [from, to] = [Math.floor(full.length / 4), Math.ceil((3 * full.length) / 4)];
      const anchor = anchorFromRange(charRange(scopeEl(host, scope), from, to));
      if (!/\S/.test(full.slice(from, to))) { expect(anchor).toBeNull(); continue; }
      expect(anchor, path).toEqual({ scope, start: from, end: to });
      const fresh = draw({ blocks, scope, marks: [mark(JSON.parse(JSON.stringify(anchor)))] });
      expect(paintedText(scopeEl(fresh, scope), '1'), path).toBe(full.slice(from, to));
      expectContract(scopeEl(fresh, scope), blocks);
      checked += 1;
    }
    expect(checked).toBeGreaterThan(id === 'fx-full' ? 60 : 20);
  });
});

describe('overlapping annotations', () => {
  it('both restore, and removing either leaves the other intact', () => {
    const text = planText(planBlocks(CONTENT));
    const host = draw({ blocks: CONTENT, scope: STEM });
    const scope = scopeEl(host, STEM);
    const first = anchorFromRange(charRange(scope, text.indexOf('netstat'), text.indexOf('listening') + 9))!;
    const second = anchorFromRange(charRange(scope, text.indexOf('check'), text.indexOf('Second') + 6))!;
    let list: Annotation[] = [];
    for (const anchor of [first, second]) { const result = addAnnotation(list, anchor); if (!result.ok) throw new Error(result.reason); list = result.list; }
    const stored = readAnnotations(JSON.parse(JSON.stringify({ v: 1, items: list })));
    expect(stored).toEqual(list);

    const fresh = draw({ blocks: CONTENT, scope: STEM, marks: marksFor(stored, STEM) });
    const painted = scopeEl(fresh, STEM);
    expect(paintedText(painted, '1')).toBe(text.slice(first.start, first.end));
    expect(paintedText(painted, '2')).toBe(text.slice(second.start, second.end));
    // In the overlap the later mark sits inside the earlier one.
    const nested = Array.from(painted.querySelectorAll(`[${MARK_ATTRIBUTE}="2"]`)).filter((element) => element.parentElement?.getAttribute(MARK_ATTRIBUTE) === '1');
    expect(nested.map((element) => element.textContent).join('')).toBe(text.slice(second.start, first.end));
    expect(painted.querySelector(`[${MARK_ATTRIBUTE}="1"] [${MARK_ATTRIBUTE}="1"], [${MARK_ATTRIBUTE}="2"] > [${MARK_ATTRIBUTE}="1"]`)).toBeNull();
    expectContract(painted, CONTENT);

    for (const [removed, kept, keptAnchor] of [[1, '2', second], [2, '1', first]] as const) {
      const rest = removeAnnotation(stored, removed);
      expect(rest).toHaveLength(1);
      redraw(fresh, { blocks: CONTENT, scope: STEM, marks: marksFor(rest, STEM) });
      expect(painted.querySelector(`[${MARK_ATTRIBUTE}="${removed}"]`)).toBeNull();
      expect(paintedText(painted, kept)).toBe(text.slice(keptAnchor.start, keptAnchor.end));
      expectContract(painted, CONTENT);
    }
  });
});

describe('identical strings', () => {
  it('anchors only the occurrence selected, after re-render', () => {
    const blocks: ContentBlock[] = [{ type: 'paragraph', text: 'Rotate the key, then store the key offline.' }, { type: 'paragraph', text: 'The key is kept.' }];
    const host = draw({ blocks, scope: STEM });
    const scope = scopeEl(host, STEM);
    for (const nth of [0, 1, 2]) {
      const at = occurrence(scope, 'key', nth);
      const anchor = anchorFromRange(charRange(scope, at, at + 3))!;
      expect(anchor.start).toBe(at);
      const fresh = draw({ blocks, scope: STEM, marks: [mark(JSON.parse(JSON.stringify(anchor)))] });
      const marks = Array.from(scopeEl(fresh, STEM).querySelectorAll(`[${MARK_ATTRIBUTE}]`));
      expect(marks).toHaveLength(1);
      expect(marks[0].textContent).toBe('key');
      expect(Number(marks[0].querySelector(`[${OFFSET_ATTRIBUTE}]`)!.getAttribute(OFFSET_ATTRIBUTE))).toBe(at);
    }
  });
});

describe('selections across scopes, outside content and in fields (documented rule in anchor.ts)', () => {
  const stem: ContentBlock[] = [{ type: 'paragraph', text: 'Which control limits the damage?' }];
  const option: ContentBlock[] = [{ type: 'paragraph', text: 'Least privilege' }];
  const directions: ContentBlock[] = [{ type: 'paragraph', text: 'Choose the best answer.' }];
  const OPTION = 'fx-full-q01.option-A';
  const DIRECTIONS = 'fx-full.directions';
  const drawQuestion = () => draw({ blocks: directions, scope: DIRECTIONS }, { blocks: stem, scope: STEM }, { blocks: option, scope: OPTION });

  it('a selection from the stem into an option is clipped to the stem', () => {
    const host = drawQuestion();
    const range = document.createRange();
    range.setStart(...pointAtChar(scopeEl(host, STEM), 'Which control '.length, 'start'));
    range.setEnd(...pointAtChar(scopeEl(host, OPTION), 5, 'end'));
    expect(anchorFromRange(range, { accept: isAnnotatableScope })).toEqual({ scope: STEM, start: 14, end: 32 });
  });

  it('one that starts past the stem text, or in directions, keeps only the part in the scope where it ends', () => {
    const host = drawQuestion();
    const range = document.createRange();
    range.setStart(scopeEl(host, STEM), scopeEl(host, STEM).childNodes.length);
    range.setEnd(...pointAtChar(scopeEl(host, OPTION), 5, 'end'));
    expect(anchorFromRange(range, { accept: isAnnotatableScope })).toEqual({ scope: OPTION, start: 0, end: 5 });
    range.setStart(...pointAtChar(scopeEl(host, DIRECTIONS), 3, 'start'));
    range.setEnd(...pointAtChar(scopeEl(host, STEM), 5, 'end'));
    expect(anchorFromRange(range, { accept: isAnnotatableScope })).toEqual({ scope: STEM, start: 0, end: 5 });
    // Without the filter, directions are a scope like any other and keep the selection.
    expect(anchorFromRange(range)?.scope).toBe(DIRECTIONS);
  });

  it('selections outside every scope, only white space, or collapsed give no anchor', () => {
    const host = drawQuestion();
    const outside = document.createElement('p');
    outside.textContent = 'Question 1 of 60';
    document.body.prepend(outside);
    const range = document.createRange();
    range.selectNodeContents(outside);
    expect(anchorFromRange(range)).toBeNull();
    range.setStart(...pointAtChar(scopeEl(host, STEM), 5, 'start'));
    range.setEnd(...pointAtChar(scopeEl(host, STEM), 6, 'end')); // one space
    expect(anchorFromRange(range)).toBeNull();
    range.collapse(true);
    expect(anchorFromRange(range)).toBeNull();
    outside.remove();
  });

  it('a selection inside a response editor or a note field creates no anchor', () => {
    const host = drawQuestion();
    const editor = document.createElement('div');
    editor.setAttribute('contenteditable', 'true');
    editor.textContent = 'My response names the key.';
    const note = document.createElement('textarea');
    note.value = 'A note about the key';
    document.body.append(editor, note);
    const inEditor = document.createRange();
    inEditor.selectNodeContents(editor);
    expect(anchorFromRange(inEditor)).toBeNull();
    // From the stem into the editor: one end is in the editor, so nothing is anchored.
    const mixed = document.createRange();
    mixed.setStart(...pointAtChar(scopeEl(host, STEM), 0, 'start'));
    mixed.setEnd(editor.firstChild!, 5);
    expect(anchorFromRange(mixed)).toBeNull();

    // A document selection over the stem gives an anchor, until a text field takes focus.
    const selection = document.getSelection()!;
    selection.removeAllRanges();
    selection.addRange(charRange(scopeEl(host, STEM), 0, 5));
    expect(anchorFromSelection(selection)).toEqual({ scope: STEM, start: 0, end: 5 });
    note.focus();
    note.select();
    expect(anchorFromSelection(selection)).toBeNull();
    note.blur();
    editor.focus();
    selection.removeAllRanges();
    selection.addRange(inEditor);
    expect(anchorFromSelection(selection)).toBeNull();
    editor.remove();
    note.remove();
  });
});

describe('anchors are plain data stored per owner in the engine', () => {
  const pack = full.pack;
  const blocksOf = (list: unknown) => list as ContentBlock[];

  it('round-trip through the engine snapshot and paint the same text after restore', () => {
    const h1 = harness(pack);
    h1.start('I');
    const question = pack.section1.questions[0];
    const scopes = questionScopes(question);
    const host = draw({ blocks: blocksOf(question.stem), scope: scopes.stem }, { blocks: blocksOf(question.options.B), scope: scopes.options.B });
    const stemText = scopeText(scopeEl(host, scopes.stem));
    const optionText = scopeText(scopeEl(host, scopes.options.B));
    const anchors = [
      anchorFromRange(charRange(scopeEl(host, scopes.stem), 2, stemText.length - 1), { accept: isAnnotatableScope })!,
      anchorFromRange(charRange(scopeEl(host, scopes.options.B), 0, Math.min(8, optionText.length)), { accept: isAnnotatableScope })!,
    ];
    let list: Annotation[] = [];
    for (const anchor of anchors) {
      expect(ownerOf(anchor.scope)).toBe(question.id);
      const result = addAnnotation(list, anchor, { style: { colour: 'pink', underline: 'solid' }, note: 'Check this' });
      if (!result.ok) throw new Error(result.reason);
      list = result.list;
    }
    h1.send(annotationCommand('I', question.id, list));

    const snapshot = JSON.parse(JSON.stringify(h1.engine.snapshot()));
    const other = createEngine(h1.deps);
    expect(other.restore(snapshot)).toEqual({ ok: true });
    const restored = annotationsOf(other.getState().attempt!.annotations, 'I', scopes.owners);
    expect(restored).toEqual(list);

    const fresh = draw(
      { blocks: blocksOf(question.stem), scope: scopes.stem, marks: marksFor(restored, scopes.stem) },
      { blocks: blocksOf(question.options.B), scope: scopes.options.B, marks: marksFor(restored, scopes.options.B) },
    );
    expect(paintedText(scopeEl(fresh, scopes.stem), '1')).toBe(stemText.slice(anchors[0].start, anchors[0].end));
    expect(paintedText(scopeEl(fresh, scopes.options.B), '2')).toBe(optionText.slice(anchors[1].start, anchors[1].end));
    expect(scopeEl(fresh, scopes.stem).querySelector('.Mark--pink.Mark--underline')).not.toBeNull();
  });

  it("a set's stimulus annotations show on every question of the set, and a question's own do not", () => {
    const h1 = harness(pack);
    h1.start('I');
    const set = pack.section1.questions.filter((question) => question.stimulus && 'ref' in question.stimulus);
    const [first, second] = set;
    const ref = (first.stimulus as { ref: string }).ref;
    expect((second.stimulus as { ref: string }).ref).toBe(ref);
    const stimulus = pack.section1.stimuli.find((item) => item.id === ref)!;
    const firstScopes = questionScopes(first);
    const secondScopes = questionScopes(second);
    expect(firstScopes.stimulus).toBe(secondScopes.stimulus);

    h1.send({ type: 'goToQuestion', index: first.number - 1 });
    const host = draw({ blocks: blocksOf(stimulus.blocks), scope: firstScopes.stimulus! }, { blocks: blocksOf(first.stem), scope: firstScopes.stem });
    const onStimulus = anchorFromRange(charRange(scopeEl(host, firstScopes.stimulus!), 3, 30), { accept: isAnnotatableScope })!;
    const onStem = anchorFromRange(charRange(scopeEl(host, firstScopes.stem), 0, 6), { accept: isAnnotatableScope })!;
    for (const anchor of [onStimulus, onStem]) {
      const owner = ownerOf(anchor.scope)!;
      const current = annotationsOf(h1.attempt().annotations, 'I', [owner]);
      const result = addAnnotation(current, anchor);
      if (!result.ok) throw new Error(result.reason);
      h1.send(annotationCommand('I', owner, result.list));
    }
    expect(Object.keys(h1.attempt().annotations).sort()).toEqual([`I:${first.id}`, `I:${ref}`].sort());

    h1.send({ type: 'goToQuestion', index: second.number - 1 });
    const shown = annotationsOf(h1.attempt().annotations, 'I', secondScopes.owners);
    expect(shown.map((item) => item.anchor)).toEqual([onStimulus]);
    const fresh = draw(
      { blocks: blocksOf(stimulus.blocks), scope: secondScopes.stimulus!, marks: marksFor(shown, secondScopes.stimulus!) },
      { blocks: blocksOf(second.stem), scope: secondScopes.stem, marks: marksFor(shown, secondScopes.stem) },
    );
    expect(paintedText(scopeEl(fresh, secondScopes.stimulus!), '1')).toBe(planText(planBlocks(blocksOf(stimulus.blocks))).slice(3, 30));
    expect(scopeEl(fresh, secondScopes.stem).querySelector(`[${MARK_ATTRIBUTE}]`)).toBeNull();
  });
});

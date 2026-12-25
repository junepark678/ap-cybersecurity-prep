import { describe, expect, it } from 'vitest';
import { droppedItem, droppedPack } from '../testing/dropped-pack';
import { readDroppedPack } from './dropped-pack';

const SKILLS = new Set(['cy-1-1', 'bc-u3-chain']);
const read = (value: unknown, name = 'mine') => readDroppedPack(name, typeof value === 'string' ? value : JSON.stringify(value), SKILLS);
const reason = (value: unknown, name?: string): string => {
  const found = read(value, name);
  if (found === 'unfinished' || !('refused' in found)) throw new Error(`not refused: ${JSON.stringify(found)}`);
  return found.refused;
};
/** A pack of one question with the given fields replaced. */
const withItem = (over: Parameters<typeof droppedItem>[3], skill = 'cy-1-1') => droppedPack('mine', [droppedItem('mine', 1, skill, over)]);
const chain = (stem: unknown) => withItem({ stem }, 'bc-u3-chain');

describe('a dropped pack', () => {
  it('is read when it is whole and right', () => {
    const pack = droppedPack('mine', [droppedItem('mine', 1), droppedItem('mine', 2, 'bc-u3-chain')]);
    expect(read(pack)).toEqual({ pack });
    expect(read(JSON.stringify(pack, null, 2))).toEqual({ pack });
  });

  it('is waited for while any part of it is still to come', () => {
    const whole = JSON.stringify(droppedPack('mine', [droppedItem('mine', 1, 'cy-1-1', {
      stem: [{ type: 'paragraph', text: 'A quote " a slash \\ a tab \t and a \u0001' }], est_seconds: 120 })]), null, 1);
    for (let length = 0; length < whole.length; length++) expect(read(whole.slice(0, length)), whole.slice(0, length)).toBe('unfinished');
    for (const cut of ['{"a": tr', '{"a": -', '{"a": 1.', '{"a": 1e+', '{"a": "\\u00', '{"a": "\\', '[fals', '{"a":[{"b":nu']) expect(read(cut), cut).toBe('unfinished');
  });

  it('says on which line it is not JSON', () => {
    expect(reason('{\n "format": 1,\n}')).toBe('It is not valid JSON. The first mistake is on line 3.');
    for (const bad of ['{]', '{"a" 1}', '{"a":1 "b":2}', 'format: 1', '{"a":1}}', "{'a':1}", '{"a":01}', '// note']) expect(reason(bad), bad).toContain('not valid JSON');
  });

  it.each<[string, unknown, string]>([
    ['text that is not ASCII', '{"format":1,"id":"mine\ufffd\ufffd"}', 'not plain ASCII'],
    ['a name twice', '{"format":1,"format":1}', 'The name “format” appears twice'],
    ['another format', { ...droppedPack(), format: 2 }, 'not a question pack'],
    ['not an object', [1], 'not a question pack'],
    ['no id', { format: 1, items: [droppedItem()], sheets: [] }, 'not a question pack'],
    ['another name than the file', droppedPack('other'), 'calls itself “other” and the file is named “mine.json”'],
    ['no questions', droppedPack('mine', []), 'holds no questions'],
    ['a focus sheet', { ...droppedPack(), sheets: [{}] }, 'holds focus sheets'],
    ['more than 500 questions', droppedPack('mine', Array.from({ length: 501 }, (_, i) => droppedItem('mine', i + 1))), 'holds 501 questions'],
    ['a figure', withItem({ stem: [{ type: 'figure', src: 'figures/cy-1-1/a.svg', alt: 'a' }] }), 'has a figure'],
    ['a figure inside a message', withItem({ stem: [{ type: 'message', headers: [{ name: 'a', value: 'b' }], body: [{ type: 'figure' }] }] }), 'has a figure'],
    ['a skill of its own', withItem({ skill: 'cy-9-9' }), 'Question 1 (x-mine-001) is for the skill “cy-9-9”'],
    ['the id of a built-in question', withItem({ id: 'cy-1-1-s01' }), 'needs an id of the form “x-mine-001”'],
    ['the id of another pack', withItem({ id: 'x-other-001' }), 'needs an id of the form'],
    ['one id twice', droppedPack('mine', [droppedItem(), droppedItem()]), 'Two questions have the id “x-mine-001”'],
    ['a missing field', withItem({ explanation: undefined }), 'Question 1 (x-mine-001) has no “explanation”'],
    ['a field of its own', withItem({ onclick: 'x' } as never), 'has “onclick”, which packs do not have'],
    ['a difficulty of its own', withItem({ difficulty: 'brutal' }), '“difficulty” is not filled in'],
    ['a block of its own', withItem({ stem: [{ type: 'html', text: '<p>' }] }), '“stem[0]'],
    ['text that is not text', withItem({ stem: [{ type: 'paragraph', text: 5 }] }), '“stem[0].text” is not filled in'],
    ['a table as text', chain([{ type: 'table', columns: ['a'], rows: 'none' }]), '“stem[0].rows” is not filled in'],
    ['no right option', withItem({ answer: { kind: 'choice', order: 'shuffle', options: droppedItem().answer.kind === 'choice'
      ? (droppedItem().answer as { options: object[] }).options.map(option => ({ ...option, correct: false })) : [] } }), 'exactly one correct option'],
    ['feedback by letter', withItem({ answer: { kind: 'choice', order: 'shuffle', options: (droppedItem().answer as { options: object[] }).options
      .map(option => ({ ...option, feedback: 'Option B is wrong.' })) } }), 'names an option by its letter'],
    ['a short table row', withItem({ stem: [{ type: 'table', columns: ['a', 'b'], rows: [['1']] }] }), 'has a table row'],
    ['line numbers out of order', withItem({ stem: [{ type: 'log', rows: [{ n: 2, text: 'a' }, { n: 2, text: 'b' }] }] }), 'line numbers'],
    ['a diagram step that is missing', chain([{ type: 'diagram', kind: 'flow', alt: 'a', data: { nodes: [{ id: 'a', label: 'A' }], edges: [{ from: 'a', to: 'b' }] } }]), 'has a diagram'],
    ['bad TeX in a block', chain([{ type: 'math-display', tex: '\\href{x}{y}' }]), 'a formula the app cannot draw'],
    ['bad TeX in a sentence', chain([{ type: 'paragraph', text: 'Take \\(\\frac{1}\\) of it.' }]), 'a formula the app cannot draw'],
    ['an unclosed formula in a table cell', chain([{ type: 'table', columns: ['a'], rows: [['\\(x']] }]), 'a formula the app cannot draw'],
  ])('is refused for %s', (_, value, words) => {
    expect(reason(value)).toContain(words);
  });

  it('takes a backslash in a cy question as a backslash', () => {
    const pack = withItem({ stem: [{ type: 'code', text: 'dir C:\\(x' }] });
    expect(read(pack)).toEqual({ pack });
  });

  it('never throws', () => {
    expect(reason(`${'['.repeat(200_000)}${']'.repeat(200_000)}`)).toBe('The app could not read it.');
    for (const odd of ['null', '1', '"x"', '{"format":1,"id":"mine","items":[null,1,"x",[]],"sheets":[]}', '{"format":1,"id":"mine","items":{},"sheets":[]}']) {
      expect(reason(odd), odd).toBeTruthy();
    }
  });
});

describe('a large pack', () => {
  it('is told from a half-copied one however long its strings are', () => {
    const text = JSON.stringify(droppedPack('mine', [droppedItem('mine', 1, 'cy-1-1', { stem: [{ type: 'paragraph', text: 'long '.repeat(180_000) }] })]));
    expect(read(text.slice(0, -40))).toBe('unfinished');
    expect(read(text.slice(0, text.length >> 1))).toBe('unfinished');
    expect(reason(`${text}}`)).toContain('not valid JSON');
  });
});

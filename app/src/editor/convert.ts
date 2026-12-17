import type { Mark as PMMark, Node as PMNode } from 'prosemirror-model';
import type { Mark, ResponseDoc } from '../contracts/session';
import { clampIndent, MARKS, MAX_LENGTH, schema } from './schema';

type Run = ResponseDoc['paragraphs'][number]['runs'][number];

/** A response with one empty paragraph: what every part starts as. */
export const emptyResponse = (): ResponseDoc => ({ v: 1, paragraphs: [{ indent: 0, runs: [] }] });

/** Characters as the engine counts them (ADR 0001 section 5): every character, plus one per paragraph break. */
export const responseLength = (doc: ResponseDoc): number =>
  doc.paragraphs.reduce((sum, p) => sum + p.runs.reduce((n, run) => n + run.text.length, 0), doc.paragraphs.length - 1);

/** The same count over an editor document. */
export const docLength = (doc: PMNode): number => {
  let length = doc.childCount - 1;
  doc.forEach(paragraph => { length += paragraph.textContent.length; });
  return length;
};

const markNames = (marks: readonly PMMark[]): Mark[] =>
  MARKS.filter(name => marks.some(mark => mark.type.name === name));

/** Editor document to the stored format: adjacent text with equal marks is one run, and no run is empty. */
export function toResponseDoc(doc: PMNode): ResponseDoc {
  const paragraphs: ResponseDoc['paragraphs'] = [];
  doc.forEach(paragraph => {
    const runs: Run[] = [];
    paragraph.forEach(child => {
      if (!child.isText || !child.text) return;
      const marks = markNames(child.marks);
      const last = runs[runs.length - 1];
      if (last && last.marks.join() === marks.join()) last.text += child.text;
      else runs.push({ text: child.text, marks });
    });
    paragraphs.push({ indent: clampIndent(paragraph.attrs.indent), runs });
  });
  return { v: 1, paragraphs: paragraphs.length ? paragraphs : emptyResponse().paragraphs };
}

/**
 * Stored format to editor document. Unknown marks are dropped, superscript wins over subscript, indent is clamped and
 * characters the editor never keeps (controls other than tab) are removed, so a damaged record still opens.
 */
export function fromResponseDoc(value: ResponseDoc | null | undefined): PMNode {
  const source = Array.isArray(value?.paragraphs) && value.paragraphs.length ? value.paragraphs : emptyResponse().paragraphs;
  return schema.node('doc', null, source.map(paragraph => {
    const runs = Array.isArray(paragraph?.runs) ? paragraph.runs : [];
    const content = runs.flatMap(run => {
      const text = typeof run?.text === 'string' ? cleanText(run.text) : '';
      if (!text) return [];
      const names = MARKS.filter(name => Array.isArray(run.marks) && run.marks.includes(name))
        .filter(name => !(name === 'subscript' && run.marks.includes('superscript')));
      return [schema.text(text, names.map(name => schema.marks[name].create()))];
    });
    return schema.node('paragraph', { indent: clampIndent(paragraph?.indent) }, content);
  }));
}

/** Plain text of a response, one line per paragraph (used for counting answered parts and in tests). */
export const responseText = (doc: ResponseDoc): string =>
  doc.paragraphs.map(p => p.runs.map(run => run.text).join('')).join('\n');

/** True when the response holds no more than the caps allow. */
export const withinLimit = (doc: ResponseDoc): boolean => responseLength(doc) <= MAX_LENGTH;

/**
 * Text the editor keeps: tab and printable characters. Line breaks become paragraph breaks before this point;
 * other C0 and C1 controls, and the line and paragraph separators used internally while pasting, are removed.
 */
export const cleanText = (text: string): string => text.replace(/[\u0000-\u0008\u000a-\u001f\u007f-\u009f\u2028\u2029]/g, '');

import type { ComponentChildren } from 'preact';
import type { Mark, ResponseDoc } from '../contracts/session';
import { MAX_INDENT } from './schema';
import './response.css';

const TAGS: Record<Mark, 'strong' | 'em' | 'u' | 'sup' | 'sub'> = {
  bold: 'strong', italic: 'em', underline: 'u', superscript: 'sup', subscript: 'sub'
};
const ORDER: readonly Mark[] = ['bold', 'italic', 'underline', 'superscript', 'subscript'];

/**
 * A stored response drawn read-only with Preact, in the same elements and style sheet the editor uses, so the results
 * view (B3.7) shows exactly what was typed. Text is rendered as text; nothing in a response can become markup.
 */
export function ResponseView({ doc, label, id }: { doc: ResponseDoc; label?: string; id?: string }) {
  return <div id={id} class="ResponseText ResponseView" role={label ? "group" : undefined} aria-label={label}>
    {doc.paragraphs.map((paragraph, index) => {
      const level = Math.min(MAX_INDENT, Math.max(0, Math.trunc(paragraph.indent) || 0));
      const runs = paragraph.runs.filter(run => run.text);
      return <p key={index} data-indent={level ? String(level) : undefined}>
        {runs.length ? runs.map((run, at) => wrap(run.text, run.marks, at)) : <br />}
      </p>;
    })}
  </div>;
}

function wrap(text: string, marks: readonly Mark[], key: number): ComponentChildren {
  let node: ComponentChildren = text;
  // Outermost first, matching the editor's mark order.
  for (const mark of [...ORDER].reverse()) {
    if (!marks.includes(mark) || (mark === 'subscript' && marks.includes('superscript'))) continue;
    const Tag = TAGS[mark];
    node = <Tag>{node}</Tag>;
  }
  return <span key={key}>{node}</span>;
}

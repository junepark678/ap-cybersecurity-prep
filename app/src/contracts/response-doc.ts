// The stored form of one Section II response (ADR 0001 section 7). Only src/editor/ knows the
// editor library; everything else, the engine included, sees this shape.

export type ResponseMark = 'bold' | 'italic' | 'underline' | 'superscript' | 'subscript';

export interface ResponseRun {
  text: string;
  /** Distinct marks, any order. */
  marks: ResponseMark[];
}

export interface ResponseParagraph {
  /** Indent level, a whole number from 0. */
  indent: number;
  runs: ResponseRun[];
}

export interface ResponseDoc {
  v: 1;
  paragraphs: ResponseParagraph[];
}

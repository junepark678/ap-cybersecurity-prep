// Package types come from schemas/ through `pnpm gen`; nothing here restates a package field.
import type { ExamPackage } from './generated/exam-package';
import type { ExamPackageQuestions } from './generated/exam-package-questions';

export type { ExamPackage };
/** Content blocks (#77), generated from blocks.schema.json; BLOCK_KINDS lists every kind the schema allows. */
export { BLOCK_KINDS, FLOW_BLOCK_KINDS } from './generated/blocks';
export type {
  BlockKind, ContentBlock, FlowBlock, Inline, EmRun, CodeRun, Paragraph, List, Code, Log, Table, Figure, Message, Excerpt
} from './generated/blocks';
/** What question screens may read: a package with no answers. */
export type ExamQuestions = ExamPackageQuestions;
/** The answers object of a package; kept in its own file and loaded only for results. */
export type ExamAnswers = ExamPackage['answers'];

// Compile-time proof that the question-only schema is the full package without `answers`: if the
// two schemas drift, this stops type-checking instead of letting the loader hand out a wrong type.
type MustBeTrue<T extends true> = T;
export type QuestionPartIsPackageMinusAnswers = MustBeTrue<ExamPackage extends ExamQuestions ? true : false>;

/** One row of exams/catalog.js. It holds no key, scoring rule or explanation. */
export interface CatalogueEntry {
  id: string;
  title: string;
  order: number;
  hash: string;
  question_count: number;
  questions: string;
  answers: string;
}
export interface ExamCatalogue { schema_version: number; exams: CatalogueEntry[] }

declare global { interface Window { APCY_DATA?: Record<string, unknown> } }

export type { VersionedManifest } from './generated/versioned-manifest';
export type { VersionedQuestions } from './generated/versioned-questions';
export type { VersionedAnswers } from './generated/versioned-answers';
export type { VersionedRouteKeys } from './generated/versioned-route-keys';

import Ajv from 'ajv/dist/2020.js';
import packageSchema from './generated/exam-package.schema.json';
import questionsSchema from './generated/exam-package-questions.schema.json';
import commonSchema from './generated/common.schema.json';
import blocksSchema from './generated/blocks.schema.json';
import manifestSchema from './generated/exam-manifest.schema.json';
import stimulusSchema from './generated/stimulus.schema.json';
import frqSchema from './generated/frq.schema.json';
import type { CatalogueEntry, ExamAnswers, ExamQuestions } from './types';

const ajv = new Ajv({ allErrors: true, strict: false });
for (const schema of [commonSchema, blocksSchema, manifestSchema, stimulusSchema, frqSchema, questionsSchema]) ajv.addSchema(schema);
const validatePackage = ajv.compile(packageSchema);
const validateQuestions = ajv.compile(questionsSchema);

export function validateExamPackage(value: unknown): value is Record<string, unknown> {
  if (!value || typeof value !== 'object') return false;
  const record = value as Record<string, unknown>;
  if (record.schema_version !== 1) throw new Error(`Unsupported schema_version ${String(record.schema_version)}; expected 1.`);
  return validatePackage(record) && validatePackageSemantics(record);
}

export function validateExamQuestions(value: unknown): value is ExamQuestions {
  return Boolean(validateQuestions(value) && validateQuestionSemantics(value as Record<string, any>));
}

function validateQuestionSemantics(pack: Record<string, any>): boolean {
  const questions = pack.section1?.questions;
  const stimuli = pack.section1?.stimuli;
  if (!Array.isArray(questions) || !Array.isArray(stimuli)) return false;
  const ids = new Set(stimuli.map((item: any) => item.id));
  return questions.every((question: any) => {
    const ref = question.stimulus?.ref;
    return (!ref || ids.has(ref)) && question.layout === (ref ? 'split' : 'single');
  });
}

function validatePackageSemantics(pack: Record<string, any>): boolean {
  if (!validateQuestionSemantics(pack)) return false;
  const questions = pack.section1.questions;
  const answers = pack.answers;
  if (answers.keys.length !== questions.length) return false;
  if (answers.scoring.parts.some((part: any) => part.points !== part.earn_rules.reduce((sum: number, rule: any) => sum + rule.points, 0))) return false;
  if (answers.alignment.some((item: any) => item.lo.split('.').slice(0, -1).join('.') !== item.topic)) return false;
  return answers.scoring.parts.every((part: any) => part.evidence_rows.every((citation: any) => {
    const source = pack.section2.sources.find((candidate: any) => candidate.id === citation.source);
    if (!source) return false;
    const rows = source.blocks.flatMap((block: any) => block.type === 'log'
      ? block.rows.map((row: any) => row.n)
      : block.type === 'table' && block.row_numbers
        ? block.rows.map((_: unknown, index: number) => (block.first_row ?? 1) + index)
        : []);
    return rows.includes(citation.row);
  }));
}

export function readableValidationError(): string {
  const issue = validatePackage.errors?.[0];
  return issue ? `${issue.instancePath || '(whole file)'}: ${issue.message ?? 'invalid package'}` : 'Invalid exam package.';
}

export async function loadScript(path: string, key: string, doc: Document = document): Promise<unknown> {
  const existing = window.APCY_DATA ?? (window.APCY_DATA = {});
  if (Object.prototype.hasOwnProperty.call(existing, key)) throw new Error(`Duplicate exam data registration: ${key}`);
  await new Promise<void>((resolve, reject) => {
    const script = doc.createElement('script');
    script.src = path;
    script.onload = () => resolve();
    script.onerror = () => reject(new Error(`Could not load ${path}.`));
    doc.head.append(script);
  });
  const data = window.APCY_DATA?.[key];
  if (data === undefined) throw new Error(`Loaded ${path} but it did not register ${key}.`);
  return data;
}

export async function loadQuestions(entry: CatalogueEntry): Promise<ExamQuestions> {
  return loadQuestionsWith(loadScript, entry);
}

export async function loadAnswers(entry: CatalogueEntry): Promise<ExamAnswers> {
  return loadAnswersWith(loadScript, entry);
}

export function createExamDataLoader(load: typeof loadScript = loadScript) {
  return {
    questions: (entry: CatalogueEntry) => loadQuestionsWith(load, entry),
    answers: (entry: CatalogueEntry) => loadAnswersWith(load, entry)
  };
}

async function loadQuestionsWith(load: typeof loadScript, entry: CatalogueEntry): Promise<ExamQuestions> {
  const registration = await load(entry.questions, `${entry.id}/questions`) as { format: number; schema_version: number; kind: string; exam_id: string; exam_hash: string; payload: unknown };
  if (registration.format !== 1 || registration.schema_version !== 1 || registration.kind !== 'questions') throw new Error('Invalid question data envelope; expected schema_version 1.');
  if (registration.exam_id !== entry.id || registration.exam_hash !== entry.hash || !validateExamQuestions(registration.payload)) throw new Error(readableValidationError());
  return registration.payload as unknown as ExamQuestions;
}

async function loadAnswersWith(load: typeof loadScript, entry: CatalogueEntry): Promise<ExamAnswers> {
  const registration = await load(entry.answers, `${entry.id}/answers`) as { format: number; schema_version: number; kind: string; exam_id: string; exam_hash: string; payload: unknown };
  if (registration.format !== 1 || registration.schema_version !== 1 || registration.kind !== 'answers') throw new Error('Invalid answer data envelope; expected schema_version 1.');
  if (registration.exam_id !== entry.id || registration.exam_hash !== entry.hash) throw new Error(`Answer package identity mismatch for ${entry.id}.`);
  const prior = window.APCY_DATA?.[`${entry.id}/questions`] as { payload: object } | undefined;
  if (!validateExamPackage({ ...prior?.payload, answers: registration.payload })) throw new Error(readableValidationError());
  return registration.payload as ExamAnswers;
}

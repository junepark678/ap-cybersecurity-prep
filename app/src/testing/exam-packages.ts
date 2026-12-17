// Reads the committed fixture packages for Node tests. Never imported by app code.
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import type { ExamAnswers, ExamPackage, ExamQuestions } from '../content/types';

const root = fileURLToPath(new URL('../../../', import.meta.url));

export function fixturePackage(id: 'fx-full' | 'fx-mini'): { questions: ExamQuestions; answers: ExamAnswers; full: ExamPackage } {
  const full = JSON.parse(readFileSync(`${root}exams/fixtures/${id}/package.json`, 'utf8')) as ExamPackage;
  const { answers, ...questions } = full;
  return { questions: questions as ExamQuestions, answers, full };
}

import { describe, expect, it } from 'vitest';
import { createExamDataLoader, validateExamPackage } from './loader';
import questionsFixture from '../../../schemas/samples/valid/questions-only.json';
import type { CatalogueEntry } from './types';

describe('exam package validation', () => {
  it('names the supported version when a package has an unknown schema version', () => {
    expect(() => validateExamPackage({ schema_version: 99 })).toThrow('expected 1');
  });

  it('loads question data without requesting the separate answers script', async () => {
    const entry: CatalogueEntry = {
      id: 'smp-min', title: 'Sample', order: 0, hash: questionsFixture.exam_hash,
      question_count: questionsFixture.section1.questions.length,
      questions: 'exams/smp-min.questions.js', answers: 'exams/smp-min.answers.js'
    };
    const calls: string[] = [];
    const loader = createExamDataLoader(async (path) => {
      calls.push(path);
      return { format: 1, schema_version: 1, kind: 'questions', exam_id: entry.id, exam_hash: entry.hash, payload: questionsFixture };
    });
    await loader.questions(entry);
    expect(calls).toEqual(['exams/smp-min.questions.js']);
    expect(calls.some((path) => path.endsWith('.answers.js'))).toBe(false);
  });
});

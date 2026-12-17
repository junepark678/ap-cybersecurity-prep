export interface ExamQuestions {
  schema_version: number;
  exam: string;
  title: string;
  exam_hash: string;
  section1: { questions: unknown[]; [key: string]: unknown };
  section2: { [key: string]: unknown };
  break_minutes: number;
}

export interface ExamAnswers { [key: string]: unknown }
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

// The few facts about a loaded exam that the engine needs, read from the question part only.
import type { ExamQuestions } from '../content/types';

export interface ExamShape {
  examId: string;
  examHash: string;
  /** Section I question numbers in position order (1 to N under the package rules). */
  questionNumbers: number[];
  /** Section II part letters in order, one per response box (DEC-56); subparts share a box. */
  parts: string[];
  section1Ms: number;
  section2Ms: number;
  breakMinutes: number;
}

const MINUTE = 60_000;

export function examShape(questions: ExamQuestions): ExamShape {
  const parts: string[] = [];
  for (const entry of questions.section2.parts) if (!parts.includes(entry.part)) parts.push(entry.part);
  return {
    examId: questions.exam,
    examHash: questions.exam_hash,
    questionNumbers: questions.section1.questions.map((question) => question.number),
    parts,
    section1Ms: questions.section1.minutes * MINUTE,
    section2Ms: questions.section2.minutes * MINUTE,
    breakMinutes: questions.break_minutes
  };
}

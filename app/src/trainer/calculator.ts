import type { Program, TrainerItem } from './types';

/**
 * Whether a practice question has the calculator (#719), as the exam it trains for would give one.
 * SAT Math: every question. Calculus BC: only where the answer is a number accepted within a tolerance, a rounded
 * decimal; the others are the exam's part without a calculator. Cybersecurity, Reading and Writing: never.
 */
export function calculatorFor(program: Program, item: TrainerItem): boolean {
  if (program === 'sat-math') return true;
  if (program !== 'bc' || item.answer.kind !== 'numeric') return false;
  // A decimal in text, as the bank writes it: any digit but 0 makes it more than nothing.
  return /[1-9]/.test(item.answer.tolerance ?? '');
}

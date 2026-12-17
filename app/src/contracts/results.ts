// What the results view reads. Derived from a finished attempt and the answers file; held only
// while results are open and never written to a snapshot.
import type { OptionId } from './attempt';

export interface Tally {
  key: string;
  correct: number;
  total: number;
}

export interface QuestionResult {
  number: number;
  selected: OptionId | null;
  correct: boolean;
}

export interface CriterionResult {
  /** `<part>/<rule>` or `<part>.<sub>/<rule>`, e.g. `B.ii/bii-r1`. */
  id: string;
  part: string;
  sub: string | null;
  rule: string;
  /** Null: not yet self-scored, distinct from a decision of 0. */
  value: 0 | 1 | null;
}

/** An exact percentage, numerator over denominator; `percent` is the same value as a float. */
export interface Composite {
  numerator: number;
  denominator: number;
  percent: number;
}

export interface Results {
  mcq: {
    correct: number;
    answered: number;
    total: number;
    byUnit: Tally[];
    bySkillCategory: Tally[];
    bySkill: Tally[];
    questions: QuestionResult[];
  };
  frq: {
    criteria: CriterionResult[];
    scored: number;
    earned: number;
    total: number;
    complete: boolean;
  };
  /** Withheld (null) while any FRQ criterion is unscored. */
  composite: Composite | null;
}

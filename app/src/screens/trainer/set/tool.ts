import { createContext, type ComponentChildren, type Ref } from 'preact';

/**
 * The calculator beside a practice question (#719), as the host gives it. The page asks `calculatorFor` whether its
 * question has one; where it does, it draws the button and gives the panel room beside the question.
 */
export interface QuestionCalculator {
  /** It stays open from question to question. */
  readonly open: boolean;
  toggle(): void;
  readonly buttonRef: Ref<HTMLButtonElement>;
  /** The panel while it is open. */
  readonly panel: ComponentChildren;
}

/** Null where there is no calculator at all. */
export const QuestionTool = createContext<QuestionCalculator | null>(null);

/** The key that opens and closes it, where no letter is typed. */
export const CALCULATOR_KEY = 'k';

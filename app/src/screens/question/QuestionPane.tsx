import { annotationScope, annotationsFor, type AnnotationStore } from '../../annotations';
import type { OptionId } from '../../engine';
import { IconButton, Separator, TextButton } from '../../components';
import { Blocks } from '../../render';
import { t, text } from '../../text/catalogue';
import { Choices, type ChoiceState } from './Choices';
import { blocksOf, scopeId, stimulusKey, type Question, type StimulusView } from './model';
import './QuestionPane.css';

export interface QuestionPaneProps {
  question: Question;
  annotations?: AnnotationStore;
  /** The order of the highlight an open annotation sheet is editing, drawn in the editing fill (DEC-48). */
  editing?: number;
  exam: string;
  selected: OptionId | null;
  marked: boolean;
  eliminatorMode: boolean;
  /** This question's struck choices (UI-CHOICE-09, DEC-35); none by default. */
  eliminated?: readonly OptionId[];
  /** Drawn above the stem; the split layout (B1.4) draws its stimulus in the other pane and passes none. */
  stimulus?: Pick<StimulusView, 'scope' | 'blocks'> | null;
  onChoose: (option: OptionId) => void;
  onMark: (marked: boolean) => void;
  /** The Option Eliminator toggle (UI-QBAR-06, DEC-36), with the mode it asks for. Without it the toggle does nothing. */
  onEliminator?: (on: boolean) => void;
  /** A row's eliminate or Undo control (UI-ELM-02, UI-ELM-03). Without it the mode shows no outer controls. */
  onEliminate?: (option: OptionId, eliminated: boolean) => void;
  /** The answer and strikes as the store holds them now, for the choices' gesture rule (ADR 0005 section 5). */
  read: () => ChoiceState;
}

/**
 * One question, top to bottom (UI-QCOL-03): the question bar (UI-QBAR-01) with the number box (UI-QBAR-03), Mark for
 * Review (UI-QBAR-04) and the Option Eliminator toggle at its right end (UI-QBAR-06); our dashed rule along the
 * bottom of the bar (UI-QBAR-09, R2); the stem (UI-QCOL-05); the four choices (UI-CHOICE-01). It fills the width of
 * its container and draws only its props, so the single column (#78) and the question pane of the split layout (B1.4)
 * use it alike. While elimination mode is on, each choice's control sits outside the pane's right edge (UI-ELM-02);
 * the container keeps room for it (`.QuestionColumn`, DEC-32).
 */
export function QuestionPane({ question, annotations = {}, editing, exam, selected, marked, eliminatorMode, eliminated = [], stimulus, onChoose, onMark, onEliminator, onEliminate, read }: QuestionPaneProps) {
  return <section class="QuestionPane" aria-label={t('questionLabel', { number: question.number })} data-question={question.number}>
    <div class="QuestionBar">
      <span class="QuestionBar__number" aria-hidden="true">{question.number}</span>
      <span class="QuestionBar__mark">
        <TextButton icon="bookmark" iconFilled={marked} pressed={marked} onClick={() => onMark(!marked)}>{text.markForReview}</TextButton>
      </span>
      <span class="QuestionBar__eliminator">
        <IconButton icon="eliminator" variant="toggle" size="eliminator" pressed={eliminatorMode} label={text.optionEliminator}
          onClick={onEliminator ? () => onEliminator(!eliminatorMode) : undefined} />
      </span>
    </div>
    <Separator placement="bar" />
    {stimulus ? <Blocks blocks={stimulus.blocks} scope={stimulus.scope} exam={exam} class="QuestionPane__stimulus"
      annotations={annotationsFor(annotations, stimulusKey(question), editing)} /> : null}
    <Blocks blocks={blocksOf(question.stem)} scope={scopeId(question.number, 'stem')} exam={exam} class="QuestionPane__stem"
      annotations={annotationsFor(annotations, annotationScope.stem(question.number), editing)} />
    <Choices question={question} annotations={annotations} editing={editing} exam={exam} selected={selected} onChoose={onChoose}
      eliminated={eliminated} eliminatorMode={eliminatorMode} onEliminate={onEliminate} read={read} />
  </section>;
}

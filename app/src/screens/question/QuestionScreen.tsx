import { useLayoutEffect, useRef } from 'preact/hooks';
import { choiceCommand, type OptionId, type QuestionPackage } from '../../engine';
import { useDispatch, useEngine, useEngineState } from '../../shell/hooks';
import { questionModel } from './model';
import { QuestionPane } from './QuestionPane';

/** The nearest ancestor that scrolls vertically: the frame's content band, or a pane of the split layout. */
function scroller(element: HTMLElement): HTMLElement | null {
  for (let node = element.parentElement; node; node = node.parentElement) {
    const { overflowY } = getComputedStyle(node);
    if (overflowY === 'auto' || overflowY === 'scroll') return node;
  }
  return null;
}

/**
 * The single-column question screen (#78) for the frame's content band: the question pane in a column 664 px wide,
 * or the band less 32 px each side when that is narrower, centred on the page axis 56 px under the header rule
 * (UI-QCOL-01, UI-QCOL-02, DEC-32). Everything it shows comes from the engine; a choice, a mark, a strike or the
 * eliminator mode is a command, and the storage binding saves the result as it changes (UI-QBAR-08, DEC-36, DEC-37),
 * so the answer, the mark and the strikes are there again after Next and Back or a reload. Each question opens at the
 * top of the band (DEC-40).
 */
export function QuestionScreen({ questions }: { questions: QuestionPackage }) {
  const model = useEngineState(state => questionModel(state, questions));
  const engine = useEngine();
  const dispatch = useDispatch();
  const column = useRef<HTMLDivElement>(null);
  const index = model?.index;
  useLayoutEffect(() => {
    const band = column.current && scroller(column.current);
    if (band) band.scrollTop = 0;
  }, [index]);
  if (!model) return null;
  const number = model.question.number;
  const choose = (option: OptionId) => {
    const attempt = engine.getState().attempt;
    if (attempt) dispatch(choiceCommand(attempt, number, option));
  };
  return <div class="QuestionColumn" ref={column} key={model.index}>
    <QuestionPane question={model.question} exam={model.exam} selected={model.selected} marked={model.marked}
      eliminatorMode={model.eliminatorMode} eliminated={model.eliminated} stimulus={model.stimulus} onChoose={choose}
      onMark={marked => { dispatch({ type: 'setMarked', question: number, marked }); }}
      onEliminator={on => { dispatch({ type: 'setPref', key: 'eliminatorMode', value: on }); }}
      onEliminate={(option, eliminated) => { dispatch({ type: 'setEliminated', question: number, option, eliminated }); }} />
  </div>;
}

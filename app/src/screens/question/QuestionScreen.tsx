import { useLayoutEffect, useRef } from 'preact/hooks';
import { annotationsFor, type AnnotationStore } from '../../annotations';
import { SplitPanes } from '../../components';
import { choiceCommand, type OptionId, type QuestionPackage } from '../../engine';
import { Blocks } from '../../render';
import { beneathBreak, useAnnotationView, useDispatch, useEngine, useEngineState } from '../../shell/hooks';
import { t, text } from '../../text/catalogue';
import { questionModel, stimulusKey, type QuestionModel, type StimulusView } from './model';
import { QuestionPane } from './QuestionPane';
import type { ChoiceState } from './Choices';

const NO_ANNOTATIONS: AnnotationStore = Object.freeze({});

/** The nearest ancestor that scrolls vertically: the frame's content band, or a pane of the split layout. */
function scroller(element: HTMLElement): HTMLElement | null {
  for (let node = element.parentElement; node; node = node.parentElement) {
    const { overflowY } = getComputedStyle(node);
    if (overflowY === 'auto' || overflowY === 'scroll') return node;
  }
  return null;
}

/**
 * The stimulus pane's column (#79): for a shared stimulus, the set label saying which questions it serves and the
 * stimulus title, then its blocks; an inline stimulus has its blocks alone. It is centred in the pane (DEC-38),
 * and the blocks keep the stimulus's own scope (DEC-51).
 */
export function StimulusColumn({ stimulus, exam, annotations }: { stimulus: StimulusView; exam: string; annotations: ReturnType<typeof annotationsFor> }) {
  return <div class="StimulusColumn" data-stimulus={stimulus.scope}>
    {stimulus.set ? <p class="StimulusColumn__label">{t('setLabel', { first: stimulus.set.first, last: stimulus.set.last })}</p> : null}
    {stimulus.title ? <h2 class="StimulusColumn__title">{stimulus.title}</h2> : null}
    <Blocks blocks={stimulus.blocks} scope={stimulus.scope} annotations={annotations} exam={exam} class="StimulusColumn__blocks" />
  </div>;
}

/**
 * Both layouts send choices, marks, strikes and the eliminator mode to the engine. The storage binding saves
 * each change along with the divider position (UI-QBAR-08, DEC-36, DEC-37, DEC-40).
 *
 * A `single` question (#78) is centred on the page axis 56 px under the header rule (UI-QCOL-01, UI-QCOL-02,
 * DEC-32). Each new question opens at the top of the band (DEC-40).
 *
 * A `split` question (#79) puts its stimulus in the left pane and the question pane in the right (UI-SPLIT-02, DEC-38),
 * each pane centring its own column and scrolling on its own (DEC-40). The split stays mounted while consecutive
 * questions are split, so the divider holds its place; the stimulus pane is keyed by the stimulus scope, so between
 * the questions of a set it keeps its scroll offset and everything drawn into its text, and a different stimulus opens
 * at the top. The question pane is keyed by the question, so each new question opens at the top.
 *
 * `lineReader` is the line reader's switch as the shell reads it (#88, DEC-53). A split question's mask is drawn by the
 * split layout over its active pane alone; the shell draws it over the content band for a `single` question.
 */
export function QuestionScreen({ questions, lineReader = false }: { questions: QuestionPackage; lineReader?: boolean }) {
  const model = useEngineState(state => questionModel(beneathBreak(state), questions));
  // An open annotation sheet's draft and editing fill (#85); otherwise the attempt's saved highlights.
  const view = useAnnotationView(model?.annotations ?? NO_ANNOTATIONS);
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
  // The engine applies each command at once, so this reads what the last one left, whatever sent it, and whether this
  // window still owns the attempt (a superseded window is read-only until Continue here).
  const read = (): ChoiceState => {
    const { attempt, readOnly } = engine.getState();
    const answer = attempt?.questions[number];
    return {
      attempt: attempt?.id ?? null, item: model.question.id, readOnly,
      selected: answer?.selected ?? null, eliminated: answer?.eliminated ?? [],
    };
  };
  const pane = (stacked: QuestionModel['stimulus']) => <QuestionPane question={model.question} exam={model.exam} selected={model.selected} annotations={view.store} editing={view.editing}
    marked={model.marked} eliminatorMode={model.eliminatorMode} eliminated={model.eliminated} stimulus={stacked} onChoose={choose} read={read}
    onMark={marked => { dispatch({ type: 'setMarked', question: number, marked }); }}
    onEliminator={on => { dispatch({ type: 'setPref', key: 'eliminatorMode', value: on }); }}
    onEliminate={(option, eliminated) => { dispatch({ type: 'setEliminated', question: number, option, eliminated }); }} />;
  if (model.layout === 'split' && model.stimulus) {
    const stimulus = model.stimulus;
    return <SplitPanes ratio={model.dividerRatio} onRatio={value => { dispatch({ type: 'setPref', key: 'dividerRatio', value }); }}
      leftKey={stimulus.scope} rightKey={String(model.index)} id="question-split" lineReader={lineReader}
      leftLabel={stimulus.set ? t('setLabel', { first: stimulus.set.first, last: stimulus.set.last }) : text.stimulusPane}
      rightLabel={text.questionArea}
      left={<StimulusColumn stimulus={stimulus} exam={model.exam} annotations={annotationsFor(view.store, stimulusKey(model.question), view.editing)} />}
      right={<div class="QuestionColumn QuestionColumn--split">{pane(null)}</div>} />;
  }
  return <div class="QuestionColumn" ref={column} key={model.index}>{pane(model.stimulus)}</div>;
}

import { render } from 'preact';
import { useEffect, useRef, useState } from 'preact/hooks';
import '../styles/index.css';
import './plan-lab.css';
import { Separator, TextButton } from '../components';
import type { OptionId } from '../engine';
import { PlanBlocks } from '../render';
import {
  DirectionsPanel, DirectionsScrim, ExamFrame, partTitle, partTools, planDirections, ToolPanel, type FrameTool, type FrameView
} from '../screens/frame';
import { NavigatorPopover, partGrid, ReviewCard, type GridCell } from '../screens/navigator';
import { ChoiceGroup, NumericResponse, PaperResponse, TypedPending, type Question } from '../screens/question';
import { planBreakdown, Summary } from '../screens/results';
import type { SubjectPart } from '../content/subject';
import { t, text } from '../text/catalogue';
import { planLabText } from '../text/plan-lab';
import {
  answered, emptyWork, labForm, labPath, labScoreInput, STORAGE_PREFIX, type LabForm, type LabItem, type LabWork
} from './plan-lab-model';

/**
 * The plan lab (development builds only, dist/gallery-plan.html): a v2 fixture form drawn by the shipped exam frame, the
 * part's policy tools, its directions, the review grid and the response placeholders, then its score breakdown under
 * the profile's provider (#341). It stands in for a framed plan sitting: the plan session's own screen
 * (src/screens/plan, #339) does not draw through these components yet.
 *
 * `?form=fx-paper4` (default) or `fx-branch` picks the form; `?view=results` shows the breakdown, and `&judged=1`
 * judges every rubric criterion as earned. Work is kept per form in local storage, so leaving and reopening a form,
 * or opening the other, changes nothing.
 */

const storageKey = (form: string) => `${STORAGE_PREFIX}${form}`;

function readWork(form: LabForm): LabWork {
  try {
    const saved = JSON.parse(localStorage.getItem(storageKey(form.id)) ?? 'null') as LabWork | null;
    if (saved && form.subject.parts.has(saved.part)) return { ...emptyWork(form.subject), ...saved };
  } catch { /* a damaged lab record starts over */ }
  return emptyWork(form.subject);
}

const SUMMARY = 'summary';
const stackOf = (form: LabForm) => labPath(form.subject).map(id => form.subject.parts.get(id)!);

function IncludedParts({ form, part }: { form: LabForm; part: SubjectPart }) {
  return <>{part.includes.map(id => {
    const included = form.subject.parts.get(id)!;
    const label = t('includedFrom', { section: partTitle(included) });
    return <section key={id} class="PlanLab__included" aria-label={label} data-included={id}>
      <h2 class="PlanLab__includedTitle">{label}</h2>
      {included.items.map(item => <PlanBlocks key={item.id} blocks={form.items.get(item.id)!.stem}
        scope={['included', item.id].join('-')} exam={form.id} />)}
    </section>;
  })}</>;
}

/** A choice item's options in the shape the shipped choice group draws: each option's text as one paragraph. */
const asQuestion = (item: LabItem, number: number) => ({
  number, options: Object.fromEntries((item.options ?? []).map((option, index) =>
    [String.fromCharCode(65 + index), [{ type: 'paragraph', text: option }]])),
}) as unknown as Question;

function Response({ form, item, number, work, update }: {
  form: LabForm; item: LabItem; number: number; work: LabWork; update: (change: (work: LabWork) => LabWork) => void;
}) {
  const press = useRef<{ x: number; y: number } | null>(null);
  const elements = useRef<(HTMLDivElement | null)[]>([]);
  const [focused, setFocused] = useState<number | null>(null);
  if (item.kind === 'choice') {
    const letters = form.subject.letters as OptionId[];
    const selected = (work.choices[item.id] ?? null) as OptionId | null;
    const index = selected ? letters.indexOf(selected) : -1;
    return <div class="PlanLab__choices">
      <ChoiceGroup question={asQuestion(item, number)} exam={form.id} selected={selected} letters={letters} press={press}
        stop={focused ?? Math.max(0, index)} focusChoice={next => elements.current[next]?.focus()} onFocusChoice={setFocused}
        onLeave={() => setFocused(null)} choiceRef={(at, element) => { elements.current[at] = element; }}
        onChoose={option => update(current => {
          const choices = { ...current.choices };
          if (choices[item.id] === option) delete choices[item.id];
          else choices[item.id] = option;
          return { ...current, choices };
        })} />
    </div>;
  }
  if (item.kind === 'numeric') return <NumericResponse id={`numeric-${item.id}`} number={number} value={work.numeric[item.id] ?? ''}
    onInput={value => update(current => ({ ...current, numeric: { ...current.numeric, [item.id]: value } }))} />;
  if (item.kind === 'paper') return <PaperResponse done={work.paper[item.id] === true}
    onDone={done => update(current => ({ ...current, paper: { ...current.paper, [item.id]: done } }))} />;
  return <TypedPending />;
}

function ItemPane({ form, part, index, work, update }: {
  form: LabForm; part: SubjectPart; index: number; work: LabWork; update: (change: (work: LabWork) => LabWork) => void;
}) {
  const subjectItem = part.items[index];
  const item = form.items.get(subjectItem.id)!;
  const marked = work.marks[item.id] === true;
  return <div class="QuestionColumn PlanLab__column">
    <IncludedParts form={form} part={part} />
    <section class="QuestionPane" aria-label={t('questionLabel', { number: subjectItem.number })} data-question={subjectItem.number}
      data-kind={item.kind}>
      <div class="QuestionBar">
        <span class="QuestionBar__number" aria-hidden="true">{subjectItem.number}</span>
        {part.marks ? <span class="QuestionBar__mark">
          <TextButton icon="bookmark" iconFilled={marked} pressed={marked}
            onClick={() => update(current => ({ ...current, marks: { ...current.marks, [item.id]: !marked } }))}>{text.markForReview}</TextButton>
        </span> : null}
      </div>
      <Separator placement="bar" />
      <div class="QuestionPane__stem"><PlanBlocks blocks={item.stem} scope={['stem', item.id].join('-')} exam={form.id} /></div>
      <Response key={item.id} form={form} item={item} number={subjectItem.number} work={work} update={update} />
    </section>
  </div>;
}

function Sitting({ form }: { form: LabForm }) {
  const [work, setWork] = useState(() => readWork(form));
  const [directions, setDirections] = useState(false);
  const [tool, setTool] = useState<FrameTool['id'] | null>(null);
  const [navigator, setNavigator] = useState(false);
  const pill = useRef<HTMLButtonElement | null>(null);
  useEffect(() => { localStorage.setItem(storageKey(form.id), JSON.stringify(work)); }, [form.id, work]);
  const update = (change: (work: LabWork) => LabWork) => setWork(change);

  const stack = stackOf(form);
  const at = Math.max(0, stack.findIndex(part => part.id === work.part));
  const part = stack[at];
  const index = Math.min(work.index, part.items.length - 1);
  const tools = partTools(part);
  const itemWork = {
    answered: (item: { id: string; kind: LabItem['kind'] }) => answered(work, item.id, item.kind),
    marked: (item: { id: string }) => work.marks[item.id] === true,
  };
  const grid = partGrid(part, itemWork, work.review ? null : index);
  const go = (next: Partial<LabWork>) => {
    setTool(null);
    setNavigator(false);
    setWork(current => ({ ...current, ...next }));
  };
  const model: FrameView = {
    section: part.id, title: partTitle(part), timer: null, studentName: planLabText.student,
    position: work.review ? null : { number: index + 1, total: part.items.length,
      label: t('questionPosition', { number: part.items[index].number, total: part.items.length }) },
    review: work.review, back: work.review || index > 0 || at > 0, next: true, partsMenu: false, tools,
  };
  const onCommand = (command: { type: string }) => {
    if (command.type === 'back') {
      if (work.review) go({ review: false, index: part.items.length - 1 });
      else if (index > 0) go({ index: index - 1 });
      else if (at > 0) go({ part: stack[at - 1].id, review: true });
    } else if (command.type === 'next') {
      if (!work.review && index < part.items.length - 1) go({ index: index + 1 });
      else if (!work.review) go({ review: true });
      else if (at < stack.length - 1) go({ part: stack[at + 1].id, index: 0, review: false });
    }
  };
  const open = tools.find(entry => entry.id === tool) ?? null;
  return <ExamFrame model={model} onCommand={onCommand}
    controls={{
      directionsOpen: directions, onDirections: () => setDirections(value => !value),
      toolOpen: open ? open.id : null, onTool: id => setTool(current => current === id ? null : id),
      navigatorOpen: navigator, onNavigator: () => setNavigator(value => !value),
      questionButton: button => { pill.current = button; },
      onEndSection: () => onCommand({ type: 'next' }),
    }}
    directionsPanel={directions ? <DirectionsPanel section={part.id} title={model.title} exam={form.id}
      blocks={planDirections(part, form.subject)} onClose={() => setDirections(false)} /> : null}
    toolPanel={open ? <ToolPanel tool={open} section={model.title} onClose={() => setTool(null)} /> : null}
    navigatorPopover={navigator ? <NavigatorPopover model={grid} onClose={() => setNavigator(false)}
      onChoose={(cell: GridCell) => go({ index: cell.index, review: false })} onReview={() => go({ review: true })} /> : null}
    overlay={directions ? <DirectionsScrim onPress={() => setDirections(false)} /> : null}>
    {work.review
      ? <ReviewCard model={grid} onChoose={next => go({ index: next, review: false })} />
      : <ItemPane form={form} part={part} index={index} work={work} update={update} />}
  </ExamFrame>;
}

function Results({ form, judged }: { form: LabForm; judged: boolean }) {
  const breakdown = planBreakdown(labScoreInput(form, readWork(form), judged));
  const heading = useRef<HTMLHeadingElement>(null);
  useEffect(() => { heading.current?.focus(); }, []);
  return <main class="Results PlanLab__results" data-view={SUMMARY}>
    <header class="Results__header">
      <div class="Results__headerInner">
        <div class="Results__titles">
          <p class="Results__form">{form.title}</p>
          <h1 class="Results__title" ref={heading} tabIndex={-1}>{text.resultsTitle}</h1>
        </div>
      </div>
    </header>
    <div class="Results__body">
      <section class="Results__panel Results__panel--summary">
        <Summary breakdown={breakdown} onScoring={() => undefined} />
      </section>
    </div>
  </main>;
}

const params = new URLSearchParams(location.search);
const formId = params.get('form') ?? 'fx-paper4';
const root = document.getElementById('lab')!;
document.title = planLabText.windowTitle;
const form = labForm(formId);
if (!form) render(<p class="PlanLab__problem" role="alert">{planLabText.unknownForm.replace('{form}', formId)}</p>, root);
else if ('problems' in form) render(<p class="PlanLab__problem" role="alert">
  {planLabText.invalidPlan.replace('{form}', formId).replace('{codes}', form.problems.join(', '))}</p>, root);
else render(params.get('view') === 'results' ? <Results form={form} judged={params.get('judged') === '1'} /> : <Sitting form={form} />, root);

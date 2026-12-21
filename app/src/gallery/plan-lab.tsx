import { render } from 'preact';
import { useEffect, useRef, useState } from 'preact/hooks';
import '../styles/index.css';
import './plan-lab.css';
import { CalculatorStores, useCalculatorTool } from '../calculator/ui';
import { Separator, TextButton } from '../components';
import type { OptionId } from '../engine';
import { PlanBlocks } from '../render';
import {
  DirectionsPanel, DirectionsScrim, ExamFrame, partTitle, partTools, planDirections, questionPosition, useReferenceTool,
  type FrameView
} from '../screens/frame';
import { NavigatorPopover, ReviewCard, visibleGrid, type GridCell, type VisibleEntry } from '../screens/navigator';
import { ChoiceGroup, NumericResponse, PaperResponse, TypedPending, useChoiceGestureCleanup, type Question } from '../screens/question';
import { planBreakdown, Summary } from '../screens/results';
import type { SubjectPart } from '../content/subject';
import { t, text } from '../text/catalogue';
import { planLabText } from '../text/plan-lab';
import {
  answered, emptyWork, labAccess, labForm, labPath, labScoreInput, STORAGE_PREFIX, type LabForm, type LabItem, type LabWork
} from './plan-lab-model';

/**
 * The plan lab (development builds only, dist/gallery-plan.html): a v2 fixture form drawn by the shipped exam frame, the
 * part's policy tools (the shipped calculator panel among them, #350), its directions, the review grid and the response placeholders, then its score breakdown under
 * the profile's provider (#341). It stands in for a framed plan sitting: the plan session's own screen
 * (src/screens/plan, #339) does not draw through these components yet.
 *
 * `?form=fx-paper4` (default), `fx-branch` or `fx-sat-routing` (student-produced responses, #372) picks the form;
 * `?view=results` shows the breakdown, and `&judged=1`
 * judges every rubric criterion as earned. Work is kept per form in local storage, so leaving and reopening a form,
 * or opening the other, changes nothing. Movement, the review page and read-only access follow #339's `modulePolicy`:
 * a part with review "none" has no review page, "all" lists the included prompts too, and an included prompt opens to
 * read only. The lab moves forward from part to part; like a sitting, it never reopens a part it has left.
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
        scope={['included', item.id].join('-')} />)}
    </section>;
  })}</>;
}

/** A choice item's options in the shape the shipped choice group draws: each option's text as one paragraph. */
const asQuestion = (item: LabItem, number: number) => ({
  number, options: Object.fromEntries((item.options ?? []).map((option, index) =>
    [String.fromCharCode(65 + index), [{ type: 'paragraph', text: option }]])),
}) as unknown as Question;

function Response({ form, item, number, work, read, update, readOnly }: {
  form: LabForm; item: LabItem; number: number; work: LabWork; read: () => LabWork; update: (change: (work: LabWork) => LabWork) => void;
  readOnly: boolean;
}) {
  const elements = useRef<(HTMLDivElement | null)[]>([]);
  const [focused, setFocused] = useState<number | null>(null);
  useChoiceGestureCleanup(form.id, number);
  if (item.kind === 'choice') {
    const letters = form.subject.letters as OptionId[];
    const selected = (work.choices[item.id] ?? null) as OptionId | null;
    const index = selected ? letters.indexOf(selected) : -1;
    return <div class="PlanLab__choices">
      <ChoiceGroup question={asQuestion(item, number)} exam={form.id} selected={selected} letters={letters} readOnly={readOnly}
        stop={focused ?? Math.max(0, index)} focusChoice={next => elements.current[next]?.focus()} onFocusChoice={setFocused}
        onLeave={() => setFocused(null)} choiceRef={(at, element) => { elements.current[at] = element; }}
        read={() => ({ attempt: form.id, item: item.id, readOnly, selected: (read().choices[item.id] ?? null) as OptionId | null, eliminated: [] })}
        onChoose={option => update(current => {
          const choices = { ...current.choices };
          if (choices[item.id] === option) delete choices[item.id];
          else choices[item.id] = option;
          return { ...current, choices };
        })} />
    </div>;
  }
  if (item.kind === 'numeric') return <NumericResponse id={`numeric-${item.id}`} number={number} value={work.numeric[item.id] ?? ''}
    readOnly={readOnly} onInput={value => update(current => ({ ...current, numeric: { ...current.numeric, [item.id]: value } }))} />;
  if (item.kind === 'paper') return <PaperResponse done={work.paper[item.id] === true} readOnly={readOnly}
    onDone={done => update(current => ({ ...current, paper: { ...current.paper, [item.id]: done } }))} />;
  return <TypedPending />;
}

/** A visible prompt's part and subject item: its own part's, or the earlier part's it is included from. */
function visibleItem(form: LabForm, entry: VisibleEntry) {
  const owner = form.subject.parts.get(entry.module)!;
  return { owner, subjectItem: owner.items.find(item => item.id === entry.id)! };
}

/** An included prompt's name with its own part, since two earlier parts can both have a prompt 1 (F2). */
const includedName = (owner: SubjectPart, number: number) => t('planIncludeFrom', { number, section: partTitle(owner) });

/**
 * The open prompt. One of the part's own is answered here, under the earlier parts it includes; an included one
 * (`writable` false in #339's policy) is shown alone, to read, with its answer fixed and its part named.
 */
function ItemPane({ form, part, entry, work, read, update }: {
  form: LabForm; part: SubjectPart; entry: VisibleEntry; work: LabWork; read: () => LabWork; update: (change: (work: LabWork) => LabWork) => void;
}) {
  const { writable } = entry;
  const { owner, subjectItem } = visibleItem(form, entry);
  const item = form.items.get(entry.id)!;
  const marked = work.marks[item.id] === true;
  const name = writable ? t('questionLabel', { number: subjectItem.number }) : includedName(owner, subjectItem.number);
  return <div class="QuestionColumn PlanLab__column">
    {writable ? <IncludedParts form={form} part={part} /> : null}
    <section class="QuestionPane" aria-label={name} data-question={subjectItem.number} data-item={item.id}
      data-kind={item.kind} data-readonly={writable ? undefined : ''}>
      <div class="QuestionBar">
        <span class="QuestionBar__number" aria-hidden="true">{subjectItem.number}</span>
        {!writable ? <span class="PlanLab__readOnly">{t('includedFrom', { section: partTitle(owner) })}</span> : owner.marks ? <span class="QuestionBar__mark">
          <TextButton icon="bookmark" iconFilled={marked} pressed={marked}
            onClick={() => update(current => ({ ...current, marks: { ...current.marks, [item.id]: !marked } }))}>{text.markForReview}</TextButton>
        </span> : null}
      </div>
      <Separator placement="bar" />
      <div class="QuestionPane__stem"><PlanBlocks blocks={item.stem} scope={['stem', item.id].join('-')} /></div>
      <Response key={item.id} form={form} item={item} number={subjectItem.number} work={work} read={read} update={update} readOnly={!writable} />
    </section>
  </div>;
}

/** The lab's calculators, one per form and part, for as long as the page is open: the lab keeps no attempt (#350). */
const calculatorStores = new CalculatorStores();

function Sitting({ form }: { form: LabForm }) {
  const [work, setWork] = useState(() => readWork(form));
  const [directions, setDirections] = useState(false);
  const [navigator, setNavigator] = useState(false);
  const pill = useRef<HTMLButtonElement | null>(null);
  useEffect(() => { localStorage.setItem(storageKey(form.id), JSON.stringify(work)); }, [form.id, work]);
  // The work as the last change left it, ahead of the next render: what the choices' gesture rule reads (ADR 0005
  // section 5). Every change goes through `update`, so it is never behind.
  const live = useRef(work);
  const update = (change: (work: LabWork) => LabWork) => {
    live.current = change(live.current);
    setWork(live.current);
  };
  const read = () => live.current;

  const stack = stackOf(form);
  const at = Math.max(0, stack.findIndex(part => part.id === work.part));
  const part = stack[at];
  const access = labAccess(form, part.id, work);
  const { index, onReview } = access;
  const current = access.items[index];
  const tools = partTools(part);
  // The reference sheet (#377) under the part's policy, as a sitting mounts it: open from prompt to prompt, closed by a new part.
  const reference = useReferenceTool({ allowed: part.reference, scope: `${form.id}/${part.id}` });
  // The shipped calculator panel (#350) under the part's policy, as a sitting mounts it; floated by an open sheet that crowds it.
  const calculator = useCalculatorTool({ policy: part.calculator, attempt: `${form.id}/${part.id}`, stores: calculatorStores, crowded: reference.crowds });
  const itemWork = {
    answered: (item: { id: string; kind: LabItem['kind'] }) => answered(work, item.id, item.kind),
    marked: (item: { id: string }) => work.marks[item.id] === true,
  };
  // The review page lists what the policy's review scope holds; the navigator, every prompt the part makes visible.
  const reviewGrid = access.review ? visibleGrid(form.subject, part, access.review, itemWork, null) : null;
  const jumpGrid = visibleGrid(form.subject, part, access.items, itemWork, onReview ? null : current.id);
  const go = (next: Partial<LabWork>) => {
    setNavigator(false);
    update(previous => ({ ...previous, ...next }));
  };
  const goTo = (id: string) => go({ index: access.items.findIndex(item => item.id === id), review: false });
  const nextPart = at < stack.length - 1 ? stack[at + 1].id : null;
  // The pill counts the part's own prompts; an authored number that is not the prompt's place is kept apart (R14).
  const own = access.items.filter(entry => entry.writable);
  const shown = visibleItem(form, current);
  const model: FrameView = {
    section: part.id, title: partTitle(part), timer: null, studentName: planLabText.student,
    position: onReview ? null : {
      number: index + 1, total: access.items.length,
      label: current.writable
        ? questionPosition(shown.subjectItem.number, own.findIndex(entry => entry.id === current.id) + 1, own.length)
        : includedName(shown.owner, shown.subjectItem.number),
    },
    review: onReview, back: !!access.previous,
    next: onReview ? nextPart !== null : !!access.next || access.nextReview || nextPart !== null, partsMenu: false, tools,
  };
  const onCommand = (command: { type: string }) => {
    if (command.type === 'back') {
      if (access.previous) goTo(access.previous.id);
    } else if (command.type === 'next') {
      if (!onReview && access.next) goTo(access.next.id);
      else if (!onReview && access.nextReview) go({ review: true });
      else if (nextPart !== null) go({ part: nextPart, index: 0, review: false });
    }
  };
  return <ExamFrame model={model} onCommand={onCommand}
    controls={{
      directionsOpen: directions, onDirections: () => setDirections(value => !value),
      referenceOpen: reference.open, referenceRef: reference.buttonRef,
      onTool: id => {
        if (id === 'calculator') calculator.toggle(); else reference.toggle();
      },
      calculatorOpen: calculator.open, calculatorRef: calculator.buttonRef,
      navigatorOpen: navigator, onNavigator: () => setNavigator(value => !value),
      questionButton: button => { pill.current = button; },
      onEndSection: () => onCommand({ type: 'next' }),
    }}
    directionsPanel={directions ? <DirectionsPanel section={part.id} title={model.title} exam={form.id}
      blocks={planDirections(part, form.subject, { timed: model.timer !== null })} onClose={() => setDirections(false)} /> : null}
    calculatorPanel={calculator.panel} calculatorDocked={calculator.docked} referencePanel={reference.panel}
    navigatorPopover={navigator ? <NavigatorPopover model={jumpGrid} onClose={() => setNavigator(false)}
      onChoose={(cell: GridCell) => goTo(cell.id!)} onReview={reviewGrid ? () => go({ review: true }) : undefined} /> : null}
    overlay={directions ? <DirectionsScrim onPress={() => setDirections(false)} /> : null}>
    {onReview && reviewGrid
      ? <ReviewCard model={reviewGrid} onChoose={(_, cell) => goTo(cell.id!)} />
      : <ItemPane form={form} part={part} entry={current} work={work} read={read} update={update} />}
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

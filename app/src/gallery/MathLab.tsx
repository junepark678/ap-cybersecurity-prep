import { useEffect, useLayoutEffect, useMemo, useRef, useState } from 'preact/hooks';
import {
  annotationsFor, captureSelection, choiceGestures, defaultStyle, firstOverlap, removeAnnotation, saveAnnotation,
  type AnnotationStore, type ChoiceContext,
} from '../annotations';
import { SPLIT_RATIO, SplitPanes } from '../components';
import type { VersionedAnswers } from '../content/generated/versioned-answers';
import type { VersionedQuestions } from '../content/generated/versioned-questions';
import { createVersionedDataLoader, type VersionedCatalogueEntry } from '../content/versioned';
import { VersionedBlocks } from '../render/VersionedBlocks';
import { paragraphs } from '../render/versioned-plan';
import { mathLabText as text, mt } from '../text/math-lab';

/**
 * The formula lab (#342): dist/gallery-math.html, development builds only. It opens the synthetic formula exam through
 * the versioned loader, draws its directions, stems, choices, tables and diagrams with the v2 renderer, and keeps a
 * response and annotation store per attempt, so the browser tests can select and highlight over formulas, split the
 * panes, leave and reopen the question screen and switch attempts. Answers load only when the results open.
 */
type Item = VersionedQuestions['items'][number];
type Opened = Awaited<ReturnType<ReturnType<typeof createVersionedDataLoader>['open']>>;
interface Step { module: string; part: number; directions: string[]; item: Item; index: number }
interface Attempt { responses: Record<string, string>; store: AnnotationStore }
type Reading = { state: 'loading' } | { state: 'failed'; reason: string } | { state: 'ready'; exam: Opened; steps: Step[] };
type Layout = 'column' | 'split';

const LETTERS = 'ABCDEFGH';
const ATTEMPTS = [1, 2] as const;
const LAYOUTS: [Layout, string][] = [['column', text.layoutColumn], ['split', text.layoutSplit]];
const scopeKey = {
  directions: (module: string) => `I:m:${module}:directions`,
  stem: (step: Step) => `I:m:${step.module}:${step.item.id}:stem`,
  choice: (step: Step, letter: string) => `I:m:${step.module}:${step.item.id}:choice:${letter}`,
  // Read-only scopes of the results: never annotated, so outside the I: and II: annotation keys.
  rationale: (step: Step) => `R:${step.item.id}:rationale`,
  criterion: (step: Step, id: string) => `R:${step.item.id}:criterion:${id}`,
};
const reasonOf = (error: unknown) => (error instanceof Error ? error.message : String(error));

async function load(entry: VersionedCatalogueEntry): Promise<{ exam: Opened; steps: Step[] }> {
  const exam = await createVersionedDataLoader().open(entry);
  const steps: Step[] = [];
  for (const [part, module] of exam.manifest.plan.modules.entries()) {
    const questions = await exam.questions(module.id);
    for (const item of questions.items) steps.push({ module: module.id, part: part + 1, directions: module.directions, item, index: steps.length });
  }
  return { exam, steps };
}

function Toggle<T extends string | number>({ id, label, options, value, onChange }: {
  id: string; label: string; options: [T, string][]; value: T; onChange: (value: T) => void;
}) {
  return <div class="MathLab__toggle" role="group" aria-label={label} id={id}>
    <span class="MathLab__toggleLabel">{label}</span>
    {options.map(([key, name]) => <button type="button" class="MathLab__choice" key={key} data-value={key} aria-pressed={key === value}
      onClick={() => onChange(key)}>{name}</button>)}
  </div>;
}

/** The split's divider position, kept for the lab's session as the exam frame keeps it for a section (DEC-39). */
interface Split { ratio: number; onRatio: (ratio: number) => void }

/** A layer of highlights for one scope, drawn without reopening its sheet. */
type Layer = (scope: string) => ReturnType<typeof annotationsFor> & { reopen: false };

/** What a gesture on the lab's choices is bound to: the attempt and the item, and the item's response (no strikes). */
interface LabChoice extends ChoiceContext { response: string }

/**
 * A choice question's options. Each is a label around its radio, so a click anywhere on it chooses. Each label binds
 * itself to the shared gesture rule (ADR 0005 section 5), as the question screen's choices do: a drag, Shift-click,
 * double or triple click that selects words in it leaves the response as it was before the gesture's first press, and
 * the rule cancels the label's own activation for it. Every activation of a radio, the one its label hands on
 * included, answers through the rule, which binds a gesture to the attempt and item it began in. This component owns
 * the labels, so an unfinished gesture is dropped when they go (the other layout draws new ones, another attempt draws
 * its own) (#447). The column layout keeps the labels from one question to the next on purpose, so a formula's box
 * outlives what it holds (ADR 0005 section 6, #342): there the item in the gesture's state, and the forgetting when
 * the item changes, are what keep a press on one question from answering the next.
 */
function ChoiceOptions({ step, attemptNumber, response, read, respond, layer }: {
  step: Step; attemptNumber: number; response: string; read: () => string; respond: (value: string) => void; layer: Layer;
}) {
  const id = step.item.id;
  useLayoutEffect(() => () => choiceGestures.forget(id), [id]);
  const state = (): LabChoice => ({ attempt: attemptNumber, item: id, readOnly: false, response: read() });
  const binding = { question: id, state, restore: (before: LabChoice) => respond(before.response) };
  return <fieldset class="MathLab__options">
    <legend class="MathLab__legend">{text.choices}</legend>
    {(step.item.options ?? []).map((option, index) => {
      const letter = LETTERS[index];
      return <label class="MathLab__option" key={letter} data-letter={letter}
        ref={(element: HTMLLabelElement | null) => choiceGestures.bind<LabChoice>(element, binding)}>
        <input type="radio" name={id} value={letter} checked={response === letter}
          onClick={(event: MouseEvent) => { choiceGestures.choose(event, () => respond(letter)); }} />
        <span class="MathLab__letter" aria-hidden="true">{letter}</span>
        <VersionedBlocks blocks={paragraphs([option])} scope={scopeKey.choice(step, letter)} annotations={layer(scopeKey.choice(step, letter))} />
      </label>;
    })}
  </fieldset>;
}

/**
 * One question of attempt `attemptNumber`: its directions and stem, and its choices or response field. `read` gives
 * the response as the last change left it, ahead of the next render, for the choices' gesture rule.
 */
function Question({ step, attemptNumber, attempt, layout, split, read, respond }: {
  step: Step; attemptNumber: number; attempt: Attempt; layout: Layout; split: Split; read: () => string; respond: (value: string) => void;
}) {
  const layer: Layer = scope => ({ ...annotationsFor(attempt.store, scope), reopen: false });
  const response = attempt.responses[step.item.id] ?? '';
  const prompt = <div class="MathLab__prompt">
    <section class="MathLab__directions" aria-label={text.directions}>
      <VersionedBlocks blocks={paragraphs(step.directions)} scope={scopeKey.directions(step.module)} variant="directions"
        annotations={layer(scopeKey.directions(step.module))} />
    </section>
    <VersionedBlocks blocks={step.item.stem} scope={scopeKey.stem(step)} annotations={layer(scopeKey.stem(step))} class="MathLab__stem" />
  </div>;
  const answer = step.item.kind === 'choice'
    ? <ChoiceOptions step={step} attemptNumber={attemptNumber} response={response} read={read} respond={respond} layer={layer} />
    : <label class="MathLab__response">
      <span class="MathLab__legend">{text.response}</span>
      <textarea class="MathLab__textarea" rows={6} value={response} onInput={event => respond(event.currentTarget.value)} />
    </label>;
  if (layout === 'split') {
    return <div class="MathLab__split">
      <SplitPanes left={prompt} right={answer} leftKey={step.item.id} rightKey={step.item.id} leftLabel={text.questionPane}
        rightLabel={text.answerPane} ratio={split.ratio} onRatio={split.onRatio} id="math-split" />
    </div>;
  }
  return <div class="MathLab__column">{prompt}{answer}</div>;
}

/** Keys, explanations and rubrics: read only, loaded on request. */
function Results({ steps, answers, attempt }: { steps: Step[]; answers: Record<string, VersionedAnswers>; attempt: Attempt }) {
  return <section class="MathLab__results" aria-labelledby="results-title" id="results">
    <h2 class="MathLab__heading" id="results-title" tabIndex={-1}>{text.resultsTitle}</h2>
    <ol class="MathLab__resultList">{steps.map(step => {
      const answer = answers[step.module]?.items[step.item.id];
      const chosen = attempt.responses[step.item.id];
      const key = typeof answer?.key === 'string' ? answer.key : undefined;
      const criteria = answer?.scoring?.criteria ?? [];
      return <li class="MathLab__result" key={step.item.id} data-item={step.item.id}>
        <h3 class="MathLab__resultTitle">{mt('resultItem', { n: step.index + 1 })}</h3>
        {key ? <p class="MathLab__key">{mt('key', { key })}</p> : null}
        {step.item.kind === 'choice' ? <p class="MathLab__chosen">{chosen ? mt('chosen', { choice: chosen }) : text.unanswered}</p> : null}
        {answer?.rationale ? <section class="MathLab__explanation" aria-label={text.explanation}>
          <h4 class="MathLab__subheading">{text.explanation}</h4>
          <VersionedBlocks blocks={paragraphs([answer.rationale])} scope={scopeKey.rationale(step)} />
        </section> : null}
        {criteria.length ? <section class="MathLab__rubric" aria-label={text.rubric}>
          <h4 class="MathLab__subheading">{text.rubric}</h4>
          <ul class="MathLab__criteria">{criteria.map(criterion => <li class="MathLab__criterion" key={criterion.id} data-criterion={criterion.id}>
            <VersionedBlocks blocks={paragraphs([criterion.text])} scope={scopeKey.criterion(step, criterion.id)} />
            <span class="MathLab__points">{mt('points', { points: criterion.points ?? 1 })}</span>
          </li>)}</ul>
        </section> : null}
      </li>;
    })}</ol>
  </section>;
}

export function MathLab({ catalogue }: { catalogue: unknown }) {
  const [reading, setReading] = useState<Reading>({ state: 'loading' });
  const [layout, setLayout] = useState<Layout>('column');
  const [ratio, setRatio] = useState<number>(SPLIT_RATIO.initial);
  const [attemptNumber, setAttemptNumber] = useState<number>(1);
  const [attempts, setAttempts] = useState<Record<number, Attempt>>({});
  const [position, setPosition] = useState(0);
  const [open, setOpen] = useState(true);
  const [view, setView] = useState<'questions' | 'results'>('questions');
  const [answers, setAnswers] = useState<Record<string, VersionedAnswers> | null>(null);
  useEffect(() => {
    const entry = catalogue as VersionedCatalogueEntry | undefined;
    if (!entry) { setReading({ state: 'failed', reason: 'no catalogue entry' }); return; }
    load(entry).then(loaded => setReading({ state: 'ready', ...loaded }), error => setReading({ state: 'failed', reason: reasonOf(error) }));
  }, [catalogue]);
  const attempt = attempts[attemptNumber] ?? { responses: {}, store: {} };
  // The attempts as the last change left them, ahead of the next render: what the choices' gesture rule reads (ADR 0005
  // section 5). Every change goes through `update`, so it is never behind.
  const live = useRef(attempts);
  const liveAttempt = () => live.current[attemptNumber] ?? { responses: {}, store: {} };
  const update = (change: Partial<Attempt>) => {
    live.current = { ...live.current, [attemptNumber]: { ...liveAttempt(), ...change } };
    setAttempts(live.current);
  };
  const highlightCount = useMemo(() => Object.values(attempt.store)
    .reduce<number>((sum, payload) => sum + ((payload as { items?: unknown[] } | null)?.items?.length ?? 0), 0), [attempt.store]);

  function annotate(action: 'add' | 'remove') {
    const target = captureSelection(document.getSelection());
    if (!target) return;
    const hit = firstOverlap(attempt.store, target);
    const change = action === 'add'
      ? saveAnnotation(attempt.store, { ...target, style: hit ? { colour: 'blue', underline: true } : defaultStyle, note: '' })
      : hit && removeAnnotation(attempt.store, hit.anchor.scope, hit.order);
    if (!change) return;
    document.getSelection()?.removeAllRanges();
    update({ store: { ...attempt.store, [change.scope]: change.payload } });
  }

  async function showResults() {
    if (reading.state !== 'ready') return;
    setView('results');
    if (answers) return;
    const loaded: Record<string, VersionedAnswers> = {};
    for (const module of reading.exam.manifest.plan.modules) loaded[module.id] = await reading.exam.answers(module.id);
    setAnswers(loaded);
  }
  useEffect(() => {
    if (view === 'results' && answers) document.getElementById('results-title')?.focus();
  }, [view, answers]);

  const steps = reading.state === 'ready' ? reading.steps : [];
  const step = steps[position];
  const keep = (event: MouseEvent) => event.preventDefault(); // keep the selection when a button is clicked
  return <main class="MathLab" data-ready={reading.state === 'ready'} data-attempt={attemptNumber} data-view={view}>
    <header class="MathLab__masthead">
      <p class="MathLab__eyebrow">{text.devNote}</p>
      <h1 class="MathLab__title">{text.title}</h1>
      <p class="MathLab__intro">{text.intro}</p>
      <div class="MathLab__controls">
        <Toggle id="layout-toggle" label={text.layoutLabel} value={layout} onChange={setLayout} options={LAYOUTS} />
        <Toggle id="attempt-toggle" label={text.attemptLabel} value={attemptNumber} onChange={setAttemptNumber}
          options={ATTEMPTS.map(n => [n, mt('attempt', { n })] as [number, string])} />
      </div>
      <div class="MathLab__controls">
        <button type="button" class="MathLab__action" id="highlight" onMouseDown={keep} onClick={() => annotate('add')}>{text.highlight}</button>
        <button type="button" class="MathLab__action" id="unhighlight" onMouseDown={keep} onClick={() => annotate('remove')}>{text.removeHighlight}</button>
        <button type="button" class="MathLab__action" id="leave" onClick={() => setOpen(!open)}>{open ? text.leave : text.reopen}</button>
        <button type="button" class="MathLab__action" id="results-toggle" onClick={() => (view === 'results' ? setView('questions') : void showResults())}>
          {view === 'results' ? text.questions : text.results}
        </button>
        <output class="MathLab__count" id="highlight-count" data-count={highlightCount}>{mt('highlightCount', { count: highlightCount })}</output>
      </div>
    </header>
    {reading.state === 'failed' ? <p role="alert">{mt('failed', { reason: reading.reason })}</p> : null}
    {reading.state === 'loading' ? <p class="MathLab__status">{text.loading}</p> : null}
    {view === 'results' && reading.state === 'ready'
      ? (answers ? <Results steps={steps} answers={answers} attempt={attempt} /> : <p class="MathLab__status">{text.resultsLoading}</p>)
      : null}
    {view === 'questions' && step && !open ? <p class="MathLab__status" id="screen-closed">{text.left}</p> : null}
    {view === 'questions' && step && open ? <section class="MathLab__screen" id="screen" data-item={step.item.id} aria-labelledby="question-title">
      <nav class="MathLab__nav" aria-label={mt('part', { n: step.part })}>
        <h2 class="MathLab__heading" id="question-title">{mt('position', { n: position + 1, total: steps.length })}</h2>
        <button type="button" class="MathLab__action" id="back" disabled={position === 0} onClick={() => setPosition(position - 1)}>{text.back}</button>
        <button type="button" class="MathLab__action" id="next" disabled={position === steps.length - 1} onClick={() => setPosition(position + 1)}>{text.next}</button>
      </nav>
      {/* Each attempt draws its own choices, so a gesture begun in one attempt ends when another is shown (#447). */}
      <Question key={attemptNumber} step={step} attemptNumber={attemptNumber} attempt={attempt} layout={layout} split={{ ratio, onRatio: setRatio }}
        read={() => liveAttempt().responses[step.item.id] ?? ''}
        respond={value => update({ responses: { ...liveAttempt().responses, [step.item.id]: value } })} />
    </section> : null}
  </main>;
}

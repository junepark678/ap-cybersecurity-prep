import { useEffect, useMemo, useState } from 'preact/hooks';
import { annotationsFor, captureSelection, defaultStyle, firstOverlap, removeAnnotation, saveAnnotation, type AnnotationStore } from '../annotations';
import { Separator } from '../components';
import { readCatalogue } from '../content/exam-catalogue';
import { createExamDataLoader } from '../content/loader';
import type { CatalogueEntry, ExamAnswers, ExamQuestions } from '../content/types';
import { Blocks, rangeFor, rangeOffsets, scopeOf, scopeText, SCOPE_ATTRIBUTE } from '../render';
import { blockGalleryText as text, bt } from '../text/block-gallery';
import { examScopes, hostileScopes, type GalleryScope } from './block-scopes';

/**
 * The content-block gallery (#77): dist/gallery-blocks.html, development builds only. It loads the fixture exams
 * through the app's own loader and draws every block list with the one renderer, at three widths. The selection
 * readout shows what the DOM contract reports for the current selection, and can select a range given by offsets.
 */
type Width = 'column' | 'half' | 'narrow';
type Content = 'fx-full' | 'fx-mini' | 'hostile';
type Loaded = { id: string; questions: ExamQuestions; answers: ExamAnswers };
type Reading = { state: 'loading' } | { state: 'failed'; reason: string } | { state: 'ready'; exams: Loaded[] };
type Selected = { scope: string; start: number; end: number; text: string } | null;

const WIDTHS: [Width, string][] = [['column', text.widthColumn], ['half', text.widthHalf], ['narrow', text.widthNarrow]];
const CONTENT: [Content, string][] = [['fx-full', 'fx-full'], ['fx-mini', 'fx-mini'], ['hostile', text.hostile]];

async function loadAll(catalogue: unknown): Promise<Loaded[]> {
  const reading = readCatalogue(catalogue);
  if (!reading.ok) throw new Error(reading.problems.map((problem) => `${problem.path}: ${problem.reason}`).join('; '));
  const loader = createExamDataLoader();
  return Promise.all(reading.exams.map(async (entry: CatalogueEntry) => {
    const questions = await loader.questions(entry);
    return { id: entry.id, questions, answers: await loader.answers(entry) };
  }));
}

/** What the DOM contract makes of the document's selection. */
function readSelection(): Selected {
  const selection = document.getSelection();
  if (!selection || selection.rangeCount === 0 || selection.isCollapsed) return null;
  const range = selection.getRangeAt(0);
  const scope = scopeOf(range.startContainer) ?? scopeOf(range.endContainer);
  if (!scope) return null;
  const offsets = rangeOffsets(scope, range);
  if (!offsets) return null;
  return { scope: scope.getAttribute(SCOPE_ATTRIBUTE) ?? '', ...offsets, text: scopeText(scope).slice(offsets.start, offsets.end) };
}

function Toggle<T extends string>({ label, options, value, onChange, id }: { label: string; options: [T, string][]; value: T; onChange: (value: T) => void; id: string }) {
  return <div class="BlockGallery__toggle" role="group" aria-label={label} id={id}>
    <span class="BlockGallery__toggleLabel">{label}</span>
    {options.map(([key, name]) => <button type="button" class="BlockGallery__choice" key={key} data-value={key} aria-pressed={key === value} onClick={() => onChange(key)}>{name}</button>)}
  </div>;
}

function SelectionPanel({ annotate }: { annotate: (action: 'add' | 'remove') => void }) {
  const [selected, setSelected] = useState<Selected>(null);
  const [scope, setScope] = useState('');
  const [start, setStart] = useState('0');
  const [end, setEnd] = useState('1');
  useEffect(() => {
    const update = () => setSelected(readSelection());
    document.addEventListener('selectionchange', update);
    return () => document.removeEventListener('selectionchange', update);
  }, []);
  const select = () => {
    const root = Array.from(document.querySelectorAll(`[${SCOPE_ATTRIBUTE}]`)).find((element) => element.getAttribute(SCOPE_ATTRIBUTE) === scope);
    const range = root ? rangeFor(root, Number(start), Number(end)) : null;
    const selection = document.getSelection();
    if (!selection) return;
    selection.removeAllRanges();
    if (range) selection.addRange(range);
    setSelected(readSelection());
  };
  return <section class="BlockGallery__selection" aria-labelledby="selection-title">
    <h2 class="BlockGallery__heading" id="selection-title">{text.selectionTitle}</h2>
    <p class="BlockGallery__note">{text.selectionNote}</p>
    <output class="BlockGallery__readout" id="selection-readout" data-scope={selected?.scope ?? ''} data-start={selected?.start ?? ''} data-end={selected?.end ?? ''} data-text={selected?.text ?? ''}>
      {selected ? bt('selectionShown', { scope: selected.scope, start: selected.start, end: selected.end }) : text.selectionNone}
    </output>
    <div class="BlockGallery__fields">
      <label class="BlockGallery__field"><span>{text.scopeField}</span><input id="select-scope" type="text" value={scope} onInput={(event) => setScope(event.currentTarget.value)} /></label>
      <label class="BlockGallery__field"><span>{text.startField}</span><input id="select-start" type="number" value={start} onInput={(event) => setStart(event.currentTarget.value)} /></label>
      <label class="BlockGallery__field"><span>{text.endField}</span><input id="select-end" type="number" value={end} onInput={(event) => setEnd(event.currentTarget.value)} /></label>
      <button type="button" class="BlockGallery__choice" id="select-offsets" onClick={select}>{text.selectOffsets}</button>
      <button type="button" class="BlockGallery__choice" id="paint-selection" onMouseDown={event => event.preventDefault()} onClick={() => annotate('add')}>{text.paintSelection}</button>
      <button type="button" class="BlockGallery__choice" id="remove-highlight" onMouseDown={event => event.preventDefault()} onClick={() => annotate('remove')}>{text.removeHighlight}</button>
    </div>
  </section>;
}

function ScopeCard({ scope, exam, store }: { scope: GalleryScope; exam: string; store: AnnotationStore }) {
  return <section class="BlockGallery__scope" aria-label={scope.label} data-scope-id={scope.id}>
    <h3 class="BlockGallery__scopeLabel">{scope.label}</h3>
    <Blocks blocks={scope.blocks} scope={scope.id} exam={exam} variant={scope.variant} annotations={scope.annotationKey ? { ...annotationsFor(store, scope.annotationKey), reopen: false } : undefined} />
  </section>;
}

export function BlockGallery({ catalogue }: { catalogue: unknown }) {
  const [reading, setReading] = useState<Reading>({ state: 'loading' });
  const [width, setWidth] = useState<Width>('column');
  const [content, setContent] = useState<Content>('fx-full');
  useEffect(() => {
    loadAll(catalogue).then(
      (exams) => setReading({ state: 'ready', exams }),
      (error: unknown) => setReading({ state: 'failed', reason: error instanceof Error ? error.message : String(error) }),
    );
  }, [catalogue]);
  const scopes = useMemo(() => {
    if (content === 'hostile') return hostileScopes();
    if (reading.state !== 'ready') return [];
    const exam = reading.exams.find((candidate) => candidate.id === content);
    return exam ? examScopes(exam.id, exam.questions, exam.answers) : [];
  }, [reading, content]);
  // Hostile samples point at a figure of fx-full; everything else at its own exam.
  const exam = content === 'hostile' ? 'fx-full' : content;
  // Development exercise for the range model. Switching fixtures unmounts the passage but keeps each exam's marks.
  const [stores, setStores] = useState<Record<string, AnnotationStore>>({});
  const store = stores[exam] ?? {};
  function annotate(action: 'add' | 'remove') {
    const target = captureSelection(document.getSelection());
    if (!target) return;
    const hit = firstOverlap(store, target);
    // Make the boundary between overlapping records visible in the gallery.
    const change = action === 'add'
      ? saveAnnotation(store, { ...target, style: hit ? { colour: 'blue', underline: true } : defaultStyle, note: '' })
      : hit && removeAnnotation(store, hit.anchor.scope, hit.order);
    if (!change) return;
    // The native selection would otherwise obscure the saved fill and underline.
    document.getSelection()?.removeAllRanges();
    setStores({ ...stores, [exam]: { ...store, [change.scope]: change.payload } });
  }
  const blockCount = scopes.reduce((sum, scope) => sum + scope.blocks.length, 0);
  // The scope list is drawn only once every run is in place, so tests can wait on its attribute.
  const ready = reading.state === 'ready' || content === 'hostile';
  return <main class="BlockGallery">
    <header class="BlockGallery__masthead">
      <p class="BlockGallery__eyebrow">{text.devNote}</p>
      <h1 class="BlockGallery__title">{text.title}</h1>
      <p class="BlockGallery__intro">{text.intro}</p>
      <div class="BlockGallery__controls">
        <Toggle id="content-toggle" label={text.sourceLabel} options={CONTENT} value={content} onChange={setContent} />
        <Toggle id="width-toggle" label={text.widthLabel} options={WIDTHS} value={width} onChange={setWidth} />
      </div>
      <SelectionPanel annotate={annotate} />
    </header>
    <Separator placement="band" />
    {reading.state === 'failed' ? <p role="alert">{bt('failed', { reason: reading.reason })}</p> : null}
    {!ready ? <p class="BlockGallery__status">{text.loading}</p> : <div class={`BlockGallery__stage BlockGallery__stage--${width}`} id="stage" data-width={width} data-content={content} data-ready={ready}>
      <div class="BlockGallery__pane" id="pane">
        <p class="BlockGallery__count" id="block-count" data-blocks={blockCount} data-scopes={scopes.length}>{bt('blockCount', { count: blockCount, scopes: scopes.length })}</p>
        {scopes.map((scope) => <ScopeCard key={scope.id} scope={scope} exam={exam} store={store} />)}
      </div>
      {width === 'half' ? <div class="BlockGallery__divider" aria-hidden="true" /> : null}
      {width === 'half' ? <div class="BlockGallery__pane BlockGallery__pane--other" aria-hidden="true" /> : null}
    </div>}
  </main>;
}

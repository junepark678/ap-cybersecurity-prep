import { useEffect, useMemo, useRef, useState } from 'preact/hooks';
import { addAnnotation, anchorFromSelection, marksFor, removeAnnotation, type Annotation, type AnnotationStyle } from '../annotations';
import { Separator } from '../components';
import { readCatalogue } from '../content/exam-catalogue';
import { createExamDataLoader } from '../content/loader';
import type { CatalogueEntry, ExamAnswers, ExamQuestions } from '../content/types';
import { Blocks, rangeFor, rangeOffsets, scopeOf, scopeText, SCOPE_ATTRIBUTE, type MarkColour } from '../render';
import { blockGalleryText as text, bt } from '../text/block-gallery';
import { examScopes, hostileScopes, type GalleryScope } from './block-scopes';

/**
 * The content-block gallery (#77): dist/gallery-blocks.html, development builds only. It loads the fixture exams
 * through the app's own loader and draws every block list with the one renderer, at three widths. The selection
 * readout shows what the DOM contract reports for the current selection, and can select a range given by offsets.
 * The annotation panel (#84) anchors the selection and paints every highlight back onto the content each time it is
 * drawn, at any width and after the content is switched away and back.
 */
type Width = 'column' | 'half' | 'narrow';
type Content = 'fx-full' | 'fx-mini' | 'hostile';
type Loaded = { id: string; questions: ExamQuestions; answers: ExamAnswers };
type Reading = { state: 'loading' } | { state: 'failed'; reason: string } | { state: 'ready'; exams: Loaded[] };
type Selected = { scope: string; start: number; end: number; text: string } | null;

const WIDTHS: [Width, string][] = [['column', text.widthColumn], ['half', text.widthHalf], ['narrow', text.widthNarrow]];
const CONTENT: [Content, string][] = [['fx-full', 'fx-full'], ['fx-mini', 'fx-mini'], ['hostile', text.hostile]];
const COLOURS: [MarkColour, string][] = [['yellow', text.colourYellow], ['blue', text.colourBlue], ['pink', text.colourPink]];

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

function SelectionPanel() {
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
    </div>
  </section>;
}

/** A highlight of the gallery: the record as the app would store it, and the text it covered when it was made. */
type Highlight = { record: Annotation; text: string };
type Outcome = { state: 'idle' } | { state: 'none' } | { state: 'added'; record: Annotation };

/**
 * Highlights made from the document's selection. A selection in the note field or in the editor stand-in (an editing
 * host Preact renders once and never diffs inside, as the response editor will be) makes none.
 */
function AnnotationPanel({ highlights, onChange }: { highlights: Highlight[]; onChange: (next: Highlight[]) => void }) {
  const [colour, setColour] = useState<MarkColour>('yellow');
  const [outcome, setOutcome] = useState<Outcome>({ state: 'idle' });
  const [attempts, setAttempts] = useState(0);
  const [note, setNote] = useState<string>(text.noteSample);
  const editor = useRef<HTMLDivElement>(null);
  useEffect(() => { if (editor.current && !editor.current.firstChild) editor.current.append(text.editorSample); }, []);
  const annotate = () => {
    setAttempts((count) => count + 1);
    const anchor = anchorFromSelection(document.getSelection());
    const root = anchor ? Array.from(document.querySelectorAll(`[${SCOPE_ATTRIBUTE}]`)).find((element) => element.getAttribute(SCOPE_ATTRIBUTE) === anchor.scope) : null;
    const style: AnnotationStyle = { colour, underline: 'none' };
    const result = anchor && root ? addAnnotation(highlights.map((item) => item.record), anchor, { style }) : null;
    if (!anchor || !root || !result?.ok) { setOutcome({ state: 'none' }); return; }
    onChange([...highlights, { record: result.annotation, text: scopeText(root).slice(anchor.start, anchor.end) }]);
    setOutcome({ state: 'added', record: result.annotation });
    document.getSelection()?.removeAllRanges();
  };
  const remove = (order: number) => {
    const kept = removeAnnotation(highlights.map((item) => item.record), order);
    onChange(highlights.filter((item) => kept.includes(item.record)));
  };
  const added = outcome.state === 'added' ? outcome.record : null;
  return <section class="BlockGallery__selection BlockGallery__annotations" aria-labelledby="annotation-title">
    <h2 class="BlockGallery__heading" id="annotation-title">{text.annotationTitle}</h2>
    <p class="BlockGallery__note">{text.annotationNote}</p>
    <div class="BlockGallery__fields">
      <Toggle id="colour-toggle" label={text.colourLabel} options={COLOURS} value={colour} onChange={setColour} />
      {/* Pressing the button must not take the selection away before it is read. */}
      <button type="button" class="BlockGallery__choice" id="annotate-selection" onMouseDown={(event) => event.preventDefault()} onClick={annotate}>{text.annotateSelection}</button>
    </div>
    <output class="BlockGallery__readout" id="annotation-status" data-status={outcome.state} data-attempts={attempts} data-order={added?.order ?? ''}>
      {added ? bt('annotationAdded', { order: added.order, scope: added.anchor.scope, start: added.anchor.start, end: added.anchor.end })
        : outcome.state === 'none' ? text.annotationNone : text.annotationIdle}
    </output>
    <ol class="BlockGallery__annotationList" id="annotation-list" data-count={highlights.length}>
      {highlights.map(({ record, text: covered }) => <li key={record.order} data-order={record.order} data-scope={record.anchor.scope} data-start={record.anchor.start} data-end={record.anchor.end} data-text={covered}>
        <span>{bt('annotationItem', { order: record.order, scope: record.anchor.scope, start: record.anchor.start, end: record.anchor.end, text: covered })}</span>
        <button type="button" class="BlockGallery__choice" data-remove={record.order} onClick={() => remove(record.order)}>{bt('removeAnnotation', { order: record.order })}</button>
      </li>)}
    </ol>
    <div class="BlockGallery__fields">
      <label class="BlockGallery__field BlockGallery__field--wide"><span>{text.noteField}</span>
        <textarea id="annotation-note" rows={2} value={note} onInput={(event) => setNote(event.currentTarget.value)} /></label>
      <div class="BlockGallery__field BlockGallery__field--wide"><span id="response-editor-label">{text.editorField}</span>
        <div class="BlockGallery__editor" id="response-editor" contentEditable aria-labelledby="response-editor-label" ref={editor} /></div>
    </div>
  </section>;
}

function ScopeCard({ scope, exam, highlights }: { scope: GalleryScope; exam: string; highlights: Annotation[] }) {
  return <section class="BlockGallery__scope" aria-label={scope.label} data-scope-id={scope.id}>
    <h3 class="BlockGallery__scopeLabel">{scope.label}</h3>
    <Blocks blocks={scope.blocks} scope={scope.id} exam={exam} variant={scope.variant} marks={marksFor(highlights, scope.id)} />
  </section>;
}

export function BlockGallery({ catalogue }: { catalogue: unknown }) {
  const [reading, setReading] = useState<Reading>({ state: 'loading' });
  const [width, setWidth] = useState<Width>('column');
  const [content, setContent] = useState<Content>('fx-full');
  const [highlights, setHighlights] = useState<Highlight[]>([]);
  const records = useMemo(() => highlights.map((item) => item.record), [highlights]);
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
      <SelectionPanel />
      <AnnotationPanel highlights={highlights} onChange={setHighlights} />
    </header>
    <Separator placement="band" />
    {reading.state === 'failed' ? <p role="alert">{bt('failed', { reason: reading.reason })}</p> : null}
    {!ready ? <p class="BlockGallery__status">{text.loading}</p> : <div class={`BlockGallery__stage BlockGallery__stage--${width}`} id="stage" data-width={width} data-content={content} data-ready={ready}>
      <div class="BlockGallery__pane" id="pane">
        <p class="BlockGallery__count" id="block-count" data-blocks={blockCount} data-scopes={scopes.length}>{bt('blockCount', { count: blockCount, scopes: scopes.length })}</p>
        {scopes.map((scope) => <ScopeCard key={scope.id} scope={scope} exam={exam} highlights={records} />)}
      </div>
      {width === 'half' ? <div class="BlockGallery__divider" aria-hidden="true" /> : null}
      {width === 'half' ? <div class="BlockGallery__pane BlockGallery__pane--other" aria-hidden="true" /> : null}
    </div>}
  </main>;
}

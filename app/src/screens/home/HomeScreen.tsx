import type { Ref } from 'preact';
import { useEffect, useRef, useState } from 'preact/hooks';
import { Checkbox, Dialog, ExportButton, Pill, Segmented, Separator, TextButton, type AttemptFile } from '../../components';
import { sameRecord, type RecordIdentity } from '../../storage';
import { t, text } from '../../text/catalogue';
import { trainerText } from '../../text/trainer';
import { resolveSelection, type AttemptEntry, type AttemptRow, type ExamCard, type HomeModel, type HomeSelection, type ProblemRow } from './model';
import './Home.css';

/** What an import came to, as the shell reports it: done, refused with a sentence, or waiting for the student's word. */
export type ImportOutcome =
  | { kind: 'done'; id: string; memoryOnly: boolean; plan?: string }
  | { kind: 'error'; message: string }
  | { kind: 'confirm'; message: string; replace: () => Promise<ImportOutcome> };

export interface HomeNotice { tone: 'info' | 'error'; text: string; retry?: () => void }

/** The control home moves focus to when it opens (B3.1: returning from a sitting lands on that attempt). */
export type HomeFocus = { kind: 'choose'; id: string } | { kind: 'attempt'; id: string; record?: RecordIdentity; examId?: string; examHash?: string }
  | { kind: 'plan'; id: string } | { kind: 'heading' } | null;

export interface HomeActions {
  onChoose(examId: string): void;
  onResume(attemptId: string): void;
  onResults(attemptId: string): void;
  /** Deletes the record and its index entry; false when storage refused. */
  onDelete(attemptId: string): boolean;
  onImport(file: File): Promise<ImportOutcome>;
  onRetrySave(): void;
  /** Choose on a versioned form's card opens its plan setup (#435). */
  onChoosePlan?(formId: string): void;
  /** Resume on one of a versioned form's saved attempts reopens it. */
  onResumePlan?(formId: string, attemptId: string): void;
}

/** The way to the Trainer (#531). The button takes focus again when the Trainer closes. */
export interface HomeTrainer { onOpen(): void; buttonRef: Ref<HTMLButtonElement> }

export interface HomeProps extends HomeActions {
  model: HomeModel;
  records: ReadonlyMap<string, Pick<AttemptEntry, 'snapshot'> & { identity: RecordIdentity; file?: AttemptFile; copies: AttemptFile[]; memoryOnly: boolean }>;
  storageAvailable: boolean;
  saveFailed: boolean;
  budgetWarning: boolean;
  /** The outcome of the last action, announced at the top of the page. */
  notice: HomeNotice | null;
  /** The exam whose questions are loading after Choose. */
  loadingExam: string | null;
  examErrors: Readonly<Record<string, string>>;
  /** True while an attempt is being opened; every opening control waits. */
  busy: boolean;
  focus: HomeFocus;
  /** The program and edition whose forms are listed (#341); the first of each when null. */
  selection?: HomeSelection | null;
  onSelect?: (selection: HomeSelection) => void;
  trainer: HomeTrainer;
}

type Dialogs =
  | { kind: 'delete'; remove: () => boolean; which: string; copies: AttemptFile[]; acknowledged: boolean }
  | { kind: 'replace'; message: string; replace: () => Promise<ImportOutcome> };

const ACCEPT = '.json,application/json';
const FILE = 'file';
const PROGRAM_GROUP = 'home-program';
const EDITION_GROUP = 'home-edition';
// A card's `data-kind`: a versioned form (#435) or a legacy one.
const KIND_PLAN = 'plan';
const KIND_LEGACY = 'legacy';

function Facts({ row }: { row: AttemptRow }) {
  return <dl class="Attempt__facts">
    <div><dt>{text.attemptName}</dt><dd class="Attempt__name">{row.name}</dd></div>
    <div><dt>{text.attemptTiming}</dt><dd>{row.timing}</dd></div>
    <div><dt>{text.attemptLastActive}</dt><dd>{row.lastActive}</dd></div>
    <div><dt>{text.attemptIdLabel}</dt><dd class="Attempt__id">{row.id}</dd></div>
  </dl>;
}

/**
 * Home (S0), our own screen under R11 (DEC-18, DEC-29 and the B3.1 attempts ruling). Unfinished attempts with Resume
 * come first; then a card per available exam with its status, Choose and its finished attempts with Results; then any
 * record that cannot be opened, listed with its status; then import. It says where work is kept, warns when it is
 * memory only, and draws no score, sign-in, check-in or code step.
 */
export function HomeScreen(props: HomeProps) {
  const { model, notice, focus } = props;
  const [dialog, setDialog] = useState<Dialogs | null>(null);
  const [importNotice, setImportNotice] = useState<(HomeNotice & { memoryId?: string }) | null>(null);
  const file = useRef<HTMLInputElement>(null);
  const heading = useRef<HTMLHeadingElement>(null);
  const targets = useRef(new Map<string, HTMLButtonElement>());
  const target = (key: string) => (element: HTMLButtonElement | null) => {
    if (element) targets.current.set(key, element); else targets.current.delete(key);
  };
  const [pendingFocus, setPendingFocus] = useState<HomeFocus>(focus);
  useEffect(() => { setPendingFocus(focus); }, [focus]);
  useEffect(() => { setImportNotice(null); }, [notice]);
  // The program and edition listed (#341); computed here because the focus effect below reads it.
  const chosen = resolveSelection(model.programs, props.selection ?? null);
  useEffect(() => {
    if (!pendingFocus) return;
    // A finished attempt is listed under its own form's card, so one of another program or edition (an import, say)
    // has no row on screen: list its program and edition first, and focus the row once it is drawn. An attempt that
    // still has no row to land on sends focus to the heading, so focus never jumps to it later.
    if (pendingFocus.kind === 'attempt' && !pendingFocus.record && !targets.current.has(`attempt:${pendingFocus.id}`)) {
      const card = model.exams.find(exam => exam.finished.some(row => row.id === pendingFocus.id));
      if (card && props.onSelect && (card.program !== chosen?.program || card.edition !== chosen?.edition)) {
        props.onSelect({ program: card.program, edition: card.edition });
        return;
      }
      if (props.records.has(pendingFocus.id)) { heading.current?.focus(); setPendingFocus(null); return; }
    }
    // A refresh can replace a row between requesting focus and this effect.
    if (pendingFocus.kind === 'attempt' && pendingFocus.record) {
      const current = props.records.get(pendingFocus.id);
      const attempt = current?.snapshot?.attempt;
      if (!current || !attempt || !sameRecord(pendingFocus.record, current.identity) ||
          (pendingFocus.examId !== undefined && pendingFocus.examId !== attempt.examId) ||
          (pendingFocus.examHash !== undefined && pendingFocus.examHash !== attempt.examHash) ||
          !targets.current.has(`attempt:${pendingFocus.id}`)) {
        heading.current?.focus();
        setPendingFocus(null);
        return;
      }
    }
    const key = pendingFocus.kind === 'heading' ? null : `${pendingFocus.kind}:${pendingFocus.id}`;
    const element = key ? targets.current.get(key) : heading.current;
    if (element) { element.focus(); setPendingFocus(null); }
  });

  const shown = importNotice?.memoryId && !props.records.get(importNotice.memoryId)?.memoryOnly ? notice : importNotice ?? notice;
  const rowFor = (id: string) => [...model.unfinished, ...model.exams.flatMap(exam => exam.finished)].find(row => row.id === id);
  const problemFor = (id: string) => model.problems.find(row => row.id === id);
  /** The sentence that names one record exactly: its form, its student and its attempt ID, as the row shows them. */
  const which = (id: string) => {
    const row = rowFor(id);
    return row ? t('attemptWhich', { form: row.form, name: row.name, id }) : t('recordWhich', { form: problemFor(id)?.form ?? text.recordUnknownForm, id });
  };
  /**
   * Every row repeats Resume, Results, Export and Delete, so each control's name starts with its visible label and
   * goes on to name its record (WCAG 2.4.6, 2.5.3); the visible label stays short.
   */
  const named = (action: string, id: string) => {
    const row = rowFor(id);
    return row ? t('attemptAction', { action, form: row.form, name: row.name, id }) : t('recordAction', { action, form: problemFor(id)?.form ?? text.recordUnknownForm, id });
  };

  async function settle(outcome: ImportOutcome) {
    if (outcome.kind === 'confirm') { setDialog({ kind: 'replace', message: outcome.message, replace: outcome.replace }); return; }
    setDialog(null);
    if (outcome.kind === 'error') { setImportNotice({ tone: 'error', text: outcome.message }); return; }
    // A versioned form's attempt (#435) is listed on its form's card, which the shell selects before focusing it.
    if (outcome.plan !== undefined) {
      setImportNotice({ tone: 'info', text: outcome.memoryOnly ? text.importDoneMemory : text.importDone });
      const card = model.exams.find(exam => exam.id === outcome.plan);
      if (card && props.onSelect && (card.program !== chosen?.program || card.edition !== chosen?.edition))
        props.onSelect({ program: card.program, edition: card.edition });
      setPendingFocus({ kind: 'plan', id: outcome.id });
      return;
    }
    setImportNotice(outcome.memoryOnly ? { tone: 'info', text: text.importDoneMemory, memoryId: outcome.id }
      : { tone: 'info', text: text.importDone });
    setPendingFocus({ kind: 'attempt', id: outcome.id });
  }
  async function chooseFile(event: Event) {
    const input = event.currentTarget as HTMLInputElement;
    const chosen = input.files?.[0];
    input.value = '';
    if (!chosen) return;
    setImportNotice(null);
    await settle(await props.onImport(chosen));
  }
  function confirmDelete(remove: () => boolean) {
    const ok = remove();
    setDialog(null);
    setImportNotice({ tone: ok ? 'info' : 'error', text: ok ? text.deleted : text.deleteFailed });
    setPendingFocus({ kind: 'heading' });
  }
  function askDelete(id: string) {
    setImportNotice(null);
    // Capture this render's row and action together. A live list refresh
    // must never retarget a confirmation that is already on screen.
    setDialog({ kind: 'delete', remove: () => props.onDelete(id), which: which(id), copies: props.records.get(id)!.copies, acknowledged: false });
  }

  const opening = (label: string, onClick: () => void, id: string, variant: 'primary' | 'outlined' = 'primary') =>
    <Pill key={props.records.get(id)?.identity.recordId} variant={variant} size="nav" disabled={props.busy}
      buttonRef={target(`attempt:${id}`)} aria-label={named(label, id)} onClick={onClick}>{label}</Pill>;
  const exportAction = (id: string) => {
    const file = props.records.get(id)?.file;
    return file && <ExportButton file={file} label={named(text.exportAttempt, id)} onOpen={() => setImportNotice(null)} />;
  };
  const deleteAction = (id: string) =>
    <TextButton variant="danger" aria-label={named(text.deleteAttempt, id)} onClick={() => askDelete(id)}>{text.deleteAttempt}</TextButton>;
  const fileActions = (id: string) => <>{exportAction(id)}{deleteAction(id)}</>;
  const notes = (row: AttemptRow | ProblemRow) => {
    const { copies, memoryOnly } = props.records.get(row.id)!;
    return <>
      {memoryOnly && props.storageAvailable ? <p class="Attempt__note Attempt__note--save">{text.attemptMemoryOnly}</p> : null}
      {copies.length ? <p class="Attempt__note">{text.attemptConflicts}</p> : null}
      {copies.map(file => <div key={file.copy}>
        <ExportButton file={file} onOpen={() => setImportNotice(null)} />
      </div>)}
    </>;
  };

  const unfinishedRow = (row: AttemptRow) => <li class="Attempt" key={row.id} data-attempt={row.id}>
    <div class="Attempt__main">
      <h3 class="Attempt__form">{row.form}</h3>
      <p class="Attempt__status">{row.status}</p>
      <Facts row={row} />
      {row.clockRunning ? <p class="Attempt__note Attempt__note--clock">{text.attemptClockRunning}</p> : null}
      {notes(row)}
    </div>
    <div class="Attempt__actions">
      {opening(text.resume, () => props.onResume(row.id), row.id)}
      {fileActions(row.id)}
    </div>
  </li>;

  const finishedRow = (row: AttemptRow) => <li class="Attempt Attempt--finished" key={row.id} data-attempt={row.id}>
    <div class="Attempt__main">
      <p class="Attempt__status">{row.status}</p>
      <Facts row={row} />
      {notes(row)}
    </div>
    <div class="Attempt__actions">
      {opening(text.results, () => props.onResults(row.id), row.id, 'outlined')}
      {fileActions(row.id)}
    </div>
  </li>;

  const examCard = (exam: ExamCard) => {
    const loading = props.loadingExam === exam.id;
    const error = props.examErrors[exam.id];
    return <li class={exam.plan ? 'ExamCard ExamCard--plan' : 'ExamCard'} key={exam.id} data-exam={exam.id} data-status={exam.status}
      data-kind={exam.plan ? KIND_PLAN : KIND_LEGACY}>
      <div class="ExamCard__head">
        <div>
          <h3 class="ExamCard__title">{exam.title}</h3>
          <p class="ExamCard__meta">{exam.questions}</p>
        </div>
        <Pill variant="primary" size="nav" disabled={props.busy || loading} buttonRef={target(`choose:${exam.id}`)}
          aria-label={loading ? undefined : t('examAction', { action: text.choose, exam: exam.name })}
          onClick={() => exam.plan ? props.onChoosePlan?.(exam.id) : props.onChoose(exam.id)}>
          {loading ? text.loadingExam : text.choose}
        </Pill>
      </div>
      <p class={`ExamCard__status ExamCard__status--${exam.status}`}>{exam.statusText}</p>
      {error ? <p class="ExamCard__error" role="alert">{error}</p> : null}
      {exam.plan?.attempts.length ? <div class="ExamCard__finished">
        <h4 class="ExamCard__subhead">{text.planCardAttempts}</h4>
        <ul class="ExamCard__plans">{exam.plan.attempts.map(attempt => <li key={attempt.id} data-plan-attempt={attempt.id}>
          <Pill variant="outlined" size="nav" disabled={props.busy || loading} buttonRef={target(`plan:${attempt.id}`)}
            onClick={() => props.onResumePlan?.(exam.id, attempt.id)}>{attempt.label}</Pill>
        </li>)}</ul>
      </div> : null}
      {exam.finished.length ? <div class="ExamCard__finished">
        <h4 class="ExamCard__subhead">{text.finishedHeading}</h4>
        <ul class="AttemptList">{exam.finished.map(finishedRow)}</ul>
      </div> : null}
    </li>;
  };

  // Program, edition and form are separate choices (#341). A catalogue of one program and one edition shows the forms
  // alone, exactly as before; otherwise a program choice and, where that program has several, an edition choice.
  const program = model.programs.find(item => item.id === chosen?.program);
  const edition = program?.editions.find(item => item.id === chosen?.edition);
  const single = model.programs.length <= 1 && (program?.editions.length ?? 0) <= 1;
  const select = (next: Partial<HomeSelection>) => {
    const resolved = resolveSelection(model.programs, { program: next.program ?? chosen?.program ?? '', edition: next.edition ?? '' });
    // The student's own choice settles focus where they made it: no earlier request may take it later.
    setPendingFocus(null);
    if (resolved) props.onSelect?.(resolved);
  };
  const choice = (items: readonly { id: string; title: string }[]) => items.map(item => ({ value: item.id, label: item.title }));
  const catalogue = single ? <ul class="ExamList">{model.exams.map(examCard)}</ul> : <div class="Home__catalogue">
    <div class="Home__choices">
      {model.programs.length > 1 && chosen ? <Segmented name={PROGRAM_GROUP} legend={text.homeProgram} value={chosen.program}
        options={choice(model.programs)} onChange={id => select({ program: id })} /> : null}
      {program && program.editions.length > 1 && chosen ? <Segmented name={EDITION_GROUP} legend={text.homeEdition} value={chosen.edition}
        options={choice(program.editions)} onChange={id => select({ program: program.id, edition: id })} /> : null}
    </div>
    <ul class="ExamList" aria-label={program && edition && program.editions.length > 1
      ? t('homeFormsInEdition', { program: program.title, edition: edition.title }) : t('homeFormsIn', { program: program?.title ?? '' })}>
      {(edition?.exams ?? []).map(examCard)}
    </ul>
  </div>;

  return <div class="Home">
    <header class="Home__header">
      <div class="Home__headerInner">
        <h1 class="Home__title" ref={heading} tabIndex={-1} aria-label={text.windowTitle}
          aria-describedby={shown ? 'home-outcome' : undefined}>{text.windowTitle}</h1>
        <p class="Home__lead">{text.homePrivacy}</p>
        <p class="Home__lead">{text.homeStorage}</p>
      </div>
      <Separator placement="band" />
    </header>
    <main class="Home__main">
      <div class="Home__notices">
        {!props.storageAvailable ? <p class="Notice Notice--warning Notice--storage" role="alert">{text.storageUnavailable}</p> : null}
        {props.saveFailed ? <div class="Notice Notice--warning Notice--save" role="alert">
          <p>{text.homeSaveFailed}</p>
          <TextButton variant="link" onClick={props.onRetrySave}>{text.saveRetry}</TextButton>
        </div> : null}
        {props.budgetWarning ? <p class="Notice Notice--budget" role="status">{text.attemptBudget}</p> : null}
        {/* Kept mounted, empty or not, so each outcome is a change a screen reader announces. */}
        <div id="home-outcome" role="status" aria-live="polite" class="Home__live">
          {shown ? <div class={`Notice Notice--action${shown.tone === 'error' ? ' Notice--warning' : ''}`}>
            <p>{shown.text}</p>
            {shown.retry ? <TextButton variant="link" onClick={shown.retry}>{text.retry}</TextButton> : null}
          </div> : null}
        </div>
      </div>

      <section class="Home__section Home__trainer" aria-labelledby="home-trainer">
        <div>
          <h2 class="Home__heading" id="home-trainer">{trainerText.area}</h2>
          <p>{trainerText.homeLead}</p>
        </div>
        <Pill variant="primary" size="nav" disabled={props.busy} buttonRef={props.trainer.buttonRef} onClick={props.trainer.onOpen}>{trainerText.homeOpen}</Pill>
      </section>

      {model.unfinished.length ? <section class="Home__section" aria-labelledby="home-unfinished">
        <h2 class="Home__heading" id="home-unfinished">{text.unfinishedHeading}</h2>
        <p class="Home__sectionLead">{text.unfinishedLead}</p>
        <ul class="AttemptList">{model.unfinished.map(unfinishedRow)}</ul>
      </section> : null}

      <section class="Home__section" aria-labelledby="home-exams">
        <h2 class="Home__heading" id="home-exams">{text.heading}</h2>
        <p class="Home__sectionLead">{text.examsLead}</p>
        {catalogue}
      </section>

      {model.problems.length ? <section class="Home__section" aria-labelledby="home-problems">
        <h2 class="Home__heading" id="home-problems">{text.problemsHeading}</h2>
        <p class="Home__sectionLead">{text.problemsLead}</p>
        <ul class="AttemptList">{model.problems.map(row => <li class="Attempt Attempt--problem" key={row.id} data-attempt={row.id}>
          <div class="Attempt__main">
            <h3 class="Attempt__form">{row.form}</h3>
            <p class="Attempt__status">{row.reason}</p>
            <dl class="Attempt__facts"><div><dt>{text.attemptIdLabel}</dt><dd class="Attempt__id">{row.id}</dd></div></dl>
            {notes(row)}
          </div>
          <div class="Attempt__actions">
            {row.exportable ? exportAction(row.id) : null}
            {deleteAction(row.id)}
          </div>
        </li>)}</ul>
      </section> : null}

      <section class="Home__section" aria-labelledby="home-files">
        <h2 class="Home__heading" id="home-files">{text.filesHeading}</h2>
        <p class="Home__sectionLead">{text.filesLead}</p>
        <Pill variant="secondary" size="nav" disabled={props.busy} onClick={() => file.current?.click()}>{text.importAttempt}</Pill>
        <input ref={file} class="Home__file" type="file" name={FILE} accept={ACCEPT} tabIndex={-1} aria-hidden="true" onChange={chooseFile} />
      </section>
    </main>

    {dialog?.kind === 'delete' ? <Dialog title={text.deleteTitle} closeLabel={text.close} onClose={() => setDialog(null)} actions={<>
      <Pill variant="secondary" size="nav" onClick={() => setDialog(null)}>{text.cancel}</Pill>
      <Pill variant="primary" size="nav" disabled={!dialog.acknowledged} onClick={() => confirmDelete(dialog.remove)}>{text.deleteConfirm}</Pill>
    </>}>
      <p>{dialog.which}</p>
      <p>{text.deleteEffect}</p>
      {dialog.copies.length ? <p class="Dialog__warning">{text.deleteConflicts}</p> : null}
      {dialog.copies.map(file => <p key={file.copy}>{t('unsavedCopy', { number: file.copy! })} {t('attemptWhich', { form: file.form, name: file.name, id: file.id })}</p>)}
      <Checkbox checked={dialog.acknowledged} onChange={acknowledged => setDialog({ ...dialog, acknowledged })}>{text.deleteAcknowledge}</Checkbox>
    </Dialog> : null}

    {dialog?.kind === 'replace' ? <Dialog title={text.importTitle} closeLabel={text.close} onClose={() => setDialog(null)} actions={<>
      <Pill variant="secondary" size="nav" onClick={() => setDialog(null)}>{text.cancel}</Pill>
      <Pill variant="primary" size="nav" onClick={() => { void dialog.replace().then(settle); }}>{text.importReplace}</Pill>
    </>}>
      <p>{dialog.message}</p>
    </Dialog> : null}
  </div>;
}

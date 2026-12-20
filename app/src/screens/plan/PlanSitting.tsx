import { useEffect, useLayoutEffect, useRef, useState } from 'preact/hooks';
import type { ComponentChildren } from 'preact';
import type { PlanCommand, PlanItemState, PlanSession as Session, PlanState } from '../../engine/plan-session';
import type { VersionedQuestions } from '../../content/generated/versioned-questions';
import { isAnswered, maxPlanStringLength, maxTypedResponseLength } from '../../engine/validation';
import { formatClock } from '../../engine/time';
import { text, t } from '../../text/catalogue';
import './plan.css';

export type PlanSession = Session;

/** What the shell gives the sitting to draw its results with: the session, its state and the way to judge a criterion. */
export interface PlanResultsView {
  session: Session;
  state: PlanState;
  onJudge: (id: string, criterion: string, value: 0 | 1 | null) => Promise<boolean>;
}
type Policy = NonNullable<ReturnType<PlanSession['policy']>>;
type Send = (command: PlanCommand) => Promise<boolean>;

const COLUMN_HEADER = 'col';
const NUMERIC_INPUT = 'decimal';


function Prompt({ item, value, writable, send, rejectEdit }: {
  item: VersionedQuestions['items'][number]; value: PlanItemState; writable: boolean; send: Send; rejectEdit: () => void;
}) {
  const respond = (response: PlanItemState['response']) => send({ type: 'respond', id: item.id, value: response });
  const [draft, setDraft] = useState<{ text: string }>();
  const response = value.response;
  const typed = response && typeof response === 'object'
    ? response.paragraphs.map(paragraph => paragraph.runs.map(run => run.text).join('')).join('\n') : '';
  function respondToInput(input: HTMLInputElement | HTMLTextAreaElement, next: PlanItemState['response']) {
    const edit = { text: input.value };
    setDraft(edit);
    void respond(next).then(() => {
      // Only the latest edit can return the field to the session's acknowledged response.
      setDraft(current => current === edit ? undefined : current);
    });
  }

  function checkPaste(event: ClipboardEvent, input: HTMLInputElement | HTMLTextAreaElement, limit: number) {
    const pasted = event.clipboardData?.getData('text/plain') ?? '';
    const inserted = input instanceof HTMLTextAreaElement ? pasted.replace(/\r\n?/g, '\n') : pasted.replace(/[\r\n]/g, '');
    const selected = (input.selectionEnd ?? 0) - (input.selectionStart ?? 0);
    if (input.value.length - selected + inserted.length > limit) {
      event.preventDefault();
      rejectEdit();
    }
  }

  return <section>
    {!writable && <p>{text.planReadOnly}</p>}
    {item.stem.map((block, index) => {
      switch (block.type) {
        case 'paragraph': return <p key={index}>{block.text}</p>;
        case 'math-inline': case 'math-display': return <p key={index}>{block.alt ?? block.tex}</p>;
        case 'table': return <div class="PlanSitting__table" key={index}>
          <table aria-label={block.alt}>
            <thead><tr>{block.columns.map((column, i) => <th scope={COLUMN_HEADER} key={i}>{column}</th>)}</tr></thead>
            <tbody>{block.rows.map((row, i) => <tr key={i}>{row.map((cell, j) => <td key={j}>{cell}</td>)}</tr>)}</tbody>
          </table>
        </div>;
        case 'diagram': return <p key={index}>{block.alt}</p>;
      }
    })}
    {item.kind === 'choice' && <fieldset disabled={!writable}>
      <legend>{text.planResponse}</legend>
      {item.options?.map((option, index) => {
        const choice = String.fromCharCode(65 + index);
        return <label key={choice}>
          <input type="radio" name={item.id} checked={response === choice} onChange={() => respond(choice)} />
          {option}
        </label>;
      })}
    </fieldset>}
    {item.kind === 'numeric' && <label>{text.planResponse}
      <input type="text" inputMode={NUMERIC_INPUT} readOnly={!writable} value={draft?.text ?? (typeof response === 'string' ? response : '')}
        aria-describedby="plan-response-limit"
        onPaste={event => checkPaste(event, event.currentTarget, maxPlanStringLength)}
        onInput={event => respondToInput(event.currentTarget, event.currentTarget.value)} />
      <small id="plan-response-limit">{t('planResponseLimit', { limit: maxPlanStringLength.toLocaleString('en-US') })}</small>
    </label>}
    {item.kind === 'typed' && <label>{text.planResponse}
      <textarea readOnly={!writable} value={draft?.text ?? typed} aria-describedby="plan-response-limit"
        onPaste={event => checkPaste(event, event.currentTarget, maxTypedResponseLength)}
        onInput={event => respondToInput(event.currentTarget, {
          v: 1, paragraphs: event.currentTarget.value.split('\n').map(line =>
            ({ indent: 0, runs: line ? [{ text: line, marks: [] }] : [] }))
        })} />
      <small id="plan-response-limit">{t('planResponseLimit', { limit: maxTypedResponseLength.toLocaleString('en-US') })}</small>
    </label>}
    {item.kind === 'paper' && <label>
      <input type="checkbox" disabled={!writable} checked={response === true} onChange={event => respond(event.currentTarget.checked)} />
      {text.planPaper}
    </label>}
    {writable && <label>
      <input type="checkbox" checked={value.marked} onChange={event => send({ type: 'mark', id: item.id, marked: event.currentTarget.checked })} />
      {text.planMark}
    </label>}
  </section>;
}

export function PlanSitting({ session, tools, results, notice, onExport, onLeave }: {
  session: PlanSession;
  /** The results of a finished sitting. The shell supplies them: one screen does not import another. */
  results?: (view: PlanResultsView) => ComponentChildren;
  onLeave: () => void;
  onExport?: () => Promise<boolean>;
  notice?: string;
  tools?: (policy: { calculator?: Policy['tools']['calculator']; reference?: true }) => ComponentChildren;
}) {
  const [state, setState] = useState(session.getState);
  const [confirm, setConfirm] = useState(false);
  const heading = useRef<HTMLHeadingElement>(null);
  const takeover = useRef<HTMLParagraphElement>(null);
  const { phase, left } = state;
  const owns = session.owns();
  const policy = session.policy();
  useLayoutEffect(() => {
    const sync = () => setState(session.getState());
    const unsub = session.subscribe(sync);
    sync();
    return unsub;
  }, [session]);
  useEffect(() => {
    const tick = () => { void session.dispatch({ type: 'tick' }); };
    const flush = () => { void session.dispatch({ type: 'flush' }); };
    const handle = window.setInterval(tick, 250);
    window.addEventListener('pageshow', tick);
    window.addEventListener('pagehide', flush);
    document.addEventListener('visibilitychange', flush);
    return () => {
      window.clearInterval(handle);
      window.removeEventListener('pageshow', tick);
      window.removeEventListener('pagehide', flush);
      document.removeEventListener('visibilitychange', flush);
    };
  }, [session]);

  const item = phase.kind === 'item' ? session.question(phase.id) : undefined;
  const screen = left ? 'left' : item?.id ?? phase.kind;
  useLayoutEffect(() => {
    setConfirm(false);
    if (owns) heading.current?.focus();
    else takeover.current?.focus();
  }, [screen, owns]);

  const [editRejected, setEditRejected] = useState(false);
  const [exportStatus, setExportStatus] = useState<'idle' | 'waiting' | 'retry'>('idle');
  async function exportAttempt() {
    setExportStatus('waiting');
    setExportStatus(await onExport?.() ? 'idle' : 'retry');
  }
  const send: Send = async command => {
    let accepted = false;
    const ok = await session.dispatch(command, () => { accepted = true; });
    if (command.type === 'respond' || command.type === 'mark' || command.type === 'eliminate' || command.type === 'judge') {
      setEditRejected(!accepted && session.owns());
      return accepted;
    }
    return ok;
  };
  const remaining = session.remaining();
  const partName = t('planModule', { number: state.visited.length });
  const title = left ? session.title : item ? t('planQuestion', { number: item.number }) :
    phase.kind === 'intro' ? partName : phase.kind === 'review' ? text.planReview :
    phase.kind === 'finished' ? text.planFinished : phase.kind === 'break' ? text.breakHeadingSecond :
    phase.kind === 'unscheduledBreak' ? text.breakHeading : text.planPreparing;
  const working = phase.kind === 'item' || phase.kind === 'review';
  const waiting = phase.kind === 'loading' || phase.kind === 'routePending';
  const announcement = !left && !working ? title : '';
  return <main class={phase.kind === 'finished' && !left ? 'PlanSitting PlanSitting--results' : 'PlanSitting'}>
    <h1 tabIndex={-1} ref={heading}>{title}</h1>
    <p class="SittingScreen__announcer" role="status">{announcement}</p>
    {!left && remaining !== null && <p role="timer" aria-label={text.timeRemaining}>
      <span aria-hidden="true">{text.timeRemaining} </span>{formatClock(remaining)}
    </p>}
    {notice && <p role="status">{notice}</p>}
    {editRejected && owns && <p role="alert">{text.planEditRejected}</p>}
    {!owns && <p role="alert" tabIndex={-1} ref={takeover}>{text.planTakenOver}</p>}
    {!owns ? null : left ? <button type="button" onClick={() => send({ type: 'reopen' })}>{t('planResume', { title: session.title })}</button> : <>
      {!state.error && <>
        {phase.kind === 'intro' && policy && <>
          {Object.prototype.hasOwnProperty.call(state.routes, state.visited[state.visited.length - 2]) && <p>{text.planLocalRouting}</p>}
          <p>{policy.minutes === null ? text.introUntimed : t('introTime', { time: formatClock(policy.minutes * 60) })}</p>
          {policy.directions.map(direction => <p key={direction}>{direction}</p>)}
          <button type="button" disabled={state.saveFailed} onClick={() => send({ type: 'begin' })}>{text.introStart}</button>
        </>}
        {working && policy && <>
          {item && <details><summary>{text.directions}</summary>{policy.directions.map(direction => <p key={direction}>{direction}</p>)}</details>}
          {tools && (policy.tools.calculator.mode !== 'off' || policy.tools.reference) && tools({
            calculator: policy.tools.calculator.mode === 'off' ? undefined : policy.tools.calculator,
            reference: policy.tools.reference ? true : undefined
          })}
          {item && <Prompt key={item.id} item={item} value={state.items[item.id]} writable={policy.current?.writable === true} send={send} rejectEdit={() => setEditRejected(true)} />}
          {phase.kind === 'review' && <ol>
            {policy.review?.map(choice => {
              const { response, marked } = state.items[choice.id];
              const answered = typeof response === 'string' ? !!response.trim() :
                response && typeof response === 'object' ? isAnswered(response) : response === true;
              const question = t(choice.writable ? 'planQuestion' : 'planInclude', { number: choice.number });
              const part = t('planModule', { number: state.visited.indexOf(choice.module) + 1 });
              const label = t('planReviewEntry', {
                part, question, response: answered ? text.planAnswered : text.planUnanswered,
                mark: marked ? text.planMarked : text.planUnmarked
              });
              return <li key={choice.id}>
                <button type="button" aria-label={label} onClick={() => send({ type: 'go', id: choice.id })}>{question}</button>
              </li>;
            })}
          </ol>}
          <nav aria-label={text.examFooter}>
            {policy.previous && <button type="button" onClick={() => send({ type: 'back' })}>{text.back}</button>}
            {(policy.next || policy.nextReview) && <button type="button" onClick={() => send({ type: 'next' })}>{text.next}</button>}
            {item && policy.review && <button type="button" onClick={() => send({ type: 'review' })}>{text.planReview}</button>}
            {policy.finish && (confirm
              ? <button type="button" aria-describedby="plan-finish-notice" onClick={() => send({ type: 'finish', confirmed: true })}>{text.planConfirmFinish}</button>
              : <button type="button" onClick={() => setConfirm(true)}>{text.planFinish}</button>)}
            <button type="button" onClick={() => send({ type: 'pause' })}>{text.ubkConfirm}</button>
          </nav>
          {confirm && <p id="plan-finish-notice" role="status">{text.planFinishNotice}</p>}
        </>}
        {phase.kind === 'finished' && results?.({ session, state, onJudge: (id, criterion, value) => send({ type: 'judge', id, criterion, value }) })}
        {phase.kind === 'unscheduledBreak' && <button type="button" onClick={() => send({ type: 'continue' })}>{text.breakResume}</button>}
        {phase.kind === 'break' && <button type="button" onClick={() => send({ type: remaining === 0 ? 'continue' : 'skipBreak' })}>
          {remaining === 0 ? text.resumeTestingNow : text.skipBreak}
        </button>}
      </>}
      {(state.error || state.saveFailed) && <><p role="alert">{state.saveFailed ? text.planSaveError : text.planLoadError}</p>
        <button type="button" onClick={() => send({ type: 'retry' })}>{text.planRetry}</button></>}
    </>}
    {exportStatus === 'retry' && <p role="alert">{text.planExportWaiting}</p>}
    {onExport && <button type="button" disabled={exportStatus === 'waiting'} onClick={exportAttempt}>
      {exportStatus === 'retry' ? text.planExportRetry : text.exportAttempt}
    </button>}
    {(!waiting || state.error || !owns) && <button type="button" disabled={owns && state.saveFailed} onClick={() => {
      if (!owns) onLeave();
      else void session.dispatch({ type: 'leave' }).then(ok => { if (ok) onLeave(); });
    }}>{text.planLeave}</button>}
  </main>;
}

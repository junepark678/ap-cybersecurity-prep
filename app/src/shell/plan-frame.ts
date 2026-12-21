// The framed plan sitting's models (#435): what the exam frame, the review card, the navigator, the break and the
// early-end confirmation draw for a versioned plan, read from #339's plan session alone. Nothing here holds state or
// sends a command; the sitting (plan-sitting.tsx) draws these and turns the frame's commands into session commands.
import { planSubject, type SubjectPart, type SubjectView } from '../content/subject';
import { isAnswered } from '../engine';
import type { PlanItemState, PlanOptions, PlanSession, PlanState } from '../engine/plan-session';
import {
  formatClock, partTitle, partTools, planDirections, questionPosition, type BreakModel, type EarlyEndModel, type FrameView
} from '../screens/frame';
import { visibleGrid, type ItemWork, type NavigatorModel } from '../screens/navigator';
import { t, text } from '../text/catalogue';

export type PlanPolicy = NonNullable<ReturnType<PlanSession['policy']>>;
export type PlanQuestion = NonNullable<ReturnType<PlanSession['questions']>>['items'][number];

/**
 * The plan's subject view with each item's authored number from its loaded question asset. An item whose module has
 * not been loaded yet (a later part, or the branch not taken) reads as number 0: nothing draws it until it is loaded.
 */
export function sittingSubject(session: Pick<PlanSession, 'manifest' | 'questions'>): SubjectView {
  const { plan } = session.manifest;
  const numbers = plan.modules.flatMap(module => {
    const loaded = new Map((session.questions(module.id)?.items ?? []).map(item => [item.id, item.number]));
    return module.items.map(item => ({ id: item.id, number: loaded.get(item.id) ?? 0 }));
  });
  return planSubject(session.manifest, numbers);
}

/** Whether a response is a handwritten question's list of written parts marked complete (#360). */
const isPartList = (response: PlanItemState['response'] | undefined): response is readonly string[] => Array.isArray(response);

/** The letters of a handwritten question's written parts marked complete (#360); none for any other response. */
export const partsDone = (response: PlanItemState['response'] | undefined): readonly string[] => isPartList(response) ? response : [];

/**
 * Whether a plan item holds work, by its kind's rule: a chosen option, a numeric answer with a character other than
 * white space, a typed response with text, a paper item marked done or, for one in written parts (`parts`, #360),
 * every part marked complete.
 */
export function planAnswered(value: Pick<PlanItemState, 'response'> | undefined, parts?: readonly string[]): boolean {
  const response = value?.response;
  if (isPartList(response)) return !!parts?.length && parts.every(part => response.includes(part));
  if (typeof response === 'string') return response.trim() !== '';
  if (response && typeof response === 'object') return isAnswered(response);
  return response === true;
}

/** How the grids read a plan item's work: answered by its kind's rule, and marked for review. */
export const planItemWork = (state: Pick<PlanState, 'items'>): ItemWork => ({
  answered: item => planAnswered(state.items[item.id], item.parts),
  marked: item => state.items[item.id]?.marked === true,
});

/** The part a visible prompt belongs to and its subject item: the open part's own, or the earlier part it is included from. */
export function ownerOf(subject: SubjectView, entry: { id: string; module: string }) {
  const owner = subject.parts.get(entry.module)!;
  return { owner, item: owner.items.find(item => item.id === entry.id)! };
}

/** An included prompt's name with its own part, since two earlier parts can both have a prompt 1 (#341, #435). */
export const includedName = (owner: Pick<SubjectPart, 'label'>, number: number) => t('planIncludeFrom', { number, section: partTitle(owner) });

/** The open part of a sitting on a working screen or review page, or null between parts. */
export function activePart(subject: SubjectView, state: Pick<PlanState, 'active'>): SubjectPart | null {
  return state.active === null ? null : subject.parts.get(state.active) ?? null;
}

/**
 * The section the sitting is in, or between sections the one it is preparing: the open part's title, else the title of
 * the step at the sitting's slot (slots and subject steps share their order). Null at a break or after the last part.
 */
export function sectionHeading(subject: SubjectView, state: Pick<PlanState, 'active' | 'slot'>): string | null {
  const part = activePart(subject, state);
  if (part) return partTitle(part);
  const step = subject.steps[state.slot];
  return step?.kind === 'part' ? t('sectionTitle', { label: step.label }) : null;
}

/**
 * Whether Next on the open prompt ends the part: its last prompt where the part has no review page (review "none")
 * and the options allow an early end. It opens the early-end confirmation, as review Next does.
 */
export const nextEnds = (policy: PlanPolicy, onReview: boolean) => !onReview && !!policy.current && !policy.next && !policy.nextReview && policy.finish;

/**
 * The frame for the open part (#341's `FrameView`), from the session's policy: the part's title from its profile label,
 * the timer with its hide and five-minute state, the footer pill as "Question N of M" over the part's own prompts (or
 * the included prompt named with its part), Back where there is a previous prompt, and Next wherever it moves or may
 * end the part. The tools are the part's policy tools as the session reports them, so a withdrawn calculator is gone.
 */
export function planFrameView(session: Pick<PlanSession, 'timer'>, state: Pick<PlanState, 'phase'>, subject: SubjectView,
  part: SubjectPart, policy: PlanPolicy): FrameView {
  const onReview = state.phase.kind === 'review';
  const own = policy.items.filter(entry => entry.writable);
  const current = policy.current;
  let position: FrameView['position'] = null;
  if (!onReview && current) {
    const { owner, item } = ownerOf(subject, current);
    const index = policy.items.findIndex(entry => entry.id === current.id);
    position = {
      number: index + 1, total: policy.items.length,
      label: current.writable ? questionPosition(item.number, own.findIndex(entry => entry.id === current.id) + 1, own.length)
        : includedName(owner, item.number),
    };
  }
  return {
    section: part.id, title: partTitle(part), timer: session.timer(), studentName: '', position, review: onReview,
    back: !!policy.previous,
    next: onReview ? policy.finish : !!policy.next || policy.nextReview || nextEnds(policy, onReview),
    partsMenu: false,
    tools: partTools({ calculator: policy.tools.calculator.mode, reference: policy.tools.reference }),
  };
}

/** The review card's grid: what the part's review scope lists, its own prompts and, for "all", the included ones. */
export function planReviewGrid(subject: SubjectView, part: SubjectPart, policy: PlanPolicy, state: Pick<PlanState, 'items'>): NavigatorModel | null {
  return policy.review ? visibleGrid(subject, part, policy.review, planItemWork(state), null) : null;
}

/** The navigator's grid: every prompt the part makes visible, with the open one current. */
export function planNavigatorGrid(subject: SubjectView, part: SubjectPart, policy: PlanPolicy, state: Pick<PlanState, 'items'>): NavigatorModel {
  return visibleGrid(subject, part, policy.items, planItemWork(state), policy.current?.id ?? null);
}

/** Whether any section remains on the plan after the slot the sitting is in: a module or a route still to come. */
export function sectionsAfter(session: Pick<PlanSession, 'manifest'>, slot: number): boolean {
  return session.manifest.plan.slots.slice(slot + 1).some(next => next.type !== 'break');
}

/**
 * The early-end confirmation for a plan part (S5's pattern, #91): what ending gives up (the time left, when the part is
 * timed) and what follows, the next part or the end of the exam. Null where the options allow no early end.
 */
export function planEarlyEnd(session: Pick<PlanSession, 'manifest'>, state: Pick<PlanState, 'slot'>, part: SubjectPart, policy: PlanPolicy): EarlyEndModel | null {
  if (!policy.finish) return null;
  const section = partTitle(part);
  const untimed = policy.minutes === null;
  const last = !sectionsAfter(session, state.slot);
  const body = last ? untimed ? 'planEarlyEndBodyUntimedLast' : 'planEarlyEndBodyTimedLast'
    : untimed ? 'planEarlyEndBodyUntimed' : 'planEarlyEndBodyTimed';
  return { title: t('earlyEndTitle', { section }), body: t(body, { section }), lock: text.earlyEndLock, acknowledgment: t('earlyEndCheckbox', { section }) };
}

/**
 * What leaving says about the open section's clock, from the attempt's own options as saved with it (a restored or
 * imported attempt keeps its policy): a timed clock that keeps running, one that stops while the attempt is left
 * (`clockOnExit: 'freezes'`), or none when the section is untimed. The session freezes exactly these: a timed section.
 */
export function planLeaveWords(minutes: number | null, clockOnExit: PlanOptions['clockOnExit']): { clock: string; acknowledge: string } {
  if (minutes === null) return { clock: text.exitClockUntimed, acknowledge: text.exitAcknowledgeUntimed };
  return clockOnExit === 'freezes' ? { clock: text.exitClockFrozen, acknowledge: text.exitAcknowledgeFrozen }
    : { clock: text.exitClock, acknowledge: text.exitAcknowledge };
}

/**
 * A plan's scheduled break (S6's screen, #91): the countdown from the session, held at 0:00 once over, and its own
 * parts named in the heading, the note and the guidance: the one that is over and the one that opens next. Slots and
 * subject steps share their order.
 */
export function planBreak(subject: SubjectView, state: Pick<PlanState, 'slot'>, remaining: number | null): BreakModel {
  const remainingSeconds = Math.max(0, remaining ?? 0);
  const before = subject.steps.slice(0, state.slot).reverse().find(step => step.kind === 'part');
  const after = subject.steps.slice(state.slot + 1).find(step => step.kind === 'part');
  const title = (step: typeof before) => step?.kind === 'part' ? t('sectionTitle', { label: step.label }) : '';
  return {
    remainingSeconds, clock: formatClock(remainingSeconds), ended: remainingSeconds === 0, studentName: '',
    over: before ? t('planBreakOver', { section: title(before) }) : undefined,
    note: after ? t('planBreakNote', { section: title(after) }) : text.planBreakNoteEnd,
    tips: [
      text.breakTip1, text.breakTip2,
      ...before ? [t('planBreakTipClosed', { section: title(before) })] : [],
      ...after ? [t('planBreakTipTime', { section: title(after) }), t('planBreakTipSettle', { section: title(after) })] : [],
    ],
  };
}

/** A part's directions as plain lines: the module's own, its tools, the parts it includes and, when timed, the timer note. */
export function planDirectionLines(subject: SubjectView, part: SubjectPart, timed: boolean): string[] {
  return planDirections(part, subject, { timed }).map(block => (block as { text: string }).text);
}

/** The intro's time line: the part's full time under the chosen timing, or the untimed line. */
export const planIntroTime = (minutes: number | null) => minutes === null ? text.introUntimed : t('introTime', { time: formatClock(minutes * 60) });

/** Whether the open module was chosen by a local practice rule: a route decision is saved for the module before it. */
export function routed(state: Pick<PlanState, 'routes' | 'visited'>): boolean {
  const source = state.visited[state.visited.length - 2];
  return source !== undefined && Object.prototype.hasOwnProperty.call(state.routes, source);
}

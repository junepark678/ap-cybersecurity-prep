import { LEGACY_LETTERS } from '../content/subject';
import { choiceCommand, type Command, type Engine, type OptionId, type QuestionPackage } from '../engine';
import { frameModel, shortcutCommand } from '../screens/frame';
import { KEY_SCOPES } from '../screens/more';
import { questionModel } from '../screens/question';
import { beneathBreak } from './hooks';
import type { KeyActionId } from './hooks/keymap.generated';
import { bindAction, type ActionHandler, type Shortcut } from './keys';
import { lineReaderShortcut } from './reader';
import { cycleRegion, hasRegions } from './regions';

/**
 * What the sitting screen exposes to its shortcuts (#87). Every function is read at the moment of a key press, so it
 * sees the screen as it is then. Each action reaches the same command, callback or engine change as its visible
 * control (ADR 0002 section 5: every shortcut also has a control on screen), and is available exactly where that
 * control is live: Back, Next and the question menu need an uncovered footer, the question tools an uncovered content
 * band, and nothing changes a read-only sitting.
 */
export interface SittingKeys {
  engine: Engine;
  questions: QuestionPackage;
  /** Use the frame's input commit and part-focus handoff for keyboard navigation too. */
  dispatch(command: Command): void;
  /** The exam frame is drawn and live: not the time-up hand-off, not under the unscheduled break. */
  framed(): boolean;
  /** The directions panel dims the content band and the footer (UI-DIR-02). */
  directionsOpen(): boolean;
  /** The annotation sheet covers the footer (UI-ANN-17). */
  sheetOpen(): boolean;
  toggleDirections(): void;
  /** The question menu's availability and toggle, as the question pill has them (DEC-43, DEC-46). */
  menuAvailable(): boolean;
  toggleMenu(): void;
  /** Annotate, as the header button does it (DEC-47). */
  annotate(): void;
  /** Review Next: the early-end confirmation (DEC-25). */
  endSection(): void;
  /** Help or Shortcuts, opened or closed (DEC-17). */
  showMore(view: 'help' | 'shortcuts'): void;
}

/** The choice keys, one per option of the legacy lens's profile (`cyber/1`). */
const LETTERS = LEGACY_LETTERS as readonly OptionId[];

// Only timer, region cycling and navigation can act while typing. The sheet disables
// navigation as well. A shortcut cannot change an answer or dismiss a draft note.
const FIELD_ACTIONS = new Set<KeyActionId>(['timer', 'regionNext', 'regionPrevious', 'back', 'next', 'questionMenu']);
export const actsFromFields = (id: KeyActionId): boolean => FIELD_ACTIONS.has(id);

/**
 * The region keys (UI-KEY-02): F6 and Shift+F6 and their fallbacks, from a typing field too, cycling the frame's
 * regions (`regions.ts`) while `framed` holds and a region is on screen. The legacy sitting, the plan sitting (#481)
 * and the calculator lab all bind these two, so every frame cycles its regions by the same keys and the same rule.
 */
export function regionShortcuts(framed: () => boolean): Shortcut[] {
  return (['regionNext', 'regionPrevious'] as const).map(id => bindAction(id, {
    inEditable: actsFromFields(id), available: () => framed() && hasRegions(), run: () => { cycleRegion(id === 'regionNext' ? 1 : -1); },
  }));
}

/** The shell actions of the keymap, each bound to what it does on the sitting screen. */
export function sittingShortcuts(keys: SittingKeys): Shortcut[] {
  const { engine, questions } = keys;
  const state = () => engine.getState();
  const live = () => keys.framed() && !state().readOnly;
  const frame = () => frameModel(beneathBreak(state()), questions);
  const question = () => questionModel(state(), questions);
  const footerLive = () => live() && !keys.directionsOpen() && !keys.sheetOpen();
  const contentLive = () => live() && !keys.directionsOpen() && question() !== null;
  const dispatch = keys.dispatch;

  const handlers: Partial<Record<KeyActionId, ActionHandler>> = {
    back: { available: () => footerLive() && !!frame()?.back, run: () => dispatch({ type: 'back' }) },
    next: {
      available: () => footerLive() && !!frame()?.next,
      run: () => { if (frame()?.review) keys.endSection(); else dispatch({ type: 'next' }); },
    },
    questionMenu: { available: () => live() && keys.menuAvailable(), run: keys.toggleMenu },
    directions: { available: live, run: keys.toggleDirections },
    timer: {
      // DEC-24: from a typing field too (actsFromFields), which keeps its focus.
      available: () => live() && !!frame()?.timer,
      run: () => {
        const timer = frame()?.timer;
        const command = timer ? shortcutCommand(timer) : null;
        // With focus on the notice's Close, use the same focus hand-off as pressing it.
        const focused = document.activeElement;
        if (command?.type === 'dismissFiveMinuteNotice' && focused instanceof HTMLButtonElement && focused.closest('.Timer__notice')) {
          focused.click();
          return;
        }
        if (command) dispatch(command);
      },
    },
    mark: {
      available: contentLive,
      run: () => {
        const model = question();
        if (model) dispatch({ type: 'setMarked', question: model.question.number, marked: !model.marked });
      },
    },
    annotate: { available: live, run: keys.annotate },
    eliminator: {
      available: contentLive,
      run: () => {
        const model = question();
        if (model) dispatch({ type: 'setPref', key: 'eliminatorMode', value: !model.eliminatorMode });
      },
    },
    shortcuts: { modalScope: KEY_SCOPES.shortcuts, available: keys.framed, run: () => keys.showMore('shortcuts') },
    help: { modalScope: KEY_SCOPES.help, available: keys.framed, run: () => keys.showMore('help') },
  };
  LETTERS.forEach(letter => {
    handlers[`select${letter}`] = {
      available: contentLive,
      run: () => {
        const model = question(), attempt = state().attempt;
        if (model && attempt) dispatch(choiceCommand(attempt, model.question.number, letter));
      },
    };
    handlers[`eliminate${letter}`] = {
      available: contentLive,
      run: () => {
        const model = question();
        if (!model) return;
        // DEC-36: an eliminate shortcut turns the mode on before acting.
        if (!model.eliminatorMode) dispatch({ type: 'setPref', key: 'eliminatorMode', value: true });
        dispatch({ type: 'setEliminated', question: model.question.number, option: letter, eliminated: !model.eliminated.includes(letter) });
      },
    };
  });
  const bound = Object.entries(handlers).map(([id, handler]) => bindAction(id as KeyActionId, { ...handler!, inEditable: actsFromFields(id as KeyActionId) }));
  return [...bound, ...regionShortcuts(keys.framed), lineReaderShortcut(engine, keys.framed)];
}

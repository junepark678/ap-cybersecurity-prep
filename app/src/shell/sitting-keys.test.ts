// @vitest-environment jsdom
import { describe, expect, it } from 'vitest';
import { full, harness } from '../testing/session-support';
import { KEY_ACTIONS, type KeyActionId } from './hooks/keymap.generated';
import type { Shortcut } from './keys';
import { actsFromFields, regionShortcuts, sittingShortcuts, type SittingKeys } from './sitting-keys';

/**
 * The sitting's shortcuts against the real engine (#87): each shell action of the keymap changes what its control on
 * screen changes, and is available exactly where that control is live.
 */
function sitting(section: 'I' | 'II' = 'I') {
  const h = harness();
  h.start(section);
  const calls: string[] = [];
  const view = { framed: true, directions: false, sheet: false, menu: true };
  const keys: SittingKeys = {
    engine: h.engine, questions: full.pack,
    dispatch: command => { h.engine.dispatch(command); },
    framed: () => view.framed,
    directionsOpen: () => view.directions,
    sheetOpen: () => view.sheet,
    toggleDirections: () => calls.push('directions'),
    menuAvailable: () => view.menu,
    toggleMenu: () => calls.push('menu'),
    annotate: () => calls.push('annotate'),
    endSection: () => calls.push('endSection'),
    showMore: target => calls.push(target),
  };
  const list = sittingShortcuts(keys);
  const byId = (id: KeyActionId): Shortcut => list.find(item => item.id === id)!;
  const press = (id: KeyActionId) => {
    const shortcut = byId(id);
    if (!shortcut.available()) return false;
    shortcut.run();
    return true;
  };
  const question = (number: number) => h.attempt().questions[number];
  return { h, view, calls, list, byId, press, question };
}

describe('the sitting shortcuts (#87)', () => {
  it('binds every shell action of the keymap once', () => {
    const { list } = sitting();
    expect(list.map(item => item.id).sort()).toEqual(KEY_ACTIONS.filter(action => action.owner === 'shell').map(action => action.id).sort());
  });

  it('selects and clears a choice, and strikes and restores one, turning the eliminator on first (DEC-33, DEC-35, DEC-36)', () => {
    const { h, press, question } = sitting();
    const number = full.pack.section1.questions[0].number;
    expect(press('selectB')).toBe(true);
    expect(question(number).selected).toBe('B');
    press('selectB');
    expect(question(number).selected).toBeNull();
    press('selectC');
    expect(h.attempt().prefs.eliminatorMode).toBe(false);
    press('eliminateC');
    expect(h.attempt().prefs.eliminatorMode).toBe(true);
    expect(question(number)).toMatchObject({ eliminated: ['C'], selected: null });
    press('eliminateC');
    expect(question(number).eliminated).toEqual([]);
    press('eliminator');
    expect(h.attempt().prefs.eliminatorMode).toBe(false);
  });

  it('marks and unmarks, and moves with Back and Next, Next opening the early-end confirmation on review (UI-KEY-01, UI-KEY-06)', () => {
    const { h, press, question, calls } = sitting();
    const number = full.pack.section1.questions[0].number;
    expect(press('back'), 'no Back on question 1 (DEC-13)').toBe(false);
    press('mark');
    expect(question(number).marked).toBe(true);
    press('mark');
    expect(question(number).marked).toBe(false);
    press('next');
    expect(h.phase()).toMatchObject({ kind: 'question', index: 1 });
    press('back');
    expect(h.phase()).toMatchObject({ kind: 'question', index: 0 });
    h.send({ type: 'openReview' });
    press('next');
    expect(h.phase().kind).toBe('review');
    expect(calls).toEqual(['endSection']);
    expect(press('mark'), 'no question to mark on the review page').toBe(false);
  });

  it('closes the five-minute notice before toggling the timer, and toggles it otherwise (UI-KEY-05, UI-TIMER-22)', () => {
    const { h, press } = sitting();
    press('timer');
    expect(h.attempt().sections.I.timerHidden).toBe(true);
    press('timer');
    expect(h.attempt().sections.I.timerHidden).toBe(false);
    h.advance((h.attempt().sections.I.remainingSeconds! - 299) * 1000);
    expect(h.attempt().sections.I.fiveMinuteNoticeDismissed).toBe(false);
    press('timer');
    expect(h.attempt().sections.I.fiveMinuteNoticeDismissed).toBe(true);
    press('timer');
    expect(h.attempt().sections.I.timerHidden).toBe(false);
  });

  it('follows its controls: footer actions wait for an uncovered footer, question tools for an uncovered band', () => {
    const { view, byId } = sitting();
    const live = (id: KeyActionId) => byId(id).available();
    expect(['next', 'questionMenu', 'mark', 'selectA', 'eliminateA', 'eliminator', 'directions', 'timer', 'annotate', 'help', 'shortcuts'].map(id => live(id as KeyActionId)))
      .toEqual(Array(11).fill(true));
    view.sheet = true;
    expect([live('next'), live('mark'), live('selectA'), live('timer')]).toEqual([false, true, true, true]);
    view.sheet = false;
    view.directions = true;
    expect([live('next'), live('mark'), live('selectA'), live('timer'), live('directions')]).toEqual([false, false, false, true, true]);
    view.directions = false;
    view.menu = false;
    expect(live('questionMenu')).toBe(false);
    view.framed = false;
    expect(KEY_ACTIONS.filter(action => action.owner === 'shell').some(action => live(action.id))).toBe(false);
  });

  it('changes nothing in a read-only window, and keeps Help and Shortcuts', () => {
    const { h, byId } = sitting();
    h.send({ type: 'setReadOnly', readOnly: true });
    const live = KEY_ACTIONS.filter(action => action.owner === 'shell' && byId(action.id).available()).map(action => action.id);
    // (Region keys need a drawn frame, which this test has none of.)
    expect(live.sort()).toEqual(['help', 'shortcuts']);
  });

  it('offers no question tools in Section II, where Mark for Review is omitted (DEC-61)', () => {
    const { byId } = sitting('II');
    for (const id of ['mark', 'selectA', 'eliminateA', 'eliminator'] as const) expect(byId(id).available(), id).toBe(false);
    expect(byId('next').available()).toBe(true);
  });

  it('owns its dialogs: F1 and the help chord close the view they opened (DEC-17)', () => {
    const { byId, press, calls } = sitting();
    expect([byId('shortcuts').modalScope, byId('help').modalScope]).toEqual(['shortcuts', 'help']);
    press('shortcuts');
    press('help');
    expect(calls).toEqual(['shortcuts', 'help']);
  });

  it('allows only navigation, region cycling and the timer from typing fields', () => {
    const { list } = sitting();
    expect(list.filter(item => item.inEditable).map(item => item.id).sort())
      .toEqual(['back', 'next', 'questionMenu', 'regionNext', 'regionPrevious', 'timer']);
    expect(actsFromFields('timer')).toBe(true);
  });

  it('cycles regions with the one pair of region shortcuts a plan sitting binds too (#481)', () => {
    let framed = true;
    const pair = regionShortcuts(() => framed);
    expect(pair.map(item => [item.id, item.inEditable])).toEqual([['regionNext', true], ['regionPrevious', true]]);
    const { list } = sitting();
    const fromSitting = list.filter(item => item.id === 'regionNext' || item.id === 'regionPrevious');
    const chords = (items: Shortcut[]) => items.map(({ id, standard, mac, fallback, inEditable }) => ({ id, standard, mac, fallback, inEditable }));
    expect(chords(fromSitting)).toEqual(chords(pair));
    expect(pair.map(item => [item.requirement, item.fallback])).toEqual([['UI-KEY-02', 'BracketRight'], ['UI-KEY-02', 'BracketLeft']]);
    // Nothing drawn: nowhere to go, so the key is left to the page.
    expect(pair.map(item => item.available())).toEqual([false, false]);
    const band = Object.assign(document.createElement('main'), { id: 'band', tabIndex: 0 });
    const pill = Object.assign(document.createElement('button'), { id: 'pill' });
    const foot = document.createElement('footer');
    foot.append(pill);
    band.dataset.region = 'content';
    foot.dataset.region = 'footer';
    document.body.replaceChildren(band, foot);
    for (const element of [band, foot, pill]) element.getClientRects = () => [{ width: 10, height: 10 }] as unknown as DOMRectList;
    expect(pair.map(item => item.available())).toEqual([true, true]);
    pair[0]!.run();
    expect(document.activeElement?.id).toBe('band');
    pair[1]!.run();
    expect(document.activeElement?.id).toBe('pill');
    framed = false;
    expect(pair.map(item => item.available())).toEqual([false, false]);
    document.body.replaceChildren();
  });
});

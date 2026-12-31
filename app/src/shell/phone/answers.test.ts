// @vitest-environment jsdom
// What keeps an answer with its question on the phone (#706), over the real engine and a store that can be slow, full
// or closed by the system: a check goes to the question it was made for, what was entered stays until it is saved, the
// question page comes back as it was after the app was killed, and the time of a question is the time it was on screen.
import { describe, expect, it, vi } from 'vitest';
import { asked, begun, drillOn, drilling, eachTest, index, OTHER, phone, rightOf, settle, SKILL, time, type Phone } from './driver';

eachTest();

describe('an answer goes to the question it was given to', () => {
  it('a choice takes neither a tap nor a key after Back, and works again at once on return', async () => {
    const app = await begun();
    await vi.waitFor(() => expect(app.parts.document?.serial).toBe(2));
    app.at('practice');
    app.tap('.PhoneChoice');
    app.root.querySelector('.PhoneChoice__answer')!.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', bubbles: true }));
    await settle();
    expect(app.up.view()).toMatchObject({ phase: 'question', text: '' });
    expect(app.root.inert).toBe(true);
    app.send({ type: 'start' });
    const serial = app.at('question');
    await vi.waitFor(() => expect(app.parts.document?.serial).toBe(serial));
    app.tap('.PhoneChoice');
    await settle();
    expect(app.root.inert).toBe(false);
    expect(app.up.view()).toMatchObject({ phase: 'question', text: app.root.querySelector<HTMLElement>('.PhoneChoice')!.dataset.option });
  });

  it('Check and the native pass action cannot record an answer from a departing question', async () => {
    const app = await begun();
    app.tap('.PhoneChoice');
    await settle();
    app.at('practice');
    await settle(185);
    app.tap('.PhoneChoice__check');
    app.send({ type: 'pass' });
    await settle();
    expect(app.log('answer')).toHaveLength(0);
  });

  it('a departing sheet cannot start checks, and the question after it takes input', async () => {
    const app = await begun();
    app.at('skill', SKILL);
    app.at('sheet', SKILL);
    const checks = '.PhoneDoc__end .PhoneButton';
    await vi.waitFor(() => expect(app.root.querySelector(checks)).toBeTruthy());
    app.at('skill', SKILL);
    app.tap(checks);
    await settle();
    expect(app.signals).not.toContainEqual({ type: 'open', page: 'question' });
    const serial = app.at('question');
    await vi.waitFor(() => expect(app.parts.document?.serial).toBe(serial));
    app.tap('.PhoneChoice');
    await settle();
    expect(app.root.querySelector('.PhoneChoice--chosen')).toBeTruthy();
  });

  it('drops a check on the question that is still on screen while the set of another skill begins', async () => {
    const app = await drilling();
    await vi.waitFor(() => { expect(app.root.querySelector('[data-option="a"]')).toBeTruthy(); });
    const old = asked(app.sets.view()), words = app.root.querySelector('.PhoneDoc__stem')!.textContent;
    app.tap('[data-option="a"]');
    await settle();
    app.at('skill', SKILL);
    app.at('skills');
    app.at('skill', OTHER);
    await settle();
    // The end of the old set is written slowly. The phone shows the question page after 250 ms, with what it has.
    const release = app.slow();
    app.send({ type: 'drill', skill: OTHER });
    app.at('question');
    await settle(400);
    expect(app.root.querySelector('.PhoneDoc__stem')!.textContent).toBe(words);
    app.root.querySelector<HTMLElement>('.PhoneChoice__check')?.click();
    app.send({ type: 'pass' });
    await settle();
    release();
    await vi.waitFor(() => { expect(app.sets.view()).toMatchObject({ phase: 'question', plan: { skills: [OTHER] } }); });
    await settle();
    // Nothing of the old question is written, and nothing to the new one, which has no answer yet.
    expect(app.log('answer')).toEqual([]);
    expect(asked(app.sets.view()).pick.item).not.toBe(old.pick.item);
    expect(app.sets.view()).toMatchObject({ phase: 'question', text: '' });
  });
});

describe('what was entered stays until it is saved', () => {
  it('goes on with a set of a skill\'s page at Start while it holds an entry, and gives way once that has its answer', async () => {
    const app = await drilling();
    const first = asked(app.sets.view());
    await app.sets.type('a');
    // As the widget, a shortcut and a return after a long time away send it, over whatever is open.
    app.send({ type: 'start' });
    await settle();
    expect(app.sets.view()).toMatchObject({ phase: 'question', plan: first.plan, pick: first.pick, text: 'a' });
    expect(app.parts.question!.skill.id).toBe(SKILL);
    expect(app.log('set_end')).toEqual([]);
    app.tap('.PhoneChoice__check');
    await vi.waitFor(() => { expect(app.log('answer')).toMatchObject([{ set: first.plan.set, item: first.pick.item, given: 'a' }]); });
    // With its answer saved, Start is Next up's again, and the set ends with the first answer there.
    app.send({ type: 'start' });
    await vi.waitFor(() => { expect(app.up.view()).toMatchObject({ phase: 'question', plan: { mode: 'quick' } }); });
    expect(app.log('set_end')).toEqual([]);
  });

  it('keeps the notice of an answer that was not saved, and its Try again, when Start is sent over it', async () => {
    const app = await drilling();
    const first = asked(app.sets.view());
    await vi.waitFor(() => { expect(app.parts.question?.canPass).toBe(true); });
    app.native.store.fail('append', 'no-space');
    app.send({ type: 'pass' });
    await vi.waitFor(() => { expect(app.parts.question?.unsaved).toBe(true); });
    app.send({ type: 'start' });
    await settle();
    expect(app.sets.view()).toMatchObject({ phase: 'checked', saved: 'failed', pick: first.pick });
    expect(app.parts.question).toMatchObject({ unsaved: true, skill: { id: SKILL } });
    expect(app.root.querySelector('.PhoneNotice')).toBeTruthy();
    app.native.store.fail('append', null);
    app.tap('.PhoneNotice button');
    await vi.waitFor(() => { expect(app.log('answer')).toMatchObject([{ set: first.plan.set, item: first.pick.item, given: null }]); });
    expect(app.parts.question?.unsaved).toBe(false);
  });

  it('goes on with the set that finds the level while it holds an entry, at Start and when something else is chosen', async () => {
    const app = await begun(true);
    const first = asked(app.sets.view());
    expect(first.plan.mode).toBe('placement');
    await app.sets.type('a');
    app.at('practice');
    await settle();
    app.send({ type: 'practise', program: 'cy', skills: [] });
    await settle();
    app.send({ type: 'start' });
    app.at('question');
    await settle();
    expect(app.sets.view()).toMatchObject({ phase: 'question', plan: first.plan, pick: first.pick, text: 'a' });
    expect(app.parts.question!.count).toMatchObject({ n: 1 });
    expect(app.log('set_end')).toEqual([]);
  });
});

describe('after the system has closed the app', () => {
  it('does not redraw a departing question after the phone has closed', async () => {
    const app = await begun();
    await vi.waitFor(() => expect(app.parts.document?.serial).toBe(2));
    vi.useFakeTimers({ toFake: ['setTimeout', 'clearTimeout'] });
    try {
      app.at('practice');
      app.close();
      await vi.advanceTimersByTimeAsync(1000);
      expect(app.root.childElementCount).toBe(0);
    } finally {
      vi.useRealTimers();
    }
  });

  it('puts a set of a skill\'s page back on the question page with what was entered, and the next choice goes to it', async () => {
    const before = await drilling();
    const first = asked(before.sets.view());
    await before.sets.type('a');
    const app = await phone(before.native, 'question', true);
    await vi.waitFor(() => { expect(app.sets.view()).toMatchObject({ phase: 'question', plan: first.plan, pick: first.pick, text: 'a' }); });
    await vi.waitFor(() => { expect(app.parts.question?.skill.id).toBe(SKILL); });
    await vi.waitFor(() => { expect(app.root.querySelector('[data-option="b"]')).toBeTruthy(); });
    app.tap('[data-option="b"]');
    await settle();
    expect(app.sets.view()).toMatchObject({ phase: 'question', plan: first.plan, text: 'b' });
    expect(app.log('set_end')).toEqual([]);
  });

  it('puts a set of so many minutes back at its question, and never says that there is nothing to ask', async () => {
    const before = await begun();
    await before.up.check({ kind: 'choice', given: 'a', ok: true });
    before.at('practice');
    await settle();
    before.send({ type: 'length', length: 5 });
    await vi.waitFor(() => { expect(before.parts.practice!.length).toBe(5); });
    before.send({ type: 'start' });
    before.at('question');
    await vi.waitFor(() => { expect(before.sets.view().phase).toBe('question'); });
    await before.sets.type('a');
    const first = asked(before.sets.view());
    const app = await phone(before.native, 'question', true);
    await vi.waitFor(() => { expect(app.sets.view()).toMatchObject({ phase: 'question', plan: first.plan, pick: first.pick, n: first.n, text: 'a' }); });
    await vi.waitFor(() => { expect(app.parts.question?.skill.id).toBe(first.pick.skill); });
    expect(app.root.querySelector('.PhoneDoc__note')).toBeNull();
    expect(app.signals.map(({ type }) => type)).not.toContain('leave');
  });

  it('draws no word under Practice, which may come a moment later than the document', async () => {
    const before = await begun();
    await before.up.check({ kind: 'choice', given: 'a', ok: true });
    before.at('practice');
    await settle();
    before.send({ type: 'length', length: 5 });
    await vi.waitFor(() => { expect(before.parts.practice!.length).toBe(5); });
    const app = await phone(before.native, 'practice', true);
    await vi.waitFor(() => { expect(app.parts.practice?.next).toBeTruthy(); });
    await settle();
    expect(app.sets.view().phase).toBe('idle');
    expect(app.root.textContent).toBe('');
  });

  it('leaves the question page when the set that was on it is over, so that it does not stand empty', async () => {
    const before = await begun();
    before.at('practice');
    await settle();
    before.send({ type: 'length', length: 5 });
    await vi.waitFor(() => { expect(before.parts.practice!.length).toBe(5); });
    before.send({ type: 'start' });
    before.at('question');
    await vi.waitFor(() => { expect(before.sets.view().phase).toBe('question'); });
    // Half a day later the set is no longer one to go on with.
    time.now += 13 * 3_600_000;
    const app = await phone(before.native, 'question', true);
    await vi.waitFor(() => { expect(app.signals).toContainEqual({ type: 'leave' }); });
    expect(app.log('set_end')).toMatchObject([{ reason: 'left' }]);
  });

  it('comes back to the question of Next up with what was entered, also where a set of a skill\'s page had given way to it', async () => {
    const before = await drilling();
    const drill = asked(before.sets.view());
    before.at('skill', SKILL);
    before.at('skills');
    before.at('practice');
    await settle();
    before.send({ type: 'start' });
    before.at('question');
    await vi.waitFor(() => { expect(before.parts.question?.skill.id).toBe(asked(before.up.view()).pick.skill); });
    const first = asked(before.up.view());
    expect(first.plan.mode).toBe('quick');
    const app = await phone(before.native, 'question', true);
    await vi.waitFor(() => { expect(app.up.view()).toMatchObject({ phase: 'question', plan: { mode: 'quick' }, pick: first.pick }); });
    await vi.waitFor(() => { expect(app.parts.question?.skill.id).toBe(first.pick.skill); });
    // The set of the skill's page is still open on the phone, and is not what the page shows.
    expect(app.parts.question).toMatchObject({ own: false });
    expect(app.root.querySelector('.PhoneDoc__stem')?.textContent).toBe(before.root.querySelector('.PhoneDoc__stem')?.textContent);
    expect(app.log('set_end')).toEqual([]);
    expect(app.log('set_start')).toMatchObject([{ set: drill.plan.set }]);
  });

  it('puts the set back under the sheet that was read over its question', async () => {
    const before = await drilling();
    const first = asked(before.sets.view());
    before.at('sheet', SKILL);
    await settle();
    const app = await phone(before.native, 'sheet', true, { skill: SKILL, over: true });
    app.at('question');
    await vi.waitFor(() => { expect(app.sets.view()).toMatchObject({ phase: 'question', plan: first.plan, pick: first.pick }); });
    await vi.waitFor(() => { expect(app.parts.question?.skill.id).toBe(SKILL); });
  });

  it('keeps the sheet that was read over the question of Next up with that question: its time counts, and it offers no quick checks', async () => {
    const before = await begun();
    const first = asked(before.up.view());
    before.tap('[data-option="a"]');
    await settle();
    time.now += 3_000;
    before.at('sheet', first.pick.skill);
    await settle();
    expect(before.root.querySelector('.PhoneDoc__end .PhoneButton')).toBeNull();
    await before.up.setHidden(true);
    before.root.remove();
    // The phone's stack says that the sheet lies over the question. No set of its own was on that page.
    const app = await phone(before.native, 'sheet', true, { skill: first.pick.skill, over: true });
    await vi.waitFor(() => { expect(app.root.querySelector('.PhoneDoc--sheet')?.childElementCount).toBeTruthy(); });
    await settle(30);
    expect(app.root.querySelector('.PhoneDoc__end .PhoneButton')).toBeNull();
    time.now += 20_000;
    app.at('question');
    await settle(30);
    expect(app.up.view()).toMatchObject({ phase: 'question', pick: first.pick, text: 'a' });
    time.now += 2_000;
    app.tap('button.PhoneChoice__check');
    await settle();
    expect(app.log('answer')).toMatchObject([{ item: first.pick.item, ms: 25_000 }]);
    // The same sheet from the page of its skill is read for itself.
    const apart = await phone(before.native, 'sheet', true, { skill: first.pick.skill, over: false });
    await vi.waitFor(() => { expect(apart.root.querySelector('.PhoneDoc__end .PhoneButton')).toBeTruthy(); });
  });
});

describe('the question of Next up that waits under a set of a skill\'s page', () => {
  it('is the same one after the system has closed the app under that set', async () => {
    const before = await drilling();
    const waits = asked(before.up.view()), drill = asked(before.sets.view());
    const app = await phone(before.native, 'question', true);
    await vi.waitFor(() => { expect(app.sets.view()).toMatchObject({ phase: 'question', plan: drill.plan, pick: drill.pick }); });
    await vi.waitFor(() => { expect(app.parts.question?.skill.id).toBe(SKILL); });
    expect(app.up.view()).toMatchObject({ phase: 'question', plan: waits.plan, pick: waits.pick });
  });
});

describe('started again on Practice, whether the system had closed the app or the learner', () => {
  const draft = (app: Phone) => JSON.parse(app.native.store.files.get('trainer/draft.json')!) as { item: string; given: string };
  it.each([true, false])('goes on at Start with the set of a skill\'s page that holds what was entered (restored: %s)', async restored => {
    const before = await drilling();
    const first = asked(before.sets.view());
    before.tap('[data-option="a"]');
    await settle();
    before.at('skill', SKILL);
    before.at('skills');
    before.at('practice');
    await settle();
    expect(before.parts.practice).toMatchObject({ open: true, next: { id: SKILL } });
    before.root.remove();
    time.now += 45_000;
    const app = await phone(before.native, 'practice', restored);
    // The card names the set with the entry, and Start opens it.
    await vi.waitFor(() => { expect(app.parts.practice).toMatchObject({ open: true, next: { id: SKILL } }); });
    app.send({ type: 'start' });
    app.at('question');
    await settle(25);
    expect(app.parts.question).toMatchObject({ own: true, skill: { id: SKILL } });
    expect(app.sets.view()).toMatchObject({ phase: 'question', plan: first.plan, pick: first.pick, text: 'a' });
    time.now += 2_000;
    app.tap('button.PhoneChoice__check');
    await settle();
    expect(app.log('answer')).toMatchObject([{ set: first.plan.set, item: first.pick.item, given: 'a' }]);
    expect(app.log('set_end')).toEqual([]);
    expect(draft(app).item).toBe(first.pick.item);
  });

  it('opens the question of Next up at Start over a set of a skill\'s page that holds nothing, and leaves that set open', async () => {
    const before = await drilling();
    const drill = asked(before.sets.view()), waits = asked(before.up.view());
    before.at('skill', SKILL);
    before.at('skills');
    before.at('practice');
    await settle();
    before.root.remove();
    const app = await phone(before.native, 'practice', true);
    await vi.waitFor(() => { expect(app.parts.practice).toMatchObject({ open: false, next: { id: waits.pick.skill } }); });
    app.send({ type: 'start' });
    app.at('question');
    await settle(25);
    expect(app.parts.question).toMatchObject({ own: false, skill: { id: waits.pick.skill } });
    expect(app.log('set_end')).toEqual([]);
    expect(app.log('set_start')).toMatchObject([{ set: drill.plan.set }]);
  });
});

describe('opened anew at the question, as the app is where Next up is on', () => {
  it('shows the question of Next up, and leaves the set of a skill\'s page open as Start does', async () => {
    const before = await drilling();
    const drill = asked(before.sets.view()), waits = asked(before.up.view());
    expect(waits.pick.item).not.toBe(drill.pick.item);
    const app = await phone(before.native, 'question');
    await vi.waitFor(() => { expect(app.up.view()).toMatchObject({ phase: 'question', plan: { mode: 'quick' }, pick: waits.pick }); });
    await vi.waitFor(() => { expect(app.parts.question).toMatchObject({ skill: { id: waits.pick.skill } }); });
    await settle();
    expect(app.log('set_end')).toEqual([]);
    // Its first answer is Next up's own, and ends the set that was left.
    await app.up.check({ kind: 'choice', given: 'a', ok: false });
    await vi.waitFor(() => { expect(app.log('answer')).toMatchObject([{ item: waits.pick.item }]); });
    expect(app.log('set_end')).toMatchObject([{ set: drill.plan.set }]);
  });

  it('shows the set of a skill\'s page while it holds what was entered', async () => {
    const before = await drilling();
    const first = asked(before.sets.view());
    await before.sets.type('a');
    const app = await phone(before.native, 'question');
    await vi.waitFor(() => { expect(app.sets.view()).toMatchObject({ phase: 'question', plan: first.plan, pick: first.pick, text: 'a' }); });
    await vi.waitFor(() => { expect(app.parts.question?.skill.id).toBe(SKILL); });
    await vi.waitFor(() => { expect(app.root.querySelector('[data-option="b"]')).toBeTruthy(); });
    app.tap('[data-option="b"]');
    await settle();
    expect(app.sets.view()).toMatchObject({ phase: 'question', plan: first.plan, text: 'b' });
    expect(app.log('set_end')).toEqual([]);
  });
});

describe('the time of a question is the time it was on screen', () => {
  const given = { kind: 'choice', given: 'a', ok: true } as const;
  const times = (app: Phone) => app.log('answer').map(({ skill, ms }) => [skill, ms]);

  it('counts nothing for the question of Next up while a set of a skill\'s page is on the page over it', async () => {
    const app = await begun();
    const waiting = asked(app.up.view());
    time.now += 3_000;
    app.at('practice');
    await settle();
    time.now += 5_000;
    await drillOn(app, SKILL);
    time.now += 90_000;
    await app.sets.check(given);
    time.now += 4_000;
    app.at('skill', SKILL);
    app.at('skills');
    app.at('practice');
    await settle();
    time.now += 10_000;
    app.send({ type: 'start' });
    app.at('question');
    await vi.waitFor(() => { expect(app.up.view()).toMatchObject({ phase: 'question', plan: { mode: 'quick' }, pick: waiting.pick }); });
    await settle();
    time.now += 2_000;
    await app.up.check(given);
    expect(times(app)).toEqual([[SKILL, 90_000], [waiting.pick.skill, 5_000]]);
  });

  /** Next up's question has been on screen for three seconds, and waits under Practice. */
  async function waitingUp() {
    const app = await begun();
    time.now += 3_000;
    app.at('practice');
    await settle();
    time.now += 5_000;
    return { app, waiting: asked(app.up.view()) };
  }
  /** Back to Practice, and on to the question of Next up, which is answered after two seconds more. */
  async function answerUp(app: Phone, waiting: ReturnType<typeof asked>) {
    app.at('practice');
    await settle();
    time.now += 10_000;
    app.send({ type: 'start' });
    app.at('question');
    await vi.waitFor(() => { expect(app.up.view()).toMatchObject({ phase: 'question', plan: { mode: 'quick' }, pick: waiting.pick }); });
    await settle();
    time.now += 2_000;
    await app.up.check(given);
    await settle();
  }

  it('counts nothing for it while the set that finds the level is on the page', async () => {
    const { app, waiting } = await waitingUp();
    app.at('settings');
    // In the other program, so that it does not ask the question that waits.
    app.send({ type: 'placement', program: index.skills.find(({ id }) => id === waiting.pick.skill)!.program === 'cy' ? 'sat-rw' : 'cy' });
    app.at('question');
    await vi.waitFor(() => { expect(app.sets.view()).toMatchObject({ phase: 'question', plan: { mode: 'placement' } }); });
    await settle();
    time.now += 40_000;
    await app.sets.check(given);
    time.now += 6_000;
    app.at('settings');
    // Something else is practised, which ends the search for the level.
    app.send({ type: 'practise', program: null, skills: [] });
    await settle();
    await answerUp(app, waiting);
    expect(times(app).map(([, ms]) => ms)).toEqual([40_000, 5_000]);
  });

  it('counts nothing for it while a focus session is read and answered', async () => {
    const { app, waiting } = await waitingUp();
    app.at('skills');
    app.at('skill', SKILL);
    await settle();
    app.send({ type: 'focus', skill: SKILL, minutes: 15 });
    app.at('question');
    await vi.waitFor(() => { expect(app.sets.view()).toMatchObject({ phase: 'reading', plan: { mode: 'focus' } }); });
    await settle();
    time.now += 120_000;
    await app.sets.next();
    await vi.waitFor(() => { expect(app.sets.view().phase).toBe('question'); });
    time.now += 30_000;
    await app.sets.check(given);
    expect(app.sets.time().ms).toBe(150_000);
    time.now += 7_000;
    app.at('skill', SKILL);
    app.at('skills');
    await answerUp(app, waiting);
    expect(times(app)).toEqual([[SKILL, 30_000], [waiting.pick.skill, 5_000]]);
  });

  it('counts nothing for it while a sheet is read from a skill\'s page and its quick checks are answered', async () => {
    const { app, waiting } = await waitingUp();
    app.at('skills');
    app.at('skill', SKILL);
    app.at('sheet', SKILL);
    await vi.waitFor(() => { expect(app.root.querySelector('.PhoneDoc__end .PhoneButton')).toBeTruthy(); });
    time.now += 20_000;
    app.tap('.PhoneDoc__end .PhoneButton');
    await vi.waitFor(() => { expect(app.signals).toContainEqual({ type: 'open', page: 'question' }); });
    app.at('question');
    await vi.waitFor(() => { expect(app.sets.view()).toMatchObject({ phase: 'question', plan: { mode: 'skill' } }); });
    await settle();
    time.now += 60_000;
    await app.sets.check(given);
    time.now += 4_000;
    await app.sets.end();
    await settle();
    await answerUp(app, waiting);
    expect(times(app).map(([, ms]) => ms)).toEqual([60_000, 5_000]);
  });

  it('counts the sheet that is read over a question for that question', async () => {
    const app = await begun();
    const waiting = asked(app.up.view());
    time.now += 3_000;
    app.at('sheet', waiting.pick.skill);
    await settle();
    time.now += 20_000;
    app.at('question');
    await settle();
    time.now += 2_000;
    await app.up.check(given);
    expect(times(app)).toEqual([[waiting.pick.skill, 25_000]]);
  });

  it('counts for a set that gives way on the question page only the time it was shown', async () => {
    const app = await drilling();
    const first = asked(app.sets.view());
    time.now += 30_000;
    await app.sets.check(given);
    time.now += 1_000;
    await app.sets.next();
    time.now += 9_000;
    // A shortcut or the widget sends Start over the page as it is: the set has nothing entered, and Next up takes the page.
    app.send({ type: 'start' });
    await vi.waitFor(() => { expect(app.up.view()).toMatchObject({ phase: 'question', plan: { mode: 'quick' } }); });
    await vi.waitFor(() => { expect(app.parts.question?.skill.id).toBe(asked(app.up.view()).pick.skill); });
    await settle();
    time.now += 50_000;
    await app.up.check(given);
    await settle();
    expect(app.log('set_end')).toMatchObject([{ set: first.plan.set, reason: 'left', ms: 40_000 }]);
    expect(times(app).map(([, ms]) => ms)).toEqual([30_000, 50_000]);
  });
});

describe('what Start goes on with', () => {
  const given = { kind: 'choice', given: 'a', ok: false } as const;

  /** Next up asks about one skill, and its first question has an answer. */
  async function nextUpOn() {
    const app = await begun();
    app.at('practice');
    app.at('skills');
    await settle();
    app.send({ type: 'practise', program: null, skills: [SKILL], now: true });
    app.at('question');
    await vi.waitFor(() => { expect(app.up.view()).toMatchObject({ phase: 'question', plan: { skills: [SKILL] } }); });
    await app.up.check(given);
    await vi.waitFor(() => { expect(app.up.view()).toMatchObject({ phase: 'checked', saved: 'saved' }); });
    return { app, first: asked(app.up.view()) };
  }

  it('begins a set of so many minutes when Next up is changed for them, and the page at its end counts that set alone', async () => {
    const { app, first } = await nextUpOn();
    app.at('practice');
    await settle();
    app.send({ type: 'length', length: 5 });
    await vi.waitFor(() => { expect(app.parts.practice).toMatchObject({ length: 5, open: false, next: { id: SKILL } }); });
    expect(app.log('set_end')).toMatchObject([{ set: first.plan.set, reason: 'left' }]);
    expect(app.parts.summary ?? null, 'what Next up asked has no page of its end').toBeNull();
    app.send({ type: 'start' });
    app.at('question');
    await vi.waitFor(() => { expect(app.sets.view()).toMatchObject({ phase: 'question', plan: { mode: 'quick', minutes: 5, skills: [SKILL] }, n: 1 }); });
    const set = asked(app.sets.view()).plan.set;
    expect(set).not.toBe(first.plan.set);
    // Two answers, the second after its five minutes.
    await app.sets.check(given);
    await app.sets.next();
    time.now += 6 * 60_000;
    await app.sets.check({ ...given, ok: true });
    await app.sets.next();
    await vi.waitFor(() => { expect(app.signals).toContainEqual({ type: 'ended' }); });
    expect(app.parts.summary).toMatchObject({ answers: 2, right: 1 });
  });

  it('goes on with what was entered for the question of Next up when it is changed for minutes, and begins the set of minutes after it', async () => {
    const { app, first } = await nextUpOn();
    await app.up.next();
    // Past what is given to read first.
    if (app.up.view().phase === 'reading') await app.up.next();
    await app.up.type('a');
    await vi.waitFor(() => { expect(app.up.view()).toMatchObject({ phase: 'question', text: 'a', n: 2 }); });
    const held = asked(app.up.view());
    app.at('practice');
    await settle();
    app.send({ type: 'length', length: 10 });
    await vi.waitFor(() => { expect(app.parts.practice).toMatchObject({ length: 10, open: true, next: { id: held.pick.skill } }); });
    app.send({ type: 'start' });
    app.at('question');
    await vi.waitFor(() => { expect(app.sets.view()).toMatchObject({ phase: 'question', plan: first.plan, pick: held.pick, text: 'a' }); });
    expect(app.log('set_end')).toEqual([]);
    await app.sets.check(given);
    app.at('practice');
    await vi.waitFor(() => { expect(app.parts.practice).toMatchObject({ open: false }); });
    app.send({ type: 'start' });
    app.at('question');
    await vi.waitFor(() => { expect(app.sets.view()).toMatchObject({ phase: 'question', plan: { mode: 'quick', minutes: 10 }, n: 1 }); });
    expect(app.log('set_end')).toMatchObject([{ set: first.plan.set, reason: 'left' }]);
  });

  it.each(['length', 'program'] as const)('begins what was chosen over an entry once that entry has its answer: a %s', async how => {
    const app = await drilling();
    const first = asked(app.sets.view());
    time.now += 1_000;
    app.tap('[data-option="a"]');
    await settle();
    app.at('skill', SKILL);
    app.at('skills');
    app.at('practice');
    await settle();
    time.now += 2_000;
    app.send({ type: 'length', length: 10 });
    await settle();
    time.now += 2_000;
    // The entry is not left: Start goes on with its set first, whatever was chosen.
    app.send(how === 'program' ? { type: 'start-in', program: 'sat-rw' } : { type: 'start' });
    app.at('question');
    await settle();
    expect(app.sets.view()).toMatchObject({ phase: 'question', plan: first.plan, text: 'a' });
    time.now += 5_000;
    app.tap('button.PhoneChoice__check');
    await settle();
    expect(app.log('answer')).toMatchObject([{ item: first.pick.item, set: first.plan.set }]);
    // The answer is later than the choice, and does not undo it.
    app.at('practice');
    await settle();
    time.now += 2_000;
    expect(app.parts.practice).toMatchObject({ length: 10, open: false });
    if (how === 'program') expect(app.parts.practice?.choice).toMatchObject({ program: { id: 'sat-rw' } });
    const named = app.parts.practice!.next!.id;
    app.send({ type: 'start' });
    app.at('question');
    await settle();
    expect(app.sets.view()).toMatchObject({ phase: 'question', plan: { mode: 'quick', minutes: 10, program: how === 'program' ? 'sat-rw' : null }, n: 1, pick: { skill: named } });
    expect(app.log('set_start').map(({ mode, minutes }) => [mode, minutes])).toEqual([['skill', 5], ['quick', 10]]);
    expect(app.log('set_end')).toMatchObject([{ set: first.plan.set, reason: 'left' }]);
  });

  it('begins with what was chosen since the open set was left, also after the app was started again', async () => {
    const before = await begun();
    before.at('practice');
    await settle();
    before.send({ type: 'length', length: 5 });
    await vi.waitFor(() => { expect(before.parts.practice!.length).toBe(5); });
    before.send({ type: 'start' });
    before.at('question');
    await vi.waitFor(() => { expect(before.sets.view().phase).toBe('question'); });
    await before.sets.check(given);
    const first = asked(before.sets.view());
    before.at('practice');
    await vi.waitFor(() => { expect(before.parts.practice!.open).toBe(true); });
    time.now += 60_000;
    before.at('skills');
    before.send({ type: 'practise', program: null, skills: [SKILL] });
    before.at('practice');
    await vi.waitFor(() => { expect(before.parts.practice).toMatchObject({ open: false, choice: { skills: 1 } }); });

    const app = await phone(before.native, 'practice');
    expect(app.parts.practice).toMatchObject({ open: false, choice: { skills: 1 }, next: { id: SKILL } });
    app.send({ type: 'start' });
    app.at('question');
    await vi.waitFor(() => { expect(app.sets.view()).toMatchObject({ phase: 'question', plan: { mode: 'quick', skills: [SKILL] } }); });
    expect(app.log('set_end')).toMatchObject([{ set: first.plan.set, reason: 'left' }]);
  });

  it('goes on with a set of a skill\'s page that was left, until something else is chosen after it', async () => {
    const before = await begun();
    before.at('practice');
    await settle();
    before.send({ type: 'length', length: 5 });
    await vi.waitFor(() => { expect(before.parts.practice!.length).toBe(5); });
    await drillOn(before, SKILL);
    await before.sets.check(given);
    const first = asked(before.sets.view());
    before.at('skill', SKILL);
    before.at('skills');
    before.at('practice');
    await vi.waitFor(() => { expect(before.parts.practice!.open).toBe(true); });

    const app = await phone(before.native, 'practice');
    expect(app.parts.practice!.open).toBe(true);
    time.now += 60_000;
    app.send({ type: 'practise', program: 'sat-rw', skills: [] });
    await vi.waitFor(() => { expect(app.parts.practice).toMatchObject({ open: false, choice: { program: { id: 'sat-rw' } } }); });
    app.send({ type: 'start' });
    app.at('question');
    await vi.waitFor(() => { expect(app.sets.view()).toMatchObject({ phase: 'question', plan: { mode: 'quick', program: 'sat-rw' } }); });
    expect(app.log('set_end')).toMatchObject([{ set: first.plan.set, reason: 'left' }]);
  });
});

describe('"Try again" after a set did not start', () => {
  it('goes to the question that it begins, from the page the phone went back to', async () => {
    const app = await begun();
    app.at('practice');
    await settle();
    app.send({ type: 'length', length: 5 });
    await vi.waitFor(() => { expect(app.parts.practice!.length).toBe(5); });
    app.native.store.fail('append', 'no-space');
    app.send({ type: 'start' });
    app.at('question');
    await vi.waitFor(() => { expect(app.signals).toContainEqual({ type: 'fault', kind: 'start' }); });
    expect(app.signals).toContainEqual({ type: 'leave' });
    app.at('practice');
    await settle();
    app.native.store.fail('append', null);
    app.send({ type: 'retry' });
    await vi.waitFor(() => { expect(app.sets.view().phase).toBe('question'); });
    await vi.waitFor(() => { expect(app.signals).toContainEqual({ type: 'open', page: 'question' }); });
  });

  it('goes to the question of a skill\'s set as well, and opens no page over the question page', async () => {
    const app = await begun();
    app.at('practice');
    app.at('skills');
    app.at('skill', SKILL);
    await settle();
    app.native.store.fail('append', 'no-space');
    app.send({ type: 'drill', skill: SKILL });
    app.at('question');
    await vi.waitFor(() => { expect(app.signals).toContainEqual({ type: 'fault', kind: 'start' }); });
    app.native.store.fail('append', null);
    // The phone has not left the question page yet when the tap comes.
    app.send({ type: 'retry' });
    await vi.waitFor(() => { expect(app.sets.view()).toMatchObject({ phase: 'question', plan: { mode: 'skill' } }); });
    await settle();
    expect(app.signals.map(({ type }) => type)).not.toContain('open');
    app.at('skill', SKILL);
    app.native.store.fail('append', 'no-space');
    app.send({ type: 'focus', skill: SKILL, minutes: 15 });
    app.at('question');
    await vi.waitFor(() => { expect(app.signals.filter(({ type }) => type === 'fault')).toHaveLength(2); });
    app.at('skill', SKILL);
    app.native.store.fail('append', null);
    app.send({ type: 'retry' });
    await vi.waitFor(() => { expect(app.signals).toContainEqual({ type: 'open', page: 'question' }); });
    expect(app.sets.view()).toMatchObject({ plan: { mode: 'focus' } });
  });
});

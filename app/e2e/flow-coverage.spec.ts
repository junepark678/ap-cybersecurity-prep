import type { Locator, Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { checkRequirement, pressCode } from './harness.ts';
import {
  BREAK_MS, EPOCH, I_MS, II_MS, MINUTE, PARTS, TOTAL, chord, clockText, deadlineOf, endEarly, onlyAttemptId,
  openHome, plain, reviewByMenu, saved, setUp, startSectionI, typeAtEnd, type Ui,
} from './support/flow.ts';
import { reportPlatform } from './support/keys.ts';
import { requirementsDir } from './support/paths.ts';
import { readRequirement } from './support/requirements.ts';
import { attemptRow, resumeFromHome } from './support/sitting.ts';
import { text } from '../src/text/catalogue.ts';

// Each sitting starts at Home. Only Date is fixed, so the app's own ticker observes the new time
// and drives expiry without a reload, a synthetic lifecycle event or a command sent to the engine.
test.use({ viewport: { width: 1366, height: 768 }, deviceScaleFactor: 1 });

async function begin(page: Page, appUrl: string, practice = true) {
  await page.clock.setFixedTime(EPOCH);
  const u = await openHome(page, appUrl);
  await setUp(page, { name: 'Lee', practice });
  await startSectionI(page);
  return u;
}

async function skipToParts(page: Page, u: Ui) {
  await reviewByMenu(page);
  await endEarly(page, 'I');
  await u.skip.click();
  await expect(u.workspace).toBeVisible();
  await expect(u.pill).toHaveText('Part A of E');
}

test('a name and practice options suffice to start without administrative check-in', async ({ page, appUrl }) => {
  const u = await openHome(page, appUrl);
  await checkRequirement('UI-FLOW-10', async () => {
    // R11 and DEC-18 replace every check-in step. A local alias is the only text entry.
    await u.card('fx-full').getByRole('button', { name: /^Choose\b/ }).click();
    await expect(u.setupName).toBeFocused();
    await expect(page.getByRole('textbox')).toHaveCount(1);
    await expect(page.locator('input[type="password"]')).toHaveCount(0);
    await u.setupName.fill('Lee');
    await u.begin.click();
    await expect(u.intro).toBeVisible();
    await expect(page.getByRole('textbox')).toHaveCount(0);
    await u.start.click();
    await expect(u.pane).toHaveAttribute('data-question', '1');
    await expect(u.name).toHaveText('Lee');
  });
});

test('strict sitting from local entry through both sections and a full scheduled break', async ({ page, appUrl }) => {
  await checkRequirement('UI-FLOW-01', async () => {
    // The common screen order, with R11 entry, DEC-20 intro and DEC-30 local completion.
    const u = await begin(page, appUrl, false);
    await expect(u.title).toHaveText('Section I');
    await reviewByMenu(page);
    await expect(u.reviewCells).toHaveCount(TOTAL);
    await page.clock.setFixedTime(EPOCH + I_MS);
    await expect(u.breakDigits).toHaveText('10:00');
    await page.clock.setFixedTime(EPOCH + I_MS + BREAK_MS);
    await u.resumeTesting.click();
    await expect(u.title).toHaveText('Section II');
    await expect(u.workspace).toBeVisible();
    await page.clock.setFixedTime(EPOCH + I_MS + BREAK_MS + II_MS);
    await expect(u.completion).toBeVisible();
    await expect(u.frame).toHaveCount(0);
  });
});

for (const format of ['exam', 'fixture'] as const) {
  test(`independent timed sections use the ${format} durations from the question package`, async ({ page, appUrl }) => {
    // fx-full deliberately uses 90/60. In the exam case vary just the two input fields in this
    // response (as in eliminator.spec.ts). No changes to the built app, disk or saved timers.
    if (format === 'exam') {
      await page.route(new URL('exams/fx-full.questions.js', appUrl).href, async route => {
        const response = await route.fetch();
        await route.fulfill({ response, body: `${await response.text()}
          self.APCY_DATA['fx-full/questions'].payload.section1.minutes = 80;
          self.APCY_DATA['fx-full/questions'].payload.section2.minutes = 50;` });
      });
    }
    const u = await begin(page, appUrl, false);
    const id = await onlyAttemptId(page);
    await checkRequirement('UI-FLOW-02', async () => {
      // The YAML value is Section I in seconds. Its note fixes II at 3000 s, also exact.
      const first = format === 'exam' ? Number(readRequirement(requirementsDir(), 'UI-FLOW-02').value) * 1000 : I_MS;
      const second = format === 'exam' ? 3000 * 1000 : II_MS;
      await expect(u.timer).toHaveText(clockText(first / 1000));
      expect(await deadlineOf(page, id, 'I')).toBe(EPOCH + first);
      await page.clock.setFixedTime(EPOCH + first - 1);
      await expect(u.timer).toHaveText('0:01');
      await page.clock.setFixedTime(EPOCH + first);
      await expect(u.breakScreen).toBeVisible();
      const startII = EPOCH + first + 2 * MINUTE;
      await page.clock.setFixedTime(startII);
      await u.skip.click();
      await expect(u.timer).toHaveText(clockText(second / 1000));
      expect(await deadlineOf(page, id, 'II')).toBe(startII + second);
      await page.clock.setFixedTime(startII + second - 1);
      await expect(u.timer).toHaveText('0:01');
      await page.clock.setFixedTime(startII + second);
      await expect(u.completion).toBeVisible();
    });
  });
}

test('an interrupted break waits at zero and a single self-service Resume starts the full second clock', async ({ page, appUrl }) => {
  const u = await begin(page, appUrl);
  const id = await onlyAttemptId(page);
  await reviewByMenu(page);
  await endEarly(page, 'I');
  await expect(u.breakDigits).toHaveText('10:00');
  await page.clock.setFixedTime(EPOCH + BREAK_MS);
  await expect(u.breakDigits).toHaveText('0:00');
  const restored = EPOCH + BREAK_MS + 7 * MINUTE;
  const activated = restored + MINUTE;
  await page.clock.setFixedTime(restored);
  await page.reload();
  await resumeFromHome(page, id);
  await checkRequirement('UI-FLOW-33', async () => {
    await expect(u.breakDigits).toHaveText('0:00');
    await page.clock.setFixedTime(activated);
    await expect(u.resumeTesting).toBeVisible();
    expect((await saved(page, id)).attempt!.sections.II.status).toBe('notStarted');
  });
  await checkRequirement('UI-BRK-06', async () => {
    await expect(u.resumeTesting).toBeEnabled();
    await u.resumeTesting.click();
    await expect(u.workspace).toBeVisible();
    await expect(u.dialog).toHaveCount(0);
    await typeAtEnd(page, 'A', 'Ready');
    await expect(u.box('A')).toHaveText('Ready');
  });
  await checkRequirement('UI-FLOW-33', async () => {
    // DEC-26: the clock starts at activation, not the break deadline.
    expect(await deadlineOf(page, id, 'II')).toBe(activated + II_MS);
    await expect(u.timer).toHaveText(clockText(II_MS / 1000));
    await page.clock.setFixedTime(activated + 17_000);
    await expect(u.timer).toHaveText(clockText(II_MS / 1000 - 17));
  });
});

test('live question navigation, last Next, review Back, numbered jumps and expiry on review', async ({ page, appUrl }) => {
  const u = await begin(page, appUrl);
  await checkRequirement('UI-FLOW-13', async () => {
    await expect(u.timer).toHaveText(clockText(I_MS / 1000));
    await u.next.click();
    await expect(u.pane).toHaveAttribute('data-question', '2');
    await u.back.click();
    await expect(u.pane).toHaveAttribute('data-question', '1');
    await page.clock.setFixedTime(EPOCH + 11_000);
    await u.pill.click();
    await u.cell(TOTAL - 1).click();
    await expect(u.pane).toHaveAttribute('data-question', String(TOTAL));
    await expect(u.timer).toHaveText(clockText(I_MS / 1000 - 11));
    await u.next.click();
    await expect(u.reviewCells).toHaveCount(TOTAL);
  });
  await checkRequirement('UI-FLOW-14', async () => {
    await u.back.click();
    await expect(u.pane).toHaveAttribute('data-question', String(TOTAL));
    await u.next.click();
    await u.reviewCells.getByText('7', { exact: true }).click();
    await expect(u.pane).toHaveAttribute('data-question', '7');
    await reviewByMenu(page);
    await page.clock.setFixedTime(EPOCH + I_MS - 1);
    await expect(u.timer).toHaveText('0:01');
    await expect(u.review).toBeVisible();
    await page.clock.setFixedTime(EPOCH + I_MS);
    await expect(u.breakScreen).toBeVisible();
    await expect(u.review).toHaveCount(0);
  });
});

test('Back works inside each section and cannot reopen a locked one', async ({ page, appUrl }) => {
  const u = await begin(page, appUrl);
  const id = await onlyAttemptId(page);
  await checkRequirement('UI-FLOW-03', async () => {
    await u.choice('A').click();
    await u.next.click();
    await expect(u.pane).toHaveAttribute('data-question', '2');
    await chord(page, 'back');
    await expect(u.pane).toHaveAttribute('data-question', '1');
    await u.choice('B').click();
    await reviewByMenu(page);
    await endEarly(page, 'I');
    await chord(page, 'back');
    await expect(u.breakScreen).toBeVisible();
    await u.skip.click();
    await u.next.click();
    await expect(u.box('B')).toBeFocused();
    await chord(page, 'back');
    await expect(u.box('A')).toBeFocused();
    await expect(u.back).toHaveCount(0);
    await chord(page, 'back');
    await expect(u.pill).toHaveText('Part A of E');
    await expect(u.pane).toHaveCount(0);
    await u.pill.click();
    await expect(u.navigator.getByRole('grid').getByRole('button')).toHaveText([...PARTS]);
    await u.goToReview.click();
    await endEarly(page, 'II');
    await chord(page, 'back');
    await expect(u.completion).toBeVisible();
    const attempt = (await saved(page, id)).attempt!;
    expect(attempt.questions[1].selected).toBe('B');
    expect([attempt.sections.I.status, attempt.sections.II.status]).toEqual(['ended', 'ended']);
    await u.returnHome.click();
    const row = attemptRow(page, id);
    await expect(row.getByRole('button', { name: /^Results,/ })).toBeVisible();
    await expect(row.getByRole('button', { name: /^Resume,/ })).toHaveCount(0);
  });
});

test('strict review in either section omits Next and waits for the deadline even when the shortcut is pressed', async ({ page, appUrl }) => {
  const u = await begin(page, appUrl, false);
  const id = await onlyAttemptId(page);
  for (const section of ['I', 'II'] as const) {
    await reviewByMenu(page);
    await checkRequirement('UI-FLOW-32', async () => {
      // DEC-25 chooses absence, not a disabled button.
      await expect(u.title).toHaveText(`Section ${section}`);
      await expect(u.back).toBeEnabled();
      await expect(u.next).toHaveCount(0);
      await expect(u.frame.getByRole('button', { name: 'End Section' })).toHaveCount(0);
    });
    await checkRequirement('UI-FLOW-04', async () => {
      const end = await deadlineOf(page, id, section);
      await page.clock.setFixedTime(end - 1);
      await expect(u.timer).toHaveText('0:01');
      await expect(u.next).toHaveCount(0);
      await chord(page, 'next');
      await expect(u.dialog).toHaveCount(0);
      await expect(u.review).toBeVisible();
      expect((await saved(page, id)).attempt!.sections[section].status).toBe('running');
      await page.clock.setFixedTime(end);
      await expect(section === 'I' ? u.breakScreen : u.completion).toBeVisible();
      expect((await saved(page, id)).attempt!.sections[section].endedBy).toBe('timeUp');
    });
    if (section === 'I') await u.skip.click();
  }
});

for (const practice of [false, true]) {
  test(`time and a half with practice ${practice ? 'on' : 'off'} keeps the same early-end rule across the standard deadline`, async ({ page, appUrl }) => {
    // B3.1 supersedes the accommodations rule in FLOW-04. Only the student's switch matters.
    await page.clock.setFixedTime(EPOCH);
    const u = await openHome(page, appUrl);
    await u.card('fx-full').getByRole('button', { name: /^Choose\b/ }).click();
    await u.setupName.fill('Lee');
    await page.getByRole('radio', { name: 'Time and a half' }).check();
    await u.practice.setChecked(practice);
    await u.begin.click();
    await startSectionI(page);
    await reviewByMenu(page);
    await checkRequirement('UI-FLOW-04', async () => {
      for (const elapsed of [0, I_MS + 1000]) {
        await page.clock.setFixedTime(EPOCH + elapsed);
        const extended = Math.ceil(I_MS / MINUTE * 1.5) * MINUTE;
        await expect(u.timer).toHaveText(clockText((extended - elapsed) / 1000));
        if (practice) {
          await u.next.click();
          await expect(u.earlyEnd('Section I')).toBeVisible();
          await expect(u.endSection).toHaveAttribute('aria-disabled', 'true');
          await page.getByRole('button', { name: 'Return to section' }).click();
        } else {
          await expect(u.next).toHaveCount(0);
          await chord(page, 'next');
        }
        await expect(u.dialog).toHaveCount(0);
        await expect(u.review).toBeVisible();
      }
    });
  });
}

test('the navigator and review give static guidance specific to questions and parts', async ({ page, appUrl }) => {
  const u = await begin(page, appUrl);
  async function legend(screen: Locator, captions: string[]) {
    const list = screen.getByRole('list');
    await expect(list).toBeVisible();
    await expect(list.getByRole('listitem')).toHaveText(captions, { useInnerText: true });
    await expect(list.locator('button, a, [role="button"], [tabindex]')).toHaveCount(0);
  }
  await checkRequirement('UI-END-05', async () => {
    // DEC-44, DEC-45 and DEC-61 supply the wording and the different legends.
    await u.mark.click();
    await u.pill.click();
    await legend(u.navigator, ['Open now', 'No answer', 'Marked']);
    await u.goToReview.click();
    await legend(u.review, ['No answer', 'Marked']);
    const guidance = u.review.locator('p.ReviewPage__guidance');
    await expect(guidance).toBeVisible();
    await expect(guidance).toHaveText('Use your remaining time to check the questions you marked or left blank. Choose a number to return to that question.');
    await expect(guidance.locator('button, a, [tabindex]')).toHaveCount(0);
    await endEarly(page, 'I');
    await u.skip.click();
    await u.pill.click();
    await legend(u.navigator, ['Open now', 'No answer']);
    await u.goToReview.click();
    await legend(u.review, ['No answer']);
    await expect(guidance).toBeVisible();
    await expect(guidance).toHaveText('Check for any parts you left blank. Choose a letter to return to that part.');
    await expect(guidance.locator('button, a, [tabindex]')).toHaveCount(0);
  });
});

test('part E leads to a live lettered review and only a separate confirmed action can finish early', async ({ page, appUrl }) => {
  const u = await begin(page, appUrl);
  const id = await onlyAttemptId(page);
  await skipToParts(page, u);
  await typeAtEnd(page, 'A', '   ');
  await typeAtEnd(page, 'E', 'Last response');
  await checkRequirement('UI-FLOW-18', async () => {
    await expect(u.pill).toHaveText('Part E of E');
    await u.next.click();
    await expect(u.review).toBeVisible();
    await expect(u.dialog).toHaveCount(0);
    await page.clock.setFixedTime(EPOCH + MINUTE);
    await expect(u.timer).toHaveText(clockText(II_MS / 1000 - 60));
    expect((await saved(page, id)).attempt!.sections.II.status).toBe('running');
  });
  await checkRequirement('UI-FLOW-31', async () => {
    await expect(u.review.getByRole('heading', { name: 'Section II Parts' })).toBeVisible();
    await expect(u.reviewCells).toHaveText([...PARTS]);
    await expect(u.review.getByRole('button', { name: /, no answer$/ })).toHaveText(['A', 'B', 'C', 'D']);
    await expect(u.review.getByRole('button', { name: 'Part E, answered' })).toHaveText('E');
    for (const part of PARTS) {
      await u.review.getByRole('button', { name: new RegExp(`^Part ${part},`) }).click();
      await expect(u.box(part)).toBeFocused();
      await reviewByMenu(page);
    }
    await u.back.click();
    await expect(u.box('E')).toBeFocused();
    await expect(u.box('E')).toHaveText('Last response');
    await u.next.click();
  });
  await checkRequirement('UI-FLOW-18', async () => {
    await u.next.click();
    await expect(u.earlyEnd('Section II')).toBeVisible();
    await expect(u.endSection).toHaveAttribute('aria-disabled', 'true');
    await page.getByRole('button', { name: 'Return to section' }).click();
    await expect(u.review).toBeVisible();
    await endEarly(page, 'II');
    await expect(u.completion).toBeVisible();
    expect((await saved(page, id)).attempt!.sections.II.endedBy).toBe('student');
  });
});

for (const offline of [false, true]) {
  test(`Section II expires on ${offline ? 'review while offline' : 'part A while reporting online'} and finishes locally without submission`, async ({ page, appUrl, context }) => {
    // The isolated runner has no network interface beyond loopback. Simulate only the online
    // signal for this case. The request guard and offline container stay in force for both.
    if (!offline) await page.addInitScript(() => Object.defineProperty(navigator, 'onLine', { get: () => true }));
    const u = await begin(page, appUrl);
    const id = await onlyAttemptId(page);
    await skipToParts(page, u);
    await typeAtEnd(page, 'A', 'Keep this answer.');
    if (offline) await reviewByMenu(page);
    if (offline) await context.setOffline(true);
    expect(await page.evaluate(() => navigator.onLine)).toBe(!offline);
    const requests: string[] = [];
    page.on('request', request => requests.push(request.url()));
    await checkRequirement('UI-FLOW-18', async () => {
      await page.clock.setFixedTime(EPOCH + II_MS - 1);
      await expect(u.timer).toHaveText('0:01');
      await expect(offline ? u.review : u.workspace).toBeVisible();
      await page.clock.setFixedTime(EPOCH + II_MS);
      await expect(u.completion).toBeVisible();
      await expect(u.frame).toHaveCount(0);
    });
    await checkRequirement('UI-FLOW-08', async () => {
      // DEC-30 replaces submission and pending submission with a local finish in both cases.
      await expect(u.completionStatus).toHaveText('Your answers are saved on this device.');
      const finished = await saved(page, id);
      expect(finished.phase).toEqual({ kind: 'finished' });
      expect(finished.attempt!.sections.II).toMatchObject({ status: 'ended', endedBy: 'timeUp' });
      expect(plain(finished.attempt!.responses.A)).toBe('Keep this answer.');
      await u.returnHome.click();
      await expect(attemptRow(page, id).getByRole('button', { name: /^Results,/ })).toBeVisible();
      await expect(page.getByRole('button', { name: /submit/i })).toHaveCount(0);
      expect(requests).toEqual([]);
    });
  });
}

async function requestBreak(page: Page, u: Ui) {
  await u.more.click();
  await u.row('Unscheduled Break').click();
  const confirm = page.getByRole('dialog', { name: text.ubkTitle });
  await expect(confirm).toBeVisible();
  return confirm;
}

async function takeBreak(page: Page, u: Ui, section: 'I' | 'II') {
  const confirm = await requestBreak(page, u);
  await confirm.getByRole('checkbox', { name: text.ubkAcknowledge }).check();
  await confirm.getByRole('button', { name: 'Take Unscheduled Break' }).click();
  const screen = page.getByRole('region', { name: 'Unscheduled break' });
  await expect(screen).toBeVisible();
  await expect(screen.getByText(`Time left in Section ${section}`, { exact: true })).toBeVisible();
  await expect(page.locator('.SittingFrame')).toHaveJSProperty('inert', true);
  return screen;
}

async function stepAway(page: Page, u: Ui, section: 'I' | 'II', elapsed: number) {
  const left = ((section === 'I' ? I_MS : II_MS) - elapsed) / 1000;
  const screen = await takeBreak(page, u, section);
  await expect(screen.getByRole('timer')).toHaveText(clockText(left));
  // Next ordinarily changes question/part or opens early end on a practice review.
  await chord(page, 'next');
  await expect(u.dialog).toHaveCount(0);
  await page.clock.setFixedTime(EPOCH + elapsed + MINUTE);
  await expect(screen.getByRole('timer')).toHaveText(clockText(left - 60));
  await screen.getByRole('button', { name: 'Resume Testing', exact: true }).click();
  await expect(screen).toHaveCount(0);
  await expect(page.locator('.SittingFrame')).toHaveJSProperty('inert', false);
  await expect(u.timer).toHaveText(clockText(left - 60));
}

test('More suspends interaction on the question and its review while Section I keeps counting down', async ({ page, appUrl }) => {
  const u = await begin(page, appUrl);
  await u.next.click();
  await u.choice('D').click();
  await checkRequirement('UI-FLOW-20', async () => {
    await stepAway(page, u, 'I', 0);
    await expect(u.pane).toHaveAttribute('data-question', '2');
    await expect(u.choice('D')).toBeChecked();
    await reviewByMenu(page);
    await stepAway(page, u, 'I', MINUTE);
    await expect(u.review).toBeVisible();
    await expect(u.review.getByRole('button', { name: 'Question 2, answered' })).toBeVisible();
  });
});

test('Section II offers the same break from the workspace and the parts review', async ({ page, appUrl }) => {
  const u = await begin(page, appUrl);
  await skipToParts(page, u);
  const source = page.getByRole('tab', { name: /^Source 2:/ });
  await source.click();
  await typeAtEnd(page, 'C', 'Before the break');
  const scroll = () => u.workspace.locator('.SplitPanes__scroll--right').evaluate(pane => pane.scrollTop);
  await checkRequirement('UI-UBK-11', async () => {
    const before = await scroll();
    expect(before).toBeGreaterThan(0);
    const confirm = await requestBreak(page, u);
    await confirm.getByRole('button', { name: 'Cancel' }).click();
    await expect(u.more).toBeFocused();
    await expect(u.pill).toHaveText('Part C of E');
    await expect(source).toHaveAttribute('aria-selected', 'true');
    expect(await scroll()).toBe(before);
    await stepAway(page, u, 'II', 0);
    await expect(u.pill).toHaveText('Part C of E');
    await expect(source).toHaveAttribute('aria-selected', 'true');
    await expect(u.box('C')).toHaveText('Before the break');
    expect(await scroll()).toBe(before);
    await reviewByMenu(page);
    await stepAway(page, u, 'II', MINUTE);
    await expect(u.review.getByRole('heading', { name: 'Section II Parts' })).toBeVisible();
    await expect(u.review.getByRole('button', { name: 'Part C, answered' })).toBeVisible();
  });
});

for (const section of ['I', 'II'] as const) {
  test(`Section ${section} expires during an unscheduled break without a Resume press`, async ({ page, appUrl }) => {
    const u = await begin(page, appUrl);
    const id = await onlyAttemptId(page);
    if (section === 'I') await u.choice('B').click();
    else {
      await skipToParts(page, u);
      await typeAtEnd(page, 'A', 'Before expiry');
      await reviewByMenu(page);
    }
    const screen = await takeBreak(page, u, section);
    const deadline = await deadlineOf(page, id, section);
    await checkRequirement('UI-FLOW-21', async () => {
      await page.clock.setFixedTime(deadline - 1);
      await expect(screen.getByRole('timer')).toHaveText('0:01');
      await page.clock.setFixedTime(deadline);
      await expect(screen).toHaveCount(0);
      await expect(u.frame).toHaveCount(0);
      const record = await saved(page, id);
      expect(record.attempt!.sections[section]).toMatchObject({ status: 'ended', endedBy: 'timeUp' });
      if (section === 'I') {
        await expect(u.breakDigits).toHaveText('10:00');
        expect(record.phase).toEqual({ kind: 'break', ended: false });
        expect(record.attempt!.questions[1].selected).toBe('B');
      } else {
        await expect(u.completion).toBeVisible();
        expect(record.phase).toEqual({ kind: 'finished' });
        expect(plain(record.attempt!.responses.A)).toBe('Before expiry');
      }
    });
  });
}

test('standard timing offers Hide and Show but no way to pause either section', async ({ page, appUrl }) => {
  const u = await begin(page, appUrl, false);
  for (const section of ['I', 'II'] as const) {
    const start = section === 'I' ? EPOCH : EPOCH + I_MS;
    const duration = section === 'I' ? I_MS : II_MS;
    await checkRequirement('UI-FLOW-09', async () => {
      await expect(u.title).toHaveText(`Section ${section}`);
      await expect(u.timer).toHaveText(clockText(duration / 1000));
      await expect(u.frame.getByRole('button', { name: /pause/i })).toHaveCount(0);
      const controls = u.frame.locator('.Timer').getByRole('button');
      await expect(controls).toHaveText(['Hide']);
      await controls.click();
      await expect(controls).toHaveText(['Show']);
      await page.clock.setFixedTime(start + MINUTE);
      await controls.click();
      await expect(u.timer).toHaveText(clockText(duration / 1000 - 60));
      await u.more.click();
      await expect(u.row('Unscheduled Break')).toBeVisible();
      await expect(u.menu.getByRole('menuitem', { name: /pause/i })).toHaveCount(0);
      await page.keyboard.press('Escape');
    });
    if (section === 'I') {
      await page.clock.setFixedTime(EPOCH + I_MS);
      await u.skip.click();
    }
  }
});

for (const platform of ['Win32', 'MacIntel'] as const) for (const section of ['I', 'II'] as const) {
  test(`${platform} leaves the pause chord unhandled while the Section ${section} timer shortcut works`, async ({ page, appUrl }) => {
    await reportPlatform(page, platform);
    const u = await begin(page, appUrl, false);
    const id = await onlyAttemptId(page);
    const modifier = platform === 'Win32' ? 'Control' : 'Meta';
    if (section === 'II') {
      await page.clock.setFixedTime(EPOCH + I_MS);
      await u.skip.click();
      await u.box('A').click();
      await expect(u.box('A')).toBeFocused();
    } else await u.frame.locator('.ExamFrame__content').focus();
    const start = section === 'I' ? EPOCH : EPOCH + I_MS;
    const duration = section === 'I' ? I_MS : II_MS;
    // Keep the actual events so defaultPrevented is sampled after all listeners have run.
    const events = await page.evaluateHandle(() => {
      const seen: KeyboardEvent[] = [];
      window.addEventListener('keydown', event => {
        if (event.code === 'KeyP' || event.code === 'KeyT') seen.push(event);
      }, true);
      return seen;
    });
    await checkRequirement('UI-KEY-20', async () => {
      await pressCode(page, 'KeyP', [modifier, 'Alt']);
      await page.clock.setFixedTime(start + 13_000);
      await expect(u.timer).toHaveText(clockText(duration / 1000 - 13));
      expect(await deadlineOf(page, id, section)).toBe(start + duration);
      if (section === 'I') await expect(u.mark).toHaveAttribute('aria-pressed', 'false');
      await pressCode(page, 'KeyT', [modifier, 'Alt']);
      await expect(u.frame.locator('.Timer__hidden')).toBeVisible();
      expect(await events.evaluate(seen => seen.map(e => [e.code, e.ctrlKey, e.metaKey, e.altKey, e.defaultPrevented]))).toEqual([
        ['KeyP', platform === 'Win32', platform === 'MacIntel', true, false],
        ['KeyT', platform === 'Win32', platform === 'MacIntel', true, true],
      ]);
      await u.more.click();
      await u.row('Shortcuts').click();
      const table = u.dialog.getByRole('table');
      await expect(table.getByText(text.shortcutTimer)).toBeVisible();
      await expect(table).not.toContainText(/pause|(?:Ctrl\+Alt|Cmd\+Opt)\+P/i);
    });
  });
}

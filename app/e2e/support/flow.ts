import type { Locator, Page } from '@playwright/test';
import { expect } from '../fixtures.ts';
import { pressCode } from '../harness.ts';
import { modifiersOf, reportPlatform } from './keys.ts';
import { EPOCH, answersPackage, attemptRow, questionPackage, recordKey } from './sitting.ts';
import type { OptionId, ResponseDoc, Snapshot } from '../../src/engine/index.ts';
import { KEY_ACTIONS, type KeyActionId } from '../../src/shell/hooks/keymap.generated.ts';
import { TIME_UP_MS } from '../../src/screens/frame/timer-model.ts';
import { t, text } from '../../src/text/catalogue.ts';

/**
 * Drivers for the whole-sitting scenarios of #97: every step goes through the built app's own controls (mouse and
 * keyboard), from Home and Setup to Results. Nothing is seeded and nothing enters the bundle; tests read storage only
 * to check what the app itself saved. Time is Playwright's installed clock: it runs while the student works, and each
 * timed step pauses it at an exact instant first.
 */
export const FULL = questionPackage('fx-full');
export const FULL_ANSWERS = answersPackage('fx-full') as {
  keys: { number: number; key: OptionId }[];
  scoring: { parts: { part: string; sub: string | null; earn_rules: { id: string }[] }[] };
};
export const TOTAL = FULL.section1.questions.length;
export const MINUTE = 60_000;
export const I_MS = FULL.section1.minutes * MINUTE;
export const II_MS = FULL.section2.minutes * MINUTE;
export const BREAK_MS = FULL.break_minutes * MINUTE;
export const LETTERS = ['A', 'B', 'C', 'D'] as const satisfies readonly OptionId[];
export const PARTS = ['A', 'B', 'C', 'D', 'E'] as const;
export const KEY = new Map(FULL_ANSWERS.keys.map(entry => [entry.number, entry.key]));

/** `m:ss` as the section timer and the break show it. */
export const clockText = (seconds: number) => `${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, '0')}`;

/** The page reports a Windows machine before any app script runs, so every chord is the standard column (DEC-64). */
export async function useStandardKeys(page: Page): Promise<void> {
  await reportPlatform(page, 'Win32');
}

/** Presses the primary standard chord (or the `which`th) of a keymap action. */
export async function chord(page: Page, id: KeyActionId, which = 0): Promise<void> {
  const action = KEY_ACTIONS.find(entry => entry.id === id);
  if (!action) throw new Error(`No key action ${id}`);
  const binding = action.standard[which];
  await pressCode(page, binding.code, modifiersOf(binding));
}

export type Shot = (name: string, target?: Locator | 'viewport') => Promise<string>;
const PLAYWRIGHT_STYLE = /^console: Refused to apply a stylesheet because its hash, its nonce, or 'unsafe-inline' does not appear in the style-src directive of the Content Security Policy\.$/;

/**
 * Records every console error and uncaught page error, so a scenario can end by asserting there were none, and every
 * main-frame navigation, so it can assert the page never left its entry document (no blob or other document replaced it).
 */
export function watchPage(page: Page, appUrl: string, shot?: Shot) {
  const errors: string[] = [];
  const documents: string[] = [];
  let shots = 0;
  page.on('console', message => { if (message.type() === 'error') errors.push(`console: ${message.text()}`); });
  page.on('pageerror', error => errors.push(`pageerror: ${error.message}`));
  page.on('framenavigated', frame => { if (frame === page.mainFrame()) documents.push(frame.url()); });
  return {
    errors,
    documents,
    /** The `shot` fixture, counted: see `expectClean`. */
    shot: async (name: string, target?: Parameters<Shot>[1]) => { shots += 1; return shot!(name, target); },
    expectClean() {
      // Each Playwright screenshot in WebKit injects a style element of its own, which the page's policy refuses with
      // exactly this message (shown by a probe with no app action between screenshots). Exactly one per counted
      // screenshot is allowed; any further refusal, or any other error, fails.
      let allowed = shots;
      const rest = errors.filter(error => !(PLAYWRIGHT_STYLE.test(error) && allowed-- > 0));
      expect(rest, 'no console error and no uncaught error').toEqual([]);
      const entry = appUrl.replace(/#.*$/, '');
      expect(documents.filter(url => url.replace(/#.*$/, '') !== entry), 'the main frame only ever loads the app entry').toEqual([]);
    },
  };
}

/** Waits, with the clock running, until the effects of the screen just drawn have run (a frame and two zero timeouts). */
export async function afterEffects(page: Page): Promise<void> {
  await page.evaluate(() => new Promise<void>(resolve => requestAnimationFrame(() => setTimeout(() => setTimeout(resolve, 0), 0))));
}

/** Sets the paused page clock to `time` and lets the app read it at once through its own `pageshow` path. */
export async function observe(page: Page, time: number): Promise<void> {
  await page.clock.setSystemTime(time);
  await page.evaluate(() => window.dispatchEvent(new Event('pageshow')));
}

export const pageNow = (page: Page) => page.evaluate(() => Date.now());

/** The only attempt id in storage (the app makes a fresh random id at Begin). */
export async function onlyAttemptId(page: Page): Promise<string> {
  const ids = await page.evaluate(() => Object.keys(localStorage).filter(key => key.startsWith('apcy:v1:attempt:')).map(key => key.slice('apcy:v1:attempt:'.length)));
  expect(ids, 'one attempt is stored').toHaveLength(1);
  return ids[0];
}

/** The snapshot the app saved for `id` (the stored record wraps it with its revision). */
export async function saved(page: Page, id: string): Promise<Snapshot> {
  const raw = await page.evaluate(key => localStorage.getItem(key), recordKey(id));
  if (!raw) throw new Error(`Nothing is stored for ${id}`);
  const record = JSON.parse(raw);
  return (record.snapshot ?? record) as Snapshot;
}

/** Plain text of a stored response, one line per paragraph. */
export const plain = (doc: ResponseDoc | undefined) => doc ? doc.paragraphs.map(p => p.runs.map(run => run.text).join('')).join('\n') : '';

export const ui = (page: Page) => ({
  home: page.getByRole('heading', { level: 1, name: text.windowTitle }),
  card: (id: string) => page.locator(`[data-exam="${id}"]`),
  setupName: page.getByLabel(text.setupName),
  standard: page.getByRole('radio', { name: new RegExp(`^${text.timingStandard}`) }),
  extended: page.getByRole('radio', { name: new RegExp(`^${text.timingExtended}`) }),
  untimed: page.getByRole('radio', { name: new RegExp(`^${text.timingUntimed}`) }),
  practice: page.getByRole('switch', { name: new RegExp(`^${text.setupPractice}`) }),
  begin: page.getByRole('button', { name: text.setupBegin, exact: true }),
  intro: page.locator('.SectionIntro'),
  start: page.getByRole('button', { name: text.introStart, exact: true }),
  frame: page.locator('.ExamFrame'),
  title: page.locator('.ExamFrame__title'),
  name: page.locator('.ExamFrame__name'),
  timer: page.locator('.ExamFrame .Timer__digits'),
  pane: page.locator('.QuestionPane'),
  choice: (letter: string) => page.locator(`.Choice[data-option="${letter}"]`),
  strike: (letter: string) => page.getByRole('button', { name: t('eliminateChoice', { letter }), exact: true }),
  mark: page.locator('.QuestionBar__mark button'),
  eliminator: page.locator('.QuestionBar__eliminator button'),
  pill: page.locator('.ExamFrame__foot .Pill--question'),
  next: page.getByRole('button', { name: text.next, exact: true }),
  back: page.getByRole('button', { name: text.back, exact: true }),
  navigator: page.locator('.Navigator'),
  cell: (index: number) => page.locator(`.Navigator .QuestionCell[data-index="${index}"]`),
  goToReview: page.locator('.Navigator__foot .Pill'),
  directionsButton: page.locator('.ExamFrame__header').getByRole('button', { name: text.directions, exact: true }),
  directions: page.locator('.DirectionsPanel'),
  annotate: page.locator('.ExamFrame__tool--annotate button'),
  sheet: page.locator('.AnnotationSheet'),
  note: page.getByRole('textbox', { name: text.note }),
  saveNote: page.getByRole('button', { name: text.save, exact: true }),
  more: page.locator('.ExamFrame__tool--more .ToolButton'),
  menu: page.getByRole('menu', { name: text.moreMenu }),
  row: (label: string) => page.getByRole('menuitem', { name: label, exact: true }),
  dialog: page.getByRole('dialog'),
  review: page.locator('.ReviewPage'),
  reviewCells: page.locator('.ReviewCard .QuestionCell'),
  timeUp: page.locator('.TimeUp'),
  breakScreen: page.locator('.BreakScreen'),
  breakDigits: page.locator('.BreakScreen__digits'),
  skip: page.getByRole('button', { name: text.skipBreak, exact: true }),
  resumeTesting: page.getByRole('button', { name: text.resumeTestingNow, exact: true }),
  workspace: page.locator('.Workspace'),
  box: (part: string) => page.locator(`#part-${part}-box`),
  tool: (part: string, fn: string) => page.locator(`#part-${part} [data-function="${fn}"]`),
  completion: page.locator('.Completion'),
  completionStatus: page.locator('.Completion__statusText'),
  returnHome: page.getByRole('button', { name: text.returnHome, exact: true }),
  earlyEnd: (section: string) => page.getByRole('dialog', { name: t('earlyEndTitle', { section }) }),
  dialogCheckbox: page.locator('.Dialog__panel .Checkbox__input'),
  endSection: page.locator('.Dialog__actions .Pill'),
  results: page.getByRole('heading', { level: 1, name: text.resultsTitle }),
  figure: (name: string) => page.locator(`[data-figure="${name}"]`),
  tab: (name: string) => page.getByRole('tab', { name, exact: true }),
  criterion: (id: string) => page.locator(`[data-criterion="${id}"]`),
  storageNotice: page.locator('.Notice--storage'),
});
export type Ui = ReturnType<typeof ui>;

/** Home, with fonts loaded. */
export async function openHome(page: Page, appUrl: string): Promise<Ui> {
  await page.goto(appUrl);
  const u = ui(page);
  await expect(u.home).toBeVisible();
  await page.evaluate(() => document.fonts.ready.then(() => undefined));
  return u;
}

export type SetupChoice = { name: string; timing?: 'standard' | 'extended' | 'untimed'; practice?: boolean };

/** Choose on the exam's card, then Setup: a name, the timing and the practice switch, and Begin; it stops on the intro. */
export async function setUp(page: Page, choice: SetupChoice, exam = 'fx-full', shoot?: (name: string) => Promise<unknown>): Promise<void> {
  const u = ui(page);
  await u.card(exam).getByRole('button', { name: /^Choose\b/ }).click();
  await expect(u.begin).toBeVisible();
  await expect(u.setupName).toBeFocused();
  await page.keyboard.type(choice.name);
  if (choice.timing === 'untimed') {
    await u.untimed.check();
    // An untimed sitting can always end a section early after confirming: the switch shows on and cannot change.
    await expect(u.practice).toBeChecked();
    await expect(u.practice).toBeDisabled();
  } else if (choice.timing === 'extended') await u.extended.check();
  else await expect(u.standard).toBeChecked();
  if (choice.practice === false) await u.practice.uncheck();
  if (choice.timing !== 'untimed') await expect(u.practice).toBeChecked({ checked: choice.practice !== false });
  if (shoot) {
    await shoot('setup');
    // The actions are below the fold at 1366×768. Keep the first view and show the controls before Begin.
    await u.begin.scrollIntoViewIfNeeded();
    await expect(u.back).toBeInViewport({ ratio: 1 });
    await expect(u.begin).toBeInViewport({ ratio: 1 });
    await expect(u.begin).toBeEnabled();
    await shoot('setup-actions');
  }
  await u.begin.click();
  await expect(u.intro).toBeVisible();
}

/** Start on the Section I intro: Section I opens on question 1. */
export async function startSectionI(page: Page): Promise<void> {
  const u = ui(page);
  await u.start.click();
  await expect(u.pane).toHaveAttribute('data-question', '1');
}

export const position = async (u: Ui) => Number(/Question (\d+) of/.exec(await u.pill.innerText())?.[1]);

/** How a question is answered: a mouse click, the select chord, or arrow keys and Space inside the radio group. */
export type AnswerMethod = 'mouse' | 'chord' | 'keys';
export async function answer(page: Page, letter: OptionId, method: AnswerMethod): Promise<void> {
  const u = ui(page);
  if (method === 'mouse') await u.choice(letter).click();
  else if (method === 'chord') await chord(page, `select${letter}` as KeyActionId);
  else {
    const checked = page.locator('.Choice[aria-checked="true"]');
    const selected = await checked.count() ? await checked.getAttribute('data-option') : null;
    const from = selected ? LETTERS.indexOf(selected as OptionId) : 0;
    await u.choice(LETTERS[from]).focus();
    const to = LETTERS.indexOf(letter);
    for (let step = from; step < to; step += 1) await page.keyboard.press('ArrowDown');
    for (let step = from; step > to; step -= 1) await page.keyboard.press('ArrowUp');
    await expect(u.choice(letter)).toBeFocused();
    await page.keyboard.press('Space');
  }
  await expect(u.choice(letter)).toHaveAttribute('aria-checked', 'true');
}

/** Selects characters [start, end) of the first text run of `scope` by dragging the mouse across them. */
export async function dragAcross(page: Page, scope: Locator, start: number, end: number): Promise<string> {
  const points = await scope.evaluate((root, [from, to]) => {
    const run = root.querySelector('[data-apcy-o]') ?? root;
    const walker = document.createTreeWalker(run, NodeFilter.SHOW_TEXT, { acceptNode: node => (node.textContent!.trim() ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_SKIP) });
    const node = walker.nextNode() as Text;
    const rect = (offset: number) => {
      const range = document.createRange();
      range.setStart(node, offset);
      range.setEnd(node, offset + 1);
      const box = range.getBoundingClientRect();
      return { x: box.left, y: box.top, width: box.width, height: box.height };
    };
    return { first: rect(from), last: rect(to - 1), words: node.data.slice(from, to) };
  }, [start, end] as const);
  await page.mouse.move(points.first.x + points.first.width * 0.25, points.first.y + points.first.height / 2);
  await page.mouse.down();
  await page.mouse.move(points.last.x + points.last.width * 0.75, points.last.y + points.last.height / 2, { steps: 8 });
  await page.mouse.up();
  await expect.poll(() => page.evaluate(() => document.getSelection()?.toString() ?? '')).toBe(points.words);
  return points.words;
}

/** Selects text in `scope`, opens the sheet by the Annotate button or Ctrl+H, writes a note and saves it. */
export async function annotateText(page: Page, scope: Locator, note: string, via: 'button' | 'chord'): Promise<string> {
  const u = ui(page);
  const words = await dragAcross(page, scope, 0, 11);
  if (via === 'button') await u.annotate.click();
  else await chord(page, 'annotate');
  await expect(u.sheet).toBeVisible();
  await expect(u.note).toBeFocused();
  await page.keyboard.type(note);
  await u.saveNote.click();
  await expect(u.sheet).toHaveCount(0);
  return words;
}

/**
 * Runs the paused clock from three seconds before `deadline` to it, checking the timer reads 0:03 first, then
 * through the time-up hand-off (UI-TIMER-20). The clock must be running when this is called.
 */
export async function runOutSection(page: Page, deadline: number, section: 'I' | 'II', before?: () => Promise<unknown>, during?: () => Promise<unknown>): Promise<void> {
  const u = ui(page);
  await page.clock.pauseAt(deadline - 3_000);
  await observe(page, deadline - 3_000);
  await expect(u.timer).toHaveText('0:03');
  await before?.();
  await page.clock.runFor(3_000);
  await expect(u.timeUp).toBeVisible();
  await expect(page.locator('.SittingScreen__announcer')).toHaveText(t('timeUp', { section: section === 'I' ? text.sectionI : text.sectionII }));
  await during?.();
  await page.clock.runFor(TIME_UP_MS[section] + 100);
  await expect(u.timeUp).toHaveCount(0);
}

/** The question menu's Go to Review Page (S4 from any question). */
export async function reviewByMenu(page: Page): Promise<void> {
  const u = ui(page);
  await u.pill.click();
  await expect(u.navigator).toBeVisible();
  await u.goToReview.click();
  await expect(u.review).toBeVisible();
}

/** Answers questions `from` to `to` with the key, by mouse, moving on with Next after each but the last. */
export async function answerRange(page: Page, from: number, to: number, pick: (n: number) => OptionId = n => KEY.get(n)!): Promise<void> {
  const u = ui(page);
  for (let n = from; n <= to; n += 1) {
    await expect(u.pane).toHaveAttribute('data-question', String(n));
    await answer(page, pick(n), n % 2 ? 'mouse' : 'chord');
    if (n < to) await u.next.click();
  }
}

/** A section's deadline as the app saved it. */
export async function deadlineOf(page: Page, id: string, section: 'I' | 'II'): Promise<number> {
  const timer = (await saved(page, id)).attempt!.sections[section].timer;
  if (timer.mode !== 'deadline') throw new Error(`Section ${section} has no deadline: ${JSON.stringify(timer)}`);
  return timer.deadline;
}

/** The early-end confirmation from a review page: tick the box, then End Section. */
export async function endEarly(page: Page, section: 'I' | 'II'): Promise<void> {
  const u = ui(page);
  await expect(u.review).toBeVisible();
  await u.next.click();
  const dialog = u.earlyEnd(section === 'I' ? text.sectionI : text.sectionII);
  await expect(dialog).toBeVisible();
  await expect(u.endSection).toHaveAttribute('aria-disabled', 'true');
  await u.dialogCheckbox.check();
  await u.endSection.click();
  await expect(dialog).toHaveCount(0);
}

/** Next through the five Section II parts to the parts review page (S9). */
export async function partsReview(page: Page): Promise<void> {
  const u = ui(page);
  for (let step = 0; step < 8 && !(await u.review.isVisible()); step += 1) await u.next.click();
  await expect(u.review).toHaveClass(/ReviewPage--parts/);
}

/** Types into a part's box at its end. */
export async function typeAtEnd(page: Page, part: string, words: string): Promise<void> {
  const box = ui(page).box(part);
  await box.click();
  await page.keyboard.press('Control+End');
  await page.keyboard.type(words);
}

/** The text of a part's box as the student sees it (paragraphs joined by new lines). */
export const boxText = (page: Page, part: string) => ui(page).box(part).evaluate(element =>
  Array.from(element.querySelectorAll('p')).map(p => p.textContent ?? '').join('\n'));

/** Every one-point criterion of the fx-full scoring guide, in package order, as the engine names them. */
export const CRITERIA = FULL_ANSWERS.scoring.parts.flatMap(part => part.earn_rules.map(rule => [part.part, part.sub, rule.id].filter(Boolean).join('.')));

/** Results from Home's row for the attempt. */
export async function openResultsFromHome(page: Page, id: string): Promise<void> {
  const u = ui(page);
  await attemptRow(page, id).getByRole('button', { name: new RegExp(`^${text.results}, .*attempt ID ${id}$`) }).click();
  await expect(u.results).toBeFocused();
}

/** Judges every criterion in Section II scoring: the first `earned` Earned, the rest Not earned. */
export async function selfScore(page: Page, earned: number, shoot?: (name: string) => Promise<unknown>): Promise<void> {
  const u = ui(page);
  await u.tab(text.resultsTabScoring).click();
  for (const [index, id] of CRITERIA.entries()) {
    await page.getByRole('tab', { name: new RegExp(`^Part ${id.split('.')[0]},`) }).click();
    const label = index < earned ? text.scoringEarned : text.scoringNotEarned;
    await u.criterion(id).getByRole('radio', { name: label, exact: true }).click();
    await expect(u.criterion(id).getByRole('radio', { name: label, exact: true })).toBeChecked();
    if (index === 1) await shoot?.('scoring-part-a');
  }
  await expect(u.figure('scoring-progress')).toContainText(text.scoringDone);
}

export { EPOCH };

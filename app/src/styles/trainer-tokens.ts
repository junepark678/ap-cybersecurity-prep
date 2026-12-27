/**
 * The Trainer's tokens (#531) and how its screens use them. `pnpm gen` writes `trainer-tokens.css` from this list.
 * The exam screens never read these, and the Trainer takes only the page, ink, accent, focus and font tokens of
 * `tokens.ts`. The layout parts named below are in `screens/trainer/layout`.
 *
 * Page. Every screen is one `Page`. Its `title` is the only h1 and the host moves focus there on each arrival, so a
 * screen never moves focus itself when it opens. On a phone it stays at the top beside Settings. Headings inside a
 * page are h2 in the lead size, weight 500. The `trailing` slot ends the heading's row: a count, one short label, one
 * quiet `Button`. It moves under a heading that leaves it no room.
 *
 * Words. Titles, names, numbers, states and verbs. No sentence explains a page: a control that needs one is the wrong
 * control. A sentence is for a fault, with what to do, and before something that cannot be undone. What things mean is in
 * `docs/trainer.md`.
 *
 * Buttons. One size, `--trainer-touch` high and as wide as the word. The accent fill belongs to the page's one main action,
 * and every other control is a quiet `Button`. The `action` slot is a row at the end of the page: for what follows from
 * reading it. An action that needs no reading first stands at the top of the body. Nothing floats over the page or
 * sticks under it: only the heading's row of a narrow window, and that of a focus session with its clock, stay in place.
 *
 * Notices. `Notice` in the `notice` slot, under the heading: one short sentence saying what happened, then at most
 * one action. One notice at a time. Never use it for praise or tips. Over a question there is none: what comes up while one
 * is read stands under its buttons, where it moves nothing.
 *
 * Lists. `<ul class="TrainerList">` with one row a line, a rule between rows and no boxes. The name is on the left in
 * the body size, one or two words of state on the right in the quiet ink. A row that opens something is a button
 * across the full width, at least `--trainer-touch` high.
 *
 * Colour. `--trainer-soft` is a choice that is not the primary action; a button filled with it takes `-hover` and
 * `-pressed`. A right answer is `--trainer-right` on `--trainer-right-soft`, a wrong one `--colour-danger` on
 * `--trainer-wrong-soft`, and nothing else uses those four. Right and wrong never differ by colour alone: each also has its
 * own icon and its word, which forced colours keep. Text on every soft colour has a contrast of at least 4.5:1:
 * `--colour-ink` on any of them, and the right and wrong colours each on its own. `trainer-tokens.test.ts` checks it.
 *
 * Bands. How well a skill goes is always a word with its own shape (`BandMark` in `screens/trainer/skills`): a block that
 * tips, a half-filled block, a full block, and a small ring for New, which is not a low score. The three `--trainer-band-*`
 * colours fill the shapes only. The word beside them stays in an ink.
 *
 * Spacing. `--trainer-space-1` inside a control, `-2` between related things, `-3` between groups and `-4` before a new
 * part of the page. Separate things with space first, then a rule. Do not add boxes, shadows or motion.
 *
 * Type. Title for the h1, action for the heading of a page opened from another and for the first answer on Progress, lead for h2 and for a sentence that stands alone, body for all
 * else, small for state words and tab labels, all in `--font-ui`. Passages and quoted sources are in `--font-reading` at
 * `--trainer-reading` with `--trainer-reading-line`; questions, choices and explanations stay in the body size. Sizes are in rem, so they follow the reader's own text size.
 *
 * Insets. Read the four `--trainer-inset-*` variables and never `env()`: Android gives CSS no safe areas, so the shell
 * sets them on the root element (#543). The layout already applies them; only something fixed to an edge needs them.
 */
export type TrainerToken = { name: `--trainer-${string}`; value: string; note: string };

export const TRAINER_TOKENS: TrainerToken[] = [
  { name: '--trainer-quiet', value: '#f1f5f9', note: 'Side column, tab bar and notices' },
  { name: '--trainer-soft', value: '#dcebf8', note: 'The current tab, and a chosen option that is not the primary action' },
  { name: '--trainer-soft-hover', value: '#cfe3f5', note: 'The soft fill of a button under the pointer' },
  { name: '--trainer-soft-pressed', value: '#bfd9f0', note: 'The soft fill of a button while pressed' },
  { name: '--trainer-right', value: '#1a6a3c', note: 'Mark and outline of a right answer' },
  { name: '--trainer-right-soft', value: '#e0f2e7', note: 'Ground of a right answer' },
  { name: '--trainer-wrong-soft', value: '#fbe7e9', note: 'Ground of a wrong answer, with --colour-danger for its mark' },
  { name: '--trainer-band-shaky', value: '#b4530a', note: 'Shape of the band Shaky' },
  { name: '--trainer-band-building', value: '#75630c', note: 'Shape of the band Building' },
  { name: '--trainer-band-solid', value: '#12606b', note: 'Shape of the band Solid' },
  { name: '--trainer-rule', value: '#ced7e0', note: 'Rules between rows and regions' },
  { name: '--trainer-edge-ink', value: '#6b7785', note: 'Outline of a control' },
  { name: '--trainer-ink-quiet', value: '#4f5b69', note: 'State words and supporting text' },
  { name: '--trainer-title', value: '1.75rem', note: 'Page heading' },
  { name: '--trainer-title-line', value: '2.25rem', note: 'Page heading, line' },
  { name: '--trainer-action', value: '1.5rem', note: 'Heading of a page opened from another' },
  { name: '--trainer-action-line', value: '2rem', note: 'Heading of a page opened from another, line' },
  { name: '--trainer-lead', value: '1.25rem', note: 'Section heading and standalone sentence' },
  { name: '--trainer-lead-line', value: '1.75rem', note: 'Section heading and standalone sentence, line' },
  { name: '--trainer-body', value: '1.0625rem', note: 'Body' },
  { name: '--trainer-body-line', value: '1.5rem', note: 'Body, line' },
  { name: '--trainer-reading', value: '1.125rem', note: 'Passages, in --font-reading' },
  { name: '--trainer-reading-line', value: '1.8125rem', note: 'Passages, line' },
  { name: '--trainer-small', value: '0.875rem', note: 'State words and tab labels' },
  { name: '--trainer-small-line', value: '1.25rem', note: 'State words and tab labels, line' },
  { name: '--trainer-space-1', value: '8px', note: 'Inside a control' },
  { name: '--trainer-space-2', value: '16px', note: 'Between related things' },
  { name: '--trainer-space-3', value: '24px', note: 'Between groups' },
  { name: '--trainer-space-4', value: '40px', note: 'Before a new part of the page' },
  { name: '--trainer-touch', value: '40px', note: 'Height of a button, and least height and width of a control' },
  { name: '--trainer-radius', value: '16px', note: 'A ground of its own, such as a dialog' },
  { name: '--trainer-radius-small', value: '10px', note: 'Buttons, tabs and notices' },
  { name: '--trainer-measure', value: '34rem', note: 'Widest column of text' },
  { name: '--trainer-inset-top', value: 'env(safe-area-inset-top, 0px)', note: 'Safe area' },
  { name: '--trainer-inset-right', value: 'env(safe-area-inset-right, 0px)', note: 'Safe area' },
  { name: '--trainer-inset-bottom', value: 'env(safe-area-inset-bottom, 0px)', note: 'Safe area' },
  { name: '--trainer-inset-left', value: 'env(safe-area-inset-left, 0px)', note: 'Safe area' },
];

/** The stylesheet `pnpm gen` writes to src/styles/trainer-tokens.css. */
export function trainerTokensCss(): string {
  const width = Math.max(...TRAINER_TOKENS.map(token => `${token.name}: ${token.value};`.length));
  return [
    '/* Generated by app/scripts/gen.mjs from src/styles/trainer-tokens.ts. Do not edit; run `pnpm gen`. */',
    '@layer tokens {',
    '  :root {',
    ...TRAINER_TOKENS.map(token => `    ${`${token.name}: ${token.value};`.padEnd(width)} /* ${token.note} */`),
    '  }',
    '}',
    '',
  ].join('\n');
}

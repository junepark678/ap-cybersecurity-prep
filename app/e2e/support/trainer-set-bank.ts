import type { PoolEntry, TrainerIndex, TrainerItem, TrainerPack, TrainerSheet } from '../../src/trainer/types';

/** Synthetic questions that are longer and wider than those of `x-fxtrainer` (#532). Written for these tests only. */
const PASSAGE = [
  'For thirty-one years the keeper of the Orrin Point light wrote down the weather four times a day. Most entries are only a few words long: “wind west, ice in the narrows,” or “fog until noon.” None says why the record was kept, and nobody seems to have asked for it. When the station closed, the ledgers went into a cupboard at the harbour office, where they stayed for half a century.',
  'A marine historian who opened them in 1998 noticed something that no single entry could have told the person who wrote it. Read one after another, the lines show the harbour freezing later each decade and clearing sooner. The keeper had recorded a change that he could not have seen, because it was slower than any one winter and larger than any one day. What looked like routine, the historian argues, had become evidence only once there was enough of it.',
];
const option = (id: 'a' | 'b' | 'c' | 'd', text: string, feedback: string, trap?: string) =>
  ({ id, correct: id === 'a', content: [{ type: 'paragraph', text }], feedback, ...(trap ? { trap } : {}) });
const math = (id: 'a' | 'b' | 'c' | 'd', tex: string, feedback: string) => ({ id, correct: id === 'a', content: [{ type: 'math-inline', tex }], feedback });
const base = { rev: 1, difficulty: 'medium', est_seconds: 60, tags: { lo: [], code: null }, origin: { kind: 'authored', author: 'e2e' }, check: { kind: 'blind' } };

const ITEMS = [
  {
    ...base, id: 'x-fxset-001', skill: 'sat-rw-i-01', passage: PASSAGE.map(text => ({ type: 'paragraph', text })),
    stem: [{ type: 'paragraph', text: 'Which choice best states the main idea of the text?' }],
    answer: { kind: 'choice', order: 'shuffle', options: [
      option('a', 'A record kept without a stated purpose came to show a change too slow for its writer to notice.',
        'The first paragraph gives the record and its missing purpose, and the second says what it showed later.'),
      option('b', 'The keeper of a lighthouse suspected that the harbour was freezing later and set out to prove it.',
        'The text says the opposite: he could not have seen the change. This choice gives him a plan that the text never mentions.', 'adds-a-motive'),
      option('c', 'Weather records are of little use to historians until they are at least fifty years old.',
        'Fifty years is how long the ledgers lay in a cupboard. The text draws no rule about age from it.'),
      option('d', 'Marine historians have begun to look for forgotten ledgers in harbour offices.',
        'One historian opened these ledgers. The text does not say that others are looking.'),
    ] },
    explanation: [{ type: 'paragraph', text: 'The passage moves from the record to what it turned out to show. The right choice covers both halves: nobody knew why the entries were made, and together they revealed a slow change.' }],
  },
  {
    ...base, id: 'x-fxset-002', skill: 'cy-1-2', passage: null,
    stem: [
      { type: 'paragraph', text: ['A server writes this log. Which account did the attacker get into? Look at ', { code: 'auth.log' }, ' and the summary below it.'] },
      { type: 'log', caption: 'auth.log', rows: [
        { n: 1, text: '2026-12-25T09:10:04Z sshd[2210]: Failed password for alice from 203.0.113.7 port 52114 ssh2' },
        { n: 2, text: '2026-12-25T09:10:09Z sshd[2212]: Failed password for bob from 203.0.113.7 port 52120 ssh2' },
        { n: 3, text: '2026-12-25T09:10:15Z sshd[2215]: Accepted password for carol from 203.0.113.7 port 52133 ssh2' },
      ] },
      { type: 'table', columns: ['Account', 'Source address', 'Failed sign-ins', 'Successful sign-ins', 'Last seen'], rows: [
        ['alice', '203.0.113.7', '1', '0', '09:10:04'], ['bob', '203.0.113.7', '1', '0', '09:10:09'], ['carol', '203.0.113.7', '0', '1', '09:10:15'],
      ] },
      { type: 'code', variant: 'terminal', text: '$ grep "Accepted password" /var/log/auth.log | awk \'{print $1, $7, $9}\' | sort | uniq -c' },
    ],
    answer: { kind: 'choice', order: 'fixed', options: [
      option('a', 'carol', 'Line 3 is the only one that says “Accepted”.'), option('b', 'alice', 'Line 1 says “Failed” for this account.'),
      option('c', 'bob', 'Line 2 says “Failed” for this account.'), option('d', 'None of these accounts', 'Line 3 shows a sign-in that worked.'),
    ] },
    explanation: [{ type: 'paragraph', text: 'One password tried against several accounts from one address is password spraying. The attempt that worked is the line that says “Accepted”.' }],
  },
  {
    ...base, id: 'x-fxset-003', skill: 'bc-u3-chain', passage: null,
    stem: [
      { type: 'paragraph', text: 'Which expression is the derivative of \\(h(x)=\\sqrt{x^4+3x^2+1}\\cdot\\sin(5x^3)\\)?' },
      { type: 'math-display', tex: 'h(x)=\\sqrt{x^{4}+3x^{2}+1}\\cdot\\sin(5x^{3})+\\frac{x^{5}+2x^{3}+7x}{x^{2}+1}-\\frac{x^{5}+2x^{3}+7x}{x^{2}+1}+\\cos(5x^{3})-\\cos(5x^{3})' },
    ],
    answer: { kind: 'choice', order: 'shuffle', options: [
      math('a', '\\frac{4x^{3}+6x}{2\\sqrt{x^{4}+3x^{2}+1}}\\sin(5x^{3})+15x^{2}\\sqrt{x^{4}+3x^{2}+1}\\cos(5x^{3})', 'Both factors were differentiated, each with its inside.'),
      math('b', '\\frac{4x^{3}+6x}{2\\sqrt{x^{4}+3x^{2}+1}}\\cos(5x^{3})', 'This multiplies the derivatives. The product rule adds two terms: \\(u\'v+uv\'\\).'),
      math('c', '\\frac{1}{2\\sqrt{x^{4}+3x^{2}+1}}\\sin(5x^{3})', 'The inside of the root was not differentiated.'),
      math('d', '15x^{2}\\cos(5x^{3})', 'The root is a factor that depends on \\(x\\) too.'),
    ] },
    explanation: [{ type: 'paragraph', text: 'Use the product rule, and the chain rule on each factor.' }],
  },
] as unknown as TrainerItem[];

const entry = ({ id, rev }: TrainerItem): PoolEntry => ({ id, rev, d: 'm', s: 60 });
export const withTestItems = (index: TrainerIndex): TrainerIndex => ({
  ...index, pools: Object.fromEntries(Object.entries(index.pools).map(([skill, pool]) => [skill, [...pool, ...ITEMS.filter(item => item.skill === skill).map(entry)]])),
});
/** A list as long as it will get: a sheet for every skill there is. Those that are not in a pack open as missing. */
export const withAllSheets = (index: TrainerIndex): TrainerIndex => ({
  ...index, sheets: index.skills.map(({ id, title }, k) => index.sheets.find(({ skill }) => skill === id) ?? { skill: id, rev: 1, title, minutes: 4 + k % 4 }),
});

const WIDE = 'h(x)=\\sqrt{x^{4}+3x^{2}+1}\\cdot\\sin(5x^{3})+\\frac{x^{5}+2x^{3}+7x}{x^{2}+1}-\\frac{x^{5}+2x^{3}+7x}{x^{2}+1}+\\cos(5x^{3})-\\cos(5x^{3})';
/** The sheet of `bc-u3-implicit` has a formula wider than a phone in every part that can hold one (#533). */
const withWideFormulas = (sheet: TrainerSheet): TrainerSheet => {
  if (sheet.skill !== 'bc-u3-implicit') return sheet;
  const display = { type: 'math-display', tex: WIDE };
  const [first, ...others] = sheet.worked, [step, ...steps] = first.steps;
  const example = { ...first, prompt: [...first.prompt, display], steps: [{ ...step, do: [...step.do, display] }, ...steps], answer: [display] };
  return { ...sheet, key_idea: [...sheet.key_idea, display], worked: [example, ...others] } as unknown as TrainerSheet;
};

export const packWithTestItems = (index: TrainerIndex, pack: TrainerPack): TrainerPack => {
  const skills = index.packs.find(({ id }) => id === pack.id)!.skills;
  return { ...pack, sheets: pack.sheets.map(withWideFormulas), items: [...pack.items, ...ITEMS.filter(({ skill }) => skills.includes(skill))] as TrainerPack['items'] };
};

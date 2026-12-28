// The document of the phone's question page (#706): the words of one question, its answers and what is said of them.
// The bar above it, its menu and the way back are native (`QuestionPage.kt`). It scrolls as the page itself, so that
// the fling, the stretch at the end and the scrollbar are the system's. What protects an answer is the set screen's
// (`screens/trainer/set/SetScreen.tsx`): the verdict shows once the answer is stored, a failed save is tried again,
// and a second tap just after the page changed does nothing.
import { useEffect, useLayoutEffect, useRef, useState } from 'preact/hooks';
import { Icon } from '../../components';
import { afterChoice, afterStrike, choiceLetter, Content as Drawn, notes, numberProblem, optionOrder, Sentence, shortest, strikes, useEarly, useItem, useLate, useSheet, useStrikeMode, type Items, type Owner } from '../../screens/trainer';
import { fill, trainerText } from '../../text/trainer';
import { paperText } from '../../text/trainer-paper';
import { nextText } from '../../text/trainer-next';
import { setText } from '../../text/trainer-set';
import { sheetText } from '../../text/trainer-sheets';
import { skillsText } from '../../text/trainer-skills';
import { calculatorFor } from '../../trainer/calculator';
import { gradeAnswer } from '../../trainer/grade';
import type { NextUp, Piece } from '../../trainer/next-up';
import type { SetController, SetView } from '../../trainer/set';
import type { TrainerIndex, TrainerPack } from '../../trainer/types';
import type { Signal } from './contract';
import { useFinish } from './finish';
import { Keys, type Key } from './Keys';
import type { Line } from './paper';
import { loadPaper, usePaper } from './paper/slot';
import { useBeside } from './room';
import { useStrike } from './strike';
import { still, useArrival, useSwipe } from './swipe';
import { minus, typeset } from './typeset';

/** What the document says of itself, for the native page around it. */
export interface Shown {
  /** Names what is on the page: one question, one piece to read. */
  key: string;
  /** The question is there with its answers: it can be passed and flagged. */
  loaded: boolean;
  /** Its answers are choices, which can be struck out. */
  choices?: boolean;
  /** Nothing more is waited for: the page can be shown. */
  settled: boolean;
  /** How much lies over the question: the scratch paper, the whole question read from it, the calculator. Back takes one away. */
  layers?: number;
}

/** What the menu of the question page asks of the document. */
export interface Actions {
  /** "I don't know." */
  pass: (() => void) | null;
  /** The question in the document, while its set is still at it. */
  asked: (() => { item: string; rev: number } | null) | null;
  /** Back, where something lies over the question: `pull` while the gesture is held, by so much of its way. */
  back: ((move: 'pull' | 'done' | 'stop', by: number) => void) | null;
}

export interface QuestionDocumentProps {
  sets: SetController;
  /** Next up is the length: one question follows another, and no set is seen. */
  nextUp: NextUp | null;
  index: TrainerIndex;
  items: Items;
  pack: (skill: string) => Promise<TrainerPack>;
  /** The question page is on screen. Under another page the document only waits. */
  onPage: boolean;
  /** What Start begins with has been looked for. */
  ready: boolean;
  /** Said when there is nothing to ask. */
  empty: string;
  /** Where this question stood before a sheet was read over it. */
  restore: { key: string; top: number } | null;
  /** The document fills in what the menu of its page does, and names the question that a flag is meant for. */
  actions: Actions;
  onShown: (shown: Shown) => void;
  onSignal: (signal: Signal) => void;
  /** The page has nothing left to show. */
  onLeave: () => void;
}

type Running = Extract<SetView, { phase: 'question' | 'checked' }>;

/** A second tap on an answer so soon after the first chose it, and did not mean to check it. */
const SETTLE_MS = 350;
/** A few words are typed on the system's keyboard, with nothing completed or corrected. A number has the page's own keys. */
const PLAIN_FIELD = { autoComplete: 'off', autoCapitalize: 'off', autoCorrect: 'off', spellcheck: false, enterkeyhint: 'done' } as const;
const NO_KEYBOARD = 'none';
/**
 * The keys of a number answer (#721): what a number is made of, and Check. They come up where the keyboard would, and
 * the system's keyboard stays away. The field is still a real one: a keyboard that is plugged in, a paste and a
 * screen reader use it as before, and it accepts what it did.
 */
type Digit = { put: string } | { do: 'back' | 'check' };
const digit = (n: string): Key<Digit> => ({ id: n, face: n, name: n, act: { put: n }, tone: 'digit' });
const NUMBER_KEYS: readonly Key<Digit>[] = [
  digit('7'), digit('8'), digit('9'), { id: 'back', face: { icon: 'backspace' }, name: paperText.back, act: { do: 'back' }, repeat: true, tone: 'act' },
  digit('4'), digit('5'), digit('6'), { id: 'minus', face: '−', name: paperText.minus, act: { put: '-' } },
  digit('1'), digit('2'), digit('3'), { id: 'over', face: '/', name: paperText.over, act: { put: '/' } },
  digit('0'), { id: 'point', face: '.', name: paperText.point, act: { put: '.' }, tone: 'digit' },
  { id: 'check', face: setText.check, name: setText.check, act: { do: 'check' }, tone: 'go', small: true, span: 2 },
];
const ENTRY_LENGTH = 64;
/** A part of a question or of a piece to read, as the phone sets it (`typeset.ts`). */
const Content = ({ blocks, ...part }: Parameters<typeof Drawn>[0]) => <Drawn {...part} blocks={typeset(blocks)} />;

/** Scrolls by the least that shows the page down to `last`, and never so far that `first` leaves at the top. */
function reveal(first: Element, last: Element): void {
  // The bar of the system lies over the end of the window.
  const under = parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--phone-inset-bottom')) || 0;
  const top = first.getBoundingClientRect().top - 12, end = last.getBoundingClientRect().bottom + 16 + under;
  const shift = Math.min(top, end - window.innerHeight);
  if (shift > 0) window.scrollBy({ top: shift, behavior: still() ? 'instant' : 'smooth' });
}

/** The question of the running set, the piece to read before one, or what is said where there is neither. */
export function QuestionDocument(props: QuestionDocumentProps) {
  const { sets, nextUp, index, pack, onPage, ready, empty, onShown } = props;
  // The host already subscribes to the set. A second subscription here would redraw the page during Back.
  const now = sets.view();
  // The last question stays while the end of its set is written and its page goes away.
  const last = useRef<Running | null>(null);
  if (now.phase === 'question' || now.phase === 'checked') last.current = now;
  else if (now.phase !== 'ended') last.current = null;
  const view = last.current;
  const piece = now.phase === 'reading' ? nextUp?.piece() ?? null : null;
  // The first question of a visit comes without a move.
  const count = useRef(0), seen = useRef('');
  const key = view ? `${view.plan.set} ${view.n} ${view.pick.item}` : piece ? `read ${piece.skill}` : '';
  if (key !== seen.current) { seen.current = key; if (key) count.current += 1; }
  // What was noted on the questions of a set goes with the set.
  const over = now.phase === 'ended' ? now.plan.set : null;
  useEffect(() => { if (over) notes.drop(over); }, [over]);
  useLayoutEffect(() => { if (!view && !piece) onShown({ key: '', loaded: false, settled: ready }); }, [!view && !piece, ready]);

  if (view) return <Asked key={key} name={key} view={view} ending={now.phase === 'ended'} moved={count.current > 1} {...props} />;
  if (piece) return <Reading key={key} name={key} piece={piece} nextUp={nextUp!} index={index} pack={pack} moved={count.current > 1} onShown={onShown} />;
  // Under Practice, which may not be drawn yet, there is nothing to say.
  return <div class="PhoneDoc">{ready && onPage && now.phase === 'idle' ? <p class="PhoneDoc__note">{empty}</p> : null}</div>;
}

function Asked({ name, view, ending, moved, sets, nextUp, index, items, onPage, restore, actions, onShown, onSignal, onLeave }: QuestionDocumentProps & {
  name: string; view: Running;
  /** The end of the set is being written. */
  ending: boolean;
  /** It follows another question, and comes in from the side. */
  moved: boolean;
}) {
  const { plan, pick } = view;
  const { item, failed, missing, retry } = useItem(items, pick);
  const page = useRef<HTMLDivElement>(null), field = useRef<HTMLInputElement>(null), end = useRef<HTMLDivElement>(null);
  /** What to correct. A new object each time, so that a second Check shows the same words again. */
  const [problem, setProblem] = useState<{ words: string } | null>(null);

  const locked = view.phase === 'checked';
  // The answer is stored first. The verdict then stays, also while a failed save is tried again.
  const stored = useRef(false);
  if (view.phase === 'checked' && view.saved !== 'saving') stored.current = true;
  const shown = view.phase === 'checked' && stored.current;
  const unsaved = shown && view.saved !== 'saved';
  const saving = useLate((locked && !shown) || ending);
  const loading = useLate(!item && !failed && !missing, 200);

  const entry = view.phase === 'checked' ? view.given ?? '' : view.text;
  const order = item ? optionOrder(plan.set, item) : [];
  const selected = order.find(({ id }) => id === entry)?.id ?? null;
  const answered = item?.answer.kind === 'choice' ? selected !== null : entry.trim() !== '';
  const early = useEarly(shown && !!item);
  const chosenAt = useRef(0);
  // The answer that was chosen before this one. Its button keeps its room until a second tap can no longer be a slip,
  // so that the answer under the finger stays where it is.
  const [gone, setGone] = useState<string | null>(null);
  useEffect(() => {
    if (gone === null) return undefined;
    const timer = setTimeout(() => setGone(null), SETTLE_MS + 50);
    return () => clearTimeout(timer);
  }, [gone]);
  // What the learner has struck out of this question. It is kept beside the page, for when the page comes back.
  const [struck, setStruck] = useState(() => strikes.of(name));
  const buttons = useStrikeMode();
  const keep = (next: readonly string[]) => { strikes.keep(name, next); setStruck(next); };
  // The scratch paper (#721), where the question is one to work out: in math. It lies over the page, and the whole
  // question can be read from it and answered: `whole`, with the paper under it.
  const program = index.skills.find(({ id }) => id === pick.skill)?.program ?? null;
  const worked = program === 'sat-math' || program === 'bc';
  // They come in a chunk of their own, when the question is drawn and the page is idle: never beside the question's own fetch.
  const paper = usePaper(worked && !!item);
  useEffect(() => { if (program === 'sat-math' || program === 'bc') paper?.questionChanged(program, name); }, [paper, program, name]);
  const [scratch, setScratch] = useState<readonly Line[]>(() => notes.of(name).paper ?? []);
  const [layer, setLayer] = useState<'paper' | 'whole' | null>(null);
  // The calculator (#718), where the exam this question trains for gives one: over the paper, or over the question.
  const tool = !!item && !!program && calculatorFor(program, item);
  const [calculating, setCalculating] = useState(false);
  // A finger writes on the paper: that ends with the paper, and Back ends it first.
  const [inking, setInking] = useState(false);
  useEffect(() => { if (layer !== 'paper') setInking(false); }, [layer]);
  useEffect(() => {
    if (!locked) return;
    setLayer(null);
    setCalculating(false);
    field.current?.blur();
  }, [locked]);
  const writing = layer === 'paper', beside = useBeside();
  const left = useRef(0);
  useLayoutEffect(() => {
    const root = document.documentElement;
    root.classList.toggle('Phone--paper', writing);
    // Under the paper the question stands at its beginning, for a look at it. Without it, it is where it was left.
    if (writing) { left.current = window.scrollY; if (!beside) window.scrollTo(0, 0); }
    else if (layer === 'whole') window.scrollTo(0, root.scrollHeight);
    else window.scrollTo(0, left.current);
    return () => root.classList.remove('Phone--paper');
  }, [layer]);
  const tick = () => onSignal({ type: 'haptic', kind: 'key' });
  // A number answer has its own keys while its field has the caret.
  const [typing, setTyping] = useState(false);
  const numbers = typing && item?.answer.kind === 'numeric' && !locked && (!writing || beside);
  const layers = (layer === 'whole' ? 2 : layer ? 1 : 0) + (calculating ? 1 : 0) + (numbers ? 1 : 0) + (writing && inking ? 1 : 0);
  /** Where the caret goes once the field shows what a key changed. */
  const caret = useRef<number | null>(null);
  useLayoutEffect(() => {
    if (caret.current !== null) field.current?.setSelectionRange(caret.current, caret.current);
    caret.current = null;
  });
  useLayoutEffect(() => {
    if (!numbers) return;
    document.documentElement.classList.add('Phone--pad');
    // The keys push the page as a keyboard does: the field stays in sight over them.
    const line = field.current?.closest('.PhoneEntry'), keys = document.querySelector<HTMLElement>('.PhonePad');
    const desk = calculating && !beside ? document.querySelector<HTMLElement>('.PaperDesk') : null;
    const show = () => {
      if (!line || !keys) return;
      // The pad slides in. Its layout height gives its final place. Only rows under the question take room from it.
      const limit = desk?.offsetTop ?? window.innerHeight - keys.offsetHeight;
      const { top, bottom } = line.getBoundingClientRect();
      const shift = Math.min(top, Math.max(0, bottom + 12 - limit));
      if (shift) window.scrollBy({ top: shift, behavior: 'instant' });
    };
    show();
    // The phone can turn, or the text grow, with the keys still up.
    const sizes = typeof ResizeObserver === 'undefined' ? null : new ResizeObserver(show);
    if (page.current) sizes?.observe(page.current);
    if (keys) sizes?.observe(keys);
    if (desk) sizes?.observe(desk);
    window.addEventListener('resize', show);
    return () => {
      sizes?.disconnect();
      window.removeEventListener('resize', show);
      document.documentElement.classList.remove('Phone--pad');
    };
  }, [numbers, calculating, beside]);
  function number(key: Digit) {
    const box = field.current;
    if (!box) return;
    if ('do' in key && key.do === 'check') return check();
    const from = box.selectionStart ?? box.value.length, to = box.selectionEnd ?? from, text = box.value;
    const cut = 'put' in key || from !== to ? from : Math.max(0, from - 1), put = 'put' in key ? key.put : '';
    const next = text.slice(0, cut) + put + text.slice(to);
    if (next.length > ENTRY_LENGTH || next === text) return;
    caret.current = cut + put.length;
    setProblem(null);
    void sets.type(next);
  }
  /** The answer was given on this page, and not found on it when the app came back. */
  const asked = useRef(view.phase === 'question');
  /**
   * The set is still at the question that this was drawn from. The page stays for a moment when another set begins, and
   * what is done on it then is meant for this question and for no other.
   */
  const here = (): boolean => {
    const now = sets.view();
    return (now.phase === 'question' || now.phase === 'checked') && now.plan.set === plan.set && now.n === view.n && now.pick.item === pick.item;
  };

  useLayoutEffect(() => {
    onShown({ key: name, loaded: !!item, choices: item?.answer.kind === 'choice', settled: !!item || failed || missing, layers });
  }, [!!item, failed, missing, layers]);
  // A new question begins at its top. One that a sheet was read over is where it was left.
  useLayoutEffect(() => { window.scrollTo(0, restore?.key === name ? restore.top : 0); }, []);

  useLayoutEffect(() => {
    if (!shown || !item) return;
    // Leaving the field closes the keyboard, which would cover the verdict.
    field.current?.blur();
    if (!asked.current) return;
    onSignal({ type: 'haptic', kind: view.phase === 'checked' && view.ok ? 'right' : 'wrong' });
    const first = page.current?.querySelector('.PhoneChoice--chosen, .PhoneChoice--right, .PhoneEntry');
    if (first && end.current) reveal(first, end.current);
  }, [shown, !!item]);

  function choose(option: string) {
    if (locked || !onPage || !here()) return;
    if (option === selected) {
      if (performance.now() - chosenAt.current >= SETTLE_MS) check();
      return;
    }
    chosenAt.current = performance.now();
    setGone(selected);
    setProblem(null);
    // A struck choice that is chosen is brought back.
    if (struck.includes(option)) keep(afterChoice({ selected, struck }, option).struck);
    onSignal({ type: 'haptic', kind: 'choose' });
    void sets.type(option);
  }
  /** Strikes a choice out, or brings it back. Struck, the chosen one is no longer chosen. */
  function strike(option: string) {
    if (locked || !onPage || !here()) return;
    const next = afterStrike({ selected, struck }, option, !struck.includes(option));
    keep(next.struck);
    setProblem(null);
    onSignal({ type: 'haptic', kind: 'choose' });
    if (next.selected !== selected) {
      setGone(null);
      void sets.type('');
    }
  }
  function check() {
    if (!item || locked || !onPage || !here()) return;
    const { kind } = item.answer;
    if (!answered) return setProblem({ words: kind === 'choice' ? setText.chooseFirst : setText.typeFirst });
    // A phone keyboard adds a space after a word.
    const given = entry.trim(), grade = gradeAnswer(item.answer, given);
    if (grade.status === 'not-a-number') {
      // It is to be typed again: the field keeps the keyboard.
      field.current?.focus();
      return setProblem({ words: item.answer.kind === 'numeric' ? numberProblem(item.answer.entry, given) : setText.typeFirst });
    }
    setProblem(null);
    void sets.check({ kind, given, ok: grade.status === 'right' });
  }
  /** Next is allowed. */
  const free = (): boolean => onPage && !early() && shown && !unsaved && !ending && here();
  /** Goes on, and says when that is done. Null where Next is not allowed. */
  const goOn = (): Promise<void> | null => free() ? sets.next() : null;
  // From the menu of the page, which takes two taps to reach: no slip is meant for the question before.
  actions.pass = () => {
    if (!item || locked || !onPage || !here()) return;
    setProblem(null);
    void sets.dontKnow(item.answer.kind);
  };
  actions.asked = () => here() ? { item: pick.item, rev: pick.rev } : null;
  // Back takes away what lies on top: the whole question gives way to the paper, and the paper to the page.
  actions.back = (move, by) => {
    // The paper stays where it is when only the pencil is put away.
    const pencil = writing && inking && !calculating && !numbers;
    document.documentElement.style.setProperty('--phone-back', move === 'pull' && !pencil ? String(Math.min(1, Math.max(0, by))) : '0');
    if (move !== 'done') return;
    // The keys of a number go first, as a keyboard does.
    if (numbers) field.current?.blur(); else if (calculating) setCalculating(false); else if (pencil) setInking(false); else setLayer(now => now === 'whole' ? 'paper' : null);
  };
  // The last question of a set that ends has nothing after it to pull in: a swipe across ends the set as Done does.
  useSwipe(page, () => !writing && free() && !(view.phase === 'checked' && view.last && !nextUp), goOn);
  // Before the check a swipe across a choice is for that choice. After it, it is the page's. One that comes as the
  // question does was meant for the one before, as a tap is: a second swipe to go on strikes nothing.
  useStrike(page, () => !writing && !!item && !locked && onPage && !early() && here(), strike);
  const pulled = useArrival(page, !!item || failed || missing);
  useFinish(page);

  const given = shown && view.phase === 'checked' ? view.given : undefined, ok = view.phase === 'checked' && view.ok;
  const grade = given !== undefined && item ? gradeAnswer(item.answer, given) : null;
  // The question may have changed since an old answer. Feedback that goes with the other verdict is not about that answer.
  const feedback = grade && grade.status === (ok ? 'right' : 'wrong') ? grade.feedback : null;
  const answer = item?.answer;

  const words = paper?.lastWords(scratch) ?? null;
  /** Puts something on the page that the chunk holds: at once where it is there, and as soon as it is where it is not. */
  const open = (what: () => void) => { what(); if (!paper) void loadPaper(); };
  return <><div ref={page} class={`PhoneDoc${moved && !pulled ? ' PhoneDoc--in' : ''}${layer === 'whole' ? ' PhoneDoc--low' : ''}${calculating && !writing ? ' PhoneDoc--desk' : ''}`} inert={(writing && !beside) || undefined}>
    <p class="PhoneDoc__announcer" role="status">{given !== undefined ? ok ? setText.right : given === null ? setText.notKnown : setText.wrong : loading ? setText.loading : ''}</p>
    {missing ? <Fault words={nextUp ? nextText.missing : setText.missing} action={nextUp ? setText.next : setText.leave} onAction={() => { if (nextUp) void nextUp.pass(); else onLeave(); }} />
      : failed ? <Fault words={setText.loadFailed} action={trainerText.tryAgain} onAction={retry} other={nextUp ? nextText.another : undefined} onOther={() => { void nextUp?.pass(); }} />
      : loading ? <p class="PhoneDoc__note" aria-hidden="true">{setText.loading}</p> : null}
    {item && answer ? <>
      {item.passage ? <section class="PhoneDoc__passage" aria-label={setText.passage}><Content item={item} id="passage" blocks={item.passage} /></section> : null}
      <div class="PhoneDoc__stem"><Content item={item} id="stem" blocks={item.stem} /></div>
      {answer.kind === 'choice' ? <div class={`PhoneChoices${buttons && !locked ? ' PhoneChoices--strike' : ''}`} role="radiogroup" aria-label={setText.choices} aria-readonly={locked ? 'true' : undefined}>
        {order.map((option, index) => {
          const chosen = option.id === selected, mark = given === undefined ? null : option.correct ? 'right' : chosen ? 'wrong' : null;
          const scope = `${item.id}-option-${option.id}`, said = mark && chosen ? feedback : null, letter = choiceLetter(index);
          // The right answer is shown in full, whatever was thought of it before.
          const out = struck.includes(option.id) && !mark;
          return <div key={option.id} class={`PhoneChoice${chosen ? ' PhoneChoice--chosen' : ''}${mark ? ` PhoneChoice--${mark}` : ''}${out ? ' PhoneChoice--struck' : ''}`} data-option={option.id} onClick={() => choose(option.id)}>
            <div class="PhoneChoice__answer" role="radio" aria-checked={chosen} tabIndex={0} aria-labelledby={out ? `${scope}--letter ${scope}--struck ${scope}--text` : `${scope}--letter ${scope}--text`}
              aria-describedby={mark ? said ? `${scope}--said ${scope}--feedback` : `${scope}--said` : undefined}
              onKeyDown={event => { if (event.key === 'Enter' || event.key === ' ') { event.preventDefault(); if (!event.repeat) choose(option.id); } }}>
              {/* The letter by the place on the screen. A tick or a cross takes its place, and it is still said. */}
              <span class="PhoneChoice__mark" aria-hidden="true">{mark === 'right' ? <Icon icon="check" /> : mark === 'wrong' ? <Icon icon="close" /> : letter}</span>
              <span class="PhoneDoc__hidden" id={`${scope}--letter`}>{letter}</span>
              {/* Said after the letter, as a part of the name, which a screen reader on a phone always says. */}
              {out ? <span id={`${scope}--struck`} hidden>{setText.struck}</span> : null}
              <div class="PhoneChoice__text" id={`${scope}--text`}><Content item={item} id={`option-${option.id}`} blocks={option.content} /></div>
            </div>
            {/* A tap on the button is a tap on its answer: one that follows the choosing at once is the same slip. */}
            {chosen && !locked ? <button type="button" class="PhoneButton PhoneChoice__check" onClick={event => { event.stopPropagation(); choose(option.id); }}>{setText.check}</button>
              : option.id === gone && !locked ? <span class="PhoneButton PhoneChoice__check PhoneChoice__check--gone" aria-hidden="true">{setText.check}</span> : null}
            {/* Strikeout is on: the choice has its button, for a hand that does not swipe and for a screen reader. */}
            {buttons && !locked ? <button type="button" class={`PhoneChoice__strike${out ? ' PhoneChoice__strike--undo' : ''}`} aria-label={fill(out ? setText.bringBack : setText.strikeOut, { letter })}
              onClick={event => { event.stopPropagation(); strike(option.id); }}>{out ? setText.strikeUndo : <Icon icon="strike" />}</button> : null}
            {/* What a screen reader is told takes no room: a card with nothing more to say ends under its answer. */}
            {mark ? <span class="PhoneDoc__hidden" id={`${scope}--said`}>{mark === 'wrong' ? setText.wrong : chosen ? setText.right : setText.rightChoice}</span> : null}
            {said ? <div class="PhoneChoice__said" id={`${scope}--feedback`}><Sentence item={item} id="feedback" words={said} /></div> : null}
          </div>;
        })}
      </div> : <form class={`PhoneEntry${given === undefined ? '' : ok ? ' PhoneEntry--right' : ' PhoneEntry--wrong'}`} noValidate onSubmit={event => { event.preventDefault(); check(); }}>
        <div class="PhoneEntry__line">
          {given === undefined ? null : <span class="PhoneChoice__mark" aria-hidden="true"><Icon icon={ok ? 'check' : 'close'} /></span>}
          <input ref={field} class="PhoneEntry__field" id={`${item.id}-answer`} type="text" aria-label={setText.answer} aria-invalid={problem ? true : undefined} aria-describedby={`${item.id}-answer--help`}
            {...PLAIN_FIELD} inputMode={answer.kind === 'short' ? answer.keyboard : NO_KEYBOARD} onFocus={() => setTyping(true)} onBlur={() => setTyping(false)}
            maxLength={ENTRY_LENGTH} placeholder={setText.answer} value={given === null ? setText.notKnown : entry} readOnly={locked} onInput={event => { setProblem(null); void sets.type(event.currentTarget.value); }} />
          {answer.kind === 'numeric' && answer.unit ? <span class="PhoneEntry__unit">{answer.unit}</span> : null}
          {/* A tap on Check leaves the field what it is: one that was typed in keeps its keyboard until the answer is taken. */}
          {/* While the number's keys are open, Check is on them: it is not said twice. */}
          {locked || numbers ? null : <button type="submit" class="PhoneButton" data-idle={answered ? undefined : ''} onMouseDown={event => event.preventDefault()}>{setText.check}</button>}
        </div>
        <p class="PhoneEntry__help" id={`${item.id}-answer--help`}>
          {problem ? problem.words : given === undefined ? answer.kind === 'short' ? answer.format : null
            : ok ? null : fill(setText.rightAnswer, { answer: answer.kind === 'numeric' ? [minus(answer.accept[0]), answer.unit].filter(Boolean).join(' ') : answer.accept[0] })}
        </p>
        {feedback ? <div class="PhoneEntry__said"><Sentence item={item} id="feedback" words={feedback} /></div> : null}
      </form>}
      {answer.kind === 'choice' && problem ? <p class="PhoneEntry__help" role="status">{problem.words}</p> : null}
      {/* The paper's row, like the top edge of a sheet: it shows the last line where there is work. */}
      {worked ? <div class="PaperRow">
        <button type="button" class="PaperRow__open" aria-label={words ? fill(paperText.open, { line: words }) : undefined} onClick={() => open(() => setLayer('paper'))}>
          <Icon icon="pencil" />{paper && words ? <paper.LastLine lines={scratch} /> : paperText.paper}
        </button>
        {tool ? <button type="button" class="PaperRow__tool" aria-label={setText.calculator} aria-pressed={calculating} onClick={() => open(() => setCalculating(on => !on))}><Icon icon="calculator" /></button> : null}
      </div> : null}
      {given !== undefined ? <section class="PhoneDoc__explanation" aria-label={setText.explanation}>
        <Content item={item} id="explanation" blocks={item.explanation} />
      </section> : null}
      <div role="alert">{unsaved ? <div class="PhoneNotice">
        <p>{setText.unsaved}</p>
        <button type="button" class="PhoneButton PhoneButton--text" onClick={() => { void sets.retry(); }}>{trainerText.tryAgain}</button>
      </div> : null}</div>
      {given !== undefined || saving ? <div ref={end} class="PhoneDoc__end">
        <button type="button" class="PhoneButton" aria-disabled={unsaved || saving || undefined} onClick={() => { void goOn(); }}>
          {saving ? setText.saving : !nextUp && view.phase === 'checked' && view.last ? skillsText.done : setText.next}
        </button>
      </div> : null}
    </> : null}
  </div>
  {!paper ? null : writing && item && (program === 'sat-math' || program === 'bc') ? <paper.Paper program={program} stem={typeset(item.stem)} asked={<Content item={item} id="asked" blocks={item.stem} />} lines={scratch} calculator={tool} calculating={calculating} onCalculator={() => setCalculating(on => !on)} inking={inking} onInking={setInking}
    onWhole={() => { setCalculating(false); setLayer('whole'); }} onTick={tick} onLines={lines => { setScratch(lines); notes.keep(name, { paper: lines }); }} />
    : calculating && (program === 'sat-math' || program === 'bc') ? <paper.CalculatorAlone program={program} onTick={tick} /> : null}
  {numbers ? <div class="PhonePad"><Keys keys={NUMBER_KEYS} columns={4} label={setText.answer} onAct={number} onTick={tick} /></div> : null}</>;
}

/** A question that cannot be shown, and the ways on. */
function Fault({ words, action, onAction, other, onOther }: { words: string; action: string; onAction: () => void; other?: string; onOther?: () => void }) {
  return <>
    <p class="PhoneDoc__note">{words}</p>
    <div class="PhoneDoc__end">
      {other ? <button type="button" class="PhoneButton PhoneButton--text" onClick={onOther}>{other}</button> : null}
      <button type="button" class="PhoneButton" onClick={onAction}>{action}</button>
    </div>
  </>;
}

/** Something short to read between two questions, about the skill that was just missed. It asks nothing, and writes nothing. */
function Reading({ name, piece, nextUp, index, pack, moved, onShown }: {
  name: string; piece: Piece; nextUp: NextUp; index: TrainerIndex; pack: (skill: string) => Promise<TrainerPack>; moved: boolean; onShown: (shown: Shown) => void;
}) {
  const { skill } = piece, { sheet, failed } = useSheet(index, pack, skill);
  const early = useEarly(true);
  const page = useRef<HTMLDivElement>(null);
  const goOn = (): Promise<void> | null => early() ? null : nextUp.sets.next();
  useSwipe(page, () => !early(), goOn);
  const pulled = useArrival(page, sheet !== undefined || failed);
  useLayoutEffect(() => { onShown({ key: name, loaded: false, settled: sheet !== undefined || failed }); }, [sheet !== undefined, failed]);
  useLayoutEffect(() => { window.scrollTo(0, 0); }, []);
  useFinish(page);
  const owner: Owner = { id: `sheet-${skill}`, skill }, what = sheet && shortest(sheet);
  const idea = what && 'idea' in what ? what.idea : null, example = what && 'example' in what ? what.example : null;
  return <div ref={page} class={`PhoneDoc${moved && !pulled ? ' PhoneDoc--in' : ''}`}>
    <p class="PhoneDoc__kicker">{nextText.toRead}</p>
    {!what ? null : idea ? <section aria-label={sheetText.keyIdea}><Content item={owner} id="idea" blocks={idea} /></section>
      : example ? <section aria-label={sheetText.example}>
        <Content item={owner} id="example" blocks={example.prompt} />
        <ol class="PhoneSteps">{example.steps.map((step, k) => <li key={k}>
          <Content item={owner} id={`step-${k + 1}`} blocks={step.do} />
          <div class="PhoneSteps__why"><Sentence item={owner} id={`why-${k + 1}`} words={step.why} /></div>
        </li>)}</ol>
        <div class="PhoneDoc__explanation"><Content item={owner} id="answer" blocks={example.answer} /></div>
      </section> : null}
    {/* One way on, as from an answer: to a question on what was read. */}
    <div class="PhoneDoc__end">
      <button type="button" class="PhoneButton" onClick={() => { void goOn(); }}>{setText.next}</button>
    </div>
  </div>;
}

import type { ComponentChildren } from 'preact';
import { useEffect, useId, useMemo, useRef, useState } from 'preact/hooks';
import { annotationScope, annotationsFor, type AnnotationStore } from '../../annotations';
import { Checkbox, Icon, Pill, Segmented, TextButton, type IconName } from '../../components';
import type { ContentBlock } from '../../content/types';
import type { OptionId } from '../../engine';
import { Blocks } from '../../render';
import { t, text } from '../../text/catalogue';
import {
  blocksOf, categoryTitle, data, domId, filterChoices, filterItems, isFiltered, NO_FILTERS, OPTIONS, questionNotes,
  type NoteView, type Outcome, type ResultFilter, type ReviewFilters, type ReviewItem
} from './model';

/** Fixed attribute values, held in constants so the text-catalogue lint rule sees that they are not words shown. */
const ANY = '';
const RESULT_FIELD = 'review-result';
const UNIT_FIELD = 'review-unit';
const SKILL_FIELD = 'review-skill';
const OUTCOME_ICON: Record<Outcome, IconName> = { correct: 'check', incorrect: 'close', blank: 'unanswered' };
const outcomeText = (outcome: Outcome) =>
  outcome === 'correct' ? text.outcomeCorrect : outcome === 'incorrect' ? text.outcomeIncorrect : text.outcomeBlank;

/** A saved highlight drawn read-only: no keyboard stop, no sheet (the sitting is finished). */
const readOnlyLayer = (store: AnnotationStore, key: string) => ({ ...annotationsFor(store, key), reopen: false });

function OutcomeBadge({ outcome }: { outcome: Outcome }) {
  return <span class={`Outcome Outcome--${outcome}`}><Icon icon={OUTCOME_ICON[outcome]} class="Outcome__icon" />{outcomeText(outcome)}</span>;
}

function Filters({ filters, items, onChange, count }: {
  filters: ReviewFilters; items: readonly ReviewItem[]; onChange: (next: ReviewFilters) => void; count: number;
}) {
  const choices = useMemo(() => filterChoices(items), [items]);
  const results: { value: ResultFilter; label: string }[] = [
    { value: 'all', label: text.reviewAll }, { value: 'wrong', label: text.reviewWrong },
    { value: 'unanswered', label: text.reviewUnanswered }, { value: 'correct', label: text.reviewCorrect },
  ];
  return <div class="ReviewFilters" role="group" aria-labelledby="review-filters-title">
    <h2 class="ReviewFilters__title" id="review-filters-title">{text.reviewFilters}</h2>
    <div class="ReviewFilters__row">
      <Segmented name={RESULT_FIELD} legend={text.reviewResult} options={results} value={filters.result}
        onChange={result => onChange({ ...filters, result })} />
      <div class="ReviewFilters__field">
        <label class="ReviewFilters__label" for={UNIT_FIELD}>{text.reviewUnit}</label>
        <select class="ReviewFilters__select" id={UNIT_FIELD} value={filters.unit ?? ANY}
          onChange={event => onChange({ ...filters, unit: (event.currentTarget as HTMLSelectElement).value || null })}>
          <option value={ANY}>{text.reviewAnyUnit}</option>
          {choices.units.map(unit => <option key={unit} value={unit}>{t('summaryUnit', { unit })}</option>)}
        </select>
      </div>
      <div class="ReviewFilters__field">
        <label class="ReviewFilters__label" for={SKILL_FIELD}>{text.reviewSkill}</label>
        <select class="ReviewFilters__select" id={SKILL_FIELD} value={filters.skill ?? ANY}
          onChange={event => onChange({ ...filters, skill: (event.currentTarget as HTMLSelectElement).value || null })}>
          <option value={ANY}>{text.reviewAnySkill}</option>
          {choices.categories.map(group => <optgroup key={group.category} label={t('categoryName', { category: group.category, title: group.title })}>
            <option value={group.category}>{t('reviewSkillCategory', { category: group.category, title: group.title })}</option>
            {group.skills.map(skill => <option key={skill} value={skill}>{t('summarySkill', { skill })}</option>)}
          </optgroup>)}
        </select>
      </div>
      <div class="ReviewFilters__check">
        <Checkbox checked={filters.marked} onChange={marked => onChange({ ...filters, marked })}>{text.reviewMarked}</Checkbox>
      </div>
      <TextButton variant="link" disabled={!isFiltered(filters)} onClick={() => onChange(NO_FILTERS)}>{text.reviewClear}</TextButton>
    </div>
    <p class="ReviewFilters__count" role="status" data-count={count}>
      {count === 1 ? t('reviewCountOne', { total: items.length }) : t('reviewCount', { count, total: items.length })}
    </p>
  </div>;
}

function Stimulus({ item, store }: { item: ReviewItem; store: AnnotationStore }) {
  const { exam } = item;
  if (item.shared) {
    const { numbers } = item.shared;
    return <section class="ReviewStimulus" aria-labelledby={`review-stimulus-${item.number}`} data-stimulus={item.shared.id}>
      <p class="ReviewStimulus__set">{t('reviewSet', { first: numbers[0], last: numbers[numbers.length - 1] })}</p>
      <h3 class="ReviewStimulus__title" id={`review-stimulus-${item.number}`}>{item.shared.title}</h3>
      <Blocks blocks={item.shared.blocks} scope={domId('review-stimulus', item.shared.id)} exam={exam}
        annotations={readOnlyLayer(store, annotationScope.stimulus(item.shared.id))} />
    </section>;
  }
  if (!item.inline) return null;
  return <section class="ReviewStimulus" aria-label={t('reviewStimulus', { number: item.number })} data-stimulus={item.number}>
    <Blocks blocks={item.inline} scope={domId('review-q', item.number, 'stimulus')} exam={exam}
      annotations={readOnlyLayer(store, annotationScope.inlineStimulus(item.number))} />
  </section>;
}

function OptionRow({ item, letter, store, exam }: { item: ReviewItem; letter: OptionId; store: AnnotationStore; exam: string }) {
  const yours = item.selected === letter;
  const key = item.key === letter;
  const struck = item.eliminated.includes(letter);
  const state = key ? 'key' : yours ? 'wrong' : 'other';
  return <li class={`ReviewOption ReviewOption--${state}${struck ? ' ReviewOption--struck' : ''}`} data-option={letter}>
    <span class="ReviewOption__badge" aria-hidden="true">{letter}</span>
    <div class="ReviewOption__body">
      <p class="ReviewOption__name">{t('reviewOption', { letter })}</p>
      <Blocks blocks={blocksOf(item.question.options[letter])} scope={domId('review-q', item.number, 'choice', letter)} exam={exam}
        class="ReviewOption__text" annotations={readOnlyLayer(store, annotationScope.choice(item.number, letter))} />
      {yours || key || struck ? <ul class="ReviewOption__tags">
        {key ? <li class="Tag Tag--key"><Icon icon="check" class="Tag__icon" />{text.reviewOptionKey}</li> : null}
        {yours ? <li class={key ? 'Tag Tag--yoursRight' : 'Tag Tag--yoursWrong'}>{text.reviewOptionYours}</li> : null}
        {struck ? <li class="Tag Tag--struck"><Icon icon="strike" class="Tag__icon" />{text.reviewOptionStruck}</li> : null}
      </ul> : null}
      <p class="ReviewOption__reason"><span class="ReviewOption__why">{text.reviewReason}</span> {item.reasons[letter]}</p>
    </div>
  </li>;
}

export function Notes({ notes, nested = false }: { notes: NoteView[]; nested?: boolean }) {
  const heading = useId();
  if (!notes.length) return null;
  const Heading = nested ? 'h4' : 'h3';
  return <section class="ReviewNotes" aria-labelledby={heading}>
    <Heading class="ReviewSection__title" id={heading}>{text.reviewNotes}</Heading>
    <ul class="ReviewNotes__list">{notes.map(note => <li key={note.order} class={`ReviewNote ReviewNote--${note.colour}`}>
      <q class="ReviewNote__quote">{note.quote}</q>
      <p class="ReviewNote__text">{note.note || text.reviewNoNote}</p>
    </li>)}</ul>
  </section>;
}

/**
 * One reviewed question, read-only: its number, outcome and saved mark; its unit, topic, LO id and skill, so the
 * student can find the guide section through the study checklist; the stimulus (a set's beside each of its
 * questions); the stem and A–D with the student's selection, the key, strikes and the reason for every option; the
 * answer and key in words; the explanation; and the saved highlights and notes. Nothing here sends a command.
 */
function QuestionReview({ item, store, nav }: { item: ReviewItem; store: AnnotationStore; nav: ComponentChildren }) {
  const { exam } = item;
  const notes = useMemo(() => questionNotes(store, item), [store, item]);
  const beside = !!item.shared || (!!item.inline && item.question.layout === 'split');
  const question = <div class="ReviewQuestion__main">
    {item.inline && !beside ? <Stimulus item={item} store={store} /> : null}
    <Blocks blocks={blocksOf(item.question.stem)} scope={domId('review-q', item.number, 'stem')} exam={exam} class="ReviewQuestion__stem"
      annotations={readOnlyLayer(store, annotationScope.stem(item.number))} />
    <ol class="ReviewOptions">{OPTIONS.map(letter => <OptionRow key={letter} item={item} letter={letter} store={store} exam={exam} />)}</ol>
    <p class="ReviewQuestion__answer" data-answer={item.selected ?? ANY}>
      <span>{t('reviewYourAnswer', { answer: item.selected ?? text.reviewNoAnswer })}</span>
      <span>{t('reviewKey', { key: item.key })}</span>
    </p>
    <section class="ReviewExplanation" aria-labelledby={`review-explanation-${item.number}`}>
      <h3 class="ReviewSection__title" id={`review-explanation-${item.number}`}>{text.reviewExplanation}</h3>
      <Blocks blocks={item.explanation} scope={domId('review-q', item.number, 'explanation')} exam={exam} />
    </section>
    <Notes notes={notes} />
  </div>;
  return <article class="ReviewQuestion" aria-labelledby={`review-q${item.number}-title`} data-question={item.number} data-outcome={item.outcome}>
    <header class="ReviewQuestion__head">
      <div class="ReviewQuestion__heading">
        <h2 class="ReviewQuestion__title" id={`review-q${item.number}-title`}>{t('reviewQuestion', { number: item.number })}</h2>
        <OutcomeBadge outcome={item.outcome} />
        {item.marked ? <span class="ReviewQuestion__marked"><Icon icon="bookmark" filled class="ReviewQuestion__markIcon" />{text.reviewMarkedFlag}</span> : null}
      </div>
      {nav}
    </header>
    <dl class="ReviewAlign">
      <div><dt>{text.reviewUnitLabel}</dt><dd {...data('align', 'unit')}>{item.unit}</dd></div>
      <div><dt>{text.reviewTopicLabel}</dt><dd {...data('align', 'topic')}>{item.topic}</dd></div>
      <div><dt>{text.reviewLoLabel}</dt><dd {...data('align', 'lo')}>{t('reviewLo', { lo: item.lo })}</dd></div>
      <div><dt>{text.reviewSkillLabel}</dt><dd {...data('align', 'skill')}>{t('reviewSkillValue', { skill: item.skill, title: categoryTitle(item.category) })}</dd></div>
    </dl>
    <p class="ReviewAlign__hint">{t('reviewChecklist', { lo: item.lo })}</p>
    {beside ? <div class="ReviewQuestion__split"><Stimulus item={item} store={store} />{question}</div> : question}
  </article>;
}

/** One Tab stop for the matches. Arrows move focus only, so Tab can always continue to the question controls. */
function ReviewList({ shown, at, go }: { shown: ReviewItem[]; at: number; go: (index: number) => void }) {
  const [focused, setFocused] = useState<number | null>(null);
  const move = (event: KeyboardEvent) => {
    if (event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
    const list = event.currentTarget as HTMLOListElement;
    const index = focused ?? at;
    const columns = getComputedStyle(list).gridTemplateColumns.split(' ').length;
    let next: number;
    switch (event.key === 'Unidentified' ? event.code : event.key) {
      case 'ArrowLeft': next = index - 1; break;
      case 'ArrowRight': next = index + 1; break;
      case 'ArrowUp': next = index - columns; break;
      case 'ArrowDown': next = index + columns; break;
      case 'Home': next = 0; break;
      case 'End': next = shown.length - 1; break;
      default: return;
    }
    event.preventDefault();
    list.children[next]?.querySelector('button')?.focus();
  };
  return <nav class="ReviewList" aria-label={text.reviewList} aria-description={text.reviewListKeys}>
    <ol class="ReviewList__items" onKeyDown={move}>{shown.map((entry, index) => <li key={entry.number}>
      <button type="button" class={`ReviewList__item ReviewList__item--${entry.outcome}`} aria-current={index === at ? 'true' : undefined}
        aria-label={t(entry.marked ? 'reviewJumpMarked' : 'reviewJump', { number: entry.number, outcome: outcomeText(entry.outcome) })}
        tabIndex={index === (focused ?? at) ? 0 : -1} onFocus={() => setFocused(index)} onBlur={() => setFocused(null)}
        onClick={() => go(index)}>
        <span class="ReviewList__number">{entry.number}</span>
        <Icon icon={OUTCOME_ICON[entry.outcome]} class="ReviewList__icon" />
        {entry.marked ? <Icon icon="bookmark" filled class="ReviewList__mark" /> : null}
      </button>
    </li>)}</ol>
  </nav>;
}

/**
 * The question review (practice-and-results, Question review): every MCQ in form order by default, filtered by the
 * intersection of Result (Wrong includes blanks), Marked, Unit and Skill. The count shown is the length of the list;
 * Back and Next move within the matches, and Clear filters is offered whenever a filter is set, including when none
 * match. Filtering never changes a score or the saved work.
 */
export function Review({ items, store, filters, onFilters, current, onCurrent }: {
  items: readonly ReviewItem[]; store: AnnotationStore; filters: ReviewFilters; onFilters: (next: ReviewFilters) => void;
  current: number | null; onCurrent: (number: number) => void;
}) {
  const shown = useMemo(() => filterItems(items, filters), [items, filters]);
  const at = Math.max(0, shown.findIndex(item => item.number === current));
  const item = shown[at] ?? null;
  const heading = useRef<HTMLDivElement>(null);
  const moved = useRef(false);
  useEffect(() => {
    if (!moved.current) return;
    moved.current = false;
    heading.current?.focus();
  }, [item?.number]);
  const go = (index: number) => {
    if (index === at) heading.current?.focus();
    else moved.current = true;
    onCurrent(shown[index].number);
  };
  const nav = item ? <div class="ReviewNav">
    <span class="ReviewNav__position" data-position={at + 1}>{t('reviewPosition', { index: at + 1, count: shown.length })}</span>
    {at > 0 ? <Pill variant="secondary" size="nav" onClick={() => go(at - 1)}>{text.reviewBack}</Pill> : null}
    {at < shown.length - 1 ? <Pill variant="primary" size="nav" onClick={() => go(at + 1)}>{text.reviewNext}</Pill> : null}
  </div> : null;
  return <div class="Review">
    <p class="Results__locked">{text.resultsLocked}</p>
    <Filters filters={filters} items={items} onChange={onFilters} count={shown.length} />
    {item ? <div class="Review__body">
      <ReviewList shown={shown} at={at} go={go} />
      <div class="Review__detail" ref={heading} tabIndex={-1} aria-label={t('reviewQuestionLabel', { number: item.number })}>
        <QuestionReview key={item.number} item={item} store={store} nav={nav} />
      </div>
    </div> : <div class="Review__empty">
      <p>{text.reviewNone}</p>
      <Pill variant="outlined" size="nav" onClick={() => onFilters(NO_FILTERS)}>{text.reviewClear}</Pill>
    </div>}
  </div>;
}

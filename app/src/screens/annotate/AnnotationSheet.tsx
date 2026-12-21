import type { Ref } from 'preact';
import { useEffect, useId, useLayoutEffect, useRef, useState } from 'preact/hooks';
import { NOTE_LIMIT, type HighlightStyle } from '../../annotations';
import { Icon, Pill, TextButton } from '../../components';
import { region } from '../../components/focus';
import { t, text } from '../../text/catalogue';
import './AnnotationSheet.css';

type Colour = HighlightStyle['colour'];

/** DEC-48: the palette, in its order, Yellow first as the default. */
export const COLOURS: readonly { colour: Colour; label: string }[] = [
  { colour: 'yellow', label: text.colourYellow },
  { colour: 'blue', label: text.colourBlue },
  { colour: 'pink', label: text.colourPink },
];
const labelOf = (colour: Colour) => COLOURS.find(item => item.colour === colour)?.label ?? colour;

export interface AnnotationSheetProps {
  /** `new` for a provisional highlight, `edit` for a saved one: the title's lead-in and the Delete control (DEC-50). */
  mode: 'new' | 'edit';
  /** The passage, shown in quotes after the lead-in (UI-ANN-06). */
  quote: string;
  style: HighlightStyle;
  note: string;
  onStyle: (style: HighlightStyle) => void;
  onNote: (note: string) => void;
  onSave: () => void;
  /** Cancel, CLOSE and Escape: each discards the draft (DEC-52, UI-ANN-22, UI-ANN-24). */
  onCancel: () => void;
  onDelete?: () => void;
  sheetRef?: Ref<HTMLElement>;
  /**
   * A write that has not settled, or was refused (#452). While `saving`, Save and Delete wait and say so; once
   * `refused`, the sheet says the highlight was not saved and offers `onRetry`. The legacy sitting writes at once and
   * never sets it.
   */
  status?: 'saving' | 'refused';
  onRetry?: () => void;
}

const keyIs = (event: KeyboardEvent, ...names: string[]) => names.some(name => event.key === name || event.code === name);

/**
 * The colour control (UI-ANN-25, DEC-48): a round swatch of the current colour in a thin dark ring. It opens a small
 * menu of the three colours; choosing one closes the menu, updates the swatch and returns focus to it. Up, Down,
 * Left, Right, Home and End move between colours; Escape closes the menu alone.
 */
function ColourControl({ colour, onColour }: { colour: Colour; onColour: (colour: Colour) => void }) {
  const [open, setOpen] = useState(false);
  const wrapper = useRef<HTMLSpanElement>(null);
  const swatch = useRef<HTMLButtonElement>(null);
  const menu = useRef<HTMLDivElement>(null);
  const menuId = useId();
  useLayoutEffect(() => {
    if (!open || !menu.current) return;
    menu.current.querySelector<HTMLElement>('[aria-checked="true"]')?.focus();
  }, [open]);
  useEffect(() => {
    if (!open) return undefined;
    const outside = (event: PointerEvent) => { if (!wrapper.current?.contains(event.target as Node)) setOpen(false); };
    document.addEventListener('pointerdown', outside, true);
    return () => document.removeEventListener('pointerdown', outside, true);
  }, [open]);
  const close = () => { setOpen(false); swatch.current?.focus(); };
  const onKeyDown = (event: KeyboardEvent) => {
    const items = Array.from(menu.current?.querySelectorAll<HTMLElement>('[role="menuitemradio"]') ?? []);
    const at = items.indexOf(document.activeElement as HTMLElement);
    const go = (index: number) => { event.preventDefault(); items[(index + items.length) % items.length]?.focus(); };
    if (keyIs(event, 'ArrowDown', 'ArrowRight')) go(at + 1);
    else if (keyIs(event, 'ArrowUp', 'ArrowLeft')) go(at - 1);
    else if (keyIs(event, 'Home')) go(0);
    else if (keyIs(event, 'End')) go(items.length - 1);
    else if (keyIs(event, 'Escape')) { event.preventDefault(); event.stopPropagation(); close(); }
    else if (keyIs(event, 'Tab')) setOpen(false);
  };
  return <span class="AnnotationSheet__control" ref={wrapper}>
    <button type="button" ref={swatch} class={`AnnotationSheet__swatch AnnotationSheet__swatch--${colour}`}
      aria-label={t('highlightColourIs', { colour: labelOf(colour) })} aria-haspopup="menu" aria-expanded={open}
      aria-controls={open ? menuId : undefined} onClick={() => setOpen(!open)} />
    <span class="AnnotationSheet__caption" aria-hidden="true">{text.highlightColour}</span>
    {open ? <div ref={menu} id={menuId} class="AnnotationSheet__palette" role="menu" aria-label={text.highlightColours} onKeyDown={onKeyDown}>
      {COLOURS.map(item => <button type="button" key={item.colour} role="menuitemradio" tabIndex={-1}
        aria-checked={item.colour === colour} class="AnnotationSheet__option" data-colour={item.colour}
        onClick={() => { onColour(item.colour); close(); }}>
        <span class={`AnnotationSheet__chip AnnotationSheet__swatch--${item.colour}`} aria-hidden="true" />
        <span class="AnnotationSheet__optionLabel">{item.label}</span>
      </button>)}
    </div> : null}
  </span>;
}

/**
 * The annotation sheet (#85): full width at the bottom of the frame, over the footer and without a scrim (UI-ANN-02,
 * UI-ANN-17). A dark title bar 44 px tall (UI-ANN-03, UI-ANN-04) names the action and quotes the passage at the left
 * and holds CLOSE at the right (UI-ANN-06, UI-ANN-21). The light body (UI-ANN-05) has, from one left edge 168 px in
 * (UI-ANN-11): the colour swatch and the underline toggle (UI-ANN-25, UI-ANN-26, DEC-48, DEC-49), the notes box
 * (UI-ANN-08, 250 characters by DEC-51), then Save, Cancel and, for a saved highlight only, the red Delete (UI-ANN-09,
 * UI-ANN-22, DEC-50).
 *
 * It is a non-modal dialog: it takes focus in the notes box when it opens, every control is reachable with Tab, and
 * Escape anywhere in it discards the draft like Cancel (DEC-52). It draws its props and owns only whether the colour
 * menu is open, so Section I and Section II share it.
 */
export function AnnotationSheet({ mode, quote, style, note, onStyle, onNote, onSave, onCancel, onDelete, sheetRef, status, onRetry }: AnnotationSheetProps) {
  const saving = status === 'saving';
  const titleId = useId();
  const notes = useRef<HTMLTextAreaElement>(null);
  useLayoutEffect(() => { notes.current?.focus(); }, []);
  return <section ref={sheetRef} class="AnnotationSheet" role="dialog" aria-labelledby={titleId} data-mode={mode} {...region('sheet')}
    onKeyDown={(event: KeyboardEvent) => { if (!event.defaultPrevented && keyIs(event, 'Escape')) { event.preventDefault(); onCancel(); } }}>
    <div class="AnnotationSheet__title">
      <h2 class="AnnotationSheet__heading" id={titleId}>
        <span class="AnnotationSheet__lead">{mode === 'new' ? text.sheetNew : text.sheetEdit}</span>
        {' '}
        <span class="AnnotationSheet__quote">{t('sheetQuote', { quote })}</span>
      </h2>
      <button type="button" class="AnnotationSheet__close" onClick={onCancel}>
        <span class="AnnotationSheet__closeLabel">{text.close}</span>
        <Icon icon="close" class="AnnotationSheet__closeIcon" />
      </button>
    </div>
    <div class="AnnotationSheet__body">
      <div class="AnnotationSheet__styles">
        <ColourControl colour={style.colour} onColour={colour => onStyle({ ...style, colour })} />
        <span class="AnnotationSheet__control">
          <button type="button" class={style.underline ? 'AnnotationSheet__underline AnnotationSheet__underline--on' : 'AnnotationSheet__underline'}
            aria-pressed={style.underline} aria-label={text.underline} onClick={() => onStyle({ ...style, underline: !style.underline })}>
            <Icon icon="underline" class="AnnotationSheet__glyph" />
          </button>
          <span class="AnnotationSheet__caption" aria-hidden="true">{text.underline}</span>
        </span>
      </div>
      <textarea ref={notes} class="AnnotationSheet__notes" aria-label={text.note} maxLength={NOTE_LIMIT} value={note}
        onInput={(event: Event) => onNote((event.currentTarget as HTMLTextAreaElement).value.slice(0, NOTE_LIMIT))} />
      <div class="AnnotationSheet__actions">
        {/* While a write is outstanding the buttons keep their place and focus, and wait (#452). */}
        <Pill variant="primary" size="save" disabled={saving} onClick={onSave}>{saving ? text.sheetSaving : text.save}</Pill>
        <span class="AnnotationSheet__cancel"><TextButton onClick={onCancel}>{text.cancel}</TextButton></span>
        {mode === 'edit' && onDelete ? <TextButton variant="danger" disabled={saving} onClick={onDelete}>{text.deleteHighlight}</TextButton> : null}
        {status === 'refused' ? <span class="AnnotationSheet__refused" role="alert">
          <Icon icon="warning" class="AnnotationSheet__refusedIcon" />
          <span>{text.sheetRefused}</span>
          {onRetry ? <TextButton variant="underlined" onClick={onRetry}>{text.planRetry}</TextButton> : null}
        </span> : null}
      </div>
    </div>
  </section>;
}

/**
 * DEC-47: the hint when Annotate is used without usable selected text (or, under DEC-51, at the attempt's limit). The
 * live region is always present so a message placed in it is announced; the box shows only while it has one.
 */
export function AnnotateHint({ message }: { message: string | null }) {
  return <div class={message ? 'AnnotateHint AnnotateHint--shown' : 'AnnotateHint'} role="status">{message}</div>;
}

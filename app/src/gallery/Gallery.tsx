import type { ComponentChildren } from 'preact';
import { useRef, useState } from 'preact/hooks';
import { icons } from '../assets/generated/icons';
import { Checkbox, Dialog, Icon, ICON_NAMES, IconButton, LineReaderMask, Menu, Pill, Popover, PopoverAnchor, Scrim, Separator, TextButton, ToolButton,
  useLineReader, type ForcedState, type MenuItem, type PillSize, type PillVariant } from '../components';
import { SEPARATOR, TOKENS } from '../styles/tokens';
import { galleryText as text } from '../text/gallery';

type Column = { key: string; label: string; state?: ForcedState; disabled?: boolean };
const DEFAULT: Column = { key: 'default', label: text.stateDefault };
const HOVER: Column = { key: 'hover', label: text.stateHover, state: 'hover' };
const FOCUS: Column = { key: 'focus', label: text.stateFocus, state: 'focus' };
const PRESSED: Column = { key: 'pressed', label: text.statePressed, state: 'pressed' };
const DISABLED: Column = { key: 'disabled', label: text.stateDisabled, disabled: true };
const STATES = [DEFAULT, HOVER, FOCUS, PRESSED, DISABLED];

function Section({ id, title, note, children }: { id: string; title: string; note?: string; children?: ComponentChildren }) {
  return <section class="Gallery__section" id={id} aria-labelledby={`${id}-title`}>
    <h2 class="Gallery__heading" id={`${id}-title`}>{title}</h2>
    {note ? <p class="Gallery__note">{note}</p> : null}
    {children}
  </section>;
}

/** Rows of one primitive, one column per state; each cell's id is `<row>-<state>` for the browser tests. */
function Matrix<Row extends { key: string; label: string }>({ id, rows, columns, render, dark = false }: {
  id: string; rows: Row[]; columns: Column[]; render: (row: Row, column: Column) => ComponentChildren; dark?: boolean;
}) {
  return <div class={`Gallery__matrix${dark ? ' Gallery__matrix--dark' : ''}`} role="table" aria-labelledby={`${id}-title`}>
    <div class="Gallery__row Gallery__row--head" role="row">
      <span class="Gallery__rowLabel" role="columnheader">{text.variant}</span>
      {columns.map(column => <span class="Gallery__colLabel" role="columnheader" key={column.key}>{column.label}</span>)}
    </div>
    {rows.map(row => <div class="Gallery__row" role="row" key={row.key}>
      <span class="Gallery__rowLabel" role="rowheader">{row.label}</span>
      {columns.map(column => <div class="Gallery__cell" role="cell" id={`${id}-${row.key}-${column.key}`} key={column.key}>{render(row, column)}</div>)}
    </div>)}
  </div>;
}

const isColour = (value: string) => /^#[0-9a-f]{6}$/i.test(value) || value.startsWith('rgb(');

function Tokens() {
  const colours = TOKENS.filter(token => isColour(token.value));
  const sizes = TOKENS.filter(token => !isColour(token.value) && !token.name.startsWith('--font-') && !token.name.startsWith('--shadow-'));
  return <>
    <Section id="tokens" title={text.tokensTitle} note={text.tokensNote}>
      <ul class="Gallery__swatches">{colours.map(token => <li class="Gallery__swatch" key={token.name}>
        <svg class="Gallery__chip" viewBox="0 0 40 40" aria-hidden="true" focusable="false"><rect class="Gallery__chipBack" width="40" height="40" /><rect class="Gallery__chipBack Gallery__chipBack--dark" y="28" width="40" height="12" /><rect width="40" height="40" fill={token.value} /></svg>
        <code class="Gallery__tokenName">{token.name}</code>
        <span class="Gallery__tokenValue">{token.value}</span>
        <span class="Gallery__tokenIds">{token.ids.join(' · ')}</span>
      </li>)}</ul>
    </Section>
    <Section id="type" title={text.typeTitle} note={text.typeNote}>
      <div class="Gallery__type">
        <div class="Gallery__typeRole" id="type-ui">
          <h3 class="Gallery__subheading">{text.typeUi}</h3>
          <p class="Gallery__typeSample Gallery__typeSample--ui400">{text.weightRegular} · {text.typeSampleUi}</p>
          <p class="Gallery__typeSample Gallery__typeSample--ui500">{text.weightMedium} · {text.typeSampleUi}</p>
          <p class="Gallery__typeSample Gallery__typeSample--ui700">{text.weightBold} · {text.typeSampleUi}</p>
          <p class="Gallery__typeSample Gallery__typeSample--ui400">{text.typeSampleGreek}</p>
        </div>
        <div class="Gallery__typeRole" id="type-reading">
          <h3 class="Gallery__subheading">{text.typeReading}</h3>
          <p class="Gallery__typeSample Gallery__typeSample--reading400">{text.typeSampleReading}</p>
          <p class="Gallery__typeSample Gallery__typeSample--reading400i">{text.styleItalic} · {text.typeSampleReading}</p>
          <p class="Gallery__typeSample Gallery__typeSample--reading700">{text.weightBold} · {text.typeSampleReading}</p>
          <p class="Gallery__typeSample Gallery__typeSample--reading700i">{text.weightBold} {text.styleItalic} · {text.typeSampleGreek}</p>
          <p class="Gallery__typeSample Gallery__typeSample--reading400">{text.typeSampleMath}</p>
        </div>
        <div class="Gallery__typeRole" id="type-code">
          <h3 class="Gallery__subheading">{text.typeCode}</h3>
          <p class="Gallery__typeSample Gallery__typeSample--code400"><code class="Gallery__codeChip">{text.typeSampleCode}</code></p>
          <p class="Gallery__typeSample Gallery__typeSample--code700"><code class="Gallery__codeChip">{text.typeSampleCode}</code></p>
        </div>
      </div>
    </Section>
    <Section id="sizes" title={text.sizesTitle} note={text.sizesNote}>
      <div class="Gallery__tableWrap">
        <table class="Gallery__table">
          <thead><tr><th>{text.tokenName}</th><th>{text.tokenValue}</th><th>{text.tokenSource}</th><th>{text.tokenUse}</th></tr></thead>
          <tbody>{sizes.map(token => <tr key={token.name}>
            <td><code>{token.name}</code></td><td>{token.value}</td><td>{token.ids.join(', ')}</td><td>{token.note}</td>
          </tr>)}</tbody>
        </table>
      </div>
    </Section>
  </>;
}

function Icons() {
  return <Section id="icons" title={text.iconsTitle} note={text.iconsNote}>
    <ul class="Gallery__icons">{ICON_NAMES.map(name => <li class="Gallery__icon" id={`icon-${name}`} key={name}>
      <span class="Gallery__iconLarge"><Icon icon={name} filled={name === 'bookmark' || name === 'location' || name === 'flag'} /></span>
      <span class="Gallery__iconSmall"><Icon icon={name} /></span>
      <code class="Gallery__iconName">{name}</code>
      <span class="Gallery__iconNote">{icons[name].note}</span>
    </li>)}</ul>
  </Section>;
}

const PILL_ROWS: { key: PillVariant; label: string; size: PillSize; text: string; icon?: 'chevron-up' }[] = [
  { key: 'primary', label: text.pillPrimary, size: 'nav', text: text.next },
  { key: 'secondary', label: text.pillSecondary, size: 'hide', text: text.hide },
  { key: 'outlined', label: text.pillOutlined, size: 'review', text: text.review },
  { key: 'dark', label: text.pillDark, size: 'question', text: text.questionPill, icon: 'chevron-up' },
  { key: 'attention', label: text.pillAttention, size: 'close', text: text.close },
  { key: 'on-dark', label: text.pillOnDark, size: 'break', text: text.skipBreak },
];
const PILL_SIZES: { key: PillSize; variant: PillVariant; label: string }[] = [
  { key: 'nav', variant: 'primary', label: text.next }, { key: 'nav', variant: 'primary', label: text.back },
  { key: 'question', variant: 'dark', label: text.questionPill }, { key: 'hide', variant: 'secondary', label: text.show },
  { key: 'review', variant: 'outlined', label: text.review }, { key: 'close', variant: 'attention', label: text.close },
  { key: 'save', variant: 'primary', label: text.save }, { key: 'resume', variant: 'attention', label: text.resumeTesting },
  { key: 'break', variant: 'attention', label: text.resume },
];

function Pills() {
  return <Section id="pills" title={text.pillsTitle} note={text.pillsNote}>
    <Matrix id="pills" rows={PILL_ROWS.filter(row => row.key !== 'on-dark')} columns={STATES} render={(row, column) =>
      <Pill variant={row.key} size={row.size} state={column.state} disabled={column.disabled} iconAfter={row.icon}>{row.text}</Pill>} />
    <Matrix id="pills-dark" dark rows={PILL_ROWS.filter(row => row.key === 'on-dark')} columns={STATES} render={(row, column) =>
      <Pill variant={row.key} size={row.size} state={column.state} disabled={column.disabled}>{row.text}</Pill>} />
    <h3 class="Gallery__subheading">{text.pillSizesTitle}</h3>
    <div class="Gallery__flow" id="pill-sizes">{PILL_SIZES.map((pill, index) =>
      <span class="Gallery__sized" id={`pill-size-${pill.key}-${index}`} key={index}>
        <Pill variant={pill.variant} size={pill.key} iconAfter={pill.key === 'question' ? 'chevron-up' : undefined}>{pill.label}</Pill>
      </span>)}</div>
  </Section>;
}

function TextButtons() {
  const rows = [
    { key: 'plain', label: text.textPlain }, { key: 'toggle', label: text.textToggle }, { key: 'underlined', label: text.textUnderlined },
    { key: 'link', label: text.textLink }, { key: 'danger', label: text.textDanger },
  ];
  return <Section id="text-buttons" title={text.textButtonsTitle} note={text.textButtonsNote}>
    <Matrix id="text" rows={rows} columns={STATES} render={(row, column) => {
      const common = { state: column.state, disabled: column.disabled };
      if (row.key === 'plain') return <TextButton {...common} iconAfter="chevron-down">{text.directions}</TextButton>;
      if (row.key === 'toggle') return <TextButton {...common} icon="bookmark" iconFilled pressed>{text.markForReview}</TextButton>;
      if (row.key === 'underlined') return <TextButton {...common} variant="underlined">{text.undo}</TextButton>;
      if (row.key === 'link') return <TextButton {...common} variant="link">{text.returnToSection}</TextButton>;
      return <TextButton {...common} variant="danger">{text.deleteHighlight}</TextButton>;
    }} />
    <div class="Gallery__flow" id="mark-unmarked"><TextButton icon="bookmark" pressed={false}>{text.markForReview}</TextButton></div>
  </Section>;
}

function ToolButtons() {
  const columns = [DEFAULT, HOVER, FOCUS, PRESSED, DISABLED, { key: 'open', label: text.stateOpen }, { key: 'muted', label: text.stateMuted }];
  const rows = [{ key: 'annotate', label: text.annotate }, { key: 'more', label: text.more }];
  return <Section id="tool-buttons" title={text.toolTitle} note={text.toolNote}>
    <Matrix id="tool" rows={rows} columns={columns} render={(row, column) => {
      if (row.key === 'annotate' && column.key === 'open') return null;
      if (row.key === 'more' && column.key === 'muted') return null;
      return <ToolButton icon={row.key === 'annotate' ? 'pencil' : 'more'} state={column.state} disabled={column.disabled} open={column.key === 'open'} muted={column.key === 'muted'}>
        {row.key === 'annotate' ? text.annotate : text.more}</ToolButton>;
    }} />
  </Section>;
}

function IconButtons() {
  const rows = [{ key: 'plain', label: text.iconPlain }, { key: 'off', label: text.iconToggleOff }, { key: 'on', label: text.iconToggleOn }, { key: 'choice', label: text.iconChoice }];
  return <Section id="icon-buttons" title={text.iconButtonsTitle} note={text.iconButtonsNote}>
    <Matrix id="iconbutton" rows={rows} columns={STATES} render={(row, column) => {
      const common = { state: column.state, disabled: column.disabled };
      if (row.key === 'plain') return <IconButton {...common} icon="close" size="close" label={text.close} />;
      if (row.key === 'choice') return <IconButton {...common} icon="strike" size="choice" label={text.eliminate} />;
      return <IconButton {...common} icon="eliminator" variant="toggle" size="eliminator" pressed={row.key === 'on'} label={text.eliminator} />;
    }} />
  </Section>;
}

function Checkboxes() {
  const rows = [{ key: 'unchecked', label: text.stateUnchecked }, { key: 'checked', label: text.stateChecked }];
  return <Section id="checkbox" title={text.checkboxTitle} note={text.checkboxNote}>
    <Matrix id="checkbox" rows={rows} columns={STATES} render={(row, column) =>
      <Checkbox checked={row.key === 'checked'} state={column.state} disabled={column.disabled}>{text.checkboxLabel}</Checkbox>} />
  </Section>;
}

const colourToken = (index: number) => `--sep-colour-${index + 1}`;

function Separators() {
  return <Section id="separator" title={text.separatorTitle} note={text.separatorNote}>
    <h3 class="Gallery__subheading">{text.separatorBand}</h3>
    <div class="Gallery__sepBand" id="separator-band"><Separator placement="band" /></div>
    <h3 class="Gallery__subheading">{text.separatorBar}</h3>
    <div class="Gallery__sepBar" id="separator-bar"><Separator placement="bar" /></div>
    <h3 class="Gallery__subheading">{text.separatorRhythm}</h3>
    <ol class="Gallery__rhythm" id="separator-rhythm">{SEPARATOR.colours.map((colour, index) => <li key={colour}>
      <span class={`Gallery__rhythmDash Gallery__rhythmDash--${index + 1}`} />
      <code>{colourToken(index)}</code> {colour} · {SEPARATOR.rhythm[index * 2]} + {SEPARATOR.rhythm[index * 2 + 1]}
    </li>)}</ol>
    <h3 class="Gallery__subheading">{text.separatorFrame}</h3>
    <div class="Gallery__frame" id="separator-frame">
      <div class="Gallery__frameHeader">{text.frameHeader}</div>
      <Separator placement="band" />
      <div class="Gallery__frameContent">
        <div class="Gallery__frameColumn">
          <div class="Gallery__frameBar">{text.frameQuestionBar}</div>
          <Separator placement="bar" />
          <p class="Gallery__frameText">{text.frameContent}</p>
        </div>
      </div>
      <Separator placement="band" />
      <div class="Gallery__frameFooter">{text.frameFooter}</div>
    </div>
  </Section>;
}

function FocusRing() {
  return <Section id="focus" title={text.focusTitle} note={text.focusNote}>
    <div class="Gallery__flow" id="focus-samples">
      <Pill state="focus">{text.next}</Pill>
      <Pill variant="dark" size="question" state="focus" iconAfter="chevron-up">{text.questionPill}</Pill>
      <TextButton state="focus" iconAfter="chevron-down">{text.directions}</TextButton>
      <ToolButton icon="more" state="focus">{text.more}</ToolButton>
      <IconButton icon="eliminator" variant="toggle" size="eliminator" state="focus" label={text.eliminator} />
      <div class="Gallery__region is-focus" id="focus-region">{text.focusRegion}</div>
    </div>
  </Section>;
}

function PopoverSamples() {
  return <Section id="popover" title={text.popoverTitle} note={text.popoverNote}>
    <div class="Gallery__popovers">
      <div class="Gallery__popoverStage Gallery__popoverStage--above" id="popover-above">
        <p class="Gallery__caption">{text.popoverAbove}</p>
        <PopoverAnchor>
          <Popover placement="above" label={text.popoverTitleSample}>
            <p class="Gallery__popoverTitle">{text.popoverTitleSample}</p>
            <p class="Gallery__popoverBody">{text.popoverBody}</p>
            <Pill variant="outlined" size="review">{text.review}</Pill>
          </Popover>
          <Pill variant="dark" size="question" iconAfter="chevron-down">{text.questionPill}</Pill>
        </PopoverAnchor>
      </div>
      <div class="Gallery__popoverStage Gallery__popoverStage--below" id="popover-below">
        <p class="Gallery__caption">{text.popoverBelow}</p>
        <PopoverAnchor>
          <TextButton iconAfter="chevron-up">{text.directions}</TextButton>
          <Popover placement="below" label={text.directions}>
            <p class="Gallery__popoverBody">{text.popoverBody}</p>
            <Pill variant="attention" size="close">{text.close}</Pill>
          </Popover>
        </PopoverAnchor>
      </div>
    </div>
  </Section>;
}

const menuItems = (states: Partial<Record<string, ForcedState>> = {}, onSelect?: () => void): MenuItem[] => [
  { id: 'help', icon: 'help', label: text.help }, { id: 'shortcuts', icon: 'keyboard', label: text.shortcuts },
  { id: 'assistive', icon: 'accessibility', label: text.assistive }, { id: 'break', icon: 'break', label: text.unscheduledBreak },
  { id: 'exit', icon: 'exit', label: text.exitExam },
].map(item => ({ ...item, icon: item.icon as MenuItem['icon'], state: states[item.id], onSelect }));

function MenuSamples() {
  return <Section id="menu" title={text.menuTitle} note={text.menuNote}>
    <div class="Gallery__menuStage" id="menu-static">
      <PopoverAnchor>
        <ToolButton icon="more" open aria-haspopup="menu">{text.more}</ToolButton>
        <Menu label={text.menuLabel} items={menuItems({ shortcuts: 'hover', assistive: 'focus', break: 'pressed' }).map(item => item.id === 'exit' ? { ...item, disabled: true } : item)} />
      </PopoverAnchor>
    </div>
  </Section>;
}

function DialogBody({ checked, onCheck }: { checked: boolean; onCheck?: (value: boolean) => void }) {
  return <>
    <p>{text.sampleDialogBody}</p>
    <Checkbox checked={checked} onChange={onCheck}>{text.sampleDialogCheckbox}</Checkbox>
  </>;
}

function DialogSamples() {
  const actions = (checked: boolean) => <>
    <TextButton variant="link">{text.returnToSection}</TextButton>
    <Pill disabled={!checked}>{text.endSection}</Pill>
  </>;
  return <Section id="dialog" title={text.dialogTitle} note={text.dialogNote}>
    <div class="Gallery__dialogs">
      <div class="Gallery__dialogStage" id="dialog-static-unchecked">
        <p class="Gallery__caption">{text.dialogUnchecked}</p>
        <Dialog inline title={text.sampleDialogTitle} closeLabel={text.close} icon="warning" onClose={() => undefined} actions={actions(false)}><DialogBody checked={false} /></Dialog>
      </div>
      <div class="Gallery__dialogStage" id="dialog-static-checked">
        <p class="Gallery__caption">{text.dialogChecked}</p>
        <Dialog inline title={text.sampleDialogTitle} closeLabel={text.close} icon="warning" onClose={() => undefined} actions={actions(true)}><DialogBody checked /></Dialog>
      </div>
    </div>
    <h3 class="Gallery__subheading">{text.scrimTitle}</h3>
    <div class="Gallery__scrims">
      <div class="Gallery__scrimStage" id="scrim-panel"><span class="Gallery__caption">{text.scrimPanel}</span><Scrim variant="panel" contained /></div>
      <div class="Gallery__scrimStage" id="scrim-dialog"><span class="Gallery__caption">{text.scrimDialog}</span><Scrim variant="dialog" contained /></div>
    </div>
  </Section>;
}

/** One reading pane with its own line reader, as each pane of the split layout (B1.4) and of Section II will have. */
function ReaderPane({ id, label, on, onActivate }: { id: string; label: string; on: boolean; onActivate: () => void }) {
  const pane = useRef<HTMLDivElement>(null);
  const top = useLineReader(pane, on);
  return <div class="Gallery__readerStage" id={id}>
    <div ref={pane} class="Gallery__readerPane" role="region" aria-label={label} tabIndex={0} onPointerEnter={onActivate} onFocus={onActivate}>
      {[0, 1, 2].map(index => <p key={index}>{text.readerSample}</p>)}
    </div>
    {top === null ? null : <LineReaderMask top={top} />}
  </div>;
}

/** The line reader over two panes: the active pane alone is dimmed (DEC-53). */
function LineReaderSample() {
  const [active, setActive] = useState<'left' | 'right'>('left');
  return <Section id="line-reader" title={text.readerTitle} note={text.readerNote}>
    <div class="Gallery__readerSplit">
      <ReaderPane id="line-reader-left" label={text.readerLeft} on={active === 'left'} onActivate={() => setActive('left')} />
      <ReaderPane id="line-reader-right" label={text.readerRight} on={active === 'right'} onActivate={() => setActive('right')} />
    </div>
  </Section>;
}

function LiveSamples() {
  const [dialogOpen, setDialogOpen] = useState(false);
  const [checked, setChecked] = useState(false);
  const [menuOpen, setMenuOpen] = useState(false);
  const [popoverOpen, setPopoverOpen] = useState(false);
  const [marked, setMarked] = useState(false);
  const [eliminating, setEliminating] = useState(false);
  const more = useRef<HTMLButtonElement>(null);
  const pill = useRef<HTMLButtonElement>(null);
  const closeDialog = () => { setDialogOpen(false); setChecked(false); };
  const closeMenu = () => { setMenuOpen(false); more.current?.focus(); };
  const closePopover = () => { setPopoverOpen(false); pill.current?.focus(); };
  return <Section id="live" title={text.liveTitle} note={text.liveNote}>
    <div class="Gallery__live">
      <span id="live-dialog"><Pill variant="primary" size="resume" aria-haspopup="dialog" onClick={() => setDialogOpen(true)}>{text.liveDialogButton}</Pill></span>
      <span id="live-popover"><PopoverAnchor>
        {popoverOpen ? <Popover placement="above" label={text.popoverTitleSample} onDismiss={closePopover}>
          <p class="Gallery__popoverTitle">{text.popoverTitleSample}</p>
          <Pill variant="outlined" size="review" onClick={closePopover}>{text.review}</Pill>
        </Popover> : null}
        <Pill variant="dark" size="question" buttonRef={pill} aria-expanded={popoverOpen} iconAfter={popoverOpen ? 'chevron-down' : 'chevron-up'}
          onClick={() => setPopoverOpen(open => !open)}>{text.questionPill}</Pill>
      </PopoverAnchor></span>
      <span id="live-mark"><TextButton icon="bookmark" iconFilled={marked} pressed={marked} onClick={() => setMarked(value => !value)}>{text.markForReview}</TextButton></span>
      <span id="live-eliminator"><IconButton icon="eliminator" variant="toggle" size="eliminator" pressed={eliminating} label={text.eliminator} onClick={() => setEliminating(value => !value)} /></span>
      <span id="live-more"><PopoverAnchor>
        <ToolButton icon="more" open={menuOpen} buttonRef={more} aria-haspopup="menu" onClick={() => setMenuOpen(open => !open)}>{text.more}</ToolButton>
        {menuOpen ? <Menu label={text.menuLabel} autoFocus items={menuItems({}, closeMenu)} onDismiss={closeMenu} /> : null}
      </PopoverAnchor></span>
      <label class="Gallery__field" id="live-field"><span>{text.liveTypingField}</span><input class="Gallery__input" type="text" /></label>
    </div>
    {dialogOpen ? <Dialog title={text.sampleDialogTitle} closeLabel={text.close} icon="warning" onClose={closeDialog} actions={<>
      <TextButton variant="link" onClick={closeDialog}>{text.returnToSection}</TextButton>
      <Pill disabled={!checked} onClick={closeDialog}>{text.endSection}</Pill>
    </>}><DialogBody checked={checked} onCheck={setChecked} /></Dialog> : null}
  </Section>;
}

export function Gallery() {
  return <main class="Gallery">
    <header class="Gallery__masthead">
      <p class="Gallery__eyebrow">{text.devNote}</p>
      <h1 class="Gallery__title">{text.title}</h1>
      <p class="Gallery__intro">{text.intro}</p>
    </header>
    <Separator placement="band" />
    <div class="Gallery__body">
      <Tokens />
      <Icons />
      <Pills />
      <TextButtons />
      <ToolButtons />
      <IconButtons />
      <Checkboxes />
      <Separators />
      <FocusRing />
      <PopoverSamples />
      <MenuSamples />
      <DialogSamples />
      <LineReaderSample />
      <LiveSamples />
    </div>
  </main>;
}

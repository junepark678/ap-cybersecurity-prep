/**
 * The design tokens (#73). Every colour, type role, size and spacing value of the certified UI specs and the #21
 * rulings that the interface draws, each traced to the requirement or decision it comes from. `pnpm gen` writes
 * `tokens.css` from this list (one custom property per entry, its ids in a comment) and the gallery prints the
 * same list as a table; `tokens.test.ts` checks every id against `specs/ui` and every measured value against its
 * requirement's tolerance.
 *
 * Ids: `UI-<AREA>-nn` (requirements-*.yaml), `DEC-nn` (decisions.md) or `R2` (the separator ruling). An entry marked
 * `own` is our design for a state the specs leave open; it cites the requirement that leaves it open.
 */
export type Token = { name: `--${string}`; value: string; ids: string[]; note: string; own?: true };

/**
 * Ruling R2: our multicolour dashed separator (UI-SEP-01, UI-SEP-02). The colour sequence and the dash rhythm are
 * ours. The rhythm is given in px at the 1920 px reference band, where one period is 96 px; a separator draws a
 * whole number of periods across its container, so every dash and gap scales with the container's width.
 */
export const SEPARATOR = {
  thickness: 2,
  colours: ['#0e7c86', '#e2a21b', '#d4523d', '#4a4fb0', '#3e9a4b'],
  /** dash, gap, dash, gap, ... in px of the 96 px reference period; one dash per colour, in colour order. */
  rhythm: [28, 4, 10, 4, 18, 4, 6, 4, 14, 4],
  /** Periods across a full-width band (header and footer rules) and across the 664 px question bar. */
  periods: { band: 20, bar: 7 },
  referenceWidth: 1920,
} as const;

const px = (value: number) => `${value}px`;

const tokenList = (): Token[] => [
  // ----------------------------------------------------------------------------------------------- colours
  { name: '--colour-page', value: '#ffffff', ids: ['UI-FRAME-02'], note: 'Page background, edge to edge' },
  { name: '--colour-ink', value: '#1c1c1c', ids: ['UI-TYPE-05', 'UI-TIMER-03', 'UI-QBAR-03', 'UI-FOOT-03'], note: 'Primary text, number box, timer digits, question pill' },
  { name: '--colour-chip', value: '#eeeeee', ids: ['UI-TYPE-04', 'UI-CHOICE-12'], note: 'Inline code chip' },
  { name: '--colour-bar', value: '#eeeeee', ids: ['UI-QBAR-02'], note: 'Question bar fill' },
  { name: '--colour-accent', value: '#006abd', ids: ['UI-FOOT-05', 'UI-ANN-10', 'UI-NAV-09', 'DEC-42'], note: 'Next and Save pills, links, answered cells, review pill border' },
  { name: '--colour-accent-hover', value: '#005da6', ids: ['DEC-11'], note: 'Blue pill or answered cell, hover' },
  { name: '--colour-accent-pressed', value: '#005190', ids: ['DEC-11'], note: 'Blue pill or answered cell, pressed' },
  { name: '--colour-timer-warning', value: '#c0213e', ids: ['UI-TIMER-05', 'UI-TIMER-16', 'DEC-24'], note: 'Timer digits and notice border at 5:00 or less' },
  { name: '--colour-mark', value: '#ab2335', ids: ['UI-QBAR-05', 'UI-MRK-02'], note: 'Mark for Review icon, marked' },
  { name: '--colour-mark-legend', value: '#bf2b3f', ids: ['UI-NAV-13', 'DEC-42'], note: 'Marked legend icon and in-cell triangle' },
  { name: '--colour-danger', value: '#ab2335', ids: ['DEC-50', 'UI-QBAR-05'], note: 'Red text button (Delete), the marked red reused', own: true },
  { name: '--colour-eliminator-on', value: '#4356a6', ids: ['UI-QBAR-06'], note: 'Option Eliminator toggle, on' },
  { name: '--colour-choice-border', value: '#464646', ids: ['UI-CHOICE-02'], note: 'Answer choice border, idle' },
  { name: '--colour-eliminated', value: '#bfbcbc', ids: ['UI-CHOICE-09'], note: 'Eliminated choice border, badge and text' },
  { name: '--colour-divider', value: '#a9a9a9', ids: ['UI-NAV-05', 'DEC-39'], note: 'Hairline dividers, split divider rule' },
  { name: '--colour-focus', value: '#9095d1', ids: ['UI-FOCUS-01', 'DEC-10'], note: 'Focus ring' },
  { name: '--colour-attention', value: '#ffd832', ids: ['UI-DIR-04', 'UI-UBK-12', 'DEC-26'], note: 'Yellow pill: Close, Resume Testing' },
  { name: '--colour-attention-hover', value: '#e0be2c', ids: ['DEC-11'], note: 'Yellow pill, hover' },
  { name: '--colour-attention-pressed', value: '#c2a426', ids: ['DEC-11'], note: 'Yellow pill, pressed' },
  { name: '--colour-dark-hover', value: '#333333', ids: ['DEC-11'], note: 'Black pill, hover' },
  { name: '--colour-dark-pressed', value: '#464646', ids: ['DEC-11'], note: 'Black pill, pressed' },
  { name: '--colour-hover', value: '#eeeeee', ids: ['UI-MORE-05', 'DEC-11'], note: 'Text action, More row or plain icon button, hover' },
  { name: '--colour-pressed', value: '#e0e0e0', ids: ['DEC-11'], note: 'Text action, More row or plain icon button, pressed' },
  { name: '--colour-outline-hover', value: '#f5f5f5', ids: ['DEC-11', 'DEC-34'], note: 'White outlined pill, empty cell or choice, hover' },
  { name: '--colour-outline-pressed', value: '#eeeeee', ids: ['DEC-11', 'DEC-34'], note: 'White outlined pill, empty cell or choice, pressed' },
  { name: '--colour-disabled-fill', value: '#e6e6e6', ids: ['DEC-11', 'UI-DLG-06'], note: 'Disabled pill fill' },
  { name: '--colour-disabled-ink', value: '#767676', ids: ['DEC-11', 'UI-DLG-06'], note: 'Disabled pill text' },
  { name: '--colour-tool-muted', value: '#767676', ids: ['UI-ANN-18'], note: 'Annotate while its sheet is open, 4.54:1 on white' },
  { name: '--colour-tool-muted-hover', value: '#6c6c6c', ids: ['DEC-11', 'UI-ANN-18'], note: 'Muted Annotate, 4.53:1 on the hover fill', own: true },
  { name: '--colour-tool-muted-pressed', value: '#636363', ids: ['DEC-11', 'UI-ANN-18'], note: 'Muted Annotate, 4.55:1 on the pressed fill', own: true },
  { name: '--colour-break', value: '#111111', ids: ['UI-BRK-02'], note: 'Scheduled break screen' },
  { name: '--colour-unscheduled-break', value: '#1c1c1c', ids: ['UI-UBK-03'], note: 'Unscheduled break screen' },
  { name: '--colour-completion', value: '#1b2264', ids: ['UI-END-02'], note: 'Completion screen' },
  { name: '--colour-sheet-title', value: '#201b20', ids: ['UI-ANN-04'], note: 'Annotation sheet title bar' },
  { name: '--colour-sheet-body', value: '#f5f5f5', ids: ['UI-ANN-05'], note: 'Annotation sheet body' },
  { name: '--colour-highlight-yellow', value: '#fae698', ids: ['UI-ANN-12', 'UI-ANN-23', 'DEC-48'], note: 'Highlight Yellow (default)' },
  { name: '--colour-highlight-blue', value: '#c2e2f9', ids: ['DEC-48'], note: 'Highlight Blue' },
  { name: '--colour-highlight-pink', value: '#f8c9dc', ids: ['DEC-48'], note: 'Highlight Pink' },
  { name: '--colour-highlight-editing', value: '#fbcb38', ids: ['UI-ANN-13', 'DEC-48'], note: 'The passage being edited' },
  { name: '--colour-highlight-yellow-edge', value: '#c8b87a', ids: ['DEC-48'], note: 'Lower edge of a saved Yellow highlight: its fill darkened by 20%' },
  { name: '--colour-highlight-blue-edge', value: '#9bb5c7', ids: ['DEC-48'], note: 'Lower edge of a saved Blue highlight: its fill darkened by 20%' },
  { name: '--colour-highlight-pink-edge', value: '#c6a1b0', ids: ['DEC-48'], note: 'Lower edge of a saved Pink highlight: its fill darkened by 20%' },
  { name: '--scrim-panel', value: 'rgb(0 0 0 / 0.3)', ids: ['UI-DIR-02', 'DEC-21'], note: 'Directions dim: white reads #b3b3b3' },
  { name: '--scrim-dialog', value: 'rgb(0 0 0 / 0.804)', ids: ['UI-DLG-05', 'UI-DLG-01'], note: 'Dialog dim: white reads #323232' },
  { name: '--scrim-line-reader', value: 'rgb(0 0 0 / 0.3)', ids: ['DEC-53'], note: 'Line reader mask' },
  { name: '--tint-dark-hover', value: 'rgb(0 0 0 / 0.08)', ids: ['DEC-11'], note: 'Active icon toggle, hover overlay' },
  { name: '--tint-dark-pressed', value: 'rgb(0 0 0 / 0.16)', ids: ['DEC-11'], note: 'Active icon toggle, pressed overlay' },
  { name: '--tint-light-hover', value: 'rgb(255 255 255 / 0.08)', ids: ['DEC-11', 'DEC-26'], note: 'White outline on dark, hover overlay' },
  { name: '--tint-light-pressed', value: 'rgb(255 255 255 / 0.16)', ids: ['DEC-11', 'DEC-26'], note: 'White outline on dark, pressed overlay' },
  { name: '--shadow-popup', value: '0 0 7px rgb(0 0 0 / 0.28)', ids: ['UI-NAV-02', 'UI-MORE-03', 'DEC-45'], note: 'Soft shadow, about 7 px, on popups, menus and cards' },
  { name: '--shadow-dialog', value: '0 8px 28px rgb(0 0 0 / 0.35)', ids: ['UI-DLG-01'], note: 'Dialog panel lift (own design)', own: true },

  // ------------------------------------------------------------------------------------------- separator (R2)
  { name: '--sep-thickness', value: px(SEPARATOR.thickness), ids: ['UI-SEP-01', 'R2'], note: 'Separator thickness' },
  ...SEPARATOR.colours.map((value, index): Token => ({ name: `--sep-colour-${index + 1}`, value, ids: ['UI-SEP-02', 'R2'], note: `Separator colour ${index + 1} of ${SEPARATOR.colours.length}, our sequence` })),
  { name: '--sep-rhythm', value: SEPARATOR.rhythm.map(px).join(' '), ids: ['UI-SEP-02', 'R2'], note: 'Dash and gap lengths of one 96 px period at the 1920 px reference band, our rhythm' },
  { name: '--sep-periods-band', value: String(SEPARATOR.periods.band), ids: ['UI-SEP-01', 'R2'], note: 'Whole periods across a header or footer rule' },
  { name: '--sep-periods-bar', value: String(SEPARATOR.periods.bar), ids: ['UI-SEP-01', 'UI-QBAR-09', 'R2'], note: 'Whole periods across the 664 px question bar rule' },

  // ------------------------------------------------------------------------------------------- type roles
  { name: '--font-symbols', value: '"Noto Sans Math"', ids: ['UI-FRQ-08'], note: 'Vendored symbol face behind every role: arrows, relations, set and logic operators the three families lack', own: true },
  { name: '--font-ui', value: '"Roboto", "Noto Sans Math", sans-serif', ids: ['UI-TYPE-01', 'DEC-04'], note: 'Interface face (vendored Roboto 400, 500, 700), then the symbol face' },
  { name: '--font-reading', value: '"Noto Serif", "Noto Sans Math", serif', ids: ['UI-TYPE-02', 'DEC-05'], note: 'Reading face (vendored Noto Serif 400, 700, upright and italic), then the symbol face' },
  { name: '--font-code', value: '"Roboto Mono", "Noto Sans Math", monospace', ids: ['UI-TYPE-03', 'DEC-06'], note: 'Code face (vendored Roboto Mono 400, 700), then the symbol face' },
  { name: '--weight-regular', value: '400', ids: ['DEC-04', 'DEC-05', 'DEC-06'], note: 'Regular' },
  { name: '--weight-medium', value: '500', ids: ['DEC-04', 'UI-TYPE-06'], note: 'Medium (section title, badge letters)' },
  { name: '--weight-bold', value: '700', ids: ['DEC-04', 'DEC-05', 'DEC-06'], note: 'Bold' },
  { name: '--type-section-title', value: px(18), ids: ['UI-TYPE-06'], note: 'Section title, 13 px cap height' },
  { name: '--type-timer', value: px(22), ids: ['UI-TYPE-07'], note: 'Timer digits, 16 px digit height' },
  { name: '--type-tool-label', value: px(12), ids: ['UI-TYPE-08', 'UI-HEAD-07'], note: 'Header tool labels and the Directions toggle' },
  { name: '--type-reading', value: px(16), ids: ['UI-TYPE-09', 'UI-QCOL-05', 'UI-DIR-03'], note: 'Reading text' },
  { name: '--line-stem', value: px(22), ids: ['UI-TYPE-09', 'UI-QCOL-05'], note: 'Stem line pitch' },
  { name: '--line-directions', value: px(24), ids: ['UI-DIR-03'], note: 'Directions line pitch' },
  { name: '--type-name', value: px(20), ids: ['UI-TYPE-10', 'UI-FOOT-02'], note: 'Footer student name, 14 px cap height' },
  { name: '--type-pill', value: px(15), ids: ['UI-FOOT-03', 'UI-FOOT-04'], note: 'Footer pill labels' },
  { name: '--type-pill-small', value: px(12), ids: ['UI-HEAD-06'], note: 'Hide pill label' },
  { name: '--type-pill-medium', value: px(14), ids: ['UI-NAV-10', 'UI-DIR-04'], note: 'Review and Close pill labels' },
  { name: '--type-control', value: px(14), ids: ['UI-QBAR-04', 'UI-NAV-06'], note: 'Mark label, legend captions, menu rows, dialog text' },
  { name: '--type-number', value: px(18), ids: ['UI-QBAR-03'], note: 'Number box numeral' },
  { name: '--type-badge', value: px(13), ids: ['UI-CHOICE-05'], note: 'Choice badge letter' },
  { name: '--type-popup-title', value: px(18), ids: ['UI-NAV-03'], note: 'Navigator and dialog title' },
  { name: '--type-cell', value: px(20), ids: ['UI-NAV-07'], note: 'Navigator cell number' },
  { name: '--type-review-title', value: px(28), ids: ['DEC-44', 'UI-REVIEW-02'], note: 'Check Your Work title' },

  // ----------------------------------------------------------------------------------------- frame and header
  { name: '--header-height', value: px(84), ids: ['DEC-01', 'UI-FRAME-06'], note: 'Header band above its rule' },
  { name: '--footer-height', value: px(75), ids: ['UI-FRAME-03'], note: 'Footer band from the top of its rule' },
  { name: '--viewport-min-width', value: px(960), ids: ['DEC-02'], note: 'Scrollable floor, width' },
  { name: '--viewport-min-height', value: px(540), ids: ['DEC-02'], note: 'Scrollable floor, height' },
  { name: '--head-inset', value: px(32), ids: ['UI-HEAD-02'], note: 'Left zone start' },
  { name: '--head-title-axis', value: px(56), ids: ['UI-HEAD-02'], note: 'Title and timer centre line above the rule' },
  { name: '--head-control-axis', value: px(24), ids: ['UI-HEAD-04'], note: 'Directions centre line above the rule' },
  { name: '--head-hide-axis', value: px(22), ids: ['UI-HEAD-06'], note: 'Hide centre line above the rule' },
  { name: '--tool-icon', value: px(11), ids: ['UI-HEAD-07'], note: 'Tool button icon height' },
  { name: '--tool-top', value: px(49), ids: ['UI-HEAD-07'], note: 'Tool icon top above the rule' },
  { name: '--tool-bottom', value: px(20), ids: ['UI-HEAD-07'], note: 'Tool label bottom above the rule' },
  { name: '--tool-annotate-axis', value: px(112), ids: ['UI-HEAD-07', 'DEC-15'], note: 'Annotate label centre from the right edge' },
  { name: '--tool-more-axis', value: px(56), ids: ['UI-HEAD-07', 'DEC-15'], note: 'More label centre from the right edge' },
  { name: '--tool-ring-width', value: px(37), ids: ['UI-HEAD-10'], note: 'Tool button focus-ring box, width' },
  { name: '--tool-ring-height', value: px(51), ids: ['UI-HEAD-10'], note: 'Tool button focus-ring box, height' },
  { name: '--tool-underline', value: px(2), ids: ['UI-HEAD-08', 'UI-HEAD-10', 'UI-MORE-03'], note: 'Open tool underline thickness' },
  { name: '--timer-icon', value: px(16), ids: ['DEC-23', 'UI-TIMER-12'], note: 'Timer-hidden icon' },
  { name: '--timer-notice-width', value: px(320), ids: ['DEC-24', 'UI-TIMER-18'], note: 'Five-minute notice, maximum width' },
  { name: '--timer-notice-offset', value: px(8), ids: ['DEC-24'], note: 'Five-minute notice below the header rule' },
  { name: '--timer-notice-border', value: px(1), ids: ['DEC-24'], note: 'Five-minute notice red border' },
  { name: '--timer-notice-radius', value: px(8), ids: ['DEC-24'], note: 'Five-minute notice corner radius' },

  // -------------------------------------------------------------------------------------- question column
  { name: '--column-width', value: px(664), ids: ['UI-QCOL-01', 'DEC-32'], note: 'Question column' },
  { name: '--column-gutter', value: px(32), ids: ['DEC-32'], note: 'Minimum side space around a narrow column' },
  { name: '--column-top', value: px(56), ids: ['UI-QCOL-02'], note: 'Header rule to question bar' },
  { name: '--stem-top', value: px(19), ids: ['UI-QCOL-03'], note: 'Bar rule to first stem line' },
  { name: '--stem-to-choices', value: px(21), ids: ['UI-QCOL-04'], note: 'Last stem line to first choice' },
  { name: '--bar-height', value: px(30), ids: ['UI-QBAR-01'], note: 'Question bar' },
  { name: '--number-box-width', value: px(26), ids: ['UI-QBAR-03'], note: 'Number box' },
  { name: '--mark-icon-width', value: px(17), ids: ['UI-QBAR-04'], note: 'Mark icon, width' },
  { name: '--mark-icon-height', value: px(21), ids: ['UI-QBAR-04'], note: 'Mark icon, height' },
  { name: '--mark-offset', value: px(16), ids: ['UI-QBAR-04'], note: 'Number box to mark icon' },
  { name: '--mark-label-gap', value: px(10), ids: ['UI-QBAR-04'], note: 'Mark icon to label' },
  { name: '--eliminator-width', value: px(28), ids: ['UI-QBAR-06'], note: 'Eliminator toggle, width' },
  { name: '--eliminator-height', value: px(26), ids: ['UI-QBAR-06'], note: 'Eliminator toggle, height' },
  { name: '--eliminator-inset', value: px(9), ids: ['UI-QBAR-06'], note: 'Eliminator toggle from the bar end' },
  { name: '--choice-height', value: px(49), ids: ['UI-CHOICE-01'], note: 'Choice box minimum height' },
  { name: '--choice-radius', value: px(8), ids: ['UI-CHOICE-03'], note: 'Choice corner radius' },
  { name: '--choice-gap', value: px(15), ids: ['UI-CHOICE-04'], note: 'Space between choices' },
  { name: '--choice-border-selected', value: px(2), ids: ['DEC-34', 'UI-CHOICE-06'], note: 'Selected choice inside border' },
  { name: '--badge-size', value: px(24), ids: ['UI-CHOICE-05'], note: 'Choice letter badge' },
  { name: '--badge-inset', value: px(13), ids: ['UI-CHOICE-05'], note: 'Badge from the box edge' },
  { name: '--choice-text-inset', value: px(58), ids: ['UI-CHOICE-05'], note: 'Choice text from the box edge' },
  { name: '--choice-text-end', value: px(16), ids: ['UI-CHOICE-01', 'DEC-32'], note: 'Choice text to the box right edge, where long text wraps', own: true },
  { name: '--choice-control-gap', value: px(12), ids: ['UI-ELM-02', 'UI-CHOICE-09'], note: 'Choice box right edge to its outer eliminate or Undo control', own: true },
  { name: '--choice-control-reserve', value: px(64), ids: ['DEC-32', 'UI-ELM-02'], note: 'Room kept beside a narrow column for the outer control: the gap and the widest control, Undo', own: true },
  { name: '--strike-thickness', value: px(1), ids: ['UI-CHOICE-09', 'UI-ELM-03'], note: 'The thin line across an eliminated row', own: true },
  { name: '--strike-overhang', value: px(6), ids: ['UI-CHOICE-09'], note: 'How far the strike line runs past each side of the box', own: true },
  { name: '--column-bottom', value: px(56), ids: ['UI-QCOL-06', 'DEC-32'], note: 'Space under the last choice before the band ends (the column top space again)', own: true },

  // -------------------------------------------------------------------------------------------- footer
  { name: '--foot-axis', value: px(38), ids: ['UI-FOOT-01'], note: 'Footer centre line below its rule' },
  { name: '--name-inset', value: px(33), ids: ['UI-FOOT-02'], note: 'Student name from the left edge' },
  { name: '--next-inset', value: px(43), ids: ['UI-FOOT-04'], note: 'Next pill from the right edge' },
  { name: '--back-gap', value: px(16), ids: ['DEC-13'], note: 'Back to the left of Next' },

  // ---------------------------------------------------------------------------------------------- pills
  { name: '--radius-pill', value: '999px', ids: ['UI-FOOT-04', 'UI-HEAD-06', 'UI-NAV-10'], note: 'Fully rounded ends' },
  { name: '--radius-question-pill', value: px(6), ids: ['UI-FOOT-03'], note: 'Question pill corners' },
  { name: '--pill-nav-width', value: px(76), ids: ['UI-FOOT-04', 'UI-FOOT-06'], note: 'Next and Back' },
  { name: '--pill-nav-height', value: px(38), ids: ['UI-FOOT-04', 'UI-FOOT-06'], note: 'Next and Back' },
  { name: '--pill-question-width', value: px(154), ids: ['UI-FOOT-03'], note: 'Question N of M pill' },
  { name: '--pill-question-height', value: px(37), ids: ['UI-FOOT-03'], note: 'Question N of M pill' },
  { name: '--pill-hide-width', value: px(50), ids: ['UI-HEAD-06'], note: 'Hide pill' },
  { name: '--pill-hide-height', value: px(20), ids: ['UI-HEAD-06'], note: 'Hide pill' },
  { name: '--pill-review-width', value: px(156), ids: ['UI-NAV-10'], note: 'Go to Review Page pill' },
  { name: '--pill-review-height', value: px(32), ids: ['UI-NAV-10'], note: 'Go to Review Page pill' },
  { name: '--pill-close-width', value: px(84), ids: ['UI-DIR-04'], note: 'Directions Close pill' },
  { name: '--pill-close-height', value: px(39), ids: ['UI-DIR-04'], note: 'Directions Close pill' },
  { name: '--pill-close-inset', value: px(30), ids: ['UI-DIR-04'], note: 'Close pill from the panel edge' },
  { name: '--pill-save-width', value: px(80), ids: ['UI-ANN-09'], note: 'Annotation Save pill' },
  { name: '--pill-save-height', value: px(40), ids: ['UI-ANN-09'], note: 'Annotation Save pill' },
  { name: '--pill-resume-width', value: px(146), ids: ['UI-UBK-08'], note: 'Resume Testing pill' },
  { name: '--pill-resume-height', value: px(44), ids: ['UI-UBK-08', 'DEC-26'], note: 'Resume and Skip Break pills' },

  // ------------------------------------------------------------------------------- popups, menus and panels
  { name: '--radius-popup', value: px(8), ids: ['UI-NAV-02', 'DEC-45'], note: 'Navigator, cards and dialogs' },
  { name: '--popup-padding', value: px(24), ids: ['UI-NAV-02', 'DEC-45'], note: 'Navigator and card padding' },
  { name: '--popup-gap', value: px(4), ids: ['UI-NAV-01'], note: 'Navigator above the footer rule' },
  { name: '--popup-caret', value: px(10), ids: ['UI-NAV-01', 'UI-DIR-01'], note: 'Popover pointer size (own design)', own: true },
  { name: '--nav-width', value: px(492), ids: ['UI-NAV-02'], note: 'Navigator width' },
  { name: '--nav-height', value: px(296), ids: ['UI-NAV-02', 'DEC-43'], note: 'Navigator height with two rows' },
  { name: '--nav-row-growth', value: px(53), ids: ['DEC-43'], note: 'Navigator growth per extra row' },
  { name: '--nav-cell', value: px(29), ids: ['UI-NAV-07', 'DEC-42'], note: 'Navigator cell' },
  { name: '--nav-cell-pitch-x', value: px(45), ids: ['UI-NAV-07'], note: 'Cell pitch across' },
  { name: '--nav-cell-pitch-y', value: px(53), ids: ['UI-NAV-07'], note: 'Cell pitch down' },
  { name: '--nav-marker', value: px(8), ids: ['DEC-42', 'UI-NAV-08'], note: 'In-cell marked triangle' },
  { name: '--nav-close', value: px(10), ids: ['UI-NAV-04'], note: 'Navigator close icon' },
  { name: '--legend-icon-width', value: px(13), ids: ['UI-NAV-13'], note: 'Marked legend icon, width' },
  { name: '--legend-icon-height', value: px(15), ids: ['UI-NAV-13'], note: 'Marked legend icon, height' },
  { name: '--directions-width', value: px(862), ids: ['UI-DIR-01'], note: 'Directions panel' },
  { name: '--directions-height', value: px(593), ids: ['UI-DIR-01'], note: 'Directions panel' },
  { name: '--directions-inset', value: px(38), ids: ['UI-DIR-01'], note: 'Directions panel from the left edge' },
  { name: '--menu-row', value: px(56), ids: ['UI-MORE-04'], note: 'More menu row' },
  { name: '--menu-inset', value: px(30), ids: ['UI-MORE-03'], note: 'More menu from the right edge' },
  { name: '--dialog-width', value: px(900), ids: ['UI-DLG-02'], note: 'Confirmation dialog width' },
  { name: '--dialog-min-height', value: px(251), ids: ['UI-DLG-03'], note: 'Confirmation dialog height' },
  { name: '--dialog-top', value: '38vh', ids: ['UI-DLG-04'], note: 'Dialog top edge as a share of the viewport' },
  { name: '--card-width', value: px(664), ids: ['DEC-45'], note: 'Review card' },
  { name: '--checkbox-size', value: px(20), ids: ['UI-DLG-08', 'UI-DLG-06'], note: 'Acknowledgment checkbox (own design)', own: true },

  // --------------------------------------------------------------------------- annotation, split and reading
  { name: '--sheet-height', value: px(300), ids: ['UI-ANN-02'], note: 'Annotation sheet' },
  { name: '--sheet-title', value: px(44), ids: ['UI-ANN-03'], note: 'Annotation sheet title bar' },
  { name: '--sheet-inset', value: px(168), ids: ['UI-ANN-11'], note: 'Annotation sheet content inset' },
  { name: '--notes-width', value: px(747), ids: ['UI-ANN-08'], note: 'Notes box' },
  { name: '--notes-height', value: px(138), ids: ['UI-ANN-08'], note: 'Notes box' },
  { name: '--swatch-size', value: px(24), ids: ['UI-ANN-25', 'UI-ANN-26'], note: 'Colour swatch and underline button' },
  { name: '--highlight-edge', value: px(1), ids: ['DEC-48'], note: 'Lower edge of a saved highlight' },
  { name: '--highlight-underline', value: px(2), ids: ['DEC-49'], note: 'Underline of a saved highlight, in the ink colour' },
  { name: '--divider-rule', value: px(2), ids: ['DEC-39'], note: 'Split divider rule' },
  { name: '--divider-hit', value: px(16), ids: ['DEC-39', 'UI-SPLIT-04'], note: 'Split divider hit area' },
  { name: '--grip-width', value: px(6), ids: ['DEC-39'], note: 'Divider grip' },
  { name: '--grip-height', value: px(36), ids: ['DEC-39'], note: 'Divider grip' },
  { name: '--editor-min-height', value: px(132), ids: ['DEC-56'], note: 'Response box minimum writing height' },
  { name: '--editor-border-width', value: px(1), ids: ['UI-FRQ-07'], note: 'Response box thin border', own: true },
  { name: '--colour-editor-border', value: '#8a8a8a', ids: ['UI-FRQ-07'], note: 'Response box border, 3.4:1 on white', own: true },
  { name: '--editor-padding', value: px(12), ids: ['UI-FRQ-07'], note: 'Response box inner padding', own: true },
  { name: '--editor-indent', value: px(32), ids: ['UI-FRQ-04', 'DEC-57'], note: 'One indent level of a response paragraph', own: true },
  { name: '--editor-tool', value: px(32), ids: ['UI-FRQ-04'], note: 'Toolbar button square', own: true },
  { name: '--editor-tool-icon', value: px(18), ids: ['UI-FRQ-04'], note: 'Toolbar icon', own: true },
  { name: '--editor-toolbar-gap', value: px(2), ids: ['UI-FRQ-05'], note: 'Space between toolbar buttons', own: true },
  { name: '--colour-editor-caption', value: '#5c5c5c', ids: ['UI-FRQ-06'], note: 'Autosave caption, small grey text', own: true },
  { name: '--type-editor-caption', value: px(12), ids: ['UI-FRQ-06'], note: 'Autosave caption size', own: true },
  { name: '--symbol-cell', value: px(32), ids: ['UI-FRQ-08'], note: 'Special-character grid cell', own: true },
  { name: '--symbol-columns', value: '10', ids: ['UI-FRQ-08'], note: 'Special-character grid columns', own: true },
  { name: '--line-reader-band', value: px(66), ids: ['DEC-53', 'UI-LNR-03'], note: 'Line reader clear band' },
  { name: '--line-reader-step', value: px(22), ids: ['DEC-53'], note: 'Line reader step per arrow key' },
  { name: '--break-box-width', value: px(274), ids: ['UI-UBK-05'], note: 'Break countdown box' },
  { name: '--break-box-height', value: px(143), ids: ['UI-UBK-05'], note: 'Break countdown box' },
  { name: '--break-box-left', value: '18vw', ids: ['UI-UBK-06'], note: 'Break countdown box from the left edge' },
  { name: '--type-break-clock', value: px(64), ids: ['UI-BRK-03', 'UI-UBK-04'], note: 'The very large break countdown', own: true },
  { name: '--type-break-heading', value: px(28), ids: ['UI-BRK-04'], note: 'Two-line break heading', own: true },
  { name: '--break-group-gap', value: 'clamp(40px, 6vw, 120px)', ids: ['UI-BRK-03', 'UI-BRK-04'], note: 'Space between the countdown box and the right group', own: true },
  { name: '--break-group-width', value: px(600), ids: ['UI-BRK-04'], note: 'Widest line of the right group', own: true },

  // ----------------------------------------------------------------------------------- content blocks (#77)
  { name: '--type-code', value: px(14), ids: ['UI-TYPE-03', 'DEC-06'], note: 'Code, terminal and log text and inline code chips', own: true },
  { name: '--line-code', value: px(22), ids: ['UI-TYPE-09', 'DEC-41'], note: 'Code and log lines match the stem pitch and Line Reader step', own: true },
  { name: '--type-table', value: px(14), ids: ['UI-SPLIT-08', 'DEC-41'], note: 'Table cells and headers (interface face)', own: true },
  { name: '--line-table', value: px(20), ids: ['UI-SPLIT-08', 'DEC-41'], note: 'Table line pitch', own: true },
  { name: '--type-caption', value: px(14), ids: ['UI-SPLIT-08'], note: 'Block captions and message header names (interface face)', own: true },
  { name: '--block-gap', value: px(16), ids: ['UI-SPLIT-08', 'UI-QCOL-05'], note: 'Space between blocks of one scope', own: true },
  { name: '--block-pad', value: px(12), ids: ['UI-SPLIT-08'], note: 'Inner padding of code, log, message and excerpt boxes', own: true },
  { name: '--cell-pad-x', value: px(10), ids: ['UI-SPLIT-08', 'DEC-41'], note: 'Table cell side padding', own: true },
  { name: '--cell-pad-y', value: px(6), ids: ['UI-SPLIT-08', 'DEC-41'], note: 'Table cell top and bottom padding', own: true },
  { name: '--gutter-gap', value: px(12), ids: ['DEC-41'], note: 'Row-number gutter to row text', own: true },
  { name: '--chip-pad', value: px(3), ids: ['UI-TYPE-04'], note: 'Inline code chip side padding', own: true },
  { name: '--colour-rule', value: '#a9a9a9', ids: ['DEC-41', 'DEC-39'], note: 'Table and block borders, the divider grey', own: true },
  { name: '--colour-gutter', value: '#5f5f5f', ids: ['DEC-41'], note: 'Row numbers', own: true },

  // ------------------------------------------------------------------------------------------ calculator (#347)
  { name: '--tool-panel-width', value: px(400), ids: ['UI-HEAD-13'], note: 'Docked calculator panel at the right of the content band, and its default floating width', own: true },
  // ------------------------------------------------------------------------------------------ reference sheet (#377)
  { name: '--reference-panel-width', value: px(320), ids: ['UI-HEAD-13'], note: 'Reference sheet panel docked at the left of the content band', own: true },
  { name: '--reference-figure-width', value: px(112), ids: ['UI-HEAD-13'], note: 'Column of the reference sheet\'s figures, beside their formulas', own: true },

  // ------------------------------------------------------------------------------------------------- focus
  { name: '--focus-width', value: px(3), ids: ['UI-FOCUS-01', 'UI-DIR-05', 'DEC-10'], note: 'Focus ring thickness' },
  { name: '--focus-radius', value: px(4), ids: ['UI-FOCUS-01', 'DEC-10'], note: 'Focus ring corner on square controls (small radius)' },
];
export const TOKENS: Token[] = /* @__PURE__ */ tokenList();

/** The stylesheet `pnpm gen` writes to src/styles/tokens.css. */
export function tokensCss(tokens: Token[] = TOKENS): string {
  const width = Math.max(...tokens.map(token => `${token.name}: ${token.value};`.length));
  const lines = tokens.map(token => `    ${`${token.name}: ${token.value};`.padEnd(width)} /* ${token.ids.join(', ')}${token.own ? ' (own design)' : ''} */`);
  return [
    '/* Generated by app/scripts/gen.mjs from src/styles/tokens.ts. Do not edit; run `pnpm gen`. */',
    '/* Each token names the requirement (UI-*), decision (DEC-*) or ruling (R2) it comes from. */',
    '@layer tokens {',
    '  :root {',
    '    color-scheme: only light;',
    ...lines,
    '  }',
    '}',
    '',
  ].join('\n');
}

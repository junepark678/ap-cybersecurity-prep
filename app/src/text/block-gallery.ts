/**
 * Strings of the content-block gallery (dist/gallery-blocks.html, development builds only, #77). Every sentence is
 * ours. Nothing here ships in a release build.
 */
export const blockGalleryText = {
  windowTitle: 'Content block gallery',
  title: 'Content block gallery',
  devNote: 'Development build only',
  intro: 'Every block list of a fixture exam drawn by the one content renderer: stems, options, stimuli, directions, Section II sources and prompts, explanations and model responses. Pick a width to see wrapping in the 664 px question column, in a half-width pane and in a narrow frame.',
  loading: 'Loading the fixture exams…',
  failed: 'The fixture exams could not be loaded: {reason}',

  sourceLabel: 'Content',
  widthLabel: 'Width',
  widthColumn: 'Question column',
  widthHalf: 'Half-width pane',
  widthNarrow: 'Narrow frame',
  hostile: 'Untrusted text samples',

  selectionTitle: 'Selection offsets',
  selectionNote: 'Select text in any scope to read its offsets, or type offsets to select them.',
  selectionNone: 'No text of a scope is selected.',
  selectionShown: '{scope}: {start} to {end}',
  scopeField: 'Scope',
  startField: 'Start',
  endField: 'End',
  selectOffsets: 'Select offsets',

  annotationTitle: 'Annotation anchors',
  annotationNote: 'Select text in any scope and highlight it. Each highlight is kept as a scope id and offsets, and is painted back whenever the content is drawn again: at another width, after switching content and back, or at another zoom.',
  annotateSelection: 'Highlight selection',
  colourLabel: 'Colour',
  colourYellow: 'Yellow',
  colourBlue: 'Blue',
  colourPink: 'Pink',
  annotationAdded: 'Highlight {order} anchored to {scope}: {start} to {end}',
  annotationNone: 'No annotatable text is selected.',
  annotationIdle: 'No highlight made yet.',
  annotationItem: '{order}. {scope} {start} to {end}: “{text}”',
  removeAnnotation: 'Remove {order}',
  noteField: 'Note field',
  noteSample: 'A note: the key appears twice in this paragraph.',
  editorField: 'Response editor stand-in',
  editorSample: 'My response says the second key was rotated.',

  scopeDirections1: 'Section I directions',
  scopeDirections2: 'Section II directions',
  scopeStimulus: 'Stimulus {id}: {title}',
  scopeStem: 'Question {number} stem',
  scopeInlineStimulus: 'Question {number} stimulus',
  scopeOption: 'Question {number} option {letter}',
  scopeSource: 'Source {id}: {title}',
  scopePrompt: 'Part {part} prompt',
  scopeExplanation: 'Question {number} explanation',
  scopeModel: 'Part {part} model response',
  scopeSample: 'Untrusted sample {number}',
  blockCount: '{count} blocks in {scopes} scopes',
} as const;

export function bt<K extends keyof typeof blockGalleryText>(id: K, values: Record<string, string | number> = {}): string {
  return blockGalleryText[id].replace(/\{(\w+)\}/g, (_, key: string) => String(values[key] ?? `{${key}}`));
}

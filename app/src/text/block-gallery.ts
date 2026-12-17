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
  paintSelection: 'Paint selection',
  removeHighlight: 'Remove first highlight',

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

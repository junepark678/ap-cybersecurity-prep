// The annotate tool (#85): the sheet, the selection hint and the controller that opens, saves and discards drafts.
// Section I's question view and the Section II screen (B3.4) share it through `AnnotationViewContext`.
export { useAnnotateTool, HINT_MS, type AnnotateTool, type AnnotateToolOptions, type WholeBlocks } from './AnnotateTool';
export { AnnotationSheet, AnnotateHint, COLOURS, type AnnotationSheetProps } from './AnnotationSheet';
export { draftView, openSaved, openSelection, quoteOf, saveDraft, deleteDraft, type Draft, type Opening } from './model';

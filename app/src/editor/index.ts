/**
 * The response editor adapter (ADR 0001 sections 7 and 12): the only module that knows ProseMirror. It turns the
 * stored `ResponseDoc` into an editable box and back, and draws a stored response read-only. The toolbar, caption and
 * special-character picker are primitive components (`components/ResponseEditor`); `shell/hooks/response-editor`
 * binds the two to the engine and the storage status.
 */
export { createResponseEditor, EDITOR_SHORTCUT_EVENT, SHORTCUTS, type ClipboardAction, type ClipboardOutcome, type EditorRequest, type EditorStatus,
  type FormatAction, type ResponseEditorHandle, type ResponseEditorOptions, type ResponseSelection } from './controller';
export { emptyResponse, fromResponseDoc, responseLength, responseText, toResponseDoc } from './convert';
export { MAX_INDENT, MAX_LENGTH } from './schema';
export { ResponseView } from './ResponseView';

/**
 * Strings of the response-editor lab (dist/gallery-editor.html, development builds only): a test bench that runs the
 * real engine and storage adapter in Section II with one response box per part. Nothing here ships in a release build.
 */
export const labText = {
  windowTitle: 'Response editor lab',
  title: 'Response editor lab',
  devNote: 'Development build only',
  intro: 'A Section II sitting of a development fixture, started directly in the working view, with the real engine, local storage and autosave. The boxes are the shipped response editor; the panel below draws each stored response read-only, as the results view will.',
  loading: 'Starting the lab sitting…',
  failed: 'The lab could not start: {reason}',
  phase: 'Phase',
  timeLeft: 'Section II time left',
  saveStatus: 'Storage',
  lastShortcut: 'Last app shortcut',
  none: 'none yet',
  untimed: 'untimed',
  storedTitle: 'Stored responses, read-only'
} as const;

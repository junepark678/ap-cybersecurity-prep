/** The words of the Trainer's Licences page and of the version in Settings (#606). Text between backticks is drawn as a name to look for. */
export const licencesText = {
  version: 'Version',
  title: 'Licences',
  lead: 'This app contains the work of others. Press a name to read its licence.',
  opening: 'Opening the list…',
  failed: 'The licences could not be opened.',
  web: 'Web libraries',
  fonts: 'Fonts',
  rust: 'Rust libraries',
  java: 'Android libraries',
  /** On the computer, whose own files hold the rest. */
  appImage: 'The AppImage holds more Rust libraries, and system libraries. Their notices are files inside it, under `usr/share/doc`.',
  openingText: 'Opening the licence…',
  source: 'Unmodified source: {url}',
  close: 'Close {name}',
} as const;

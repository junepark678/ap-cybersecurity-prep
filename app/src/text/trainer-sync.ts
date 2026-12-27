/**
 * The words of the Trainer's Settings and Sync pages (#536). `screens/trainer/sync/messages.ts` chooses among the states.
 * Text between backticks is drawn as a name to look for: a folder, or a setting in another app.
 */
export const syncText = {
  // Settings
  programs: 'Programs',
  examDate: 'Exam date',
  addDate: 'Add',
  removeDate: 'Remove the exam date of',
  examPassed: 'Passed',
  unsavedChange: 'This change is not saved yet.',

  // Sync, before a folder is chosen
  title: 'Sync',
  back: 'Back',
  offLead: 'Progress stays on this device.',
  chooseFolder: 'Choose folder',
  choosing: 'Choosing a folder…',

  /** What is done outside this app, one act a line. `docs/trainer.md` has them at length. */
  steps: 'Set up Syncthing',
  linux: [
    'Install Syncthing here, and Syncthing-Fork or BasicSync on the phone.',
    'Add each device in the other: `Actions`, `Show ID`, then scan the code.',
    'Here, share `Documents/apcy-sync` with the phone: label `apcy-sync`, type `Send & Receive`.',
    'On the phone, accept it into `Documents/apcy-sync`: type `Send & Receive`.',
    'On the phone, turn on `Autostart` and set battery use to `Unrestricted`.',
    'Choose `apcy-sync` here, and in this app on the phone.',
  ],
  android: [
    'Install Syncthing-Fork or BasicSync here, and Syncthing on the computer.',
    'Add each device in the other: `Actions`, `Show ID`, then scan the code.',
    'On the computer, share `Documents/apcy-sync` with this phone: label `apcy-sync`, type `Send & Receive`.',
    'Here, accept it into `Documents/apcy-sync`: type `Send & Receive`.',
    'Here, turn on `Autostart` and set battery use to `Unrestricted`.',
    'Choose `apcy-sync` here, and in this app on the computer.',
  ],

  // Sync, after choosing a folder that is not in use yet
  reviewTitle: 'Use this folder?',
  reviewLead: 'Its progress is added to yours. This cannot be undone.',
  reviewDevices: 'In this folder',
  answers: '{count} answers',
  oneAnswer: '1 answer',
  noAnswers: 'No answers yet',
  useFolder: 'Use this folder',
  chooseAnother: 'Choose another',
  doNotSync: 'Do not sync',
  wrongTitle: 'Wrong folder',
  insideText: 'This folder is inside the sync folder. Choose the folder that contains `v1`, not `v1` or a folder in it.',
  ownText: 'This folder belongs to Syncthing itself. Choose `{shared}` instead.',
  aboveText: 'The sync folder is inside this one. Choose `{nested}` instead.',
  unreadableTitle: 'This folder cannot be read',
  unreadableText: 'Nothing in it was used or changed. Choose it again, or choose another.',
  chosen: '`{label}`',

  // Sync, with a folder
  unsyncedHow: 'In Syncthing, share it with your other device.',
  hideDetails: 'Hide details',
  devices: 'Devices',
  thisDevice: 'This device',
  unnamed: 'Unnamed device',
  /** The same inside a sentence. */
  another: 'another device',
  lastAnswer: 'Last answer {when}',
  noOthers: 'No other device yet',
  rename: 'Rename',
  renameLabel: 'Name of this device',
  save: 'Save',
  cancel: 'Cancel',
  renameFailed: 'The name could not be saved. The old one is still in use.',
  folder: 'Folder',
  location: 'Location',
  lastPass: 'Last check',
  neverPassed: 'Not finished yet',
  counted: 'On this device',
  writeAll: 'Write everything I have',
  writingAll: 'Writing…',
  wroteAll: 'Done',
  notAllWritten: 'Not everything could be written. The line at the top says why.',
  stop: 'Stop syncing',
  chooseFailed: 'The folder chooser did not open.',
  stopFailed: 'Syncing could not be stopped. The folder is still in use.',
  inBrowser: 'A browser cannot open a sync folder. Use the app.',

  // Times
  today: 'today, {time}',
  yesterday: 'yesterday, {time}',
} as const;

/** One state of section 3.7: the sentence, the few words of it for the row in Settings, and what its button says. */
export const syncStates = {
  checking: { words: 'Looking at the folder…', short: 'Checking' },
  off: { words: syncText.offLead, short: 'Off' },
  ready: { words: 'Up to date.', short: 'Folder up to date' },
  lacks: { words: 'The folder does not have everything from {name} yet.', short: 'Folder not complete yet' },
  lacksMany: { words: 'The folder does not have everything from {count} other devices yet.', short: 'Folder not complete yet' },
  unsynced: { words: 'Syncthing does not seem to sync this folder yet.', short: 'Not in Syncthing yet' },
  waiting: { words: 'Saving to the folder…', short: 'Saving' },
  gap: { words: 'Some progress from {name} has not arrived ({count} records). Open Syncthing on both devices.', short: 'Some progress missing' },
  gapOne: { words: 'Some progress from {name} has not arrived (1 record). Open Syncthing on both devices.', short: 'Some progress missing' },
  review: { words: 'You chose a sync folder. It is not in use yet.', short: 'Not finished', action: 'Look at it' },
  missing: { words: 'The sync folder is not there. Your progress is safe on this device.', short: 'Folder not found', action: 'Choose folder' },
  withdrawn: { words: 'Android withdrew access to the folder, or the folder was deleted. Your progress is safe on this device.', short: 'No access', action: 'Allow again' },
  denied: { words: 'This app may not open the sync folder. Your progress is safe on this device.', short: 'No access', action: 'Choose folder' },
  unwritten: { words: 'Could not write to the folder. Will try again.', short: 'Could not write', action: 'Details' },
  ownStorage: { words: 'Progress from the folder could not be saved on this device. Will try again.', short: 'Could not save', action: 'Details' },
  newer: { words: 'Another device uses a newer Trainer. Update this one.', short: 'Newer app elsewhere' },
  clock: { words: 'This device’s clock looks wrong. Check the date and time.', short: 'Check the clock' },
  unsaved: { words: 'Your last answer or change is not saved yet. Do not close the app.', short: 'Not saved', action: 'Try again' },
} as const;

/** What Details adds, by the error. */
export const syncDetails = {
  'read-only': 'The app can read the folder but may not change it. Check the permissions of the folder.',
  'no-space': 'The disk is full. Free some space on this device.',
  io: 'The system reported an error with the disk or the folder.',
  safe: 'Your progress is saved on this device in the meantime.',
  notImported: 'What this device already had is safe, and the new files stay in the folder.',
  last: 'Last time it worked: {when}.',
  never: 'It has not worked since the app was opened.',
} as const;


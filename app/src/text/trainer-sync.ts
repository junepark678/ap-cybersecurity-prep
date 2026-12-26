/**
 * The words of the Trainer's Settings and Sync pages (#536). `screens/trainer/sync/messages.ts` chooses among the states.
 * Text between backticks is drawn as a name to look for: a folder, or a setting in another app.
 */
export const syncText = {
  // Settings
  programs: 'Programs',
  programsNote: 'The more programs are on, the less time each one gets. Exam dates are optional.',
  programsAsk: 'Turn off any program you are not preparing for. Exam dates are optional.',
  datesNote: 'The exam date is optional.',
  examDate: 'Exam date',
  addDate: 'Add',
  removeDate: 'Remove the exam date of',
  examPassed: 'This day has passed.',
  unsavedChange: 'This change is not saved yet.',

  // Sync, before a folder is chosen
  title: 'Sync',
  back: 'Back',
  offLead: 'Progress stays on this device.',
  offHow: 'To have it on your other devices too, choose a folder that Syncthing keeps the same on all of them.',
  shared: 'What is shared',
  sharedText: 'Your answers, results and settings, as plain text. Anyone who can open the folder can read them.',
  notShared: 'What this app does not do',
  notSharedText: 'It sends nothing. Syncthing is a separate app, and it does the copying. This app cannot see whether Syncthing is running.',
  chooseFolder: 'Choose folder',
  choosing: 'Choosing a folder…',

  stepsLinux: 'Set it up on this computer',
  stepsAndroid: 'Set it up on this phone',
  apps: 'Syncthing is free. On Android, use Syncthing-Fork or BasicSync. The older app named only Syncthing is no longer maintained.',
  linux: [
    'Install Syncthing on this computer, and one of those apps on the phone. Start both. On the phone, allow what the app asks for: access to all files, notifications and, from Android 17, the local network. It does not need your location.',
    'Connect the two: each has to be added in the other. On this computer, open Syncthing’s page in the browser, then `Actions` and `Show ID`. On the phone, add a device and scan the code. Then accept the phone on this computer.',
    'On this computer, make the folder `Documents/apcy-sync`. Add it in Syncthing with the label `apcy-sync`, as `Send & Receive`, and share it with the phone.',
    'On the phone, accept the folder. Syncthing-Fork offers it in a notification, not under `Folders`. Put it in `Documents/apcy-sync` there too, as `Send & Receive`. BasicSync asks for access to files only then.',
    'Keep Syncthing running on the phone: turn on `Autostart` in the settings of Syncthing-Fork, and set its battery use to `Unrestricted` in Android’s. Without that, open it once after each restart of the phone.',
    'Press Choose folder here and pick `apcy-sync`. Then do the same in this app on the phone.',
  ],
  android: [
    'Install one of those apps on this phone, and Syncthing on the computer. Start both. Allow what the app asks for: access to all files, notifications and, from Android 17, the local network. It does not need your location.',
    'Connect the two: each has to be added in the other. On the computer, open Syncthing’s page in the browser, then `Actions` and `Show ID`. On this phone, add a device and scan the code. Then accept the phone on the computer.',
    'On the computer, make the folder `Documents/apcy-sync`. Add it in Syncthing with the label `apcy-sync`, as `Send & Receive`, and share it with the phone.',
    'On this phone, accept the folder. Syncthing-Fork offers it in a notification, not under `Folders`. Put it in `Documents/apcy-sync` here too, as `Send & Receive`. BasicSync asks for access to files only then.',
    'Keep Syncthing running on this phone: turn on `Autostart` in the settings of Syncthing-Fork, and set its battery use to `Unrestricted` in Android’s. Without that, open it once after each restart.',
    'Press Choose folder here, open `Documents` and pick `apcy-sync`. Then do the same in this app on the computer.',
  ],
  refused: 'Folders that Android refuses',
  refusedText: 'Android does not let an app open the top level of the storage, `Download`, `Android/data` or `Android/obb`. A folder inside `Documents` works.',

  // Sync, after choosing a folder that is not in use yet
  reviewTitle: 'Use this folder?',
  reviewLead: 'It already holds progress. If you use it, that progress is added to yours.',
  reviewEmpty: 'It holds files from another device, but no answers yet. If you use it, new ones are added to yours.',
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
  chosen: 'You chose `{label}`.',

  // Sync, with a folder
  /** Under "Up to date". */
  readyMeans: 'The folder has everything from this device. Syncthing shows whether your other devices have it yet.',
  unsyncedHow: 'It holds everything from this device. In Syncthing, share it with your other device. If you deleted the folder and made it again, remove it in Syncthing, restart Syncthing and accept it again. This line goes away by itself.',
  hideDetails: 'Hide details',
  devices: 'Devices',
  thisDevice: 'This device',
  unnamed: 'Unnamed device',
  /** The same inside a sentence. */
  another: 'another device',
  lastAnswer: 'Last answer {when}',
  noOthers: 'No other device has written here yet. If one has, check that you chose the same folder on both, not one above or inside it.',
  rename: 'Rename',
  renameLabel: 'Name of this device',
  save: 'Save',
  cancel: 'Cancel',
  renameFailed: 'The name could not be saved. The old one is still in use.',
  folder: 'Folder',
  location: 'Location',
  lastPass: 'Last check of the folder',
  neverPassed: 'Not finished yet',
  counted: 'On this device',
  writeAll: 'Write everything I have',
  writingAll: 'Writing…',
  writeAllText: 'Helps when the folder was emptied, or when another device is missing answers that you see here.',
  wroteAll: 'Done. The folder now has everything this device has.',
  notAllWritten: 'Not everything could be written. The line at the top says why.',
  stop: 'Stop syncing',
  stopText: 'Your progress stays on this device, and the files stay in the folder.',
  chooseFailed: 'The folder chooser did not open.',
  stopFailed: 'Syncing could not be stopped. The folder is still in use.',
  inBrowser: 'This copy of the app runs in a browser, which cannot open a sync folder. Progress stays in this browser.',

  // Times
  today: 'today, {time}',
  yesterday: 'yesterday, {time}',
} as const;

/** One state of section 3.7: the sentence, the few words of it for the row in Settings, and what its button says. */
export const syncStates = {
  checking: { words: 'Looking at the folder…', short: 'Checking' },
  off: { words: syncText.offLead, short: 'Off' },
  ready: { words: 'Up to date.', short: 'Folder up to date' },
  readyFrom: { words: 'Up to date. Last answers from {name}: {when}.', short: 'Folder up to date' },
  lacks: { words: 'The folder does not have everything from {name} yet. That device puts it there itself, or this one does within a day.', short: 'Folder not complete yet' },
  lacksMany: { words: 'The folder does not have everything from {count} other devices yet. They put it there themselves, or this one does within a day.', short: 'Folder not complete yet' },
  unsynced: { words: 'Syncthing does not seem to sync this folder yet.', short: 'Not in Syncthing yet' },
  waiting: { words: 'Your latest progress goes into the folder in a moment.', short: 'Saving' },
  gap: { words: 'Some progress from {name} has not arrived ({count} records). Syncthing may still be copying.', short: 'Some progress missing' },
  gapOne: { words: 'Some progress from {name} has not arrived (1 record). Syncthing may still be copying.', short: 'Some progress missing' },
  review: { words: 'You chose a sync folder. It is not in use yet.', short: 'Not finished', action: 'Look at it' },
  missing: { words: 'The sync folder is not there. Your progress is safe on this device.', short: 'Folder not found', action: 'Choose folder' },
  withdrawn: { words: 'Android withdrew access to the folder, or the folder was deleted. Your progress is safe on this device.', short: 'No access', action: 'Allow again' },
  denied: { words: 'This app may not open the sync folder. Your progress is safe on this device.', short: 'No access', action: 'Choose folder' },
  unwritten: { words: 'Could not write to the folder. Will try again.', short: 'Could not write', action: 'Details' },
  ownStorage: { words: 'Progress from the folder could not be saved on this device. Will try again.', short: 'Could not save', action: 'Details' },
  newer: { words: 'Another device uses a newer Trainer. Its new records are kept but not counted here.', short: 'Newer app elsewhere' },
  clock: { words: 'This device’s clock looks wrong. Review dates may be off.', short: 'Check the clock' },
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


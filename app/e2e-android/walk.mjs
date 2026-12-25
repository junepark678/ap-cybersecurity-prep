// Walks one made-up learner through the installed Trainer on an emulator and saves a picture of each screen, held
// upright and on its side. It works through the system alone, so it runs on the release build too. The app's progress
// on that emulator is deleted first.
//
// Usage: ANDROID_SERIAL=emulator-5554 node e2e-android/walk.mjs FOLDER
import { openDevice, sleep } from './device.mjs';

const [out] = process.argv.slice(2);
if (!out) throw new Error('usage: ANDROID_SERIAL=emulator-5554 node e2e-android/walk.mjs FOLDER');
const phone = openDevice(out);
const { find, tap, shot, turn } = phone;

/** A picture upright and one on its side. The words must be there both ways. */
async function both(name, words) {
  await find(words);
  await shot(`${name}-portrait`);
  turn(1);
  await sleep(1000);
  await find(words);
  await shot(`${name}-landscape`);
  turn(0);
  await sleep(1000);
  console.log(`walk: ${name}`);
}

try {
  turn(0);
  phone.sh('logcat -c');
  phone.clear();
  phone.launch();
  await both('01-start', /^Start 5 minutes/);

  await tap(/^Start 5 minutes/);
  await both('02-question', 'Question 1');
  // Longer than the time in which a tap is taken for a slip.
  await sleep(500);
  const field = (await phone.screen()).find(({ kind }) => kind === 'EditText');
  if (field) { phone.touch(field); phone.sh('input text 1'); } else await phone.chooseFirst();
  await tap('Check');
  await both('03-feedback', 'Explanation');
  await tap('Leave');
  // Another start finds the answer.
  phone.stop();
  phone.launch();
  await both('04-start-after', /^Continue, 1 done/);

  await tap('Skills');
  await both('05-skills', /^\d+ New$|^New$/);
  await tap('Sheets');
  await both('06-sheets', 'Focus session');
  await tap(/\d min$/);
  await both('07-sheet', 'Key idea');
  await tap('Back');
  await tap('Focus session');
  await both('08-session-setup', /^Start \d+ minutes/);
  await tap(/^Start \d+ minutes/);
  await both('09-session', /^Go on to/);
  await tap('Pause');
  await tap('Leave');
  await tap('Settings');
  await both('10-settings', 'Programs');
  await tap(/^Sync/);
  await both('11-sync', 'Choose folder');

  const crash = phone.sh('logcat -d').split('\n').find(line => /FATAL EXCEPTION|Fatal signal|ANR in dev\.apcyprep|RustPanic|panicked at/.test(line));
  if (crash) throw new Error(`the app crashed: ${crash}`);
  console.log(`walk: ok, pictures in ${out}`);
} finally {
  turn(0);
}

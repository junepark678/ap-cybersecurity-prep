// The emulator as a finger and a screen reader have it: what is on screen comes from the system's accessibility tree,
// which holds the page's own names and roles, and every touch is one of the system's. Nothing here needs a debug build.
import { execFileSync } from 'node:child_process';
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

export const PACKAGE = 'dev.apcyprep.practice';
export const sleep = ms => new Promise(done => setTimeout(done, ms));

const ENTITIES = { amp: '&', lt: '<', gt: '>', quot: '"', apos: "'" };
const plain = text => text.replace(/&(?:#(\d+)|(\w+));/g, (all, code, name) => code ? String.fromCodePoint(Number(code)) : ENTITIES[name] ?? all);

/** The nodes of a `uiautomator dump` in reading order, with their box as [left, top, right, bottom] in pixels. */
export function nodesOf(xml) {
  return [...xml.matchAll(/<node ([^>]*?)\/?>/g)].map(([, attributes]) => {
    const at = Object.fromEntries([...attributes.matchAll(/([\w-]+)="([^"]*)"/g)].map(([, name, value]) => [name, plain(value)]));
    return {
      words: at.text || at['content-desc'] || '', kind: at.class.split('.').pop(), app: at.package, box: at.bounds.match(/-?\d+/g).map(Number),
      checked: at.checked === 'true', focused: at.focused === 'true', enabled: at.enabled === 'true',
    };
  });
}

export function openDevice(out, serial = process.env.ANDROID_SERIAL) {
  if (!/^emulator-\d+$/.test(serial ?? '')) throw new Error('set ANDROID_SERIAL to an emulator: this deletes the app\'s progress');
  mkdirSync(out, { recursive: true });
  const sdk = process.env.ANDROID_HOME ?? `${process.env.HOME}/Android/Sdk`;
  const adb = (args, encoding = 'utf8') => execFileSync(`${sdk}/platform-tools/adb`, ['-s', serial, ...args], { encoding, maxBuffer: 1 << 27, stdio: ['ignore', 'pipe', 'pipe'] });
  const sh = command => adb(['shell', command]).replaceAll('\r', '');

  /** Everything on screen. The tree cannot be read while something moves, so it is asked for again. */
  async function screen() {
    for (let left = 10; ; left -= 1) {
      const xml = adb(['exec-out', 'uiautomator dump /dev/tty 2>/dev/null || true']);
      if (xml.includes('</hierarchy>')) return nodesOf(xml);
      if (!left) throw new Error('the screen could not be read');
      await sleep(300);
    }
  }
  const matches = (node, words, kind) => (typeof words === 'string' ? node.words === words : words.test(node.words)) && (!kind || node.kind === kind);
  /** The first node with those words, once it is there. */
  async function find(words, { kind, within = 20_000 } = {}) {
    const end = Date.now() + within;
    for (;;) {
      const nodes = await screen();
      const found = nodes.find(node => matches(node, words, kind));
      if (found) return found;
      if (Date.now() > end) throw new Error(`not on screen: ${words}. There is: ${nodes.map(node => node.words).filter(Boolean).join(' | ')}`);
    }
  }
  const touch = ({ box: [left, top, right, bottom] }) => sh(`input tap ${(left + right) >> 1} ${(top + bottom) >> 1}`);
  const tap = async (words, options) => { const node = await find(words, options); touch(node); return node; };

  /** Chooses the first option of the question on screen, below a long passage perhaps. */
  async function chooseFirst() {
    for (let left = 10; left; left -= 1) {
      const nodes = await screen();
      const { box } = nodes.find(({ kind }) => kind === 'RadioButton'), [, floor] = nodes.find(({ words }) => words === 'Check').box;
      if (box[3] - box[1] > 100 && box[3] < floor) return touch({ box });
      const [,, right, bottom] = nodes[0].box;
      sh(`input swipe ${right >> 1} ${Math.round(bottom * 0.6)} ${right >> 1} ${Math.round(bottom * 0.35)} 300`);
      await sleep(700);
    }
    throw new Error('no option came into view');
  }

  return {
    adb, sh, screen, find, touch, tap, chooseFirst,
    key: name => sh(`input keyevent KEYCODE_${name}`),
    /** The picture is of the whole screen, with the system's bars. */
    async shot(name) {
      await sleep(400);
      writeFileSync(join(out, `${name}.png`), adb(['exec-out', 'screencap -p'], 'buffer'));
    },
    /** Opens the app from its icon, as the home screen does. */
    launch: () => sh(`am start -W -a android.intent.action.MAIN -c android.intent.category.LAUNCHER -f 0x10200000 -n ${PACKAGE}/.MainActivity`),
    stop: () => sh(`am force-stop ${PACKAGE}`),
    /** The app as after its first installation. */
    clear: () => sh(`pm clear ${PACKAGE}`),
    pid: () => sh(`pidof ${PACKAGE} || true`).trim(),
    turn: rotation => sh(`settings put system accelerometer_rotation 0; settings put system user_rotation ${rotation}`),
    /** The app whose window is in front. */
    front: () => /topResumedActivity=.*? ([\w.]+)\//.exec(sh('dumpsys activity activities'))?.[1] ?? '',
  };
}

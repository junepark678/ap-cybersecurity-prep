// sign.sh (#544) against a throwaway GNOME Keyring and the real openssl and
// apksigner. Every `keygen` and `sign` goes through throwaway-keyring.sh, which
// starts from an empty environment: the keyring of this session is never asked.
// `publish`, which asks no keyring, is run directly. Every key here is made for
// the test. Needs the Android SDK, a JDK, openssl, gpg, gnome-keyring,
// secret-tool and busctl, so it is run by hand, from app/:
// node --test scripts/android/sign.test.mjs

import assert from 'node:assert/strict';
import { execFileSync, spawnSync } from 'node:child_process';
import { chmodSync, copyFileSync, existsSync, mkdirSync, mkdtempSync, readdirSync, readFileSync, rmSync, utimesSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { after, test } from 'node:test';
import { fileURLToPath } from 'node:url';

const HERE = fileURLToPath(new URL('.', import.meta.url));
const SDK = process.env.ANDROID_HOME ?? `${process.env.HOME}/Android/Sdk`;
const TOOLS = join(SDK, 'build-tools', '36.0.0');
const PACKAGE = 'dev.apcyprep.practice';
const ENTRY = `application ${PACKAGE} use android-release-signing`;

const scratch = mkdtempSync(join(tmpdir(), 'apcy-sign-test-'));
after(() => rmSync(scratch, { recursive: true, force: true }));

const script = (path, text) => {
  writeFileSync(path, `#!/usr/bin/env bash\n${text}\n`);
  chmodSync(path, 0o755);
};
const which = name => execFileSync('sh', ['-c', `command -v ${name}`], { encoding: 'utf8' }).trim();

/** An APK as far as aapt2 and apksigner care: a manifest and one library. */
function apk(name, { code = 5, debuggable = false, abi = 'arm64-v8a', id = PACKAGE } = {}) {
  const dir = mkdtempSync(join(scratch, 'apk-'));
  const platforms = join(SDK, 'platforms');
  const jar = join(platforms, readdirSync(platforms).sort().at(-1), 'android.jar');
  writeFileSync(join(dir, 'AndroidManifest.xml'), `<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="${id}">
  <uses-sdk android:minSdkVersion="26" android:targetSdkVersion="36" />
  <application android:hasCode="false" android:debuggable="${debuggable}" />
</manifest>`);
  const out = join(scratch, name);
  execFileSync(join(TOOLS, 'aapt2'), ['link', '-I', jar, '--manifest', join(dir, 'AndroidManifest.xml'),
    '--version-code', String(code), '--version-name', '1.2', '-o', out]);
  mkdirSync(join(dir, 'lib', abi), { recursive: true });
  writeFileSync(join(dir, 'lib', abi, 'libx.so'), 'x');
  execFileSync('zip', ['-q', out, `lib/${abi}/libx.so`], { cwd: dir });
  return out;
}

/** A checkout with only what sign.sh reads, and a cache of its own. */
function checkout({ certificateSha256 = '', lastPublishedVersionCode = 0 } = {}) {
  const root = mkdtempSync(join(scratch, 'checkout-'));
  mkdirSync(join(root, 'app', 'scripts', 'android'), { recursive: true });
  mkdirSync(join(root, 'app', 'src-tauri'), { recursive: true });
  execFileSync('git', ['init', '-q', root]);
  const sign = join(root, 'app', 'scripts', 'android', 'sign.sh');
  copyFileSync(join(HERE, 'sign.sh'), sign);
  chmodSync(sign, 0o755);
  const signing = join(root, 'app', 'src-tauri', 'android-signing.json');
  const commit = value => writeFileSync(signing, JSON.stringify(value));
  commit({ certificateSha256, lastPublishedVersionCode });
  return { root, sign, signing, commit, committed: () => JSON.parse(readFileSync(signing, 'utf8')), cache: join(root, 'cache') };
}

/** `body` in bash beside a fresh keyring, with `$SIGN` the checkout's script. */
function beside(repo, body, { sdk = SDK } = {}) {
  const run = spawnSync(join(HERE, 'throwaway-keyring.sh'), ['bash', '-c', `set -u; SIGN=${repo.sign}\n${body}`], {
    encoding: 'utf8',
    env: { PATH: process.env.PATH, HOME: process.env.HOME, ANDROID_HOME: sdk, APCY_ANDROID_CACHE: repo.cache },
    timeout: 120_000,
  });
  return { status: run.status, out: run.stdout, err: run.stderr, all: run.stdout + run.stderr };
}

const signed = repo => (existsSync(join(repo.cache, 'signed')) ? readdirSync(join(repo.cache, 'signed')).sort() : []);
/** The SHA-256 of the certificate in the entry with the given attributes. */
const FINGERPRINT = `fingerprint() {
  secret-tool lookup "$@" | openssl x509 -noout -fingerprint -sha256 | sed 's/^.*=//' | tr -d ':' | tr 'A-F' 'a-f'
}`;
/** `pem SUBJECT`: a key and its certificate as one text, the shape an entry holds. */
const PEM = `pem() {
  local k; k=$(openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:4096 2>/dev/null)
  printf '%s\\n' "$k"; printf '%s\\n' "$k" | openssl req -x509 -new -key /dev/stdin -sha256 -days 100 -subj "$1"
}`;
/** An entry as the learner might already have one, under names invented for the test. */
const store = (attributes, value) => `${value} | secret-tool store --label=example ${attributes}`;
const LOCK = 'busctl --user call org.freedesktop.secrets /org/freedesktop/secrets org.freedesktop.Secret.Service Lock ao 1 /org/freedesktop/secrets/collection/login >/dev/null';

test('keygen makes one key in the entry, tells how to back it up, and never overwrites it', () => {
  const repo = checkout();
  const run = beside(repo, `${FINGERPRINT}
    $SIGN keygen; echo "first:$?"; one=$(fingerprint ${ENTRY})
    $SIGN keygen; echo "second:$?"; [ "$(fingerprint ${ENTRY})" = "$one" ] && echo unchanged
    echo "kept:$one"
    secret-tool lookup ${ENTRY} | grep -e '-----BEGIN'
    secret-tool lookup ${ENTRY} | openssl x509 -noout -text | grep 'Public-Key'`);
  assert.match(run.out, /first:0/, run.all);
  assert.match(run.out, /second:1\nunchanged/);
  assert.match(run.err, /already in the keyring/);
  assert.equal(/Certificate SHA-256: ([0-9a-f]{64})/.exec(run.out)[1], /kept:([0-9a-f]{64})/.exec(run.out)[1]);
  assert.match(run.out, /Back the key up now/);
  assert.match(run.out, /gpg --symmetric/);
  assert.match(run.out, /-----BEGIN PRIVATE KEY-----\n-----BEGIN CERTIFICATE-----\n.*\(4096 bit\)/);
  assert.doesNotMatch(run.all.replace(/^-----BEGIN .*$/gm, ''), /-----BEGIN|MII/, 'the key was printed');
  assert.equal(repo.committed().certificateSha256, '', 'the fingerprint is the learner\'s to commit');
});

test('keygen refuses once a fingerprint is committed, or a key of the learner\'s is named', () => {
  const run = beside(checkout({ certificateSha256: 'a'.repeat(64) }), `$SIGN keygen; echo "exit:$?"
    secret-tool lookup ${ENTRY} >/dev/null; echo "lookup:$?"`);
  assert.match(run.out, /exit:1\nlookup:1/, run.all);
  assert.match(run.err, /restore the old one from your backup/);
  const named = beside(checkout(), `mkdir -p ~/.config/apcy-android; echo service=example > ~/.config/apcy-android/signing-entry
    $SIGN keygen; echo "exit:$?"; secret-tool lookup ${ENTRY} >/dev/null; echo "lookup:$?"`);
  assert.match(named.out, /exit:1\nlookup:1/, named.all);
  assert.match(named.err, /names a key you already have/);
});

test('the backup that keygen names restores the same key', () => {
  const repo = checkout();
  const first = beside(repo, `$SIGN keygen
    secret-tool lookup ${ENTRY} | gpg --batch --passphrase test --symmetric --cipher-algo AES256 -o ${scratch}/backup.gpg`);
  const made = /Certificate SHA-256: ([0-9a-f]{64})/.exec(first.out)[1];
  repo.commit({ certificateSha256: made, lastPublishedVersionCode: 0 });
  const second = beside(repo, `
    gpg --batch --passphrase test -d ${scratch}/backup.gpg 2>/dev/null | secret-tool store --label='Trainer Android release key' ${ENTRY}
    $SIGN sign ${apk('restored.apk')}`);
  assert.equal(second.status, 0, second.all);
  assert.deepEqual(signed(repo), ['latest', 'trainer-1.2-5-arm64.apk', 'trainer-1.2-5-arm64.apk.sha256']);
});

test('without a committed fingerprint sign makes only files marked as test keys, and only when asked', () => {
  const repo = checkout();
  const unsigned = apk('trial.apk', { debuggable: true, abi: 'x86_64' });
  const plain = apk('plain.apk');
  const run = beside(repo, `$SIGN keygen >/dev/null
    $SIGN sign ${plain}; echo "release:$?"
    $SIGN sign --test ${unsigned} ${plain}; echo "test:$?"`);
  assert.match(run.out, /release:1/, run.all);
  assert.match(run.err, /no fingerprint is committed\. If [0-9a-f]{64} is the key/);
  assert.match(run.out, /test:0/);
  assert.deepEqual(signed(repo), [
    'latest',
    'trainer-1.2-5-arm64-TEST-KEY.apk', 'trainer-1.2-5-arm64-TEST-KEY.apk.sha256',
    'trainer-1.2-5-x86_64-TEST-KEY.apk', 'trainer-1.2-5-x86_64-TEST-KEY.apk.sha256',
  ]);
  const made = join(repo.cache, 'signed');
  execFileSync('sha256sum', ['-c', 'trainer-1.2-5-x86_64-TEST-KEY.apk.sha256'], { cwd: made });
});

test('sign says which certificate it uses, signs with v2 and v3, and takes no other', () => {
  const repo = checkout();
  const five = apk('five.apk', { code: 5 }), six = apk('six.apk', { code: 6 });
  const other = apk('other.apk', { id: 'com.example.other' });
  const debuggable = apk('debuggable.apk', { code: 6, debuggable: true });
  const kept = join(scratch, 'kept-entry');
  const made = beside(repo, `${FINGERPRINT}\n$SIGN keygen >/dev/null; fingerprint ${ENTRY}
    secret-tool lookup ${ENTRY} > ${kept}`);
  const key = made.out.trim();
  const restore = store(ENTRY, `cat ${kept}`);

  repo.commit({ certificateSha256: 'b'.repeat(64), lastPublishedVersionCode: 0 });
  const foreign = beside(repo, `${restore}\n$SIGN sign ${six}; echo "exit:$?"; $SIGN sign --test ${six}; echo "test:$?"`);
  assert.match(foreign.out, /exit:1\ntest:1/, foreign.all);
  assert.match(foreign.err, new RegExp(`certificate is ${key}, not the committed b{64}`));
  assert.match(foreign.err, /--test is for the time before the release key is committed/);
  assert.deepEqual(signed(repo), []);

  repo.commit({ certificateSha256: key, lastPublishedVersionCode: 5 });
  // No entry at all: what is refused without the key never asks for it.
  const early = beside(repo, `$SIGN sign ${five}; echo "old:$?"; $SIGN sign ${other}; echo "other:$?"
    $SIGN sign ${debuggable}; echo "debuggable:$?"`);
  assert.match(early.out, /old:1\nother:1\ndebuggable:1/, early.all);
  assert.match(early.err, /version code 5, not above 5/);
  assert.match(early.err, /is com\.example\.other/);
  assert.match(early.err, /is debuggable: a release is not/);
  assert.doesNotMatch(early.err, /keyring/);

  // As openssl and keytool print it: capitals and colons.
  const printed = key.toUpperCase().match(/../g).join(':');
  const given = beside(repo, `${restore}\n$SIGN sign --fingerprint ${'c'.repeat(64)} ${six}; echo "wrong:$?"
    $SIGN sign --fingerprint ${printed} ${six}; echo "right:$?"`);
  assert.match(given.out, /wrong:1/, given.all);
  assert.match(given.err, /the entry is the wrong one/);
  assert.match(given.out, /right:0/);
  // Said before anything is signed.
  assert.match(given.out, new RegExp(`SHA-256: +${key}\n +key: +RSA, 4096 bit\n +valid until: \\d{4}-\\d\\d-\\d\\d [\\d:]+Z\nsigned and verified \\(v2, v3\\): .*\n +certificate SHA-256: ${key}`));
  assert.deepEqual(signed(repo), ['latest', 'trainer-1.2-6-arm64.apk', 'trainer-1.2-6-arm64.apk.sha256']);
  const checked = execFileSync(join(TOOLS, 'apksigner'), ['verify', '--verbose', join(repo.cache, 'signed', 'trainer-1.2-6-arm64.apk')], { encoding: 'utf8' });
  assert.match(checked, /v2 scheme .*: true\nVerified using v3 scheme .*: true/);
  const entries = execFileSync('unzip', ['-Z1', join(repo.cache, 'signed', 'trainer-1.2-6-arm64.apk')], { encoding: 'utf8' });
  assert.doesNotMatch(entries, /META-INF\/(MANIFEST\.MF|.*\.SF)/, 'no v1 signature');
});

test('an entry is named by --entry or the learner\'s file, and no message repeats the names', () => {
  const repo = checkout();
  const unsigned = apk('named.apk');
  const run = beside(repo, `${PEM}
    ${store('service zebra-quartz account heron', 'pem /CN=Someone')}
    ${store('service debug-one account heron', "pem '/CN=Android Debug/O=Android'")}
    ${store('service twin-pair account a', 'pem /CN=A')}
    ${store('service twin-pair account b', 'pem /CN=B')}
    $SIGN sign --test ${unsigned}; echo "default:$?"
    $SIGN sign --test --entry service=debug-one ${unsigned}; echo "debug:$?"
    $SIGN sign --test --entry service=twin-pair ${unsigned}; echo "twin:$?"
    $SIGN sign --test --entry service=zebra-quartz --entry account=heron ${unsigned}; echo "option:$?"
    mkdir -p ~/.config/apcy-android
    printf '# mine\\nservice=zebra-quartz\\naccount=heron\\n' > ~/.config/apcy-android/signing-entry
    $SIGN sign --test ${unsigned}; echo "file:$?"`);
  assert.match(run.out, /default:1\ndebug:1\ntwin:1\n/, run.all);
  assert.match(run.err, /no keyring entry has the signing key's attributes/);
  assert.match(run.err, /debug key \(CN=Android Debug\)/);
  assert.match(run.err, /2 keyring entries have these attributes/);
  assert.match(run.out, /option:0/);
  assert.match(run.out, /file:0/);
  assert.doesNotMatch(run.all, /zebra-quartz|heron|debug-one|twin-pair/);
});

test('an entry that is not one key and its own certificate is refused', () => {
  const repo = checkout();
  const unsigned = apk('shape.apk');
  const run = beside(repo, `${PEM}
    a=$(pem /CN=A); b=$(pem /CN=B)
    key() { printf '%s\\n' "$1" | sed -n '/BEGIN PRIVATE/,/END PRIVATE/p'; }
    cert() { printf '%s\\n' "$1" | sed -n '/BEGIN CERT/,/END CERT/p'; }
    ${store('case two-certificates', 'printf "%s\\n%s\\n" "$a" "$(cert "$b")"')}
    ${store('case second-key', 'printf "%s\\n%s\\n%s\\n" "$(key "$a")" "$(key "$b" | openssl rsa -traditional)" "$(cert "$a")"')}
    ${store('case no-certificate', 'key "$a"')}
    ${store('case strangers', 'printf "%s\\n%s\\n" "$(key "$a")" "$(cert "$b")"')}
    ${store('case encrypted', 'printf "%s\\n%s\\n" "$(key "$a" | openssl pkcs8 -topk8 -passout pass:x)" "$(cert "$a")"')}
    ${store('case damaged', 'printf "%s\\n%s\\n" "$(key "$a" | sed 3d)" "$(cert "$a")"')}
    for case in two-certificates second-key no-certificate strangers encrypted damaged; do
      $SIGN sign --test --entry case=$case ${unsigned}; echo "$case:$?"
    done`);
  assert.match(run.out, /two-certificates:1\nsecond-key:1\nno-certificate:1\nstrangers:1\nencrypted:1\ndamaged:1/, run.all);
  assert.equal(run.err.match(/must hold one unencrypted private key/g).length, 4);
  assert.match(run.err, /do not belong together/);
  assert.match(run.err, /private key in the entry cannot be read/);
  assert.doesNotMatch(run.all, /-----BEGIN [A-Z ]+-----\n|MII/);
  assert.deepEqual(signed(repo), []);
});

test('a locked keyring or a missing entry ends with a message and changes nothing', () => {
  const repo = checkout();
  const unsigned = apk('locked.apk');
  const run = beside(repo, `$SIGN keygen >/dev/null; $SIGN sign --test ${unsigned} >/dev/null
    before=$(sha256sum ${repo.cache}/signed/*)
    $SIGN sign --test --entry service=nowhere ${unsigned}; echo "missing:$?"
    printf '' | secret-tool store --label=example case empty
    $SIGN sign --test --entry case=empty ${unsigned}; echo "empty:$?"
    ${LOCK}
    $SIGN sign --test ${unsigned}; echo "sign:$?"
    $SIGN keygen; echo "keygen:$?"
    [ "$(sha256sum ${repo.cache}/signed/*)" = "$before" ] && echo untouched`);
  assert.match(run.out, /missing:1\nempty:1\nsign:1\nkeygen:1\nuntouched/, run.all);
  assert.match(run.err, /or the entry is empty \(a restore that failed leaves one/);
  assert.match(run.err, /no keyring entry has the signing key's attributes.*Nothing was changed/);
  assert.match(run.err, /did not give the key: it is locked, the prompt was dismissed.*Nothing was changed/);
  assert.match(run.err, /the keyring is locked\. Unlock it and run keygen again/);
});

/** An SDK whose apksigner is `body`; `$REAL` is the true one. */
function sdkWith(body) {
  const sdk = mkdtempSync(join(scratch, 'sdk-'));
  const tools = join(sdk, 'build-tools', '36.0.0');
  mkdirSync(tools, { recursive: true });
  script(join(tools, 'aapt2'), `exec ${join(TOOLS, 'aapt2')} "$@"`);
  script(join(tools, 'apksigner'), `REAL=${join(TOOLS, 'apksigner')}\n${body}`);
  return sdk;
}

test('the key is in no file, argument, environment or output: apksigner reads it from a pipe', () => {
  const repo = checkout();
  const unsigned = apk('watched.apk');
  const seen = join(scratch, 'seen'), shims = mkdtempSync(join(scratch, 'shims-'));
  const note = name => `{ echo "${name} $*"; env; } >> ${seen}`;
  for (const name of ['openssl', 'secret-tool']) script(join(shims, name), `${note(name)}\nexec ${which(name)} "$@"`);
  const sdk = sdkWith(`${note('apksigner')}
if [ "$1" = sign ]; then stat -L -c 'key:%F' /dev/fd/8 >> ${seen}; fi
exec $REAL "$@"`);
  // An export of the same name from outside must not carry the key into what the script runs.
  const run = beside(repo, `export KEY_TEXT=outside; PATH=${shims}:$PATH
    $SIGN keygen && $SIGN sign --test ${unsigned}; echo "exit:$?"
    secret-tool lookup ${ENTRY} > ${scratch}/secret
    middle=$(sed -n 20p ${scratch}/secret); rm ${scratch}/secret
    grep -rlF "$middle" "$XDG_RUNTIME_DIR" "$HOME" /dev/shm/apcy-* ${scratch} 2>/dev/null; echo "files:done"
    printf '%s' "$middle" > ${scratch}/middle`, { sdk });
  assert.match(run.out, /exit:0/, run.all);
  assert.match(run.out, /\nfiles:done/);
  const middle = readFileSync(join(scratch, 'middle'), 'utf8');
  assert.ok(middle.length === 64, 'a line of the private key');
  assert.deepEqual(run.out.split('\n').filter(line => line.startsWith('/')), [], 'a file holds the key');
  const record = readFileSync(seen, 'utf8');
  assert.match(record, /^apksigner sign --key \/dev\/fd\/8 --cert \/dev\/fd\/9 /m);
  assert.match(record, /^key:fifo$/m);
  assert.ok(!record.includes(middle), 'the key was an argument or in an environment');
  assert.ok(!run.all.includes(middle), 'the key was printed');
});

/** A stub's half-written APK, at whatever follows --out. */
const HALF = 'while [ "$1" != --out ]; do shift; done; echo half > "$2"';

test('when apksigner fails or the command is interrupted, no half file and no list to publish is left', () => {
  const repo = checkout();
  const unsigned = apk('stopped.apk');
  const failing = beside(repo, `$SIGN keygen >/dev/null; $SIGN sign --test ${unsigned}; echo "exit:$?"`,
    { sdk: sdkWith(`[ "$1" = sign ] || exec $REAL "$@"; ${HALF}; exit 3`) });
  assert.match(failing.out, /exit:3/, failing.all);
  assert.deepEqual(signed(repo), ['latest']);
  assert.equal(readFileSync(join(repo.cache, 'signed', 'latest'), 'utf8'), '');

  // A group of its own, as a terminal's Ctrl-C reaches: the script and what it is waiting for.
  const interrupt = join(scratch, 'interrupt.mjs');
  writeFileSync(interrupt, `
    import { spawn } from 'node:child_process';
    import { existsSync, readdirSync } from 'node:fs';
    const run = spawn(process.argv[2], ['sign', '--test', process.argv[3]], { detached: true, stdio: 'inherit' });
    while (!existsSync(process.argv[4])) await new Promise(done => setTimeout(done, 50));
    process.kill(-run.pid, process.argv[5]);
    run.on('exit', code => console.log('exit:' + code + ' left:' + readdirSync(process.argv[6]).join()));
  `);
  for (const [signal, code] of [['SIGINT', 130], ['SIGTERM', 143], ['SIGHUP', 129]]) {
    const started = join(scratch, `started-${signal}`);
    const run = beside(repo, `$SIGN keygen >/dev/null; node ${interrupt} $SIGN ${unsigned} ${started} ${signal} ${repo.cache}/signed`,
      { sdk: sdkWith(`[ "$1" = sign ] || exec $REAL "$@"; ${HALF}; touch ${started}\nsleep 30`) });
    assert.match(run.out, new RegExp(`exit:${code} left:latest\\n`), run.all);
  }
});

test('sign takes from out only what a finished build of this commit, from committed files, left there', () => {
  const repo = checkout();
  // The real tools/android.sh, with a podman that stands in for the container: it puts $APKS into /out, or fails.
  const scripts = join(repo.root, 'app', 'scripts', 'android');
  mkdirSync(join(repo.root, 'tools'));
  copyFileSync(join(HERE, '..', '..', '..', 'tools', 'android.sh'), join(repo.root, 'tools', 'android.sh'));
  chmodSync(join(repo.root, 'tools', 'android.sh'), 0o755);
  for (const name of ['Containerfile', 'downloads.sha256', 'debs.sha256']) copyFileSync(join(HERE, name), join(scripts, name));
  // The page is built before the container starts (#543). What it holds does not matter here.
  writeFileSync(join(repo.root, 'app', 'scripts', 'build.mjs'), '');
  writeFileSync(join(repo.root, 'app', 'source'), 'one');
  writeFileSync(join(repo.root, 'elsewhere'), 'one');
  const git = (...args) => execFileSync('git', ['-C', repo.root, ...args], {
    env: { ...process.env, GIT_CONFIG_GLOBAL: '/dev/null', GIT_AUTHOR_NAME: 't', GIT_AUTHOR_EMAIL: 't@example.invalid', GIT_COMMITTER_NAME: 't', GIT_COMMITTER_EMAIL: 't@example.invalid' },
  });
  git('add', 'app', 'tools', 'elsewhere');
  git('commit', '-qm', 'one');

  const built = mkdtempSync(join(scratch, 'built-'));
  copyFileSync(apk('built-arm64.apk'), join(built, 'app-arm64-release-unsigned.apk'));
  copyFileSync(apk('built-x86_64.apk', { abi: 'x86_64' }), join(built, 'app-x86_64-release-unsigned.apk'));
  const shims = mkdtempSync(join(scratch, 'podman-'));
  script(join(shims, 'podman'), `[ "$1" = run ] || exit 0
[ -z "\${FAIL:-}" ] || exit 7
for a in "$@"; do case $a in *:/out) cp "$APKS"/* "\${a%:/out}/" ;; esac; done`);
  const build = (env = {}) => spawnSync(join(repo.root, 'tools', 'android.sh'), ['build'], {
    encoding: 'utf8',
    env: { PATH: `${shims}:${process.env.PATH}`, HOME: process.env.HOME, APCY_ANDROID_CACHE: repo.cache, APKS: built, ...env },
  });
  const sign = () => beside(repo, `$SIGN keygen >/dev/null; $SIGN sign --test`);
  const refused = why => {
    const run = sign();
    assert.equal(run.status, 1, run.all);
    assert.match(run.err, why);
    assert.deepEqual(signed(repo), []);
  };

  // APKs that lie in out without a record, as a failed build could leave them.
  mkdirSync(join(repo.cache, 'out'), { recursive: true });
  execFileSync('cp', ['-r', `${built}/.`, join(repo.cache, 'out')]);
  refused(/no finished build is recorded .*: run tools\/android\.sh build/);
  assert.equal(build({ FAIL: '1' }).status, 7);
  refused(/no finished build is recorded/);

  // Uncommitted outside app/ counts too, the signing file does not.
  writeFileSync(join(repo.root, 'elsewhere'), 'two');
  assert.equal(build().status, 0);
  refused(/built with uncommitted changes: commit or undo them, then run tools\/android\.sh build/);
  git('commit', '-qam', 'two');
  refused(/were built from commit [0-9a-f]{9}, not the checked-out [0-9a-f]{9}: run tools\/android\.sh build/);

  repo.commit({ certificateSha256: '', lastPublishedVersionCode: 1 });
  const done = build();
  assert.equal(done.status, 0, done.stderr);
  const run = sign();
  assert.equal(run.status, 0, run.all);
  assert.equal(signed(repo).filter(name => name.endsWith('TEST-KEY.apk')).length, 2);
});

/** A checkout with a release in its cache, signed by the key whose fingerprint it commits. */
function released(code) {
  const repo = checkout();
  const run = beside(repo, `key=$($SIGN keygen | sed -n 's/^Certificate SHA-256: //p')
    printf '{"certificateSha256":"%s","lastPublishedVersionCode":0}' "$key" > ${repo.signing}
    $SIGN sign ${apk(`release-${code}.apk`, { code })}`);
  assert.equal(run.status, 0, run.all);
  return repo;
}

test('publish to a folder puts a file under its final name only when it is whole', () => {
  const repo = released(7);
  const folder = mkdtempSync(join(scratch, 'synced-'));
  const app = join(folder, 'app');
  const run = (env, args = ['publish', '--folder', folder]) => spawnSync(repo.sign, args, {
    encoding: 'utf8',
    env: { PATH: process.env.PATH, HOME: process.env.HOME, ANDROID_HOME: SDK, APCY_ANDROID_CACHE: repo.cache, ...env },
  });

  // A build after the last sign: what that signed is not what is in out now.
  const newer = join(repo.cache, 'out', 'app-arm64-release-unsigned.apk');
  mkdirSync(join(repo.cache, 'out'));
  writeFileSync(newer, 'a newer build');
  utimesSync(newer, new Date(), new Date(Date.now() + 60_000));
  const stale = run({});
  assert.equal(stale.status, 1);
  assert.match(stale.stderr, /built after the last sign: run tools\/android\.sh sign/);
  assert.ok(!existsSync(app));
  assert.equal(repo.committed().lastPublishedVersionCode, 0);
  utimesSync(newer, new Date(), new Date(Date.now() - 3_600_000));

  // A copy that stops half way leaves neither name, and no part of it.
  const shims = mkdtempSync(join(scratch, 'cp-'));
  script(join(shims, 'cp'), 'head -c 100 "$2" > "$3"; exit 1');
  assert.equal(run({ PATH: `${shims}:${process.env.PATH}` }).status, 1);
  assert.deepEqual(readdirSync(app), []);
  assert.equal(repo.committed().lastPublishedVersionCode, 0);

  // Killed outright while copying, only a name that Syncthing and the app pass over is there.
  script(join(shims, 'cp'), 'head -c 100 "$2" > "$3"; kill -KILL "$PPID"');
  run({ PATH: `${shims}:${process.env.PATH}` });
  assert.deepEqual(readdirSync(app), ['.syncthing.trainer-1.2-7.apk.tmp']);

  const done = run({});
  assert.equal(done.status, 0, done.stderr);
  assert.deepEqual(readdirSync(app).sort(), ['trainer-1.2-7.apk', 'trainer-1.2-7.apk.sha256']);
  execFileSync('sha256sum', ['-c', 'trainer-1.2-7.apk.sha256'], { cwd: app });
  assert.equal(repo.committed().lastPublishedVersionCode, 7);
  // Now published: the same code is not signed again, and the signed file may still be delivered.
  assert.equal(run({}).status, 0);
  const again = beside(repo, `$SIGN sign ${apk('again.apk', { code: 7 })}`);
  assert.match(again.err, /version code 7, not above 7/);
});

test('publish by adb names the device, refuses to guess, and keeps test keys off phones', () => {
  const repo = released(8);
  const calls = join(scratch, 'adb-calls');
  /** A stand-in for adb: `devices` lists $DEVICES, and each is a phone unless it is an emulator. */
  const sdk = mkdtempSync(join(scratch, 'adb-'));
  mkdirSync(join(sdk, 'platform-tools'), { recursive: true });
  mkdirSync(join(sdk, 'build-tools'), { recursive: true });
  execFileSync('ln', ['-s', TOOLS, join(sdk, 'build-tools', '36.0.0')]);
  script(join(sdk, 'platform-tools', 'adb'), `case "$*" in
  start-server) ;;
  devices) echo 'List of devices attached'; for d in $DEVICES; do printf '%s\\tdevice\\n' $d; done; echo ;;
  *'ro.product.manufacturer'*) echo 'Maker Model, Android 17' ;;
  *ro.product.cpu.abi) echo arm64-v8a ;;
  *ro.kernel.qemu) case $2 in emulator-*) echo 1 ;; *) echo ;; esac ;;
  *' install -r '*) echo "$*" >> ${calls}; echo Success ;;
esac`);
  const publish = (devices, env = {}) => spawnSync(repo.sign, ['publish'], {
    encoding: 'utf8',
    env: { PATH: process.env.PATH, HOME: process.env.HOME, ANDROID_HOME: sdk, APCY_ANDROID_CACHE: repo.cache, DEVICES: devices, ...env },
  });

  const two = publish('PHONE1 emulator-5554');
  assert.equal(two.status, 1);
  assert.match(two.stderr, /several devices are connected: PHONE1 emulator-5554\. Set ANDROID_SERIAL/);
  assert.match(publish('').stderr, /no device is connected/);
  assert.ok(!existsSync(calls));

  const emulator = publish('emulator-5554');
  assert.equal(emulator.status, 0, emulator.stderr);
  assert.match(emulator.stdout, /Installing trainer-1\.2-8-arm64\.apk on emulator-5554: Maker Model, Android 17/);
  assert.equal(repo.committed().lastPublishedVersionCode, 0, 'an emulator is not a publication');

  const phone = publish('PHONE1 emulator-5554', { ANDROID_SERIAL: 'PHONE1' });
  assert.equal(phone.status, 0, phone.stderr);
  assert.equal(repo.committed().lastPublishedVersionCode, 8);
  assert.match(readFileSync(calls, 'utf8'), /-s PHONE1 install -r .*trainer-1\.2-8-arm64\.apk/);

  const trial = checkout();
  trial.cache = repo.cache;
  const marked = beside(trial, `$SIGN keygen >/dev/null; $SIGN sign --test ${apk('phone-trial.apk', { code: 9 })}`);
  assert.equal(marked.status, 0, marked.all);
  const refused = publish('PHONE1');
  assert.match(refused.stderr, /signed with a test key and goes on an emulator only/);
  const copy = spawnSync(trial.sign, ['publish', '--folder', scratch], {
    encoding: 'utf8', env: { PATH: process.env.PATH, HOME: process.env.HOME, ANDROID_HOME: SDK, APCY_ANDROID_CACHE: trial.cache },
  });
  assert.match(copy.stderr, /signed with a test key: it is not copied into a folder/);
});

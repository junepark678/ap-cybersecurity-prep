// The phone app has no way to a network, on an emulator: what its manifest asks for and lets in, the groups its
// processes are in, and the system's tables of sockets while it is used. It works on a release build. The app's
// progress on the emulator is deleted.
//
// Usage: ANDROID_SERIAL=emulator-5554 node e2e-android/no-network.mjs APP.apk BANK OUT [ANSWERS]
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { readdirSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';

import { checkManifest, summariseManifest } from '../scripts/check-android-config.mjs';
import { openApp } from './app.mjs';
import { openDevice, PACKAGE } from './device.mjs';
import { openBank } from './year.mjs';

/** The group that Android gives the processes of an app with the INTERNET permission. Without it, no socket is made. */
const INET = '3003';

const [apk, bankDir, out, answers = '12'] = process.argv.slice(2);
if (!out) throw new Error('usage: ANDROID_SERIAL=emulator-5554 node e2e-android/no-network.mjs APP.apk BANK OUT [ANSWERS]');
const tools = join(process.env.ANDROID_HOME ?? `${process.env.HOME}/Android/Sdk`, 'build-tools');
const aapt2 = (...args) => execFileSync(join(tools, readdirSync(tools).sort().at(-1), 'aapt2'), ['dump', ...args, resolve(apk)], { encoding: 'utf8', maxBuffer: 1 << 26 });
const manifest = aapt2('xmltree', '--file', 'AndroidManifest.xml'), { permissions, components, debuggable } = summariseManifest(manifest);
const receivers = components.filter(([kind]) => kind === 'receiver').map(([, name, exported, permission]) => ({ name, exported, permission }));
/** What stands in the manifest of one receiver. */
const receiver = name => manifest.split(/\n(?=\s*E: )/).find(part => /^\s*E: receiver/.test(part) && part.includes(`"${name}"`));
console.log(`permissions: ${permissions.join(', ')}\nreceivers: ${receivers.map(one => JSON.stringify(one)).join('\n           ')}`);
// A debug build differs from a release in this one thing.
assert.deepEqual(checkManifest(manifest).filter(line => !line.startsWith('manifest debuggable')), [], 'the manifest asks for and lets in what the repository says, and nothing else');
assert.ok(!permissions.includes('android.permission.INTERNET'));
assert.match(receiver(`${PACKAGE}.outside.ReminderReceiver`), /:enabled\([^)]*\)=false/, 'the reminder is off until it is switched on');

const phone = openDevice(out), { sh } = phone, app = openApp(phone, { bank: openBank(bankDir) });
phone.install(apk);
const uid = Number(sh(`su 0 stat -c %u /data/data/${PACKAGE}`).trim());
const seen = { samples: 0, sockets: new Set(), lines: 0, groups: {} };
/** The app's process, and the web view's own, which is of another user. */
const processes = () => sh('su 0 ps -A -o PID,NAME').split('\n').map(line => line.trim().split(/\s+/)).filter(([, name = '']) => name === PACKAGE || name.includes('webview:sandboxed'));
function look() {
  const rows = sh('su 0 cat /proc/net/tcp /proc/net/tcp6 /proc/net/udp /proc/net/udp6').split('\n').map(line => line.trim().split(/\s+/)).filter(([first]) => /^\d+:$/.test(first));
  for (const row of rows) if (Number(row[7]) === uid) seen.sockets.add(row.slice(1, 4).join(' '));
  seen.lines = Math.max(seen.lines, rows.length);
  seen.samples += 1;
  for (const [pid, name] of processes()) {
    const groups = /^Groups:\s*(.*)$/m.exec(sh(`su 0 cat /proc/${pid}/status 2>/dev/null || true`))?.[1];
    if (groups !== undefined) seen.groups[name.replace(/:.*:\d+$/, ':sandboxed')] = groups.trim();
  }
}
/** Every call of the app's processes that makes a socket or connects one, with the kind of address, until it is stopped. */
function trace() {
  const file = '/data/local/tmp/apcy-calls', pids = processes().map(([pid]) => `-p ${pid}`).join(' ');
  sh(`su 0 sh -c 'strace -f -qq -e trace=socket,connect,sendto,sendmsg -o ${file} ${pids} >/dev/null 2>&1 &'`);
  return () => {
    sh('su 0 pkill -INT strace || true');
    const calls = sh(`su 0 cat ${file}; su 0 rm -f ${file}`).split('\n').filter(Boolean);
    return { traced: calls.length, internet: calls.filter(line => /AF_INET6?\b/.test(line)) };
  };
}
const timer = setInterval(() => { try { look(); } catch { /* the app is between two processes */ } }, 1000);
try {
  phone.launch();
  await app.firstRun();
  const stop = trace();
  for (let k = 0; k < Number(answers); k += 1) await app.answer(['right', 'wrong', 'unknown'][k % 3]);
  for (const page of ['Skills', 'Progress', 'Sync', 'Practice']) await app.go(page);
  seen.calls = stop();
} finally { clearInterval(timer); }
look();
const report = { version: phone.versionOf(), debuggable, permissions, receivers, uid, samples: seen.samples, linesInTheTables: seen.lines, socketsOfTheApp: [...seen.sockets], groupsOfItsProcesses: seen.groups, calls: seen.calls };
console.log(JSON.stringify(report, null, 2));
writeFileSync(join(out, 'report.json'), `${JSON.stringify(report, null, 2)}\n`);
assert.deepEqual(report.socketsOfTheApp, [], 'the app holds no socket');
assert.deepEqual(report.calls.internet, [], 'no call that has to do with the internet');
assert.ok(report.calls.traced > 0, 'the calls were seen');
assert.ok(Object.keys(seen.groups).length && seen.lines > 0, 'there was something to look at');
for (const [name, groups] of Object.entries(seen.groups)) assert.ok(!groups.split(/\s+/).includes(INET), `${name} is not in the group that may open sockets`);
app.close();
console.log('PASS no network');

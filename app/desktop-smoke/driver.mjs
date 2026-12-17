// Starting and stopping `tauri-driver`, the app it launches, and everything below them.
//
// Teardown is by process group (the driver is spawned detached, so it leads its
// own group) and then by token: any process that still carries the run token in
// its environment after the group is gone is a leak, and is killed and reported.

import { spawn, spawnSync } from 'node:child_process';
import { createWriteStream } from 'node:fs';
import { createServer } from 'node:net';
import { join } from 'node:path';

import { WebDriverClient } from './webdriver.mjs';
import { processesWithToken, listeningSockets } from './procfs.mjs';

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

/** A free loopback TCP port. */
export function freePort() {
  return new Promise((resolve, reject) => {
    const server = createServer();
    server.once('error', reject);
    server.listen(0, '127.0.0.1', () => {
      const { port } = server.address();
      server.close(() => resolve(port));
    });
  });
}

/** `taskkill` arguments that end a process and everything it started. */
export function windowsKillArgs(pid) {
  return ['/PID', String(pid), '/T', '/F'];
}

function signalGroup(pid, signal) {
  if (process.platform === 'win32') {
    // There are no process groups or signals: end the whole tree.
    spawnSync('taskkill', windowsKillArgs(pid), { stdio: 'ignore', windowsHide: true });
    return true;
  }
  try {
    process.kill(-pid, signal);
    return true;
  } catch {
    return false;
  }
}

function alive(pid) {
  try {
    process.kill(pid, 0);
    return true;
  } catch {
    return false;
  }
}

/**
 * Start `tauri-driver` on loopback ports and wait until it answers.
 *
 * @param {{driverBin: string, nativeDriver?: string, env: NodeJS.ProcessEnv, logDir?: string, label?: string}} options
 */
export async function startDriver({ driverBin, nativeDriver, env, logDir, label = 'driver' }) {
  const port = await freePort();
  const nativePort = await freePort();
  const args = ['--port', String(port), '--native-port', String(nativePort)];
  if (nativeDriver) args.push('--native-driver', nativeDriver);
  const child = spawn(driverBin, args, { env, detached: true, windowsHide: true, stdio: ['ignore', 'pipe', 'pipe'] });
  const output = [];
  const sink = logDir ? createWriteStream(join(logDir, `${label}.log`), { flags: 'a' }) : null;
  const capture = (chunk) => {
    output.push(String(chunk));
    if (output.length > 200) output.shift();
    sink?.write(chunk);
  };
  child.stdout.on('data', capture);
  child.stderr.on('data', capture);
  let exit = null;
  child.on('exit', (code, signal) => {
    exit = { code, signal };
  });
  child.on('error', (error) => {
    exit = { code: null, signal: null, error: String(error) };
  });
  const client = new WebDriverClient(`http://127.0.0.1:${port}`);
  try {
    // The driver must answer within the budget unless it already died.
    const deadline = Date.now() + 20_000;
    for (;;) {
      if (exit) throw new Error(`${driverBin} exited at start (${JSON.stringify(exit)}): ${output.join('').slice(-400)}`);
      try {
        await client.status();
        break;
      } catch (error) {
        if (Date.now() > deadline) throw new Error(`${driverBin} did not answer on port ${port}: ${error.message}\n${output.join('').slice(-400)}`);
        await sleep(100);
      }
    }
  } catch (error) {
    signalGroup(child.pid, 'SIGKILL');
    throw error;
  }
  return {
    client,
    pid: child.pid,
    port,
    nativePort,
    output: () => output.join(''),
    exited: () => exit,
    /** Stop the driver group; resolves when no process of the group is left. */
    async stop({ graceMs = 4000 } = {}) {
      sink?.end();
      if (!alive(child.pid) && !exit) return;
      signalGroup(child.pid, 'SIGTERM');
      const deadline = Date.now() + graceMs;
      while (alive(child.pid) && Date.now() < deadline) await sleep(50);
      if (alive(child.pid)) signalGroup(child.pid, 'SIGKILL');
      for (let i = 0; i < 40 && alive(child.pid); i += 1) await sleep(50);
    },
  };
}

/** Kill every process that still carries the token; return what was found. */
export async function killLeftovers(token, { graceMs = 2000 } = {}) {
  const first = processesWithToken(token);
  if (first.length === 0) return [];
  for (const entry of first) {
    try {
      process.kill(entry.pid, 'SIGTERM');
    } catch {
      // gone already
    }
  }
  const deadline = Date.now() + graceMs;
  while (Date.now() < deadline && processesWithToken(token).length > 0) await sleep(50);
  for (const entry of processesWithToken(token)) {
    try {
      process.kill(entry.pid, 'SIGKILL');
    } catch {
      // gone already
    }
  }
  for (let i = 0; i < 40 && processesWithToken(token).length > 0; i += 1) await sleep(50);
  return first.map((entry) => ({ pid: entry.pid, comm: entry.comm, exe: entry.exe }));
}

/** Run the app a second time with the same environment (the single-instance check). */
export function launchSecond({ appPath, env, timeoutMs = 15_000 }) {
  return new Promise((resolve) => {
    const started = Date.now();
    const child = spawn(appPath, [], { env, detached: true, windowsHide: true, stdio: ['ignore', 'ignore', 'pipe'] });
    let stderr = '';
    child.stderr.on('data', (chunk) => {
      stderr += String(chunk);
    });
    let settled = false;
    const done = (value) => {
      if (settled) return;
      settled = true;
      clearTimeout(timer);
      resolve({ ...value, elapsedMs: Date.now() - started, stderr: stderr.slice(-400) });
    };
    const timer = setTimeout(() => {
      signalGroup(child.pid, 'SIGKILL');
      done({ exited: false, code: null, signal: 'timeout-killed' });
    }, timeoutMs);
    child.on('exit', (code, signal) => done({ exited: true, code, signal }));
    child.on('error', (error) => done({ exited: false, code: null, signal: String(error) }));
  });
}

/** Sockets the driver tree listens on, to prove it stays on loopback. */
export function driverListeners(token) {
  return listeningSockets(processesWithToken(token).map((entry) => entry.pid));
}

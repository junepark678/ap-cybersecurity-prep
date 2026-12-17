// Linux process and socket inspection through /proc, for the smoke only.
//
// A process belongs to a smoke run when its environment carries the run's token
// (`APCY_SMOKE_TOKEN`). The token is set on the driver, so the app and its web
// helper processes inherit it however deep the tree is.

import { readFileSync, readdirSync, readlinkSync } from 'node:fs';

export const TOKEN_VAR = 'APCY_SMOKE_TOKEN';

function safe(read, fallback) {
  try {
    return read();
  } catch {
    return fallback;
  }
}

/** Every live process whose environment holds `TOKEN_VAR=<token>`. */
export function processesWithToken(token, proc = '/proc') {
  const needle = `${TOKEN_VAR}=${token}`;
  const found = [];
  for (const entry of safe(() => readdirSync(proc), [])) {
    if (!/^\d+$/.test(entry)) continue;
    const environ = safe(() => readFileSync(`${proc}/${entry}/environ`, 'latin1'), '');
    if (!environ.split('\0').includes(needle)) continue;
    const stat = safe(() => readFileSync(`${proc}/${entry}/stat`, 'latin1'), '');
    // pid (comm) state ppid ...: comm may hold spaces and parentheses, so split after the last ')'.
    const tail = stat.slice(stat.lastIndexOf(')') + 2).split(' ');
    found.push({
      pid: Number(entry),
      ppid: Number(tail[1]),
      state: tail[0],
      comm: stat.slice(stat.indexOf('(') + 1, stat.lastIndexOf(')')),
      exe: safe(() => readlinkSync(`${proc}/${entry}/exe`), ''),
      cmdline: safe(() => readFileSync(`${proc}/${entry}/cmdline`, 'latin1'), '').split('\0').filter(Boolean),
    });
  }
  return found.filter((process) => process.state !== 'Z');
}

/** Socket inodes held open by a process. */
export function socketInodes(pid, proc = '/proc') {
  const inodes = new Set();
  for (const fd of safe(() => readdirSync(`${proc}/${pid}/fd`), [])) {
    const target = safe(() => readlinkSync(`${proc}/${pid}/fd/${fd}`), '');
    const match = /^socket:\[(\d+)\]$/.exec(target);
    if (match) inodes.add(match[1]);
  }
  return inodes;
}

const TCP_STATES = { '01': 'ESTABLISHED', '02': 'SYN_SENT', '03': 'SYN_RECV', '06': 'TIME_WAIT', '0A': 'LISTEN', '07': 'CLOSE' };

/** Decode `/proc/net/*` hex addresses (`0100007F:1F90`, or 32 hex digits for IPv6). */
export function decodeAddress(hex) {
  const [address, port] = hex.split(':');
  const bytes = address.match(/../g).map((pair) => parseInt(pair, 16));
  if (bytes.length === 4) {
    return { ip: bytes.reverse().join('.'), port: parseInt(port, 16), v6: false };
  }
  // Four little-endian 32-bit words.
  const words = [];
  for (let index = 0; index < 16; index += 4) {
    words.push(bytes.slice(index, index + 4).reverse());
  }
  const flat = words.flat();
  const groups = [];
  for (let index = 0; index < 16; index += 2) groups.push(((flat[index] << 8) | flat[index + 1]).toString(16));
  return { ip: groups.join(':'), port: parseInt(port, 16), v6: true, raw: flat };
}

const isZero = (decoded) => (decoded.v6 ? decoded.raw.every((byte) => byte === 0) : decoded.ip === '0.0.0.0');

/** 127.0.0.0/8, ::1 and ::ffff:127.0.0.0/8. The unspecified address (all interfaces) is not loopback. */
export function isLoopbackAddress(decoded) {
  if (!decoded.v6) return decoded.ip.startsWith('127.');
  const bytes = decoded.raw;
  const loopback = bytes.slice(0, 15).every((byte) => byte === 0) && bytes[15] === 1;
  const mapped = bytes.slice(0, 10).every((byte) => byte === 0) && bytes[10] === 0xff && bytes[11] === 0xff && bytes[12] === 127;
  return loopback || mapped;
}

/** Parse the text of a /proc/net/{tcp,tcp6,udp,udp6} file into rows. */
export function parseNetTable(text, protocol) {
  const rows = [];
  for (const line of text.split('\n').slice(1)) {
    const columns = line.trim().split(/\s+/);
    if (columns.length < 10) continue;
    rows.push({
      protocol,
      local: decodeAddress(columns[1]),
      remote: decodeAddress(columns[2]),
      state: TCP_STATES[columns[3]] ?? columns[3],
      inode: columns[9],
    });
  }
  return rows;
}

export function netRows(proc = '/proc') {
  const rows = [];
  for (const [file, protocol] of [['tcp', 'tcp'], ['tcp6', 'tcp'], ['udp', 'udp'], ['udp6', 'udp']]) {
    rows.push(...parseNetTable(safe(() => readFileSync(`${proc}/net/${file}`, 'utf8'), ''), protocol));
  }
  return rows;
}

/**
 * Sockets held by the given pids that can carry traffic off this machine: a listener on anything
 * but loopback (0.0.0.0 listens on every interface), a connection to a non-loopback peer, or an
 * unconnected socket bound to a specific non-loopback address.
 */
export function externalSockets(pids, proc = '/proc') {
  const owned = new Set();
  for (const pid of pids) for (const inode of socketInodes(pid, proc)) owned.add(inode);
  return netRows(proc).filter((row) => {
    if (!owned.has(row.inode)) return false;
    if (row.state === 'LISTEN') return !isLoopbackAddress(row.local);
    if (isZero(row.remote)) return !isLoopbackAddress(row.local) && !isZero(row.local);
    return !isLoopbackAddress(row.remote);
  });
}

/** Sockets in LISTEN state held by the given pids. */
export function listeningSockets(pids, proc = '/proc') {
  const owned = new Set();
  for (const pid of pids) for (const inode of socketInodes(pid, proc)) owned.add(inode);
  return netRows(proc).filter((row) => owned.has(row.inode) && row.protocol === 'tcp' && row.state === 'LISTEN');
}

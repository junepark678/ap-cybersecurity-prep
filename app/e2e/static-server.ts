import http from 'node:http';
import { createReadStream, statSync } from 'node:fs';
import type { AddressInfo } from 'node:net';
import { extname, resolve, sep } from 'node:path';

const types: Record<string, string> = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.woff2': 'font/woff2', '.svg': 'image/svg+xml', '.txt': 'text/plain; charset=utf-8' };

/**
 * Serves one directory on a loopback port chosen by the operating system (never a fixed port, so a stale server of
 * another build cannot be reused by mistake). Responses are not cacheable. Returns the origin and a closer.
 */
export async function startStaticServer(rootArgument: string): Promise<{ origin: string; close: () => Promise<void> }> {
  const root = resolve(rootArgument);
  const server = http.createServer((req, res) => {
    let path: string;
    try { path = resolve(root, `.${decodeURIComponent(new URL(req.url ?? '/', 'http://localhost').pathname)}`); }
    catch { res.writeHead(400).end(); return; }
    if (path !== root && !path.startsWith(root + sep)) { res.writeHead(403).end(); return; }
    try {
      if (statSync(path).isDirectory()) path = resolve(path, 'index.html');
      res.writeHead(200, { 'content-type': types[extname(path)] ?? 'application/octet-stream', 'cache-control': 'no-store' });
      createReadStream(path).pipe(res);
    } catch { res.writeHead(404, { 'cache-control': 'no-store' }).end('not found'); }
  });
  await new Promise<void>((done, fail) => { server.once('error', fail); server.listen(0, '127.0.0.1', done); });
  const { port } = server.address() as AddressInfo;
  return { origin: `http://127.0.0.1:${port}`, close: () => new Promise<void>(done => { server.close(() => done()); server.closeAllConnections(); }) };
}

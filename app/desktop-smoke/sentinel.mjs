// A loopback HTTP server that records every request it receives.
//
// The page is never expected to reach it: every probe that points at the
// sentinel is a request the policy or the navigation guard must have refused.
// A hit is therefore evidence of external traffic or a navigation that got
// through. It binds 127.0.0.1 only.

import { createServer } from 'node:http';

export async function startSentinel() {
  const hits = [];
  const server = createServer((request, response) => {
    hits.push({ method: request.method, url: request.url, at: Date.now(), origin: request.headers.origin ?? null });
    response.writeHead(200, { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-store' });
    response.end('<!doctype html><title>sentinel</title><p>sentinel reached</p>');
  });
  server.on('upgrade', (request, socket) => {
    hits.push({ method: 'UPGRADE', url: request.url, at: Date.now(), origin: request.headers.origin ?? null });
    socket.destroy();
  });
  await new Promise((resolve, reject) => {
    server.once('error', reject);
    server.listen(0, '127.0.0.1', resolve);
  });
  const { port } = server.address();
  return {
    port,
    url: `http://127.0.0.1:${port}/`,
    hits,
    count: () => hits.length,
    close: () =>
      new Promise((resolve) => {
        server.close(() => resolve());
        server.closeAllConnections?.();
      }),
  };
}

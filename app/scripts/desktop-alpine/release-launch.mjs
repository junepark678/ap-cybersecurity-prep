import assert from 'node:assert/strict';

const mandatoryChecks = [
  'page: the packaged release catalogue and rendered content match',
  'processes: program and both WebKit helpers run through the bundled loader',
  'processes: no host library or executable code is mapped',
];

export function checkReleaseLaunch(launch, bundle) {
  assert.equal(launch.appimage?.sha256, bundle.sha256, 'matrix launched a different AppImage');
  assert.equal(launch.appimage?.file, bundle.name);
  assert.equal(launch.distro, 'fedora45');
  assert.equal(launch.session, 'x11');
  assert.equal(launch.passed, true, 'matrix did not report success');
  assert.ok(!Object.hasOwn(launch, 'error'), 'matrix reported a probe error');
  const { checks } = launch;
  assert.ok(checks && typeof checks === 'object' && !Array.isArray(checks), 'matrix did not record checks');
  for (const name of mandatoryChecks) assert.ok(Object.hasOwn(checks, name), 'missing mandatory matrix check: ' + name);
  for (const [name, check] of Object.entries(checks)) assert.equal(check?.pass, true, 'failed matrix check: ' + name);
}

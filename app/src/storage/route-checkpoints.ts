import type { RouteCheckpointPort } from '../engine/plan-session';

// #340 owns versioned attempt snapshots, export and import. This port stores
// only the route transaction, without changing the legacy attempt record.
export function routeCheckpoints(storage: Pick<Storage, 'getItem' | 'setItem'> | null): RouteCheckpointPort {
  const keyFor = ({ attempt, examHash, source }: Parameters<RouteCheckpointPort['read']>[0]) =>
    'apcy:v2:route:' + JSON.stringify([attempt, examHash, source]);

  return {
    read(identity) {
      if (!storage) throw new Error('Route storage unavailable');
      const raw = storage.getItem(keyFor(identity));
      return raw === null ? null : JSON.parse(raw);
    },
    write(identity, expected, next) {
      if (!storage) throw new Error('Route storage unavailable');
      const key = keyFor(identity);
      if (storage.getItem(key) !== (expected === null ? null : JSON.stringify(expected)))
        throw new Error('Route checkpoint changed');
      const raw = JSON.stringify(next);
      storage.setItem(key, raw);
      if (storage.getItem(key) !== raw) throw new Error('Route checkpoint was not saved');
    }
  };
}

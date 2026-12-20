import { describe, expect, it } from 'vitest';
import { full } from '../../testing/session-support';
import { activeTools, LEGACY_TOOLS } from './tools';

describe('the active module tools (#347)', () => {
  it('offers no calculator and no reference in a legacy two-section sitting (DEC-15)', () => {
    expect(activeTools(full.pack)).toBe(LEGACY_TOOLS);
    expect(LEGACY_TOOLS).toEqual({ calculator: { mode: 'off', onEnter: 'keep' }, reference: false });
    expect(Object.isFrozen(LEGACY_TOOLS) && Object.isFrozen(LEGACY_TOOLS.calculator)).toBe(true);
  });
});

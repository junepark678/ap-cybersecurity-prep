import { describe, expect, it } from 'vitest';
import { local } from '../../../testing/local-storage';
import { nextSwitch, questionNote } from './device';

const refusing = () => { const refuse = () => { throw new Error('refused'); }; return { getItem: refuse, setItem: refuse, removeItem: refuse }; };

describe('the switch of this device', () => {
  it('stands as the device has it until the learner moves it, and then as they left it', () => {
    for (const phone of [true, false]) {
      const storage = local();
      expect(nextSwitch(storage, phone).on()).toBe(phone);
      nextSwitch(storage, phone).set(!phone);
      expect(nextSwitch(storage, phone).on()).toBe(!phone);
      expect(nextSwitch(storage, !phone).on()).toBe(!phone);
    }
  });

  it('is said once, and only where it is on by itself', () => {
    const phone = local();
    expect(nextSwitch(phone, true).news()).toBe(true);
    expect(nextSwitch(phone, true).news()).toBe(false);
    expect(nextSwitch(local(), false).news()).toBe(false);
    const moved = nextSwitch(local(), true);
    moved.set(true);
    expect(moved.news()).toBe(false);
  });

  it('holds while the app is open where nothing can be kept', () => {
    const at = nextSwitch(refusing(), true);
    expect(at.news()).toBe(true);
    expect(at.news()).toBe(false);
    at.set(false);
    expect(at.on()).toBe(false);
  });
});

describe('the note of the question on screen', () => {
  it('is there after a restart, and gone once it is taken back', () => {
    const storage = local();
    questionNote(storage).write('a');
    expect(questionNote(storage).read()).toBe('a');
    questionNote(storage).write(null);
    expect(questionNote(storage).read()).toBeNull();
    expect([...storage.raw.keys()]).toEqual(['other']);
  });
});

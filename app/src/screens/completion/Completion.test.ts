// @vitest-environment jsdom
import { h, render } from 'preact';
import { act } from 'preact/test-utils';
import { afterEach, describe, expect, it, vi } from 'vitest';
import type { SaveStatus } from '../../storage';
import { text } from '../../text/catalogue';
import { Completion, GUIDANCE, type CompletionProps } from './Completion';

const host = document.body.appendChild(document.createElement('div'));
afterEach(() => { act(() => { render(null, host); }); });
const buttons = () => [...host.querySelectorAll('button')];
const button = (label: string) => buttons().find(node => node.textContent === label)!;
const click = (label: string) => act(() => { button(label).click(); });
const heading = () => host.querySelector('h1')!;
const status = () => host.querySelector('[role="status"]')!;
function draw(save: SaveStatus | null, props: Partial<CompletionProps> = {}) {
  act(() => {
    render(h(Completion, { save, onReturnHome: vi.fn(), onHelp: vi.fn(), onRetry: vi.fn(), ...props }), host);
  });
}

describe('the completion screen (#94)', () => {
  it('draws the strip, heading, save line, illustrated card and pill in order (UI-END-01)', () => {
    draw('saved');
    const order = [...host.querySelectorAll('nav, h1, .Completion__status, section, .Completion__action')];
    expect(order.map(node => node.className)).toEqual(['Completion__strip', 'Completion__heading',
      'Completion__status', 'Completion__card', 'Completion__action']);
    expect(host.querySelector('.Artwork--completion-motif')?.getAttribute('aria-hidden')).toBe('true');
    expect(order[3].querySelector('.Artwork--completion-illustration')?.getAttribute('aria-hidden')).toBe('true');
    expect(order[3].querySelector('button')).toBeNull();
    expect(order[4].querySelector('.Pill--attention')).toBe(button(text.returnHome));
    expect(order[0].getAttribute('aria-label')).toBe(text.completionLinks);
    expect(order[3].getAttribute('aria-label')).toBe(text.completionGuidance);
  });

  it('holds exactly three guidance groups of our own words (UI-END-03)', () => {
    draw('saved');
    const groups = [...host.querySelectorAll('.Completion__group')];
    expect(groups).toHaveLength(3);
    expect(groups.map(group => [...group.children].map(child => child.textContent))).toEqual(GUIDANCE);
  });

  it('offers Help and both routes Home, leaving Results on Home (DEC-31)', () => {
    const onReturnHome = vi.fn(), onHelp = vi.fn();
    draw('saved', { onReturnHome, onHelp });
    expect(buttons().map(node => node.textContent)).toEqual([text.helpTitle, text.home, text.returnHome]);
    click(text.helpTitle);
    click(text.home);
    click(text.returnHome);
    expect(onHelp).toHaveBeenCalledOnce();
    expect(onReturnHome).toHaveBeenCalledTimes(2);
  });

  const lines: [SaveStatus | null, string][] = [
    [null, text.completionSaving], ['pending', text.completionSaving], ['saved', text.completionSaved],
    ['failed', text.completionFailed], ['unavailable', text.completionUnavailable], ['superseded', text.completionSuperseded],
  ];
  it.each(lines)('describes the heading with the actual save status for %s (DEC-30)', (save, line) => {
    draw(save);
    expect(heading().textContent).toBe(text.completionHeading);
    expect(document.getElementById(heading().getAttribute('aria-describedby')!)?.textContent).toBe(line);
    expect(host.textContent?.includes(text.completionSaved)).toBe(save === 'saved');
    expect(host.querySelector('.Completion')!.hasAttribute('inert')).toBe(save === 'superseded');
    expect(host.textContent).not.toMatch(/submitted|uploaded|exported|downloaded|\.json/i);
  });

  it.each(['failed', 'unavailable'] as const)('keeps %s work recoverable and announces retry without losing focus', save => {
    const recovery = { id: 'a', examId: 'exam', name: 'Robin', form: 'Practice Exam 1', download: vi.fn() };
    const onRetry = vi.fn();
    draw(save, { recovery, onRetry });
    expect(document.activeElement).toBe(heading());
    const live = status();
    const warning = host.querySelector('[role="alert"]')!;
    const first = warning.firstElementChild;
    expect(warning.textContent).not.toContain(text.saveRetry);
    expect(button(text.exportAttempt)).toBeDefined();
    button(text.saveRetry).focus();
    click(text.saveRetry);
    expect(onRetry).toHaveBeenCalledOnce();
    expect(document.activeElement).toBe(button(text.saveRetry));
    expect(warning.firstElementChild).not.toBe(first);
    draw('saved');
    expect(status()).toBe(live);
    expect(live.textContent).toBe(text.completionSaved);
    expect(document.activeElement).toBe(button(text.returnHome));
    expect(host.querySelector('[role="alert"]')).toBeNull();
    expect(button(text.saveRetry)).toBeUndefined();
    expect(button(text.exportAttempt)).toBeUndefined();
  });
});

import { expect, it } from 'vitest';
import type { Skill } from '../../../trainer/types';
import { grouped, matching } from './list';

const skill = (id: string, program: Skill['program'], group: string, title: string): Skill =>
  ({ id, program, group, group_title: group.toUpperCase(), title, order: 1, source: id });
const SKILLS = [
  skill('cy-1-1', 'cy', 'unit 1', 'Risk'), skill('cy-1-2', 'cy', 'unit 1', 'Threats and attacks'),
  skill('bc-a', 'bc', 'unit 3', 'Chain rule'), skill('bc-b', 'bc', 'unit 4', 'L’Hospital’s rule'),
];

it('groups sheets by program and unit, in their order', () => {
  expect(grouped(SKILLS).map(({ program, groups }) => [program, groups.map(({ title, skills }) => [title, skills.length])]))
    .toEqual([['cy', [['UNIT 1', 2]]], ['bc', [['UNIT 3', 1], ['UNIT 4', 1]]]]);
});

it('finds sheets by words of the title, the unit or the program, titles first', () => {
  const find = (query: string) => matching(SKILLS, query).map(({ id }) => id);
  expect(find('chain')).toEqual(['bc-a']);
  expect(find('  RULE ')).toEqual(['bc-a', 'bc-b']);
  expect(find("l'hos")).toEqual(['bc-b']);
  expect(find('unit 1')).toEqual(['cy-1-1', 'cy-1-2']);
  expect(find('calculus unit 4')).toEqual(['bc-b']);
  expect(find('nothing')).toEqual([]);
});

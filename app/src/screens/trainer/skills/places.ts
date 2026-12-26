/**
 * Where the learner can be in this part of the Trainer: the skills, one of them, an answer to look at again (by the id
 * of its record), the end of a set and the numbers. The host shows `Progress` at all of them.
 */
export type ProgressPlace = 'skills' | 'progress' | `skill/${string}` | `answer/${string}` | `summary/${string}`;

export const isProgress = (place: string): place is ProgressPlace =>
  place === 'skills' || place === 'progress' || /^(?:skill|answer|summary)\//.test(place);
/** The destination a place belongs to, which its tab shows. */
export const sectionOf = (place: ProgressPlace): 'start' | 'skills' | 'progress' => place === 'progress' ? place : place.startsWith('summary/') ? 'start' : 'skills';

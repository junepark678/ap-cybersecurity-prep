/** The pages behind the rows of Settings that are about what the learner wants. The host shows `Goals` at all of them. */
export type GoalsPlace = 'placement' | 'stars' | 'mocks' | 'reset';

export const isGoals = (place: string): place is GoalsPlace => ['placement', 'stars', 'mocks', 'reset'].includes(place);

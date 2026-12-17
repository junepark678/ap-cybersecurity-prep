// The engine's public surface. Screens and the shell import from here.
export { createEngine, FIVE_MINUTE_SECONDS } from './engine';
export { examShape, type ExamShape } from './exam';
export { SECTION_WEIGHTS, composite, computeResults, criteriaOf, criterionId, formatPercent } from './scoring';
export {
  DEFAULT_OPTIONS, RESPONSE_CHAR_LIMIT, isResponseAnswered, mergeOptions, responseLength, snapshotProblem
} from './validate';
export * from './types';

/**
 * Strings of the plan lab (dist/gallery-plan.html, development builds only): a test bench that draws the v2 fixture
 * forms through the subject view, since the plan sitting (src/screens/plan, #339) does not draw through the frame yet.
 * Nothing here ships in a release build.
 */
export const planLabText = {
  windowTitle: 'Plan lab',
  student: 'Lab student',
  resultsLead: 'Plan lab: {form}',
  unknownForm: 'The plan lab has no form {form}.',
  invalidPlan: 'The plan lab could not read {form}: {codes}',
  backToSitting: 'Back to the sitting',
  openResults: 'Show results',
} as const;

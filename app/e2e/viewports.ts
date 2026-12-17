/**
 * Viewports for the visual assertions, identical in both HTTP projects. The three required viewports of issue #72 use
 * 1920×1080 as the flow reference. The gallery also checks the 1909×951 shell. Include the layout
 * checks 1280×768 and 960×540 of ADR 0002 section 7.
 */
export const REQUIRED_VIEWPORTS = [
  { width: 1920, height: 1080 },
  { width: 1366, height: 768 },
  { width: 1280, height: 800 },
] as const;
export const LAYOUT_VIEWPORTS = [
  { width: 1280, height: 768 },
  { width: 960, height: 540 },
] as const;
export const VIEWPORTS = [...REQUIRED_VIEWPORTS, ...LAYOUT_VIEWPORTS];

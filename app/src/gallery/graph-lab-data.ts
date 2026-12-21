import { graphLabText } from '../text/graph-lab';

/**
 * The fixed rows of the graph lab, so every browser test starts from the same data. Each preset has one kind of curve
 * the graph has to get right: straight lines, quadratics, high curvature, roots, restricted domains, vertical
 * asymptotes and jumps. `mixed` has a bare expression (`y1`) beside two definitions.
 */
export const graphLab = {
  presets: {
    lines: ['f(x)=2x+1', 'g(x)=-0.5x+3', 'h(x)=4'],
    quadratics: ['f(x)=x^2-3', 'g(x)=-(x-2)^2+4', 'h(x)=0.5x^2+x-4'],
    curvature: ['f(x)=sin(40x)', 'g(x)=x^3-6x', 'h(x)=1/(1+25x^2)'],
    roots: ['f(x)=x^3-4x', 'g(x)=sin(x)', 'h(x)=x^2-2'],
    domain: ['f(x)=sqrt(x)', 'g(x)=ln(x)', 'h(x)=sqrt(9-x^2)'],
    asymptotes: ['f(x)=1/x', 'g(x)=tan(x)', 'h(x)=1/(x-2)^2'],
    jumps: ['f(x)=floor(x)', 'g(x)=abs(x)/x', 'h(x)=x-floor(x)'],
    mixed: ['x^2-3', 'f(x)=1/x', 'g(x)=sin(x)']
  } as Record<string, readonly string[]>,
  names: {
    lines: graphLabText.presetLines,
    quadratics: graphLabText.presetQuadratics,
    curvature: graphLabText.presetCurvature,
    roots: graphLabText.presetRoots,
    domain: graphLabText.presetDomain,
    asymptotes: graphLabText.presetAsymptotes,
    jumps: graphLabText.presetJumps,
    mixed: graphLabText.presetMixed
  } as Record<string, string>
};

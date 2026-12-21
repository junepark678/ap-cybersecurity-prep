import { graphLabText } from '../text/graph-lab';

/**
 * The fixed rows of the graph lab, so every browser test starts from the same data. Each preset has one kind of curve
 * the graph has to get right: straight lines, quadratics, high curvature, roots, restricted domains, vertical
 * asymptotes and jumps. `mixed` has a bare expression (`y1`) beside two definitions. The relation presets (#376) hold a
 * vertical line, a circle crossed and touched by a line, strict and inclusive inequalities, a system whose regions overlap,
 * one whose regions cannot (two parallel strict inequalities), nested discs, and comparisons the graph does not draw.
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
    mixed: ['x^2-3', 'f(x)=1/x', 'g(x)=sin(x)'],
    vertical: ['x=3', 'y=x^2-4'],
    circleLine: ['x^2+y^2=25', 'y=x+1'],
    inequalities: ['y<2x+1', 'y>=-x-2'],
    system: ['y<=-0.5x+4', 'y>x-2', 'x>=-3'],
    empty: ['y>x+1', 'y<x-1'],
    tangent: ['x^2+y^2=25', 'y=5'],
    nested: ['x^2+y^2<=25', 'x^2+y^2<4'],
    unsupported: ['1<x<3', '2<3', 'x^2+y^2<9']
  } as Record<string, readonly string[]>,
  names: {
    lines: graphLabText.presetLines,
    quadratics: graphLabText.presetQuadratics,
    curvature: graphLabText.presetCurvature,
    roots: graphLabText.presetRoots,
    domain: graphLabText.presetDomain,
    asymptotes: graphLabText.presetAsymptotes,
    jumps: graphLabText.presetJumps,
    mixed: graphLabText.presetMixed,
    vertical: graphLabText.presetVertical,
    circleLine: graphLabText.presetCircleLine,
    inequalities: graphLabText.presetInequalities,
    system: graphLabText.presetSystem,
    empty: graphLabText.presetEmpty,
    tangent: graphLabText.presetTangent,
    nested: graphLabText.presetNested,
    unsupported: graphLabText.presetUnsupported
  } as Record<string, string>
};

/**
 * Every word of the reference sheet (#377): its panel and the formulas and facts it lists, in our own words and order.
 * A line may hold formulas between `\(` and `\)`, in the subset of ADR 0005, drawn as MathML and read by their spoken
 * text. Each figure's description says what the drawing shows, so a reader who cannot see it loses nothing.
 */
export const referenceText = {
  title: 'Reference Sheet',
  close: 'Close reference sheet',
  contents: 'Formulas and facts',
  lead: 'Formulas and facts for this section. Each letter names the length or angle its figure labels.',

  areaHeading: 'Area and circumference',
  rectangle: 'Rectangle',
  rectangleArea: 'Area: \\(A = \\ell w\\)',
  rectangleFigure: 'A rectangle. Its length, ℓ, is the bottom side and its width, w, is the right side.',
  triangle: 'Triangle',
  triangleArea: 'Area: \\(A = \\frac{1}{2}bh\\)',
  triangleFigure: 'A triangle. Its base, b, is the bottom side. Its height, h, is a dashed line from the top corner straight down to the base, at a right angle to it.',
  circle: 'Circle',
  circleArea: 'Area: \\(A = \\pi r^2\\)',
  circleCircumference: 'Circumference: \\(C = 2\\pi r\\)',
  circleFigure: 'A circle with its centre marked. The radius, r, runs from the centre to the edge.',

  rightHeading: 'Right triangles',
  pythagorean: 'Pythagorean theorem',
  pythagoreanRule: '\\(a^2 + b^2 = c^2\\)',
  pythagoreanNote: 'The hypotenuse, \\(c\\), is the side across from the right angle.',
  pythagoreanFigure: 'A right triangle with the right angle marked at the lower left. Its legs are a, the left side, and b, the bottom side. Its hypotenuse, c, is the slanted side.',
  thirtySixty: 'Angles of 30°, 60° and 90°',
  thirtySixtyRule: 'Sides: \\(x\\), \\(x\\sqrt{3}\\) and \\(2x\\)',
  thirtySixtyNote: 'The side across from 30° is \\(x\\), the side across from 60° is \\(x\\sqrt{3}\\) and the hypotenuse is \\(2x\\).',
  thirtySixtyFigure: 'A right triangle with angles of 30, 60 and 90 degrees. The left leg, across from the 30 degree angle, is x. The bottom leg, across from the 60 degree angle, is x times the square root of 3. The hypotenuse is 2x.',
  fortyFive: 'Angles of 45°, 45° and 90°',
  fortyFiveRule: 'Sides: \\(s\\), \\(s\\) and \\(s\\sqrt{2}\\)',
  fortyFiveNote: 'The two legs are equal, and the hypotenuse is \\(s\\sqrt{2}\\).',
  fortyFiveFigure: 'A right triangle with angles of 45, 45 and 90 degrees. Both legs are s. The hypotenuse is s times the square root of 2.',

  volumeHeading: 'Volume',
  prism: 'Rectangular prism',
  prismVolume: '\\(V = \\ell wh\\)',
  prismFigure: 'A box. Its length, ℓ, runs along the front, its width, w, runs back along the bottom right edge, and its height, h, is the right edge.',
  cylinder: 'Cylinder',
  cylinderVolume: '\\(V = \\pi r^2 h\\)',
  cylinderFigure: 'An upright cylinder. The radius of its circular top is r, and its height, h, is the side.',
  sphere: 'Sphere',
  sphereVolume: '\\(V = \\frac{4}{3}\\pi r^3\\)',
  sphereFigure: 'A sphere with its centre marked. The radius, r, runs from the centre to the surface.',
  cone: 'Cone',
  coneVolume: '\\(V = \\frac{1}{3}\\pi r^2 h\\)',
  coneFigure: 'A cone standing on its circular base. The radius of the base is r. Its height, h, is a dashed line from the tip straight down to the centre of the base.',
  pyramid: 'Rectangular pyramid',
  pyramidVolume: '\\(V = \\frac{1}{3}\\ell wh\\)',
  pyramidFigure: 'A pyramid on a rectangular base. The base has length ℓ along the front and width w along the right. Its height, h, is a dashed line from the tip straight down to the base.',

  anglesHeading: 'Angles',
  fullTurn: 'Around a point',
  fullTurnRule: 'One full turn: 360°, or \\(2\\pi\\) radians',
  fullTurnFigure: 'A circle with a ray from its centre and an arrow that turns once all the way around the centre.',
  triangleAngles: 'Inside a triangle',
  triangleAnglesRule: '\\(a + b + c = 180\\)',
  triangleAnglesNote: 'The three angles of every triangle add up to 180°.',
  triangleAnglesFigure: 'A triangle whose three angles measure a, b and c degrees.'
} as const;

export type ReferenceTextKey = keyof typeof referenceText;

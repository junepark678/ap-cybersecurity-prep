/**
 * Words of the calculator's field (#715). All but `otherwise`, which stands beside the last line of a piecewise function,
 * are only heard; the rest of what a screen reader says for a formula is in `math.ts`.
 */
export const calculatorFieldText = {
  otherwise: 'otherwise',
  blank: 'blank',
  call: '{name} of {body}',
  callGroup: '{name} of, open paren {body} close paren',
  inverse: 'inverse {name}',
  floor: 'the floor of {body}, end floor',
  integral: '{integral} {body} d {letter}, end integral',
  derivative: 'the derivative of {body}, at {letter} equals {at}, end derivative',
  derivativeOf: 'the derivative of {body} with respect to {letter}, end derivative',
  sum: '{sum} {body}, end sum',
  sumFrom: '{index} equals {from}'
} as const;

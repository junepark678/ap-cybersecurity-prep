const structural = new Set(['class', 'className', 'role', 'id', 'type',
  // Enumerated props of our primitive components (#73) and SVG geometry: values chosen from a fixed list, never shown.
  'icon', 'iconAfter', 'art', 'variant', 'size', 'placement', 'state', 'focusable', 'preserveAspectRatio', 'viewBox']);
// ARIA attributes that carry words a person hears; every other aria-* attribute is a state or a reference.
const spokenAria = new Set(['aria-label', 'aria-description', 'aria-roledescription', 'aria-valuetext', 'aria-placeholder', 'aria-braillelabel', 'aria-brailleroledescription']);
const isStructural = name => structural.has(name) || (name.startsWith('aria-') && !spokenAria.has(name));

export default {
  meta: {
    type: 'problem', schema: [],
    messages: { catalogue: 'Use a text catalogue entry for visible JSX text.' }
  },
  create(context) {
    // Follow expressions that can supply the displayed value. Conditions, catalogue
    // keys and function arguments are not themselves displayed.
    function check(node) {
      switch (node.type) {
        case 'ArrayExpression':
          for (const element of node.elements) if (element) check(element);
          break;
        case 'SpreadElement':
          check(node.argument);
          break;
        case 'ConditionalExpression':
          check(node.consequent);
          check(node.alternate);
          break;
        case 'LogicalExpression':
          if (node.operator !== '&&') check(node.left);
          check(node.right);
          break;
        case 'BinaryExpression':
          if (node.operator === '+') {
            check(node.left);
            check(node.right);
          }
          break;
        case 'TSAsExpression':
        case 'TSSatisfiesExpression':
        case 'TSNonNullExpression':
          check(node.expression);
          break;
        case 'TemplateLiteral':
          if (node.quasis.some(part => /\p{L}/u.test(part.value.cooked ?? '')))
            context.report({ node, messageId: 'catalogue' });
          node.expressions.forEach(check);
          break;
        case 'JSXText':
        case 'Literal':
          if (typeof node.value === 'string' && /\p{L}/u.test(node.value))
            context.report({ node, messageId: 'catalogue' });
          break;
      }
    }
    return {
      JSXText: check,
      JSXExpressionContainer(node) {
        if (node.parent.type !== 'JSXAttribute' || !isStructural(node.parent.name.name))
          check(node.expression);
      },
      JSXAttribute(node) {
        if (!isStructural(node.name.name) && node.value?.type === 'Literal') check(node.value);
      }
    };
  }
};

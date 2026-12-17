export default {
  meta: { type: 'problem', docs: { description: 'Require JSX-visible text to come from the text catalogue.' }, schema: [], messages: { catalogue: 'Use a text catalogue entry for visible JSX text.' } },
  create(context) {
    return {
      JSXText(node) {
        const value = node.value.trim();
        if (value && /[\p{L}]/u.test(value)) context.report({ node, messageId: 'catalogue' });
      },
      JSXExpressionContainer(node) {
        const expression = node.expression;
        if (expression.type === 'Literal' && typeof expression.value === 'string' && /[\p{L}]/u.test(expression.value))
          context.report({ node: expression, messageId: 'catalogue' });
        if (expression.type === 'TemplateLiteral' && expression.quasis.some((part) => /[\p{L}]/u.test(part.value.cooked ?? '')))
          context.report({ node: expression, messageId: 'catalogue' });
      },
      JSXAttribute(node) {
        if (['class', 'className', 'role', 'id', 'type'].includes(node.name.name) || !node.value) return;
        if (node.value.type === 'Literal' && typeof node.value.value === 'string' && /[\p{L}]/u.test(node.value.value))
          context.report({ node: node.value, messageId: 'catalogue' });
      }
    };
  }
};

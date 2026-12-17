const sinks = new Set(['innerHTML', 'outerHTML', 'insertAdjacentHTML', 'setHTML', 'setHTMLUnsafe', 'dangerouslySetInnerHTML']);

function propertyName(node) {
  const key = node.property ?? node.key ?? node.name;
  if (!node.computed && key.name) return key.name;
  if (key.type === 'Literal') return key.value;
  if (key.type === 'TemplateLiteral' && !key.expressions.length) return key.quasis[0].value.cooked;
}

export default {
  meta: {
    type: 'problem', schema: [],
    messages: { sink: 'HTML-string sink {{name}} is forbidden. Render text or elements instead.' }
  },
  create(context) {
    function check(node) {
      const name = propertyName(node);
      const receiver = node.object ?? node.parent.parent?.init;
      const documentWrite = (name === 'write' || name === 'writeln') &&
        (receiver?.name === 'document' ||
         (receiver?.type === 'MemberExpression' && propertyName(receiver) === 'document'));
      if (sinks.has(name) || documentWrite) context.report({ node, messageId: 'sink', data: { name } });
    }
    return { MemberExpression: check, Property: check, JSXAttribute: check };
  }
};

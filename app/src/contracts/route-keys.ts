export function validNumericKey(key: unknown): boolean {
  const forms = Array.isArray(key) ? key : [key];
  return forms.length > 0 && forms.every(form => typeof form === 'string' && form.length > 0 && form.trim() === form);
}

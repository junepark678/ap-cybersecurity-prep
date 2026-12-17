// SPDX licence expression parsing and election for the native inventory.
//
// Fail closed: an expression that does not parse, names a licence outside the
// policy, uses a deprecated "+" suffix or an exception the policy has not
// reviewed cannot be elected. Nothing here reads a file or the network.

const MAX_LENGTH = 512;
const MAX_DEPTH = 16;
const MAX_CLAUSES = 512;

export function tokenize(text) {
  if (typeof text !== 'string' || !text.trim()) throw new Error('missing licence expression');
  if (text.length > MAX_LENGTH) throw new Error('licence expression too long');
  const pattern = /\s*([()/]|[A-Za-z0-9][A-Za-z0-9.+:-]*|\S)/y;
  const tokens = [];
  for (let at = 0; at < text.length;) {
    pattern.lastIndex = at;
    const match = pattern.exec(text);
    if (!match) break; // only trailing whitespace remains
    if (!/^(?:[()/]|[A-Za-z0-9][A-Za-z0-9.+:-]*)$/.test(match[1])) {
      throw new Error('unsupported character in licence expression: ' + JSON.stringify(match[1]));
    }
    tokens.push(match[1]);
    at = pattern.lastIndex;
  }
  return tokens;
}

// Grammar, lowest to highest precedence: or (OR or the legacy "/"), and (AND),
// with (id WITH exception). Operators are matched case-insensitively because
// published crates use both spellings. Identifiers are matched exactly.
export function parseExpression(text) {
  const tokens = tokenize(text);
  let position = 0;
  const peek = () => tokens[position];
  const operator = (...names) => names.includes(peek()?.toUpperCase());

  function atom(depth) {
    if (depth > MAX_DEPTH) throw new Error('licence expression nested too deeply');
    const token = tokens[position++];
    if (token === undefined) throw new Error('licence expression ends early');
    if (token === '(') {
      const inner = or(depth + 1);
      if (tokens[position++] !== ')') throw new Error('unbalanced parentheses in licence expression');
      return inner;
    }
    if (token === ')' || token === '/' || ['AND', 'OR', 'WITH'].includes(token.toUpperCase())) {
      throw new Error('unexpected ' + JSON.stringify(token) + ' in licence expression');
    }
    if (token.endsWith('+')) throw new Error('unsupported "+" licence suffix: ' + token);
    if (/^LicenseRef-|^DocumentRef-|:/i.test(token)) throw new Error('unsupported licence reference: ' + token);
    if (operator('WITH')) {
      position++;
      const exception = tokens[position++];
      if (exception === undefined || exception === '(' || exception === ')' || exception === '/' ||
          ['AND', 'OR', 'WITH'].includes(exception.toUpperCase())) {
        throw new Error('missing licence exception after WITH');
      }
      return { id: token, exception };
    }
    return { id: token };
  }
  function and(depth) {
    const parts = [atom(depth)];
    while (operator('AND')) { position++; parts.push(atom(depth)); }
    return parts.length === 1 ? parts[0] : { and: parts };
  }
  function or(depth) {
    const parts = [and(depth)];
    while (operator('OR', '/')) { position++; parts.push(and(depth)); }
    return parts.length === 1 ? parts[0] : { or: parts };
  }
  const tree = or(0);
  if (position !== tokens.length) throw new Error('unexpected ' + JSON.stringify(tokens[position]) + ' in licence expression');
  return tree;
}

// Every way to satisfy an expression, as lists of { id, exception? } terms.
export function clauses(node) {
  if (node.id) return [[{ id: node.id, ...(node.exception ? { exception: node.exception } : {}) }]];
  if (node.or) {
    const all = node.or.flatMap(clauses);
    if (all.length > MAX_CLAUSES) throw new Error('licence expression has too many alternatives');
    return all;
  }
  let product = [[]];
  for (const part of node.and) {
    const next = [];
    for (const left of product) for (const right of clauses(part)) next.push([...left, ...right]);
    if (next.length > MAX_CLAUSES) throw new Error('licence expression has too many alternatives');
    product = next;
  }
  return product;
}

const unique = items => [...new Set(items)];

// tiers: an ordered list of { name, ids: [...] } from most to least preferred.
// exceptions: { "<exception id>": ["<licence id it may accompany>", ...] }.
// Returns the cheapest satisfiable clause, or throws naming what is not approved.
export function elect(expression, { tiers, exceptions = {} }) {
  const tree = parseExpression(expression);
  const rank = new Map();
  tiers.forEach((tier, index) => tier.ids.forEach((id, order) => rank.set(id, { index, order })));
  const usable = [];
  const refused = new Set();
  for (const clause of clauses(tree)) {
    const bad = clause.filter(term => !rank.has(term.id) ||
      (term.exception && !(exceptions[term.exception] || []).includes(term.id)));
    if (bad.length) {
      for (const term of bad) refused.add(term.exception ? term.id + ' WITH ' + term.exception : term.id);
      continue;
    }
    const ids = unique(clause.map(term => term.id)).sort();
    const tier = Math.max(...ids.map(id => rank.get(id).index));
    const cost = ids.map(id => rank.get(id)).sort((a, b) => a.index - b.index || a.order - b.order);
    usable.push({ ids, tier, cost });
  }
  if (!usable.length) {
    throw new Error('licence not approved: ' + expression + ' (not approved: ' + [...refused].sort().join(', ') + ')');
  }
  const compare = (x, y) => x.tier - y.tier || x.ids.length - y.ids.length || order(x, y);
  const order = (x, y) => {
    for (let i = 0; i < Math.min(x.cost.length, y.cost.length); i++) {
      if (x.cost[i].order !== y.cost[i].order) return x.cost[i].order - y.cost[i].order;
    }
    return 0;
  };
  const [best] = usable.sort(compare);
  return { applied: best.ids, tier: tiers[best.tier].name };
}

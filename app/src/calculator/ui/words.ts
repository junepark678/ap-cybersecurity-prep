import { wt } from '../../text/calculator-workspace';
import type { Failure, RowKind } from '../types';

/** The name an `unknownName` failure is about: the text under its span. */
const nameAt = (failure: Failure, text: string): string => text.slice(failure.span.start, failure.span.end) || '?';

/** Brackets opened and never closed. */
function open(text: string): number {
  let depth = 0;
  for (const character of text) {
    if (character === '(') depth += 1;
    else if (character === ')') depth = Math.max(0, depth - 1);
  }
  return depth;
}

/**
 * A few words about a row that was left with a problem (#717): what is missing, never a sentence. `kind` is what the
 * row parsed to; a row that only a graph can show says so where there is no graph.
 */
export function problemWords(failure: Failure, text: string, kind: RowKind): string {
  if (failure.twice) return wt('definedTwice', { name: nameAt(failure, text) });
  if (kind === 'relation' || kind === 'parametric' || kind === 'polar' || kind === 'sequence') return wt('noGraph');
  switch (failure.code) {
    case 'syntax':
      if (failure.span.start >= text.trimEnd().length) return open(text) > 0 ? wt('needsBracket') : wt('unfinished');
      return wt('unreadable');
    case 'unknownName': return wt('unknownName', { name: nameAt(failure, text) });
    case 'arity': return wt('arity');
    case 'divisionByZero': return wt('divisionByZero');
    case 'invalidDomain': return wt('invalidDomain');
    case 'overflow': return wt('overflow');
    case 'limitExceeded': return wt('limitExceeded');
    case 'budgetExceeded': return wt('budgetExceeded');
    case 'cycle': return wt('cycle');
    case 'undefinedInInterval': return wt('undefinedInside');
    default: return wt('noAnswer');
  }
}

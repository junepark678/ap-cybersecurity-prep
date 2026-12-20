import { describe, expect, it } from 'vitest';
import corpus from './corpus.json';
import { evaluateExpression, evaluateRows, evaluateRowsAsync } from './evaluator';

describe('calculator corpus evaluate records', () => {
  const owned = corpus.filter((item) => item.op === 'evaluate');
  it.each(owned)('$id', (item) => {
    const input = item.input as { expression: string; angle?: 'degrees'|'radians' };
    const expected = item.expected as { value?: number; error?: { code: string; offset?: number } };
    const result = evaluateExpression(input.expression, input.angle ?? 'radians');
    if (expected.error) {
      expect('value' in result).toBe(false);
      if ('code' in result) expect(result.code).toBe(expected.error.code);
      if (expected.error.offset !== undefined && 'code' in result) expect(result.span.start).toBe(expected.error.offset);
    } else {
      expect('value' in result).toBe(true);
      if ('value' in result) expect(Math.abs(result.value - expected.value!)).toBeLessThanOrEqual(Number((item.tolerance as {value:string}).value) * Math.max(1,Math.abs(expected.value!)));
    }
  });
});

describe('row evaluation', () => {
  it('resolves row references and user functions independent of row order', () => {
    expect(evaluateRows([{id:'out',text:'f(3)'},{id:'a',text:'2'},{id:'fdef',text:'f(x)=x^2+a'}])).toEqual([{value:11},{value:2},{defined:true}]);
  });
  it('marks every direct, indirect and function-mediated cycle while evaluating unrelated rows', () => {
    expect(evaluateRows([{id:'a',text:'b+1'},{id:'b',text:'a+1'},{id:'ok',text:'4'}]).map(x=>'code'in x?x.code:'value'in x?x.value:'defined')).toEqual(['cycle','cycle',4]);
    expect(evaluateRows([{id:'a',text:'b+1'},{id:'b',text:'c+1'},{id:'c',text:'a+1'},{id:'ok',text:'5'}]).map(x=>'code'in x?x.code:'value'in x?x.value:'defined')).toEqual(['cycle','cycle','cycle',5]);
    expect(evaluateRows([{id:'result',text:'f(1)'},{id:'base',text:'result+1'},{id:'function',text:'f(x)=base+x'},{id:'ok',text:'9'}]).map(x=>'code'in x?x.code:'value'in x?x.value:'defined')).toEqual(['cycle','cycle','cycle',9]);
  });
  it('recomputes deterministically and propagates definition changes to dependents', () => {
    const input=[{id:'a',text:'2'},{id:'f',text:'f(x)=x^2+a'},{id:'answer',text:'f(3)'},{id:'other',text:'10'}];
    expect(evaluateRows(input)).toEqual(evaluateRows(input));
    expect(evaluateRows(input).map(x=>'value'in x?x.value:'defined'in x?'defined':x.code)).toEqual([2,'defined',11,10]);
    input[0]!.text='4';
    expect(evaluateRows(input).map(x=>'value'in x?x.value:'defined'in x?'defined':x.code)).toEqual([4,'defined',13,10]);
  });
  it('enforces row, text, node and nesting limits with spans', () => {
    expect(evaluateRows(Array.from({length:33},(_,i)=>({id:String(i),text:'1'})))[0]).toMatchObject({code:'limitExceeded',span:{start:0,end:0}});
    expect(evaluateExpression('1'.repeat(513))).toMatchObject({code:'limitExceeded',span:{start:512,end:513}});
    expect(evaluateExpression(Array(130).fill('1').join('+'))).toMatchObject({code:'limitExceeded'});
    expect(evaluateExpression('('.repeat(33)+'1'+')'.repeat(33))).toMatchObject({code:'limitExceeded'});
  });
  it('shares the budget across a function call tree and returns no partial value', () => {
    const rows=[{id:'out',text:'f0(1)'},...Array.from({length:18},(_,i)=>({id:`d${i}`,text:`f${i}(x)=f${i+1}(x)+f${i+1}(x)`})),{id:'end',text:'f18(x)=x+1'}];
    expect(evaluateRows(rows)[0]).toMatchObject({code:'budgetExceeded',span:expect.any(Object)});
  });
  it('cancels obsolete work with injected clock and scheduler', async () => {
    let current=1,now=0;const queue:Array<()=>void>=[];const rows=Array.from({length:32},(_,i)=>({id:String(i),text:'1'}));
    const old=evaluateRowsAsync(rows,'radians',1,()=>current,()=>{}, {now:()=>{now+=9;return now},schedule:cb=>queue.push(cb)});
    current=2;queue.shift()!();
    await expect(old).rejects.toMatchObject({name:'AbortError'});
    expect(queue.length).toBe(0);
  });
});

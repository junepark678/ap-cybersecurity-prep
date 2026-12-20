export type ErrorCode = 'syntax' | 'unknownName' | 'arity' | 'limitExceeded' | 'invalidDomain' | 'divisionByZero' | 'overflow' | 'noRoot' | 'notConverged' | 'undefinedInInterval' | 'illConditioned' | 'insufficientData' | 'budgetExceeded' | 'cycle';
export type Result = { value: number } | { code: ErrorCode; span?: { start: number; end: number } };
export type Row = { id: string; text: string };
export type Angle = 'degrees' | 'radians';
export type Scheduler = (resume: () => void) => void;
type Node = { k: string; a?: Node; b?: Node; n?: number; s?: string; args?: Node[]; start: number; end: number };
class Failure extends Error { constructor(readonly code: ErrorCode, readonly span?: {start:number;end:number}) { super(code); } }

const funcs = new Set(['sqrt','nthroot','abs','exp','ln','log','sin','cos','tan','asin','acos','atan','floor','min','max']);
function tokenize(src: string) {
  const out: {t:string; start:number; end:number}[]=[]; let i=0;
  while(i<src.length) {
    if (/\s/.test(src[i]!)) { i++; continue; }
    const start=i, rest=src.slice(i); const m=rest.match(/^(?:(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?|[A-Za-z_][A-Za-z_0-9]*|.)/);
    if(!m) break; const t=m[0];
    if(!/^(?:(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?|[A-Za-z_][A-Za-z_0-9]*|[()+\-*/^!,=])$/.test(t)) throw new Failure('syntax',{start,end:start+1});
    out.push({t,start,end:start+t.length}); i+=t.length;
  }
  out.push({t:'<eof>',start:src.length,end:src.length}); return out;
}
function parse(src:string):Node {
  const ts=tokenize(src); let p=0, nodes=0;
  const peek=()=>ts[p]!, take=()=>ts[p++]!;
  const make=(k:string,start:number,end:number, extra:Partial<Node>={}):Node=>{ if(++nodes>256) throw new Failure('limitExceeded',{start,end}); return {k,start,end,...extra}; };
  const expr=(min=0,depth=0):Node=>{
    if(depth>32) throw new Failure('limitExceeded',{start:peek().start,end:peek().end});
    let t=take(), left:Node;
    if(t.t==='+'||t.t==='-') left=make('unary',t.start,t.end,{s:t.t,a:expr(25,depth+1)});
    else if(t.t==='('){ left=expr(0,depth+1); if(peek().t!==')') throw new Failure('syntax',{start:src.length,end:src.length}); take(); }
    else if(/^\d|^\./.test(t.t)){ const n=Number(t.t); if(!Number.isFinite(n)) throw new Failure('overflow',{start:t.start,end:t.end}); left=make('num',t.start,t.end,{n}); }
    else if(/^[A-Za-z_]/.test(t.t)) {
      if(peek().t==='('){ take(); const args:Node[]=[]; if(peek().t!==')'){ do { args.push(expr(0,depth+1)); if(peek().t!==',') break; take(); } while(true); } if(peek().t!==')') throw new Failure('syntax',{start:src.length,end:src.length}); const e=take(); left=make('call',t.start,e.end,{s:t.t,args}); }
      else left=make('name',t.start,t.end,{s:t.t});
    } else throw new Failure('syntax',{start:t.start,end:t.end});
    while(true){ const q=peek();
      if(q.t==='!'&&30>=min){take();left=make('fact',left.start,q.end,{a:left});continue;}
      let op=q.t, prec=({'+':10,'-':10,'*':20,'/':20,'^':30}[op]??-1), implicit=false;
      if(prec<0 && (q.t==='('||/^[A-Za-z_]|^\d|^\./.test(q.t))) {op='*';prec=20;implicit=true;}
      if(prec<min||prec<0) break;
      if(!implicit) take(); const right=expr(prec+(op==='^'?0:1),depth+1); left=make('bin',left.start,right.end,{s:op,a:left,b:right});
    }
    return left;
  };
  const root=expr(); if(peek().t!=='<eof>') throw new Failure('syntax',{start:peek().start,end:peek().end}); return root;
}
function evaluate(node:Node, env:Map<string,number>, angle:Angle, budget:{steps:number}, local?:{name:string;arg:number;body:Node}) :number {
  if(++budget.steps>100000) throw new Failure('budgetExceeded');
  const ev=(n:Node)=>evaluate(n,env,angle,budget,local);
  let v:number;
  switch(node.k){
    case 'num': v=node.n!; break;
    case 'name': if(node.s==='pi')v=Math.PI; else if(node.s==='e')v=Math.E; else if(local?.name===node.s)v=local.arg; else if(env.has(node.s!))v=env.get(node.s!)!; else throw new Failure('unknownName',{start:node.start,end:node.end}); break;
    case 'unary': v=node.s==='-'?-ev(node.a!):ev(node.a!); break;
    case 'bin': {const a=ev(node.a!),b=ev(node.b!); switch(node.s){case '+':v=a+b;break;case '-':v=a-b;break;case '*':v=a*b;break;case '/':if(b===0)throw new Failure('divisionByZero',{start:node.b!.start,end:node.b!.end});v=a/b;break;default: if(a<0 && Number.isInteger(1/b)===false && Number.isFinite(b)) {const d=Math.round(1/b); if(Math.abs(b-1/d)<1e-14 && Math.abs(d)%2===1)v=-Math.pow(-a,b); else throw new Failure('invalidDomain');} else v=Math.pow(a,b); } break;}
    case 'fact': {const a=ev(node.a!);if(a<0||a>170||!Number.isInteger(a))throw new Failure('invalidDomain');v=1;for(let i=2;i<=a;i++)v*=i;break;}
    case 'call': {const args=node.args!.map(ev), name=node.s!; const arity=(n:number)=>{if(args.length!==n)throw new Failure('arity',{start:node.start,end:node.end});}; if(!funcs.has(name))throw new Failure('unknownName',{start:node.start,end:node.end});
      if(['min','max'].includes(name)){if(!args.length)throw new Failure('arity',{start:node.start,end:node.end});v=name==='min'?Math.min(...args):Math.max(...args);break;}
      arity(name==='nthroot'?2:1); let a=args[0]!; if(name==='sqrt'){if(a<0)throw new Failure('invalidDomain');v=Math.sqrt(a);} else if(name==='nthroot'){const n=args[1]!;if(n===0||!Number.isInteger(n))throw new Failure('invalidDomain');if(a<0&&Math.abs(n)%2===0)throw new Failure('invalidDomain');v=a<0?-Math.pow(-a,1/n):Math.pow(a,1/n);} else if(name==='abs')v=Math.abs(a);else if(name==='exp')v=Math.exp(a);else if(name==='ln'||name==='log'){if(a<=0)throw new Failure('invalidDomain');v=name==='ln'?Math.log(a):Math.log10(a);}else if(['sin','cos','tan'].includes(name)){a=angle==='degrees'?a*Math.PI/180:a;v=name==='sin'?Math.sin(a):name==='cos'?Math.cos(a):Math.tan(a);}else if(['asin','acos','atan'].includes(name)){if(name!=='atan'&&(a < -1||a>1))throw new Failure('invalidDomain');v=name==='asin'?Math.asin(a):name==='acos'?Math.acos(a):Math.atan(a);if(angle==='degrees')v*=180/Math.PI;}else v=Math.floor(a); break; }
    default: throw new Failure('syntax');
  }
  if(!Number.isFinite(v))throw new Failure('overflow'); return v;
}
function definition(src:string):{name:string;arg:string;body:string}|undefined { const m=src.match(/^\s*([A-Za-z_]\w*)\s*\(\s*([A-Za-z_]\w*)\s*\)\s*=(.*)$/); return m?{name:m[1]!,arg:m[2]!,body:m[3]!}:undefined; }
export function evaluateExpression(expression:string, angle:Angle='radians', variables:ReadonlyMap<string,number>=new Map()):Result { try {if(expression.length>512)throw new Failure('limitExceeded');const tree=parse(expression);return {value:evaluate(tree,new Map(variables),angle,{steps:0})};}catch(e){return e instanceof Failure?{code:e.code,...(e.span?{span:e.span}:{})}:{code:'syntax'};} }
export function evaluateRows(rows:readonly Row[], angle:Angle='radians'):Result[] {
  if(rows.length>32)return rows.map(()=>({code:'limitExceeded'}));
  const parsed=rows.map(r=>{try{if(r.text.length>512)throw new Failure('limitExceeded');const d=definition(r.text);return d?{d,tree:parse(d.body)}:{tree:parse(r.text)};}catch(e){return {error:e instanceof Failure?e:new Failure('syntax')};}});
  const status:Result[]=rows.map(()=>({code:'cycle'})), env=new Map<string,number>(), defs=new Map<string,{i:number;arg:string;tree:Node}>();
  parsed.forEach((p,i)=>{if('d'in p)defs.set(p.d.name,{i,arg:p.d.arg,tree:p.tree});});
  const visiting=new Set<number>(),done=new Set<number>(),values=new Map<number,number>();
  const run=(i:number):number=>{if(done.has(i))return values.get(i)!;if(visiting.has(i))throw new Failure('cycle');visiting.add(i);const p=parsed[i]!;if('error'in p)throw p.error;let value:number;
    if('d'in p){ // Definitions are validated when called; a definition row evaluates to no scalar.
      done.add(i);visiting.delete(i);return NaN;
    }
    const resolve=(n:Node):number=>{if(n.k==='name'&&defs.has(n.s!)){const d=defs.get(n.s!)!;run(d.i);throw new Failure('arity',{start:n.start,end:n.end});} if(n.k==='call'&&defs.has(n.s!)){const d=defs.get(n.s!)!;if(n.args!.length!==1)throw new Failure('arity',{start:n.start,end:n.end});run(d.i);return evaluate(d.tree,new Map([...env,[d.arg,evaluate(n.args![0]!,env,angle,{steps:0})]]),angle,{steps:0});} if(n.a)resolve(n.a);if(n.b)resolve(n.b);n.args?.forEach(resolve);return 0;};
    resolve(p.tree);value=evaluate(p.tree,env,angle,{steps:0}); env.set(rows[i]!.id,value); values.set(i,value);done.add(i);visiting.delete(i);return value;};
  rows.forEach((r,i)=>{try{const value=run(i);status[i]=Number.isFinite(value)?{value}:{code:'syntax'};}catch(e){status[i]=e instanceof Failure?{code:e.code,...(e.span?{span:e.span}:{})}:{code:'syntax'};}});return status;
}
export function evaluateRowsAsync(rows:readonly Row[], angle:Angle, generation:number, currentGeneration:()=>number, scheduler:Scheduler=(resume)=>setTimeout(resume,0)):Promise<Result[]> {
  return new Promise(resolve=>{let index=0, results:Result[]=[];let sliceStart=performance.now(); const step=()=>{if(generation!==currentGeneration()){resolve(rows.map(()=>({code:'cycle'})));return;} const end=Math.min(rows.length,index+1);results= evaluateRows(rows.slice(0,end),angle);index=end;if(index>=rows.length){resolve(results);return;} if(performance.now()-sliceStart>=8){sliceStart=performance.now();scheduler(step);}else step();};step();});
}

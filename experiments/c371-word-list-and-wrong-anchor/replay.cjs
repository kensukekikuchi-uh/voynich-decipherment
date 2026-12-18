'use strict';const fs=require('node:fs'),crypto=require('node:crypto');if(process.argv.length!==3)throw Error('Use pinned Macer JSON only');const bytes=fs.readFileSync(process.argv[2]);if(bytes.length!==127299||crypto.createHash('sha256').update(bytes).digest('hex')!=='652b9ad8e415a1341b68cc40299c9f1eb881cb9894320a8801de7b726fcea2b6')throw Error('source does not match pinned Macer');
const words=s=>s.toLowerCase().normalize('NFD').replace(/\p{M}/gu,'').replace(/v/g,'u').replace(/j/g,'i').match(/[a-z]+/g)||[];
const rows=JSON.parse(bytes.toString('utf8')).chapters.map(ch=>{const n=words(ch.name);if(n[0]==='de')n.shift();if(n.length!==1)throw Error('name not single word');return {name:n[0],body:words(ch.text.split('About this digital edition')[0]).slice(1)}});if(rows.length!==77||rows.reduce((i,x)=>i+x.body.length,0)!==13901)throw Error('edition schema');
const c371=(function candidates(names){
 const abc='abcdefghijklmnopqrstuvwxyz',encode=w=>[...w].map(c=>abc[(5*abc.indexOf(c)+7)%26]).reverse().join(''),cipher=names.map(encode);
 function profile(w){const m={};for(const c of w)m[c]=(m[c]||0)+1;return Object.values(m).sort((x,y)=>x-y).join(',')}
 const pool=names.slice(0,32);function options(n){const seen=new Set([n]),sx=[n];for(const v of pool)if(!seen.has(v)&&profile(v)===profile(n)){seen.add(v);sx.push(v);if(sx.length===3)break;}return sx}
 function vectors(ws){let a=new Map();for(const c of abc){const v=ws.map(w=>[...w].filter(x=>x===c).length).join(',');(a.get(v)||a.set(v,[]).get(v)).push(c)}return a}
 const norm=m=>[...m].map(([v,cs])=>v+':'+cs.length).sort().join('|');
 function infer(qg,refs,w,plaintext){const count={};for(const c of w)count[c]=(count[c]||0)+1;let result=Object.fromEntries([...abc].map(c=>[c,Infinity]));for(const r of refs)for(const[k,cs]of qg){const h=Math.min(...cs.map(c=>count[c]||0)),p=r.get(k);if(p?.length!==cs.length)throw Error('ref mismatch');for(const c of p)result[c]=Math.min(result[c],h)}
 let total=0;for(const[c,n]of Object.entries(result)){if(n>[...plaintext].filter(x=>x===c).length)throw Error('incorrect lower bound');total+=n}return [Number(total===w.length),total]}
 const make=()=>({tests:0,product:0,exactCompatible:0,relaxedCompatible:0,exactSingle:0,relaxedSingle:0,relaxedNone:0,relaxedMultiple:0});const out={includingAll:make(),includingAllFourMultiple:make(),excludingOne:make(),excludingOneAllFourMultiple:make()};
 for(let t=32;t<names.length;t++){const p=names.slice(t-4,t),opts=p.map(options),q=cipher.slice(t-4,t),base=norm(vectors(q)),relax=new Set([base]);for(let w=0;w<4;w++)for(let i=0;i<q[w].length;i++)for(const c of abc)if(c!==q[w][i]){let y=q.slice();y[w]=y[w].slice(0,i)+c+y[w].slice(i+1);relax.add(norm(vectors(y)))}
 const quadruple=opts.every(x=>x.length>1);const configs=[[opts,[out.includingAll,...(quadruple?[out.includingAllFourMultiple]:[])]]];for(let i=0;i<4;i++)if(opts[i].length>1)configs.push([opts.map((a,j)=>j===i?a.slice(1):a),[out.excludingOne,...(quadruple?[out.excludingOneAllFourMultiple]:[])]]);
 for(const [os,g]of configs){let exact=0,loose=0;function nested(z){if(z.length===4){const k=norm(vectors(z));exact+=+(k===base);loose+=+relax.has(k);return}for(const a of os[z.length])nested(z.concat(a))}
 nested([]);for(const a of g){a.tests++;a.product+=os.reduce((n,x)=>n*x.length,1);a.exactCompatible+=exact;a.relaxedCompatible+=loose;a.exactSingle+=+(exact===1);a.relaxedSingle+=+(loose===1);a.relaxedNone+=+(loose===0);a.relaxedMultiple+=+(loose>1)}}
 }return out}),c372=(function lexicon(rows){const names=rows.map(r=>r.name),abc='abcdefghijklmnopqrstuvwxyz',enc=w=>[...w].map(c=>abc[(5*abc.indexOf(c)+7)%26]).reverse().join(''),cipher=names.map(enc);const title=new Set(names),index=new Map();for(let i=0;i<rows.length;i++)for(const w of rows[i].body){let p=index.get(w)||new Set();p.add(i);index.set(w,p)}const res={D1:{G:{all:Array(7).fill(0),present:Array(7).fill(0)},E:{all:Array(7).fill(0),present:Array(7).fill(0)}},D2:{G:{all:Array(7).fill(0),present:Array(7).fill(0)},E:{all:Array(7).fill(0),present:Array(7).fill(0)}}};
 function c(w){const f={};for(const x of w)f[x]=(f[x]||0)+1;return f}function grp(ws){const m=new Map(),F=ws.map(c);for(const x of abc){const s=F.map(d=>d[x]||0).join(',');(m.get(s)||m.set(s,[]).get(s)).push(x)}return m}
 function feed(to,list,w,available){const trueIn=list.includes(w),j=trueIn?(list.length===1?2:3):list.length?4:5;for(const a of available?[to.all,to.present]:[to.all]){a[0]++;a[1]+=+available;a[j]++;a[6]+=list.length-Number(trueIn)}}
 for(let t=32;t<names.length;t++){const ref=grp(names.slice(t-4,t)),obs=grp(cipher.slice(t-4,t)),held=c(cipher[t]),expected=new Map();for(const [g,chars]of obs){let s=chars.map(x=>held[x]||0).sort((a,b)=>a-b);expected.set(g,s)}
 for(const mode of ['D1','D2']){const candidates=mode==='D1'?[...title]:[...index].filter(([,s])=>s.size>1||!s.has(t)).map(([w])=>w),av=candidates.includes(names[t]),G=[],E=[];
 for(const w of candidates){if(w.length!==cipher[t].length)continue;const F=c(w);let p=true,e=true;for(const[k,X]of ref){const a=expected.get(k),v=X.map(x=>F[x]||0).sort((x,y)=>x-y);if(a.length!==v.length)throw Error('class mismatch');if(v[0]<a[0]){p=false;break}if(a.join()!==v.join())e=false}if(p)G.push(w);if(p&&e)E.push(w)}feed(res[mode].G,G,names[t],av);feed(res[mode].E,E,names[t],av)}
 }
 return res}),c373=(function lexiconNoisy(rows){const names=rows.map(r=>r.name),abc='abcdefghijklmnopqrstuvwxyz',enc=w=>[...w].map(c=>abc[(5*abc.indexOf(c)+7)%26]).reverse().join(''),encoded=names.map(enc);const namesDict=new Map(),index=new Map();
 function freq(w){const m={};for(const c of w)m[c]=(m[c]||0)+1;return m}
 for(const n of new Set(names)){(namesDict.get(n.length)||namesDict.set(n.length,[]).get(n.length)).push({n,c:freq(n)})}
 for(let i=0;i<rows.length;i++)for(const w of rows[i].body){let d=index.get(w);if(!d)index.set(w,d={n:w,c:freq(w),prefixes:new Set()});d.prefixes.add(i)}
 const byLen=new Map();for(const d of index.values())(byLen.get(d.n.length)||byLen.set(d.n.length,[]).get(d.n.length)).push(d);
 function groups(ws){const F=ws.map(freq),m=new Map();for(const c of abc){const sig=F.map(w=>w[c]||0).join(',');(m.get(sig)||m.set(sig,[]).get(sig)).push(c)}return m}
 const sig=m=>[...m].map(([k,a])=>k+':'+a.length).sort().join('|');
 function observe(ref,codes){
  let rs=new Map(),m0=ref==='eras'?1:0,stem=codes.slice(), c0=stem[1][0];
  stem[1]=ref==='eras'?'!'+stem[1].slice(1):abc[(abc.indexOf(c0)+1)%26]+stem[1].slice(1);
  function remember(q){rs.set(q.map(w=>[...w].sort().join('')).join('|'),q)}
  if(m0){for(const c of abc){const w=stem.slice();w[1]=c+w[1].slice(1);remember(w)}}else{
   remember(stem);for(let j=0;j<4;j++)for(let i=0;i<stem[j].length;i++)for(const c of abc)if(c!==stem[j][i]){const q=stem.slice();q[j]=q[j].slice(0,i)+c+q[j].slice(i+1);remember(q)}
  }
  return [...rs.values()].map(groups)
 }
 const I=()=>({all:[0,0,0,0,0,0,0],present:[0,0,0,0,0,0,0]}),out={eras:{D1:I(),D2:I()},error:{D1:I(),D2:I()}};
 function update(res,w,candidates,trueWord){const has=candidates.some(z=>z.n===trueWord),yes=w.includes(trueWord),j=yes?(w.length===1?2:3):(w.length?4:5),n=w.length-Number(yes);for(const a of has?[res.all,res.present]:[res.all]){a[0]++;a[1]+=+has;a[j]++;a[6]+=n}}
 for(let t=32;t<names.length;t++){const prior=groups(names.slice(t-4,t)),x=sig(prior),repairByMode=new Map();for(const mode of ['eras','error']){const p=observe(mode,encoded.slice(t-4,t)).filter(m=>sig(m)===x);if(!p.length)throw Error('true prefix missing');repairByMode.set(mode,p)}const len=encoded[t].length;
 const sets={D1:namesDict.get(len)||[],D2:(byLen.get(len)||[]).filter(z=>z.prefixes.size>1||!z.prefixes.has(t))};
 for(const mode of ['eras','error']){const candidates=repairByMode.get(mode);const F=freq(encoded[t]),sigs=new Set(candidates.map(g=>[...prior.keys()].map(k=>g.get(k).map(c=>F[c]||0).sort((a,b)=>a-b).join(',')).join('|')));
 for(const [d,ls]of Object.entries(sets)){const matches=[];for(const z of ls){let s=[...prior.values()].map(a=>a.map(c=>z.c[c]||0).sort((x,y)=>x-y).join(',')).join('|');if(sigs.has(s))matches.push(z.n)}update(out[mode][d],matches,ls,names[t])}}
 }
 return out});console.log(JSON.stringify({c371:c371(rows.map(r=>r.name)),c372:c372(rows),c373:c373(rows)}));

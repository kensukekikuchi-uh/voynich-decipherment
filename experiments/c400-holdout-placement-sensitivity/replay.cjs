'use strict';const fs=require('node:fs'),crypto=require('node:crypto');if(process.argv.length!==4)throw Error('Use fixed F75R MACER_JSON');const sha=s=>crypto.createHash('sha256').update(s).digest('hex');
const lines=fs.readFileSync(process.argv[2],'utf8').replace(/^\uFEFF/,'').replace(/\r\n/g,'\n').replace(/\n$/,'').split('\n');
function canonical(lines){let rows=[],owner=false;for(const l of lines){if(/^\s*$/.test(l)||l.startsWith('#')){owner=false;continue}if(l.startsWith('<')){owner=false;const m=l.match(/^(<f75r\.([PL])\.\d+;[HV]>)(.*)$/);if(!m)continue;rows.push([m[1],m[3].trim()]);owner=m[2]==='P'}else if(owner)rows.push(['+',l.trim()])}return JSON.stringify(rows)+'\n'}



if(lines.length!==385||sha(canonical(lines))!=='371b6872f2f3336ee793620df1985e272f724273ba902e42900bad07e1a1098d')throw Error('wrong historic page canonical records');const raw=fs.readFileSync(process.argv[3]);if(raw.length!==127299||sha(raw)!=='652b9ad8e415a1341b68cc40299c9f1eb881cb9894320a8801de7b726fcea2b6')throw Error('wrong edition bytes');
const words=s=>s.toLowerCase().normalize('NFD').replace(/\p{M}/gu,'').replace(/v/g,'u').replace(/j/g,'i').match(/[a-z]+/g)||[];
const rows=JSON.parse(raw.toString('utf8')).chapters.map(ch=>{let n=words(ch.name);if(n[0]==='de')n.shift();if(n.length!==1)throw Error('not one name');return {name:n[0],body:words(ch.text.split('About this digital edition')[0]).slice(1)}});if(rows.length!==77||rows.reduce((a,x)=>a+x.body.length,0)!==13901)throw Error('edition schema');
const selectTraining=(function orderConstraint(lines,chapters){
 const abc='abcdefghijklmnopqrstuvwxyz',length=26;
 const r={H:new Map(),V:new Map()};for(const l of lines){const h=l.match(/^<f75r\.L\.(\d+);([HV])>\s*(.*)$/);if(!h)continue;const n=+h[1],a=r[h[2]],s=h[3].replace(/\{[^{}]*\}/g,'').trim();if(a.has(n))throw Error('duplicate');const w=s.endsWith('=')?s.slice(0,-1).split('.'):[];a.set(n,w.length&&w.every(t=>/^[a-z!]+$/.test(t)&&/[a-z]/.test(t))?w.map(t=>t.replace(/!/g,'')):null)}
 if(r.H.size!==7||r.V.size!==7)throw Error('layout');
 const shared=[...r.H].filter(([i,a])=>a&&a.join('.')===r.V.get(i)?.join('.')).sort((a,b)=>a[0]-b[0]).map(([,a])=>a);
 const train=shared.filter(a=>a.length===1).map(a=>a[0]),bits=new Set(train.join(''));if(train.length!==4||train.some(w=>w.length>=16))throw Error('Planned four short terms not met');
 const arr=w=>{const a=Array(length).fill(0);for(const x of w)a[abc.indexOf(x)]++;return a},upper=s=>[...s].sort().join(''),sig=v=>v.filter(x=>x>0).sort((a,b)=>a-b).join(',');
function incidence(ws){let x=Array(26).fill(0);for(const p of ws){const y=arr(p);x=x.map((v,k)=>v*16+y[k])}return sig(x)}

 function maxMatch(w){
   let n=w.length,m=w[0].length,U=Array(n+1).fill(0),V=Array(m+1).fill(0),P=Array(m+1).fill(0),Way=Array(m+1).fill(0);
   for(let i=1;i<=n;i++){P[0]=i;let j0=0,min=Array(m+1).fill(Infinity),used=Array(m+1).fill(false);do{used[j0]=true;let i0=P[j0],delta=Infinity,j1=0;for(let j=1;j<=m;j++)if(!used[j]){let cost=-w[i0-1][j-1]-U[i0]-V[j];if(cost<min[j]){min[j]=cost;Way[j]=j0}if(min[j]<delta){delta=min[j];j1=j}}for(let j=0;j<=m;j++){if(used[j]){U[P[j]]+=delta;V[j]-=delta}else min[j]-=delta}j0=j1}while(P[j0]);do{let j1=Way[j0];P[j0]=P[j1];j0=j1}while(j0)}let v=0;for(let j=1;j<=m;j++)if(P[j])v+=w[P[j]-1][j-1];return v;
 }

 const out={};function edit(a,b){
   const cs=[...new Set(a.join(''))],ts=[...new Set(b.join(''))],n=Math.max(cs.length,ts.length),W=Array.from({length:n},()=>Array(n).fill(0));
   for(let k=0;k<a.length;k++){const p=arr(a[k]),q=arr(b[k]);for(let i=0;i<cs.length;i++)for(let j=0;j<ts.length;j++)W[i][j]+=Math.min(p[abc.indexOf(cs[i])],q[abc.indexOf(ts[j])]);}
   return a.join('').length-maxMatch(W)
 }

 const training=[];const cases=[[1,1,1]];for(let a=1;a<=3;a++)for(let d=1;d<=3;d++)for(let c=1;c<=3;c++)if(a+d+c>3)cases.push([a,a+d,a+d+c]);
 cases[0]=[1,2,3];
 const group=()=>({all:0,lengthMatched:0,localShapeMatched:0,hist:{},oldHistogram:{},min:null,minWithinOldGate:null,throughTwo:[0,0,0]});
 for(const[role,obs]of [['forward',train],['reverse',[...train].reverse()]]){const G={contiguous:group(),spaced:group()},lengths=obs.map(x=>x.length),shapes=obs.map(x=>sig(arr(x)));out[role]=G;
  for(const [chapter,{body}]of chapters.entries())for(let i=0;i<body.length;i++)for(const [a,d,c]of cases){if(i+c>=body.length)continue;
    const g=c===3?[G.spaced,G.contiguous]:[G.spaced];for(const x of g)x.all++;
    if(body[i].length!==lengths[0]||body[i+a].length!==lengths[1]||body[i+d].length!==lengths[2]||body[i+c].length!==lengths[3])continue;
    const target=[body[i],body[i+a],body[i+d],body[i+c]], local=target.every((w,j)=>sig(arr(w))===shapes[j]),ed=edit(obs,target);if(ed<=2)training.push({chapter,positions:[i,i+a,i+d,i+c],direction:role,min:ed});
    for(const h of g){h.lengthMatched++;h.hist[ed]=(h.hist[ed]||0)+1;h.min=h.min===null?ed:Math.min(h.min,ed);for(let k=ed;k<=2;k++)h.throughTwo[k]++;
      if(local){h.localShapeMatched++;h.oldHistogram[ed]=(h.oldHistogram[ed]||0)+1;h.minWithinOldGate=h.minWithinOldGate===null?ed:Math.min(h.minWithinOldGate,ed);}
    }
 }}
 return training});
const selectEntries=(function selectEntries(lines){const r={H:new Map(),V:new Map()};for(const l of lines){const m=l.match(/^<f75r\.L\.(\d+);([HV])>\s*(.*)$/);if(!m)continue;const n=+m[1],a=r[m[2]],s=m[3].replace(/\{[^{}]*\}/g,'').trim();if(a.has(n))throw Error('duplicate');const w=s.endsWith('=')?s.slice(0,-1).split('.'):[];a.set(n,w.length&&w.every(t=>/^[a-z!]+$/.test(t)&&/[a-z]/.test(t))?w.map(t=>t.replace(/!/g,'')):null)}if(r.H.size!==7||r.V.size!==7)throw Error('layout');const held=[...r.H].filter(([i,a])=>a&&a.join('.')===r.V.get(i)?.join('.')).sort((a,b)=>a[0]-b[0]).map(([id,words])=>({id,words}));if(held.filter(q=>q.words.length===1).length!==4||held.filter(q=>q.words.length===2).length!==2||held.length!==6)throw Error('layout');return held});
const c400=(function c400(E,chapters,T){
 function maxMatch(w){
   let n=w.length,m=w[0].length,U=Array(n+1).fill(0),V=Array(m+1).fill(0),P=Array(m+1).fill(0),Way=Array(m+1).fill(0);
   for(let i=1;i<=n;i++){P[0]=i;let j0=0,min=Array(m+1).fill(Infinity),used=Array(m+1).fill(false);do{used[j0]=true;let i0=P[j0],delta=Infinity,j1=0;for(let j=1;j<=m;j++)if(!used[j]){let cost=-w[i0-1][j-1]-U[i0]-V[j];if(cost<min[j]){min[j]=cost;Way[j]=j0}if(min[j]<delta){delta=min[j];j1=j}}for(let j=0;j<=m;j++){if(used[j]){U[P[j]]+=delta;V[j]-=delta}else min[j]-=delta}j0=j1}while(P[j0]);do{let j1=Way[j0];P[j0]=P[j1];j0=j1}while(j0)}let v=0;for(let j=1;j<=m;j++)if(P[j])v+=w[P[j]-1][j-1];return v;
 }
 const letters=w=>{if(!/^[a-z]+$/.test(w))throw Error('invalid normalized token');const r=new Uint16Array(26);for(const c of w)r[c.charCodeAt(0)-97]++;return r}, form=q=>[...q].filter(Boolean).sort((x,y)=>x-y).join(',');
 const gs=()=>({training:0,withPhysical:0,physical:0,withLengths:0,lengths:0,withShapes:0,shapes:0,checkedKeys:0,heldOnlyImpossible:0,trainingConflicts:0,unchecked:0,extensions:0,trainWindowsExtending:0});
 const result={forward:{Afirst:gs(),Bfirst:gs()},reverse:{Afirst:gs(),Bfirst:gs()}}, P=[];const H=E.filter(q=>q.words.length===2).map(q=>q.words), train0=E.filter(q=>q.words.length===1).map(q=>q.words[0]);if(E.length!==6||H.length!==2||train0.length!==4)throw Error('source scope');
 for(const order of ['Afirst','Bfirst'])for(const d of ['forward','reverse']){
 const y=order==='Afirst'?H:[...H].reverse(), obs=y.flat(), O=obs.map(letters),F=O.map(form), source=d==='forward'?train0:[...train0].reverse(),S=source.map(letters),width=source.join('').length,r=result[d][order];
 const rows=T.filter(q=>q.direction===d).sort((a,b)=>a.chapter-b.chapter||a.positions[0]-b.positions[0]||a.positions[1]-b.positions[1]||a.positions[2]-b.positions[2]||a.positions[3]-b.positions[3]);
 for(const t of rows){const at=t.positions,w=chapters[t.chapter].body,spoken=at.map(i=>w[i]);const D=spoken.map(letters), W=Array.from({length:26},(_,i)=>Array.from({length:26},(_,j)=>S.reduce((z,c,k)=>z+Math.min(c[i],D[k][j]),0)));
 if(width-maxMatch(W)!==t.min||spoken.some((x,i)=>x.length!==source[i].length))throw Error('training gate disagreement');
 const occupied=new Set(at),start=[];for(let i=0;i+1<w.length;i++)if(!occupied.has(i)&&!occupied.has(i+1))start.push(i);
 let physical=0,lengths=0,local=0;const rec={d,order,O,width,min:t.min,W,pairs:[]};r.training++;
 for(let l=0;l<start.length;l++)for(let m=l+1;m<start.length;m++){
 const i=start[l],j=start[m];if(j===i+1)continue;physical++;
 const x=[w[i],w[i+1],w[j],w[j+1]];if(x.some((q,k)=>q.length!==obs[k].length))continue;lengths++;
 const G=x.map(letters);if(G.some((q,k)=>form(q)!==F[k]))continue;local++;rec.pairs.push(G);
 }
 const adj=start.slice(1).filter((x,i)=>x-start[i]===1).length;if(start.length*(start.length-1)/2-adj!==physical)throw Error('physical count mismatch');
 r.physical+=physical;r.withPhysical+=+(physical>0);r.lengths+=lengths;r.withLengths+=+(lengths>0);r.shapes+=local;r.withShapes+=+(local>0);if(local)P.push(rec)
 }}
 let budget=10000;for(const rec of P){const {d,order,O,width,min,W,pairs}=rec,r=result[d][order];let any=false;
 for(const G of pairs){if(!budget){r.unchecked++;continue}budget--;r.checkedKeys++;const joint=Q=>Array.from({length:26},(_,i)=>Q.map(r=>r[i]).join(',')).sort().join(';');if(joint(O)!==joint(G)){r.heldOnlyImpossible++;continue;}const C=W.map((row,i)=>row.map((x,j)=>O.every((q,k)=>q[i]===G[k][j])?x:-100000));const ok=maxMatch(C)===width-min;r.extensions+=+ok;r.trainingConflicts+=+!ok;any||=ok}
 r.trainWindowsExtending+=+any;
 }
 return result;
});
const c401=(function c401(entries,chapters,train){
 function maxMatch(w){
   let n=w.length,m=w[0].length,U=Array(n+1).fill(0),V=Array(m+1).fill(0),P=Array(m+1).fill(0),Way=Array(m+1).fill(0);
   for(let i=1;i<=n;i++){P[0]=i;let j0=0,min=Array(m+1).fill(Infinity),used=Array(m+1).fill(false);do{used[j0]=true;let i0=P[j0],delta=Infinity,j1=0;for(let j=1;j<=m;j++)if(!used[j]){let cost=-w[i0-1][j-1]-U[i0]-V[j];if(cost<min[j]){min[j]=cost;Way[j]=j0}if(min[j]<delta){delta=min[j];j1=j}}for(let j=0;j<=m;j++){if(used[j]){U[P[j]]+=delta;V[j]-=delta}else min[j]-=delta}j0=j1}while(P[j0]);do{let j1=Way[j0];P[j0]=P[j1];j0=j1}while(j0)}let v=0;for(let j=1;j<=m;j++)if(P[j])v+=w[P[j]-1][j-1];return v;
 }
const count=t=>[...t].reduce((r,c)=>(r[c.charCodeAt(0)-97]++,r),new Uint16Array(26)), shape=t=>[...t].filter(Boolean).sort((a,b)=>a-b).join(',');
const blank=()=>({starts:0,length:0,local:0,scores:0,pass:0,unknown:0,windowsWithPass:0});
const out={forward:{A:blank(),B:blank(),bothIndividual:0},reverse:{A:blank(),B:blank(),bothIndividual:0}};
const singles=entries.filter(e=>e.words.length===1).map(e=>e.words[0]),pairs=entries.filter(e=>e.words.length===2).map(e=>e.words),opts=[];
if(entries.length!==6||singles.length!==4||pairs.length!==2)throw Error('frozen cohort mismatch');
for(const direction of ['forward','reverse']){
 const Q=direction==='forward'?singles:[...singles].reverse(),x=Q.map(count),len=Q.join('').length,G=out[direction];
 const rows=train.filter(e=>e.direction===direction).sort((a,b)=>a.chapter-b.chapter||a.positions[0]-b.positions[0]||a.positions[1]-b.positions[1]||a.positions[2]-b.positions[2]||a.positions[3]-b.positions[3]);
 for(const z of rows){
   const body=chapters[z.chapter].body,f=new Set(z.positions),r=z.positions.map(i=>count(body[i])),M=Array.from({length:26},(_,i)=>Array.from({length:26},(_,j)=>x.reduce((s,y,k)=>s+Math.min(y[i],r[k][j]),0)));
   if(len-maxMatch(M)!==z.min)throw Error('frozen optimum mismatch');
   const o={G,match:[false,false],local:[[],[]],M,expected:len-z.min};
   for(let j=0;j<2;j++){
    const q=pairs[j],qcs=q.map(count),qs=qcs.map(shape),S=G[j?'B':'A'];let present=0;
    for(let i=0;i+1<body.length;i++){
       if(f.has(i)||f.has(i+1))continue;S.starts++;const candidate=[body[i],body[i+1]];
       if(candidate.some((w,k)=>w.length!==q[k].length))continue;S.length++;
       const arr=candidate.map(count);if(arr.some((a,k)=>shape(a)!==qs[k]))continue;S.local++;o.local[j].push([qcs,arr]);
    }
   }
   opts.push(o);
 }}
let budget=10000;for(const o of opts){for(let j=0;j<2;j++){const S=o.G[j?'B':'A'];for(const [A,B]of o.local[j]){if(!budget){S.unknown++;continue}budget--;S.scores++;
 const k=o.M.map((row,i)=>row.map((v,j)=>A[0][i]===B[0][j]&&A[1][i]===B[1][j]?v:-100000));
 if(maxMatch(k)===o.expected){S.pass++;o.match[j]=true;}
 }S.windowsWithPass+=+o.match[j];}o.G.bothIndividual+=+(o.match[0]&&o.match[1]);}
return out;});
const train=selectTraining(lines,rows),entries=selectEntries(lines);if(train.length!==4||train.filter(x=>x.direction==='forward').length!==2)throw Error('training roster changed');console.log(JSON.stringify({c400:c400(entries,rows,train),c401:c401(entries,rows,train)}));

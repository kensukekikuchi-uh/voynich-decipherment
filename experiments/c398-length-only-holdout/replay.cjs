'use strict';const fs=require('node:fs'),crypto=require('node:crypto');if(process.argv.length!==4)throw Error('Use fixed F75R MACER_JSON');const sha=s=>crypto.createHash('sha256').update(s).digest('hex');
const lines=fs.readFileSync(process.argv[2],'utf8').replace(/^\uFEFF/,'').replace(/\r\n/g,'\n').replace(/\n$/,'').split('\n');
function canonical(lines){let rows=[],owner=false;for(const l of lines){if(/^\s*$/.test(l)||l.startsWith('#')){owner=false;continue}if(l.startsWith('<')){owner=false;const m=l.match(/^(<f75r\.([PL])\.\d+;[HV]>)(.*)$/);if(!m)continue;rows.push([m[1],m[3].trim()]);owner=m[2]==='P'}else if(owner)rows.push(['+',l.trim()])}return JSON.stringify(rows)+'\n'}



if(lines.length!==385||sha(canonical(lines))!=='371b6872f2f3336ee793620df1985e272f724273ba902e42900bad07e1a1098d')throw Error('wrong historic page canonical records');const raw=fs.readFileSync(process.argv[3]);if(raw.length!==127299||sha(raw)!=='652b9ad8e415a1341b68cc40299c9f1eb881cb9894320a8801de7b726fcea2b6')throw Error('wrong edition bytes');
const words=s=>s.toLowerCase().normalize('NFD').replace(/\p{M}/gu,'').replace(/v/g,'u').replace(/j/g,'i').match(/[a-z]+/g)||[];
const rows=JSON.parse(raw.toString('utf8')).chapters.map(ch=>{let n=words(ch.name);if(n[0]==='de')n.shift();if(n.length!==1)throw Error('not one name');return {name:n[0],body:words(ch.text.split('About this digital edition')[0]).slice(1)}});if(rows.length!==77||rows.reduce((a,x)=>a+x.body.length,0)!==13901)throw Error('edition schema');
const c398=(function orderConstraint(lines,chapters){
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

 const cases=[[1,1,1]];for(let a=1;a<=3;a++)for(let d=1;d<=3;d++)for(let c=1;c<=3;c++)if(a+d+c>3)cases.push([a,a+d,a+d+c]);
 cases[0]=[1,2,3];
 const group=()=>({all:0,lengthMatched:0,localShapeMatched:0,hist:{},oldHistogram:{},min:null,minWithinOldGate:null,throughTwo:[0,0,0]});
 for(const[role,obs]of [['forward',train],['reverse',[...train].reverse()]]){const G={contiguous:group(),spaced:group()},lengths=obs.map(x=>x.length),shapes=obs.map(x=>sig(arr(x)));out[role]=G;
  for(const {body}of chapters)for(let i=0;i<body.length;i++)for(const [a,d,c]of cases){if(i+c>=body.length)continue;
    const g=c===3?[G.spaced,G.contiguous]:[G.spaced];for(const x of g)x.all++;
    if(body[i].length!==lengths[0]||body[i+a].length!==lengths[1]||body[i+d].length!==lengths[2]||body[i+c].length!==lengths[3])continue;
    const target=[body[i],body[i+a],body[i+d],body[i+c]], local=target.every((w,j)=>sig(arr(w))===shapes[j]),ed=edit(obs,target);
    for(const h of g){h.lengthMatched++;h.hist[ed]=(h.hist[ed]||0)+1;h.min=h.min===null?ed:Math.min(h.min,ed);for(let k=ed;k<=2;k++)h.throughTwo[k]++;
      if(local){h.localShapeMatched++;h.oldHistogram[ed]=(h.oldHistogram[ed]||0)+1;h.minWithinOldGate=h.minWithinOldGate===null?ed:Math.min(h.minWithinOldGate,ed);}
    }
 }}
 return out});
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
const c399=(function c399(E,chapters,training){
 function maxMatch(w){
   let n=w.length,m=w[0].length,U=Array(n+1).fill(0),V=Array(m+1).fill(0),P=Array(m+1).fill(0),Way=Array(m+1).fill(0);
   for(let i=1;i<=n;i++){P[0]=i;let j0=0,min=Array(m+1).fill(Infinity),used=Array(m+1).fill(false);do{used[j0]=true;let i0=P[j0],delta=Infinity,j1=0;for(let j=1;j<=m;j++)if(!used[j]){let cost=-w[i0-1][j-1]-U[i0]-V[j];if(cost<min[j]){min[j]=cost;Way[j]=j0}if(min[j]<delta){delta=min[j];j1=j}}for(let j=0;j<=m;j++){if(used[j]){U[P[j]]+=delta;V[j]-=delta}else min[j]-=delta}j0=j1}while(P[j0]);do{let j1=Way[j0];P[j0]=P[j1];j0=j1}while(j0)}let v=0;for(let j=1;j<=m;j++)if(P[j])v+=w[P[j]-1][j-1];return v;
 }
 const a=w=>{if(!/^[a-z]+$/.test(w))throw Error('bad text');const r=new Uint16Array(26);for(const x of w)r[x.charCodeAt(0)-97]++;return r}, 
 base=w=>[...a(w)].filter(Boolean).sort((x,y)=>x-y).join(',');
 const result={};let budget=10000;
 for(const d of ['forward','reverse']){
 const g={trainWindows:0,needsNewSymbols:[0,0],pairPlacementWindows:0,pairPlacements:0,lengthMatched:0,localShapeMatched:0,constrainedScored:0,unscored:0,extendedPairs:0,windowsWithExtension:0};result[d]=g;
 const Q=d==='forward'?E:[...E].reverse(), singles=Q.filter(x=>x.words.length===1).map(x=>x.words[0]),hold=Q.filter(x=>x.words.length===2).map(x=>x.words),L=Q.map(z=>z.words.length);if(L.length!==6||singles.length!==4||hold.length!==2)throw Error('shape');
 const truth=singles.map(a),qHold=hold.flat().map(a), total=singles.join('').length,K=new Set(singles.join(''));for(const[i,x]of hold.entries())g.needsNewSymbols[i]=[...x.join('')].filter(c=>!K.has(c)).length;
 for(const w of training.filter(x=>x.direction===d).sort((a,b)=>a.chapter-b.chapter||a.positions[0]-b.positions[0]||a.positions[1]-b.positions[1]||a.positions[2]-b.positions[2]||a.positions[3]-b.positions[3])){
 g.trainWindows++;const B=chapters[w.chapter].body,T=w.positions.map(k=>B[k]),inds=w.positions;if(T.some((x,j)=>x.length!==singles[j].length))throw Error('training size changed');
 const t=T.map(a), W=Array.from({length:26},(_,i)=>Array.from({length:26},(_,j)=>truth.reduce((u,v,k)=>u+Math.min(v[i],t[k][j]),0)));
 if(total-maxMatch(W)!==w.min)throw Error('training min changed');
 const bands=[];let last=-1,j=0;for(const k of L){if(k===1){last=inds[j];j++;}else bands.push([last+1,inds[j]??B.length]);}
 let p=0,win=0;
 for(let x=bands[0][0];x+1<bands[0][1];x++)for(let y=Math.max(x+2,bands[1][0]);y+1<bands[1][1];y++){
 p++;const cand=[B[x],B[x+1],B[y],B[y+1]],query=hold.flat();if(cand.some((v,i)=>v.length!==query[i].length))continue;
 g.lengthMatched++;if(cand.some((v,i)=>base(v)!==base(query[i])))continue;
 g.localShapeMatched++;if(budget===0){g.unscored++;continue}budget--;g.constrainedScored++;
 const h=cand.map(a), W2=W.map((r,i)=>r.map((z,j)=>qHold.every((v,k)=>v[i]===h[k][j])?z:-100000));
 if(maxMatch(W2)===total-w.min){g.extendedPairs++;win++;}
 }
 g.pairPlacements+=p;g.pairPlacementWindows+=+(p>0);g.windowsWithExtension+=+(win>0);
 }}
 return result
});
const o=c398(lines,rows),training=selectTraining(lines,rows);for(const d of ['forward','reverse'])if(training.filter(t=>t.direction===d).length!==o[d].spaced.throughTwo[2])throw Error('training cohort mismatch');
console.log(JSON.stringify({c398:o,c399:c399(selectEntries(lines),rows,training)}));

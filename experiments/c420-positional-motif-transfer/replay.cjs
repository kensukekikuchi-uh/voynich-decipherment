'use strict';const fs=require('node:fs'),crypto=require('node:crypto');if(process.argv.length!==7)throw Error('Usage: F75R F68R1 F68R2 F68R3 MACER_JSON');const sha=s=>crypto.createHash('sha256').update(s).digest('hex');
const pages={};[["f75r",385,"da9713b3801545f6816559da7f0245a37ba08df9f843c8ed02a2ea29fe7941fd"],["f68r1",247,"f490e912bbdcba15ff2761542fc7c1bffe02aa0b33586182a9066016b85e8583"],["f68r2",271,"cfedf060b78c679f766a23ab75669295c212a234f6052d763bc7e94b5176ecb4"],["f68r3",215,"1c056773e6976aaf3773dc540d06aa5030e008a63ac8282884bd9a352bfbd22b"]].forEach(([k,n,d],j)=>{const L=fs.readFileSync(process.argv[j+2],'utf8').replace(/^\uFEFF/,'').replace(/\r\n/g,'\n').replace(/\n$/,'').split('\n');if(L.length!==n||sha(L.join('\n')+'\n')!==d)throw Error('wrong historical source: '+k);pages[k]=L;});
const raw=fs.readFileSync(process.argv[6]);if(raw.length!==127299||sha(raw)!=='652b9ad8e415a1341b68cc40299c9f1eb881cb9894320a8801de7b726fcea2b6')throw Error('wrong edition bytes');
const words=s=>s.toLowerCase().normalize('NFD').replace(/\p{M}/gu,'').replace(/v/g,'u').replace(/j/g,'i').match(/[a-z]+/g)||[];
const rows=JSON.parse(raw.toString('utf8')).chapters.map(ch=>{let n=words(ch.name);if(n[0]==='de')n.shift();if(n.length!==1)throw Error('not one name');return {name:n[0],body:words(ch.text.split('About this digital edition')[0]).slice(1)}});if(rows.length!==77||rows.reduce((a,x)=>a+x.body.length,0)!==13901)throw Error('edition schema');
const cohort=(function matchedFourSource(lines){
 const R={H:{L:new Map,P:new Map},V:{L:new Map,P:new Map}};let own;
 function body(s){let clean='',dep=0;for(const c of s){if(c==='{'){if(!dep++)clean+='#'}else if(c==='}'){if(!dep)return [];dep--}else if(!dep)clean+=c}return dep?[]:clean.split('.').slice(1,-1).filter(x=>/^[a-z!]+$/.test(x)&&/[a-z]/.test(x)).map(x=>x.replace(/!/g,''))}
 for(const l of lines){if(l.startsWith('#')||/^\s*$/.test(l)){own=null;continue}if(l.startsWith('<')){own=null;const a=l.match(/^<f75r\.([PL])\.(\d+);([HV])>\s*(.*)$/);if(!a)continue;const m=R[a[3]][a[1]],i=+a[2],s=a[4];if(m.has(i))throw Error('duplicate row');if(a[1]==='P'){own=body(s);m.set(i,own)}else{const v=s.replace(/\{[^{}]*\}/g,'').trim(),parts=v.endsWith('=')?v.slice(0,-1).split('.'):[];m.set(i,parts.length&&parts.every(w=>/^[a-z!]+$/.test(w)&&/[a-z]/.test(w))?parts.map(w=>w.replace(/!/g,'')):null)}}else if(own)own.push(...body(l))}
 for(const x of [R.H,R.V])if(x.L.size!==7||x.P.size!==46)throw Error('unexpected layout');const l=[...R.H.L].sort(([a],[b])=>a-b).filter(([i,w])=>w?.length===1&&R.V.L.get(i)?.length===1&&w[0]===R.V.L.get(i)[0]).map(([,w])=>w[0]);if(l.length!==4||new Set(l).size!==4)throw Error('not four types');
 const ordinary=new Set;for(const [i,ws]of R.H.P){const v=new Set(R.V.P.get(i)??[]);for(const w of ws)if(v.has(w))ordinary.add(w)}
 const sig=s=>Object.values([...s].reduce((a,c)=>{a[c]=(a[c]||0)+1;return a},Object.create(null))).sort((a,b)=>a-b).join(',');
 const typeShape=l.map(sig),pool=typeShape.map(z=>[...ordinary].filter(w=>!l.includes(w)&&sig(w)===z).sort());
 return {l,pool,ordinary:ordinary.size}
});
const sample=(function select(source,shapes,sha){
 const bins=new Map;for(let i=0;i<4;i++){const s=shapes[i];if(!bins.has(s))bins.set(s,{p:source.pool[i],slots:[]});bins.get(s).slots.push(i)}
 const B=[...bins.values()],groups=B.map(g=>{const out=[];const walk=(start,q)=>{if(q.length===g.slots.length){out.push(q);return}for(let i=start;i+g.slots.length-q.length<=g.p.length;i++)walk(i+1,[...q,g.p[i]])};walk(0,[]);return out});
 const size=groups.reduce((a,b)=>a*b.length,1);if(!size)return {size:0};const all=[];for(let j=0;j<size;j++){let n=j,q=[];for(let i=groups.length-1;i>=0;i--){const g=groups[i],k=n%g.length;n=Math.floor(n/g.length);for(const [t,w] of g[k].entries())q[B[i].slots[t]]=w}if(new Set(q).size!==4)throw Error('control duplicates');all.push(q)}
 const active=q=>new Set(q.join('')).size, A=all.filter(q=>active(q)===active(source.l));function sample(a,label){if(a.length<=1024)return a;const tag='C393:f75r:off-topic-control:v1:'+label+':',n=BigInt(a.length),total=1n<<256n,max=total-total%n,ranks=new Set;for(let i=0;ranks.size<1024;i++){const v=BigInt('0x'+sha(tag+i));if(v<max)ranks.add(Number(v%n))}return [...ranks].map(i=>a[i])}return {size,activeSize:A.length,main:sample(all,'primary'),active:sample(A,'active-count'),L:source.l}
});
const score=(function scoreControls(Q,dict){
 const shape=w=>[...new Set(w)].map(x=>w.split(x).length-1).sort((a,b)=>a-b).join(',');
 if(!Q.length||dict.length>1216||new Set(dict).size!==dict.length||![...Q.flat(),...dict].every(w=>/^[a-z]{1,15}$/.test(w)))throw Error('input contract');
 const S=Q[0].map(shape);for(const q of Q)if(q.length!==4||new Set(q).size!==4||q.some((w,i)=>shape(w)!==S[i]))throw Error('different shape group');
 const buf=new Uint16Array(26),hashBins=new Int32Array(65536);for(let i=1;i<65536;i++){let x=Math.imul(i,0x9e3779b9);x^=x>>>16;x=Math.imul(x,0x85ebca6b);x^=x>>>13;x=Math.imul(x,0xc2b2ae35);hashBins[i]=x^(x>>>16)}
 function encode(w){const a=new Uint8Array(26);for(const c of w)a[c.charCodeAt(0)-97]++;const r=[];for(let i=0;i<26;i++)if(a[i])r.push([i,a[i]]);return r}
 const batch=dict.map((w,i)=>({i,lo:basket(i),s:shape(w),p:encode(w)}));
 const bins=S.map(s=>batch.filter(x=>x.s===s));
 function basket(i){return i<76?0:i<152?1:i<304?2:i<608?3:4}
 function exact(){const v=[];for(const z of buf)if(z)v.push(z);return v.sort((a,b)=>a-b).join(',')}
 const blank=()=>({counts:[0,0,0,0,0],bins:new Map(),visited:0,stopped:false});
 const top=blank(),paths=[];function child(n,hash,key){let g=n.bins.get(hash);if(!g){g=new Map();n.bins.set(hash,g)}if(!g.has(key))g.set(key,blank());return g.get(key)}
 for(const q of Q){buf.fill(0);let n=top,hash=0,path=[n];for(let d=0;d<4;d++){for(const[i,c]of encode(q[d])) {const v=buf[i],u=v+(c<<(4*d));buf[i]=u;hash=(hash+hashBins[u]-hashBins[v])|0}n=child(n,hash,exact());path.push(n)}paths.push(path)}
 buf.fill(0);
 // Conservative per-depth caps ensure every four-branch path stays within the fixed ten-million bound.
 let allEarlier=0,product=1;const limits=[];for(let d=0;d<4;d++){product*=bins[d].length;const bound=10_000_000-allEarlier;if(bound<=0)throw Error('bound too small');limits.push(bound);allEarlier+=product}
 const taken=new Uint8Array(dict.length);
 function scan(n,d,hash,high){
  if(d===4){n.counts[high]++;return}
  const shift=4*d;
  for(const obj of bins[d]){
   if(taken[obj.i])continue;if(n.visited===limits[d]){n.stopped=true;return}n.visited++;
   const p=obj.p;let next=hash;for(let i=0;i<p.length;i++){const j=p[i][0],v=buf[j];next=(next+hashBins[v+(p[i][1]<<shift)]-hashBins[v])|0}
   const bucket=n.bins.get(next);if(!bucket)continue;
   for(let i=0;i<p.length;i++)buf[p[i][0]]+=p[i][1]<<shift;
   const match=bucket.get(exact());if(match){taken[obj.i]=1;scan(match,d+1,next,Math.max(obj.lo,high));taken[obj.i]=0}
   for(let i=0;i<p.length;i++)buf[p[i][0]]-=p[i][1]<<shift;
 }}
 scan(top,0,0,0);
 return paths.map(p=>{let t=0;return {complete:!p.some(n=>n.stopped),visits:p.reduce((a,n)=>a+n.visited,0),counts:p[4].counts.map(k=>t+=k)}});
});

const folds=(function getTypes(lines){
 const R={H:new Map,V:new Map};let own=null;
 function slots(v){let s='',n=0;for(const c of v){if(c==='{'){if(n++===0)s+='@'}else if(c==='}'){if(n===0)return [];n--}else if(!n)s+=c}return n?[]:s.split('.').slice(1,-1)}
 for(const l of lines){if(l.startsWith('#')||/^\s*$/.test(l)){own=null;continue}if(l.startsWith('<')){own=null;const m=l.match(/^<f75r\.P\.(\d+);([HV])>\s*(.*)$/);if(!m)continue;const i=+m[1],r=R[m[2]];if(r.has(i))throw Error('duplicate row');own=[slots(m[3])];r.set(i,own)}else if(own)own.push(slots(l))}

 const rows=[...R.H.keys()].filter(k=>R.V.has(k)),out={};
 for(const bang of [false,true]){const G=[new Set(),new Set()],norm=w=>(bang?/^[a-z!]+$/.test(w)&&/[a-z]/.test(w):/^[a-z]+$/.test(w))?w.replace(/!/g,''):null;
 for(const i of rows){const H=R.H.get(i),V=R.V.get(i);if(H.length!==V.length)continue;for(let j=0;j<H.length;j++){const p=H[j],q=V[j];if(p.length!==q.length)continue;
 for(let k=0;k<p.length;k++){const a=norm(p[k]),b=norm(q[k]);if(a!==null&&a===b&&a.length>=4)G[i<=23?0:1].add(a);}}}
 out[bang?'bang':'strict']=G.map(x=>[...x].sort());}return out;
});
const records=(function getTypes(lines){
 const R={H:new Map,V:new Map};let own=null;
 function slots(v){let s='',n=0;for(const c of v){if(c==='{'){if(n++===0)s+='@'}else if(c==='}'){if(n===0)return [];n--}else if(!n)s+=c}return n?[]:s.split('.').slice(1,-1)}
 for(const l of lines){if(l.startsWith('#')||/^\s*$/.test(l)){own=null;continue}if(l.startsWith('<')){own=null;const m=l.match(/^<f75r\.P\.(\d+);([HV])>\s*(.*)$/);if(!m)continue;const i=+m[1],r=R[m[2]];if(r.has(i))throw Error('duplicate row');own=[slots(m[3])];r.set(i,own)}else if(own)own.push(slots(l))}

 const rows=[...R.H.keys()].filter(k=>R.V.has(k)),out={};
 for(const bang of [false,true]){const G=[[],[]],norm=w=>(bang?/^[a-z!]+$/.test(w)&&/[a-z]/.test(w):/^[a-z]+$/.test(w))?w.replace(/!/g,''):null;
 for(const i of rows){const H=R.H.get(i),V=R.V.get(i);if(H.length!==V.length)continue;for(let j=0;j<H.length;j++){const p=H[j],q=V[j];if(p.length!==q.length)continue;
 for(let k=0;k<p.length;k++){const a=norm(p[k]),b=norm(q[k]);if(a!==null&&a===b&&a.length>=4)G[i<=23?0:1].push({row:i,type:a});}}}
 out[bang?'bang':'strict']=G.flat();}return out;
});
const rotate=(function rotationTransfer(low,high){
 const groups=[...new Set(low),...new Set(high)];if(groups.some(w=>!/^[a-z]{4,}$/.test(w)))throw Error('eligible length/type contract');
 const gcd=(x,y)=>y?gcd(y,x%y):x, lcm=(x,y)=>x/gcd(x,y)*y;
 function cyclic(w){const x=new Map;for(let i=0;i<w.length;i++){const k=w[i]+w[(i+1)%w.length];x.set(k,(x.get(k)||0)+1)}return x}
 function test(A,B,isEnd){
  const set=new Set(A),held=[...new Set(B)].filter(w=>!set.has(w)),train=[...set],D=train.reduce((a,w)=>lcm(a,BigInt(w.length)),1n),motif=new Map;
  let bestPositiveScore=0n,best=null;
  for(const w of train){const front=isEnd?w.slice(-2):w.slice(0,2),mul=D/BigInt(w.length);for(const [k,n]of cyclic(w)){
    const d=motif.get(k)??{support:0,obs:0,expectedNumerator:0n};d.support++;d.obs+=+(k===front);d.expectedNumerator+=BigInt(n)*mul;motif.set(k,d);
  }}
  let countEligibleMotifs=0;for(const [k,d]of motif){if(d.support<5)continue;const m=BigInt(d.obs)*D-d.expectedNumerator;if(m<=0n)continue;countEligibleMotifs++;if(m>bestPositiveScore||m===bestPositiveScore&&(best===null||k<best)){bestPositiveScore=m;best=k;}}
  const R={trainTypes:train.length,heldTypes:held.length,removedForTrainOverlap:new Set(B).size-held.length,trainingEligibleMotifs:countEligibleMotifs,trainingSupport:best?motif.get(best).support:null,heldSupport:null,heldObserved:null,heldExpected:null,upperTail:null,passesFixedFour:null,status:'no-training-candidate'};
  if(!best)return R;
  const Z=held.map(w=>[w.length,cyclic(w).get(best)??0,+(best===(isEnd?w.slice(-2):w.slice(0,2)))]); 
  R.heldSupport=Z.filter(row=>row[1]>0).length;R.heldObserved=Z.reduce((a,r)=>a+r[2],0);
  const E=Z.reduce((a,r)=>lcm(a,BigInt(r[0])),1n),exp=Z.reduce((a,r)=>a+BigInt(r[1])*(E/BigInt(r[0])),0n),red=gcd(exp,E);R.heldExpected=[(exp/red).toString(),(E/red).toString()];
  if(held.length<15){R.status='held-size-insufficient';return R}if(R.heldSupport<5){R.status='held-motif-exposure-insufficient';return R}
  let coeff=[1n],total=1n;for(const [den,x]of Z){const c=BigInt(x),r=BigInt(den-x);total*=BigInt(den);const next=Array(coeff.length+1).fill(0n);coeff.forEach((m,j)=>{next[j]+=m*r;next[j+1]+=m*c;});coeff=next;}
  const tail=coeff.slice(R.heldObserved).reduce((a,x)=>a+x,0n),g=gcd(tail,total);
  R.upperTail=[(tail/g).toString(),(total/g).toString()];R.passesFixedFour=80n*tail<=total;R.status='scored';return R;
 }
 return {lowToHigh:{initial:test(low,high,false),terminal:test(low,high,true)},highToLow:{initial:test(high,low,false),terminal:test(high,low,true)}};
});
const transfer=(function transferMotif(train,seen,panels){
 const d=(a,b)=>b?d(b,a%b):a,lc=(a,b)=>a/d(a,b)*b, q=(w,k)=>{let n=0;for(let j=0;j<w.length;j++)n+=+(w[j]+w[(j+1)%w.length]===k);return n;}
 const U=[...new Set(train)],D=U.reduce((a,w)=>lc(a,BigInt(w.length)),1n),cands=new Set(U.flatMap(w=>[...w].map((a,j)=>a+w[(j+1)%w.length])));let motif=null,m=0n,trainSupport=null;
 for(const k of cands){const x=U.map(w=>[q(w,k),w.length,+(w.startsWith(k))]),n=x.filter(z=>z[0]>0).length;if(n<5)continue;const v=x.reduce((a,[i,l,o])=>a+BigInt(o)*D-BigInt(i)*(D/BigInt(l)),0n);if(v>m||v===m&&v>0n&&(motif===null||k<motif)){m=v;motif=k;trainSupport=n;}}
 if(!motif)return {trainingTypes:U.length,trainingSupport:null,status:'no-frozen-motif',target:null};
 const known=new Set(seen),target={};
 for(const[k,raw]of Object.entries(panels)){
   const u=[...new Set(raw)].filter(w=>w.length>=4),t=u.filter(w=>!known.has(w)),weights=t.map(w=>[w.length,q(w,motif),+(w.startsWith(motif))]);
   const o=weights.reduce((a,w)=>a+w[2],0),support=weights.filter(w=>w[1]>0).length,E=weights.reduce((a,w)=>lc(a,BigInt(w[0])),1n),e=weights.reduce((a,[n,f])=>a+BigInt(f)*(E/BigInt(n)),0n),g=d(e,E);
   const r={lengthEligibleTypes:u.length,excludedEarlierLiteralTypes:u.length-t.length,testTypes:t.length,withMotifOpportunity:support,observedInitial:o,expectedInitial:[(e/g).toString(),(E/g).toString()],upperTail:null,passesFixedTwo:null,status:null};target[k]=r;
   if(t.length<15||support<5){r.status=t.length<15?'target-type-count-insufficient':'motif-opportunity-insufficient';continue;}
   let score=[1n],D=1n;for(const[n,q]of weights){const m=BigInt(n),q0=BigInt(q),next=Array(score.length+1).fill(0n);score.forEach((a,i)=>{next[i]+=(m-q0)*a;next[i+1]+=q0*a;});score=next;D*=m;}
   const tail=score.slice(o).reduce((a,b)=>a+b,0n),r0=d(tail,D);r.upperTail=[(tail/r0).toString(),(D/r0).toString()];r.passesFixedTwo=40n*tail<=D;r.status='scored';
 }
 return {trainingTypes:U.length,trainingSupport:trainSupport,status:'frozen',target,internalMotif:motif};
});
const diagnose=(function positionDiagnosis(records,m){
 if(!/^[a-z]{2}$/.test(m))throw Error('frozen motif');
 const lower=new Set(records.filter(z=>z.row<=23&&/^[a-z]{4,}$/.test(z.type)).map(z=>z.type)),held=new Map;const rawHigh=new Set;for(const{row,type}of records){if(row<=23||!/^[a-z]{4,}$/.test(type))continue;rawHigh.add(type);if(lower.has(type))continue;const x=held.get(type)??new Set;x.add(row);held.set(type,x);}
 const allRows=new Set([...held.values()].flatMap(x=>[...x])),T=[...held.entries()],positive=T.filter(([w])=>w.startsWith(m)),positiveRows=new Set(positive.flatMap(([,R])=>[...R]));let least=null,most=null;for(const n of allRows){const k=positive.filter(([,v])=>v.size!==1||!v.has(n)).length;least=Math.min(k,least??k);most=Math.max(k,most??k);}
 const gcd=(a,b)=>b?gcd(b,a%b):a,lcm=(a,b)=>a/gcd(a,b)*b;
 function summary(restrict){const counts=T.map(([w])=>{let den=0,s=0;for(let k=0;k<w.length;k++){if(restrict&&w[k]!==w[0])continue;den++;if(w[k]+w[(k+1)%w.length]===m)s++}return [den,s]});const D=counts.reduce((a,z)=>lcm(a,BigInt(z[0])),1n),E=counts.reduce((a,[d,n])=>a+BigInt(n)*(D/BigInt(d)),0n),div=gcd(E,D);const info={support:counts.filter(([,n])=>n>0).length,variable:counts.filter(([d,n])=>n>0&&n<d).length,certain:counts.filter(([d,n])=>d===n).length,expected:[(E/div).toString(),(D/div).toString()],exploratoryUpper:null};
 if(restrict&&T.length>=15&&info.variable>=5){let row=[1n],total=1n;for(const[d,n]of counts){const p=BigInt(n),q=BigInt(d-n),x=Array(row.length+1).fill(0n);total*=BigInt(d);row.forEach((v,j)=>{x[j]+=v*q;x[j+1]+=v*p});row=x;}const p=row.slice(positive.length).reduce((a,b)=>a+b,0n),s=gcd(total,p);info.exploratoryUpper=[(p/s).toString(),(total/s).toString()];}
 return info;}
 const ordinary=summary(false),conditional=summary(true);
 return {heldTypes:T.length,excludedTypes:rawHigh.size-T.length,positiveTypes:positive.length,heldRows:allRows.size,positiveRows:positiveRows.size,minPositiveTypesLeavingOneRow:least,maxPositiveTypesLeavingOneRow:most,ordinary,conditional,conditionalStatus:T.length<15?'held-size-insufficient':conditional.variable<5?'conditional-variation-insufficient':'exploratory-scored'};
});
const cueAudit=(function leadingCueAudit(m,cohorts){
 if(!/^[a-z]{2}$/.test(m))throw Error('fixed cue');const first=m[0],r={};
 for(const [k,raw] of Object.entries(cohorts)){
 const words=[...new Set(raw)];if(words.some(w=>!/^[a-z]{4,}$/.test(w)))throw Error('format');const o={types:words.length,hasLeadingSymbol:0,leadingAtStart:0,leadingInside:0,leadingAtStartAndInside:0,leadingOccurrences:0,leadingInitialOccurrences:0,startsWithLeadingNotFullCue:0,fullCueInitial:0,fullCueNoninitial:0,fullCueWrap:0};
 for(const w of words){const n=[...w].filter(c=>c===first).length,p=w[0]===first,i=w.slice(1).includes(first),q=w.startsWith(m),v=w.slice(1).includes(m);
 o.hasLeadingSymbol+=+(n>0);o.leadingAtStart+=+p;o.leadingInside+=+i;o.leadingAtStartAndInside+=+(p&&i);o.leadingOccurrences+=n;o.leadingInitialOccurrences+=+p;o.startsWithLeadingNotFullCue+=+(p&&!q);o.fullCueInitial+=+q;o.fullCueNoninitial+=+v;o.fullCueWrap+=+(w[w.length-1]+w[0]===m);}
 r[k]=o;
 }return r;
});
const panels=(function panelTypes(pages,allowBang){
 function clean(s){const t=s.replace(/\{[^{}]*\}/g,'').trim();if(!t.endsWith('='))return null;const w=t.slice(0,-1);return (allowBang?/^[a-z!]+$/.test(w)&&/[a-z]/.test(w):/^[a-z]+$/.test(w))?w.replace(/!/g,''):null;}
 const U={S:[],X:[]};for(const [k,kind]of [['f68r1','S'],['f68r2','S'],['f68r3','X']]){
   const r={H:new Map,V:new Map};for(const l of pages[k]){const x=l.match(/^<([a-z0-9]+)\.([SX])\.(\d+);([HV])>\s*(.*)$/);if(!x||x[1]!==k||x[2]!==kind)continue;
   const z=r[x[4]],p=+x[3];if(z.has(p))throw Error('duplicate');z.set(p,clean(x[5]));}
   for(const[n,a]of r.H)if(a!==null&&r.V.get(n)===a)U[kind].push(a);
 }return U;});
const filter=(function restrictMatched(letter,L,main,second,mScore,sScore,target){
 if(!/^[a-z]$/.test(letter)||L.length!==4)throw Error('leading role');
 const safe=!L.some(w=>w.includes(letter));
 function report(rows,score){if(rows.length!==score.length||score.some(v=>!Number.isSafeInteger(v)))throw Error('unknown score position');const valid=[];
 for(let i=0;i<rows.length;i++){if(rows[i].length!==4)throw Error('bad tuple');if(rows[i].every(w=>!w.includes(letter)))valid.push(score[i]);}
 const n=valid.length;const agg={original:rows.length,excluded:rows.length-n,remaining:n,scoreSummary:null};if(safe&&n){valid.sort((a,b)=>a-b);agg.scoreSummary={min:valid[0],median:valid[Math.floor((n-1)/2)],max:valid[n-1],below:valid.filter(x=>x<target).length,equal:valid.filter(x=>x===target).length,above:valid.filter(x=>x>target).length};}return agg;
 }
 return {targetContainsLeadingSymbol:!safe,main:report(main,mScore),sameActiveCount:report(second,sScore)};
});
const types=folds(pages.f75r),seen=[...new Set([...types.strict.flat(),...types.bang.flat()])],sourceRecords=records(pages.f75r),targets={},c420={},c421={},c422={},c423={};let motif;
for(const [k,g]of Object.entries(types)){c420[k]=rotate(...g);const rr=panels(pages,k==='bang');targets[k]=rr;const z=transfer(types.strict[0],seen,rr);const t=z.internalMotif;delete z.internalMotif;if(!t||motif!==undefined&&motif!==t)throw Error('primary frozen selection changed');motif=t;c421[k]=z;}
for(const [k,g]of Object.entries(types)){c422[k]=diagnose(sourceRecords[k],motif);const low=new Set(g[0]),done=new Set(seen),u=targets[k];c423[k]=cueAudit(motif,{F75:g[1].filter(w=>!low.has(w)),S:u.S.filter(w=>w.length>=4&&!done.has(w)),X:u.X.filter(w=>w.length>=4&&!done.has(w))});}
const a=cohort(pages.f75r),shape=w=>Object.values([...w].reduce((o,c)=>(o[c]=(o[c]||0)+1,o),Object.create(null))).sort((x,y)=>x-y).join(',');
const D=[...new Set(rows.flatMap(x=>x.body))].map(w=>[w,sha('C385-reference-order-v1:'+w)]).sort((a,b)=>a[1]<b[1]?-1:a[1]>b[1]?1:a[0]<b[0]?-1:a[0]>b[0]?1:0).slice(0,1216).map(z=>z[0]);
const gi=sample(a,a.l.map(shape),sha),M=score([gi.L,...gi.main,...gi.active],D),o=1+gi.main.length;
if(gi.main.length!==1024||gi.active.length!==1024||M.some(x=>!x.complete)||M[0].counts[4]!==4121)throw Error('C393 fixed arms failed verification');
const c425=filter(motif[0],gi.L,gi.main,gi.active,M.slice(1,o).map(x=>x.counts[4]),M.slice(o).map(x=>x.counts[4]),M[0].counts[4]);
console.log(JSON.stringify({c420,c421,c422,c423,c425}));

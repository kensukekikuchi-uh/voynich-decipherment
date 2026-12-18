'use strict';const fs=require('node:fs'),crypto=require('node:crypto');if(process.argv.length!==4)throw Error('Use fixed F75R MACER_JSON');const sha=s=>crypto.createHash('sha256').update(s).digest('hex');
const lines=fs.readFileSync(process.argv[2],'utf8').replace(/^\uFEFF/,'').replace(/\r\n/g,'\n').replace(/\n$/,'').split('\n');
function canonical(lines){let rows=[],owner=false;for(const l of lines){if(/^\s*$/.test(l)||l.startsWith('#')){owner=false;continue}if(l.startsWith('<')){owner=false;const m=l.match(/^(<f75r\.([PL])\.\d+;[HV]>)(.*)$/);if(!m)continue;rows.push([m[1],m[3].trim()]);owner=m[2]==='P'}else if(owner)rows.push(['+',l.trim()])}return JSON.stringify(rows)+'\n'}



if(lines.length!==385||sha(canonical(lines))!=='371b6872f2f3336ee793620df1985e272f724273ba902e42900bad07e1a1098d')throw Error('wrong historic page canonical records');const raw=fs.readFileSync(process.argv[3]);if(raw.length!==127299||sha(raw)!=='652b9ad8e415a1341b68cc40299c9f1eb881cb9894320a8801de7b726fcea2b6')throw Error('wrong edition bytes');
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
const source=cohort(lines),shape=t=>Object.values([...t].reduce((a,c)=>(a[c]=(a[c]||0)+1,a),Object.create(null))).sort((a,b)=>a-b).join(','),S=source.l.map(shape);
const dictionary=[...new Set(rows.flatMap(x=>x.body))].map(w=>[w,sha('C385-reference-order-v1:'+w)]).sort((a,b)=>a[1]<b[1]?-1:a[1]>b[1]?1:a[0]<b[0]?-1:a[0]>b[0]?1:0).slice(0,1216).map(x=>x[0]);
if(dictionary.length!==1216)throw Error('fixed main pool insufficient');const minimum=new Map();for(const x of S)minimum.set(x,(minimum.get(x)||0)+1);for(const [s,n]of minimum)if(dictionary.filter(w=>shape(w)===s).length<n)throw Error('insufficient fixed shape opportunities');
const s=sample(source,S,sha);if(!s.main?.length)throw Error('No matched ordinary control; comparison unavailable');const overlap=new Set(s.active.map(x=>JSON.stringify(x))),x=score([s.L,...s.main,...s.active],dictionary),n=1+s.main.length;
function report(a){if(!a.length||!x[0].complete||a.some(z=>!z.complete))return {comparison:'unavailable',requested:a.length,referenceComplete:x[0].complete,unresolved:a.filter(z=>!z.complete).length};const eligible=a.filter(z=>z.complete),max=Math.max(...a.map(z=>z.visits));const res=[0,1,2,3,4].map(j=>{const vals=eligible.map(z=>z.counts[j]).sort((u,v)=>u-v),v=x[0].counts[j],q=p=>vals.length?vals[Math.floor((vals.length-1)*p)]:null;return [q(0),q(.25),q(.5),q(.75),q(1),vals.filter(t=>t===0).length,vals.filter(t=>t<v).length,vals.filter(t=>t===v).length,vals.filter(t=>t>v).length]});return {complete:eligible.length,unresolved:a.length-eligible.length,max,byScale:res}}
console.log(JSON.stringify({L:x[0],totalCohort:s.size,totalActiveCohort:s.activeSize,main:report(x.slice(1,n)),active:report(x.slice(n)),overlap:s.main.filter(z=>overlap.has(JSON.stringify(z))).length}));

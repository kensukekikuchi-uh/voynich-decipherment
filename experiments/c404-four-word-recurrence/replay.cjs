'use strict';const fs=require('node:fs'),crypto=require('node:crypto');if(process.argv.length!==4)throw Error('Use fixed F75R MACER_JSON');const sha=s=>crypto.createHash('sha256').update(s).digest('hex');
const lines=fs.readFileSync(process.argv[2],'utf8').replace(/^\uFEFF/,'').replace(/\r\n/g,'\n').replace(/\n$/,'').split('\n');
function canonical(lines){let rows=[],owner=false;for(const l of lines){if(/^\s*$/.test(l)||l.startsWith('#')){owner=false;continue}if(l.startsWith('<')){owner=false;const m=l.match(/^(<f75r\.([PL])\.\d+;[HV]>)(.*)$/);if(!m)continue;rows.push([m[1],m[3].trim()]);owner=m[2]==='P'}else if(owner)rows.push(['+',l.trim()])}return JSON.stringify(rows)+'\n'}



if(lines.length!==385||sha(canonical(lines))!=='371b6872f2f3336ee793620df1985e272f724273ba902e42900bad07e1a1098d')throw Error('wrong historic page canonical records');const raw=fs.readFileSync(process.argv[3]);if(raw.length!==127299||sha(raw)!=='652b9ad8e415a1341b68cc40299c9f1eb881cb9894320a8801de7b726fcea2b6')throw Error('wrong edition bytes');
const words=s=>s.toLowerCase().normalize('NFD').replace(/\p{M}/gu,'').replace(/v/g,'u').replace(/j/g,'i').match(/[a-z]+/g)||[];
const rows=JSON.parse(raw.toString('utf8')).chapters.map(ch=>{let n=words(ch.name);if(n[0]==='de')n.shift();if(n.length!==1)throw Error('not one name');return {name:n[0],body:words(ch.text.split('About this digital edition')[0]).slice(1)}});if(rows.length!==77||rows.reduce((a,x)=>a+x.body.length,0)!==13901)throw Error('edition schema');
const c404=(function repeats(lines){
 const R={H:new Map,V:new Map};let own=null;
 function slots(v){let s='',n=0;for(const c of v){if(c==='{'){if(n++===0)s+='@'}else if(c==='}'){if(n===0)return [];n--}else if(!n)s+=c}return n?[]:s.split('.').slice(1,-1)}
 for(const l of lines){if(l.startsWith('#')||/^\s*$/.test(l)){own=null;continue}if(l.startsWith('<')){own=null;const m=l.match(/^<f75r\.P\.(\d+);([HV])>\s*(.*)$/);if(!m)continue;const i=+m[1],r=R[m[2]];if(r.has(i))throw Error('duplicate row');own=[slots(m[3])];r.set(i,own)}else if(own)own.push(slots(l))}
 const rows=[...R.H.keys()].filter(i=>R.V.has(i)).sort((a,b)=>a-b), out={commonRows:rows.length,Hrows:R.H.size,Vrows:R.V.size,branches:{}};
 const plain=t=>/^[a-z]+$/.test(t),clean=t=>/^[a-z!]+$/.test(t)&&/[a-z]/.test(t)?t.replace(/!/g,''):null;
 function b(e,i,j){if(e[0]===i[0])return e[1]===i[1]&&Math.abs(e[2]-i[2])<4?'sameOverlap':'sameDisjoint';return Math.abs(e[0]-i[0])<=3?'near':'far'}
 for(const allow of [false,true]){
 const modes={};
 for(const e of ['H','V']){
  const W=[],catalog=new Map,overflow=rows.map(r=>R[e].get(r).length).reduce((a,n)=>a+n,0);let eligibleOp=0;
  for(const row of rows)for(const [fragment,S]of R[e].get(row).entries())for(let j=0;j+3<S.length;j++){
    eligibleOp++;const a=S.slice(j,j+4);
    const q=allow?a.map(clean):a.map(w=>plain(w)?w:null);
    if(q.every(Boolean)){const loc=[row,fragment,j];const k=loc.join(':');W.push([loc,q,k]);catalog.set(k,q)}
  }
  const group=()=>({all:0,exact:0,changedOne:0,types:new Set(),numberPairs:new Set(),variants:[]});
  const G={sameOverlap:group(),sameDisjoint:group(),near:group(),far:group()};
  for(let i=0;i<W.length;i++)for(let j=i+1;j<W.length;j++){
   const [a,v,l]=W[i],[b0,w,r]=W[j],n=G[b(a,b0)];n.all++;
   const delta=[];for(let k=0;k<4;k++)if(v[k]!==w[k])delta.push(k);
   if(!delta.length)n.exact++;else if(delta.length===1){n.changedOne++;const k=delta[0];let key=JSON.stringify([a[0],b0[0],k,v,w]);n.types.add(key);n.numberPairs.add(a[0]+':'+b0[0]);n.variants.push([l,r,key,k]);}
  }
  modes[e]={windows:W.length,fragments:overflow,slotOpportunities:eligibleOp,G,catalog};
 }
 const compare={};const R0={};for(const e of ['H','V'])R0[e]={windows:modes[e].windows,fragments:modes[e].fragments,slotOpportunities:modes[e].slotOpportunities,unreadableWindows:modes[e].slotOpportunities-modes[e].windows,strata:{}};
 for(const t of ['sameOverlap','sameDisjoint','near','far']){
  const a=modes.H.G[t],r=modes.V.G[t]; const u=[...a.types].filter(k=>r.types.has(k)).length;
  for(const e of ['H','V']){
    const own=modes[e].G[t],other=modes[e==='H'?'V':'H'];let cm=[0,0,0,0];
    for(const [x,y,k]of own.variants){
      if(!other.catalog.has(x)||!other.catalog.has(y)){cm[3]++;continue;}
      const j=other.catalog.get(x),l=other.catalog.get(y),n=j.filter((z,i)=>z!==l[i]).length;
      const ck=n===1?JSON.stringify([+x.split(':')[0],+y.split(':')[0],j.findIndex((z,i)=>z!==l[i]),j,l]):null;
      if(ck===k)cm[0]++;else if(n===1)cm[1]++;else cm[2]++;
    }
    R0[e].strata[t]={all:own.all,exact:own.exact,oneWordChange:own.changedOne,distinctTypes:own.types.size,distinctNumberPairs:own.numberPairs.size,otherCoordinateCheck_same_different_notone_unavailable:cm};
  }
  compare[t]={bothTypes:u,typeOnlyH:a.types.size-u,typeOnlyV:r.types.size-u};
 }
 out.branches[allow?'bang':'strict']={edition:R0,concordantTypes:compare};
 }return out;
});
const c406=(function macerRepeat(chapters){
 const out={chapters:chapters.length,contiguousWindows:0,opportunityChapters:0,nonoverlapPairs:0,exactPairs:0,variantPairs:0,exactChapters:0,variantChapters:0,distinctExactTypes:0,distinctVariantPairTypes:0,distinctVariantContexts:0};
 const x=new Set(),y=new Set(),z=new Set();
 for(const {body:A}of chapters){const n=Math.max(0,A.length-3),p=n>=5?(n-4)*(n-3)/2:0;out.contiguousWindows+=n;out.nonoverlapPairs+=p;out.opportunityChapters+=+(p>0);let count=0,ex=0,vr=0;
  for(let i=0;i<n;i++)for(let j=i+4;j<n;j++){
   count++;let mismatch=0,slot=-1;for(let d=0;d<4;d++)if(A[i+d]!==A[j+d]){mismatch++;slot=d;if(mismatch>=2)break}
   if(mismatch===0){ex++;x.add(A.slice(i,i+4).join('.'))}else if(mismatch===1){vr++;const l=A.slice(i,i+4),r=A.slice(j,j+4),marked=[...l];marked[slot]='';z.add(String(slot)+'|'+marked.join('.'));y.add([l.join('.'),r.join('.')].sort().join('|')+'|'+slot);}
  }if(count!==p)throw Error('denominator');out.exactChapters+=+(ex>0);out.variantChapters+=+(vr>0);out.exactPairs+=ex;out.variantPairs+=vr;
 }
 out.distinctExactTypes=x.size;out.distinctVariantPairTypes=y.size;out.distinctVariantContexts=z.size;return out;
});
const c407=(function sliceCensus(chapters,widths=[61,80,96,115]){
 const out={};for(const k of widths){if(!Number.isInteger(k)||k<1||out[k])throw Error('capacity inputs');out[k]={chapterCount:0,total:0,neither:0,exactOnly:0,variantOnly:0,both:0,chaptersWithExact:0,chaptersWithVariant:0};}
 for(const {body:b}of chapters){const n=Math.max(0,b.length-3),exact=[],varied=[];
 for(let i=0;i<n;i++)for(let j=i+4;j<n;j++){let d=0;for(let k=0;k<4;k++)if(b[i+k]!==b[j+k]&&++d===2)break;if(d===0)exact.push([i,j]);else if(d===1)varied.push([i,j]);}
 for(const k of widths){if(k>n)continue;const T=n-k+1,A=new Int32Array(T+1),B=new Int32Array(T+1),z=out[k];z.chapterCount++;z.total+=T;
 for(const [p,c]of [[exact,A],[varied,B]])for(const[i,j]of p){const low=Math.max(0,j-k+1),up=Math.min(i,n-k);if(low<=up){c[low]++;c[up+1]--;}}
 let a=0,b=0,E=false,V=false;for(let i=0;i<T;i++){a+=A[i];b+=B[i];if(a>0)E=true;if(b>0)V=true;const cat=a>0?(b>0?'both':'exactOnly'):(b>0?'variantOnly':'neither');z[cat]++;}
 z.chaptersWithExact+=+E;z.chaptersWithVariant+=+V;
 }}
 for(const z of Object.values(out))if(z.total!==z.neither+z.exactOnly+z.variantOnly+z.both)throw Error('slice denominator not partitioned');
 return out;
});
console.log(JSON.stringify({c404:c404(lines),c406:c406(rows),c407:c407(rows)}));

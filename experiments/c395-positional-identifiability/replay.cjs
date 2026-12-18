'use strict';const fs=require('node:fs'),crypto=require('node:crypto');if(process.argv.length!==7)throw Error('Usage: F75R F68R1 F68R2 F68R3 MACER_JSON');const sha=s=>crypto.createHash('sha256').update(s).digest('hex');
const pages={};[["f75r",385,"da9713b3801545f6816559da7f0245a37ba08df9f843c8ed02a2ea29fe7941fd"],["f68r1",247,"f490e912bbdcba15ff2761542fc7c1bffe02aa0b33586182a9066016b85e8583"],["f68r2",271,"cfedf060b78c679f766a23ab75669295c212a234f6052d763bc7e94b5176ecb4"],["f68r3",215,"1c056773e6976aaf3773dc540d06aa5030e008a63ac8282884bd9a352bfbd22b"]].forEach(([k,n,d],j)=>{const L=fs.readFileSync(process.argv[j+2],'utf8').replace(/^\uFEFF/,'').replace(/\r\n/g,'\n').replace(/\n$/,'').split('\n');if(L.length!==n||sha(L.join('\n')+'\n')!==d)throw Error('wrong historical source: '+k);pages[k]=L;});
const raw=fs.readFileSync(process.argv[6]);if(raw.length!==127299||sha(raw)!=='652b9ad8e415a1341b68cc40299c9f1eb881cb9894320a8801de7b726fcea2b6')throw Error('wrong edition bytes');
const words=s=>s.toLowerCase().normalize('NFD').replace(/\p{M}/gu,'').replace(/v/g,'u').replace(/j/g,'i').match(/[a-z]+/g)||[];
const rows=JSON.parse(raw.toString('utf8')).chapters.map(ch=>{let n=words(ch.name);if(n[0]==='de')n.shift();if(n.length!==1)throw Error('not one name');return {name:n[0],body:words(ch.text.split('About this digital edition')[0]).slice(1)}});if(rows.length!==77||rows.reduce((a,x)=>a+x.body.length,0)!==13901)throw Error('edition schema');
const c395=(function c395gate(pages){
 const counts=(x)=>x===null?null:x.map(z=>z.length).join(',');
 const pagesOut={};
 for(const [page,lines]of Object.entries(pages)){
 const rows={H:new Map,V:new Map};let owner=null;
 function content(v){let s='',nest=0;for(const c of v){if(c==='{'){if(nest++===0)s+='@'}else if(c==='}'){if(nest===0)return [];nest--}else if(!nest)s+=c}return nest?[]:s.split('.').slice(1,-1);}
 for(const line of lines){if(line.startsWith('#')||/^\s*$/.test(line)){owner=null;continue}if(line.startsWith('<')){owner=null;const m=line.match(/^<([a-z0-9]+)\.P\.(\d+);([HV])>\s*(.*)$/);if(!m||m[1]!==page)continue;const row=+m[2],ed=m[3];if(rows[ed].has(row))throw Error('duplicate P');owner=[content(m[4])];rows[ed].set(row,owner)}else if(owner)owner.push(content(line))}
 const h=rows.H,v=rows.V, out={headers:[h.size,v.size],available:h.size>0&&v.size>0,common:0,hWithFlank:0,vWithFlank:0,bothWithFlank:0,reciprocalUniqueKeys:0,ordinalEligibleKeys:0,rowsWithUnique:0,selected:0,arms:{}};
 const strict=t=>/^[a-z]+$/.test(t),bang=t=>/^[a-z!]+$/.test(t)&&/[a-z]/.test(t)?t.replace(/!/g,''):null;
 function flanks(fs){const m=new Map;for(const[j,L]of fs.entries())for(let b=0;b+7<L.length;b++){const keys=[L[b],L[b+1],L[b+6],L[b+7]];if(!keys.every(strict))continue;const k=keys.join('.'),z=m.get(k)??[];z.push([j,b+2]);m.set(k,z)}return m}
 function eligible(L,idx,mode){const q=L.slice(idx,idx+4);if(q.length!==4)throw Error('invalid bounds');if(mode==='strict')return q.every(strict)?q:null;const z=q.map(bang);return z.every(Boolean)?z:null}
 function index(x,mode){const all=new Map;for(const[n,fs]of x)for(const[j,L] of fs.entries())for(let i=0;i+3<L.length;i++){const q=eligible(L,i,mode);if(!q)continue;const k=counts(q),m=all.get(k)??{total:0,row:new Map};const rr=m.row.get(n)??[];rr.push([j,i]);m.row.set(n,rr);m.total++;all.set(k,m)}return all}
 const pos=[];
 for(const [n,fs]of h){const ts=v.get(n);if(!ts)continue;out.common++;const a=flanks(fs),b=flanks(ts);out.hWithFlank+=+(a.size>0);out.vWithFlank+=+(b.size>0);out.bothWithFlank+=+(a.size>0&&b.size>0);let selected=null,atLeastOne=false;
 for(const [key,l]of a){const r=b.get(key);if(l.length!==1||r?.length!==1)continue;out.reciprocalUniqueKeys++;atLeastOne=true;if(l[0][0]!==r[0][0])continue;out.ordinalEligibleKeys++;if(!selected)selected=[l[0],r[0]]}
 out.rowsWithUnique+=+atLeastOne;if(selected){out.selected++;pos.push([n,selected])}}
 for(const mode of ['strict','bang']){const idx=[index(h,mode),index(v,mode)],arms={centerReadable:[0,0],bothReadable:0,newBothReadable:0,equalShapes:0,newEqualShapes:0,otherNumberByDirection:[0,0],sameNumberOtherByDirection:[0,0],sameNumberDisjointByDirection:[0,0],usableBothDirections:0};for(const[n,loc]of pos){const raw=[h,v].map((w,e)=>w.get(n)[loc[e][0]]),q=raw.map((L,e)=>eligible(L,loc[e][1],mode));
 for(let i=0;i<2;i++)arms.centerReadable[i]+=+(q[i]!==null);
 if(q.some(x=>x===null))continue;
 const orig=raw.map((L,e)=>eligible(L,loc[e][1],'strict'));arms.bothReadable++;arms.newBothReadable+=+(mode==='bang'&&orig.some(x=>x===null));
 const a=counts(q[0]),b=counts(q[1]);if(a!==b)continue;arms.equalShapes++;arms.newEqualShapes+=+(mode==='bang'&&(orig.some(x=>x===null)||counts(orig[0])!==counts(orig[1])));
 let use=[false,false];for(let d=0;d<2;d++){const target=1-d,K=idx[target].get(a);if(!K)throw Error('true key shape not available');const local=K.row.get(n);if(!local||!local.some(x=>x[0]===loc[target][0]&&x[1]===loc[target][1]))throw Error('true location not available');use[d]=K.total>local.length;arms.otherNumberByDirection[d]+=+use[d];arms.sameNumberOtherByDirection[d]+=+(local.length>1);arms.sameNumberDisjointByDirection[d]+=+local.some(x=>x[0]!==loc[target][0]||Math.abs(x[1]-loc[target][1])>=4)}
 arms.usableBothDirections+=+(use.every(Boolean))}
 out.arms[mode]=arms}
 pagesOut[page]=out;
 }
 return pagesOut;
});
const c396=(function knownPositions(chapters){
 const cache=new Map(), scale=[1,256,65536,16777216],v=new Float64Array(26),z=[];
 const measure=['length','incidence'];const encode=w=>{if(cache.has(w))return cache.get(w);if(!/^[a-z]{1,255}$/.test(w))throw Error('noncanonical token');const cnt=new Uint16Array(26);for(const t of w)cnt[t.charCodeAt(0)-97]++;const x=[];cnt.forEach((k,i)=>{if(k)x.push([i,k])});const q=[w.length,x];cache.set(w,q);return q;}
 const rows=chapters.map(x=>x.body.map(encode));
 function key(a,b,c,d,need){const t=[a,b,c,d];if(need==='length')return t.reduce((k,x,i)=>k+x[0]*scale[i],0);
 v.fill(0);for(let i=0;i<4;i++)for(const [j,k]of t[i][1])v[j]+=k*scale[i];z.length=0;for(const k of v)if(k)z.push(k);z.sort((x,y)=>x-y);return z.join(',')}
 function blank(){return [0,new Map()]}
 const fixed={length:new Map,incidence:new Map},extended={length:new Map,incidence:new Map};let nn=0,tt=0;
 function add(m,k,h){if(!m.has(k))m.set(k,blank());const bucket=m.get(k);bucket[0]++;bucket[1].set(h,(bucket[1].get(h)??0)+1);}
 for(const[h,A]of rows.entries())for(let i=0;i+3<A.length;i++){nn++;for(const ty of measure)add(fixed[ty],key(A[i],A[i+1],A[i+2],A[i+3],ty),h)}
 for(const[h,A]of rows.entries())for(let i=0;i+3<A.length;i++)for(let a=1;a<=3;a++)for(let b=1;b<=3;b++)for(let c=1;c<=3;c++){
 const j=i+a+b+c;if(j>=A.length)continue;tt++;const x=A[i],y=A[i+a],z=A[i+a+b],w=A[j];for(const ty of measure){const k=key(x,y,z,w,ty);if(fixed[ty].has(k))add(extended[ty],k,h)}
 }
 const results={};for(const ty of measure){const stats=(map)=>{const r=[0,0,0,0], bins=[0,0,0,0,0,0];let max=0;for(const [k,[,m]]of fixed[ty]){const [total,loc]=map.get(k);for(const[h,n]of m){const same=loc.get(h);if(!same||total<same||same<n)throw Error('known position missing');const sameAlt=same>1,otherAlt=total>same;r[+sameAlt+2*+otherAlt]+=n;max=Math.max(max,total);const idx=total===1?0:total<=2?1:total<=5?2:total<=20?3:total<=100?4:5;bins[idx]+=n}}if(r.reduce((a,b)=>a+b,0)!==nn)throw Error('lost known positions');return {uniqueSameOtherBoth:r,candidateBins_1_2_5_20_100_inf:bins,max}};
 results[ty]={contiguous:stats(fixed[ty]),spaced:stats(extended[ty])}}
 return {rawWindows:[nn,tt],results};
});
const c397=(function oneCorruption(chapters){
 const cache=new Map();
 const row=w=>{let r=cache.get(w);if(r)return r;if(!/^[a-z]+$/.test(w))throw Error('expected normalized word');r=new Int32Array(26);for(const c of w)r[c.charCodeAt(0)-97]++;cache.set(w,r);return r;};
 const out={windows:0,characterOccurrences:0,mutations:0,unassessable:0,eligibleExact:0,eligibleExactlyOne:0};
 for(const{body}of chapters){const rows=body.map(row);
 for(let i=0;i+3<rows.length;i++){out.windows++;const C=rows.slice(i,i+4);
 for(let j=0;j<4;j++)for(let a=0;a<26;a++){const n=C[j][a];if(!n)continue;out.characterOccurrences+=n;for(let b=0;b<26;b++){if(a===b)continue;out.mutations+=n;if(n!==C[j][b]+1){out.unassessable+=n;continue}
 let ok=true;for(let k=0;k<4;k++)if(k!==j&&C[k][a]!==C[k][b]){ok=false;break}
 if(ok)out.eligibleExact+=n;else out.eligibleExactlyOne+=n;
 }}}}
 if(out.mutations!==25*out.characterOccurrences||out.mutations!==out.unassessable+out.eligibleExact+out.eligibleExactlyOne)throw Error('denominator not conserved');
 return out
});
console.log(JSON.stringify({c395:c395(pages),c396:c396(rows),c397:c397(rows)}));

'use strict';
const fs=require('node:fs'),crypto=require('node:crypto');
if(process.argv.length!==3) throw new Error('pass exact archived C787–791 expected.jsonl');
const buf=fs.readFileSync(process.argv[2]);
if(crypto.createHash('sha256').update(buf).digest('hex')!=='2c9ae592c416cc6f918d401c045a1ce5413e820161dc098b59d621265c1c8e2a') throw new Error('archive hash mismatch');
const old=buf.toString('utf8').trim().split('\n').map(JSON.parse).find(x=>x.C788);
if(!old) throw new Error('C788 missing');
function sum(xs) { return xs.reduce((a,b)=>a+b,0); }
function subsets(n) { return Array.from({length:1<<n}, (_,u)=>Array.from({length:n},(_,i)=>i).filter(i=>u>>i&1)); }
function model(raw) {
  return {L:raw.L.map(([t,ids,f])=>({t,ids,f})),R:raw.R.map(([t,ids,f])=>({t,ids,f}))};
}
function widths(m,lo,hi) {
  const bound=Number.isFinite(hi)?hi:Infinity;
  return [...m.L,...m.R].every(g=>(g.ids.length+g.f)*lo<=g.t && (bound===Infinity||g.t<=(g.ids.length+g.f)*bound));
}
function moments(m) {
  const ids=[...new Set([...m.L,...m.R].flatMap(g=>g.ids))];
  const side=(s,e)=>s.findIndex(g=>g.ids.includes(e));
  for(const id of ids) for(const s of [m.L,m.R]) if(s.filter(g=>g.ids.includes(id)).length!==1) throw new Error('one-link incidence per side required');
  return {n:ids.length, pairs:ids.map(e=>[side(m.L,e),side(m.R,e)]),ids};
}
function fixture(kind) {
  const r=kind==='free'?
    {L:[[3,[0],0],[3,[1],0]],R:[[4,[0],1],[16,[1],1]],assign:[3,3]}
    :{L:[[4,[0,1],0],[16,[2,3],0]],R:[[4,[0],1],[3,[1],0],[16,[2],1],[3,[3],0]],assign:[1,3,13,3]};
  const rem=Array.from({length:8-r.assign.length},(_,i)=>i+r.assign.length);
  for(const g of [r.L,r.R]) g.push([2*rem.length,rem,0]);
  const moreG=15-r.L.length-r.R.length, moreF=87-2;
  if(moreG<=0) throw new Error('padding');
  for(let i=0;i<moreG;i++){const f=Math.floor(moreF/moreG)+(i<moreF%moreG?1:0); (i%2?r.R:r.L).push([2*f,[],f]);}
  return {m:model(r),w:[...r.assign,...rem.map(()=>2)]};
}
function solutionStats({m,w},lo,hi) {
  const labels=moments(m).ids, totals=[...m.L,...m.R], found=[];
  function visit(seq){
    if(seq.length===labels.length) {
      const xs=totals.map(g=>g.t-sum(g.ids.map(x=>seq[x])));
      if(xs.every((x,i)=>x>=lo*totals[i].f && (!Number.isFinite(hi)||x<=hi*totals[i].f) && (totals[i].f!==0||x===0))) found.push({seq:[...seq],xs});
      return;
    }
    const j=seq.length, upper=Math.min(hi,...totals.filter(g=>g.ids.includes(j)).map(g=>g.t-(g.f+g.ids.length-1)*lo));
    for(let x=lo;x<=upper;x++) visit([...seq,x]);
  }
  if(!widths(m,lo,hi)) return {valid:false};
  visit([]);
  const e=found.find(x=>x.seq.every((y,i)=>y===w[i]));
  return {valid:found.length>0,design:e};
}
function proofShort(dims,pairs,free,u,w) {
  const out=[];
  for(const [nn,E,F,a,b,side] of [[dims,pairs,free,u,w,'L'],[[dims[1],dims[0]],pairs.map(([x,y])=>[y,x]),[free[1],free[0]],w,u,'R']]){
    for(const S of subsets(nn[0])){
      if(S.some(i=>F[0][i])) continue;
      const N=[...new Set(E.filter(([i])=>S.includes(i)).map(([,j])=>j))];
      const d=sum(S.map(i=>a[i]))-sum(N.map(j=>b[j]));
      if(d>0) out.push({side,S,N,d});
    }
  }
  return out;
}
function proofLong(dims,pairs,free,u,w,M) {
  const cs=[];
  for(const [nn,E,F,a,b,side] of [[dims,pairs,free,u,w,'L'],[[dims[1],dims[0]],pairs.map(([x,y])=>[y,x]),[free[1],free[0]],w,u,'R']]){
    for(const A of subsets(nn[0])){
      if(A.some(i=>a[i]<=M*F[0][i])) continue;
      for(const B of subsets(nn[1])){
        const es=E.map(([i,j],e)=>A.includes(i)&&!B.includes(j)?e:-1).filter(e=>e>=0);
        const d=sum(A.map(i=>a[i]-M*F[0][i]))-sum(B.map(j=>b[j]))-M*es.length;
        if(d>0) cs.push({side,A,B,es,d});
      }
    }
  }
  return cs;
}
function ground(dims,pairs,free,u,w,M) {
  const out=[], idx=Array(pairs.length).fill(0);
  function rec(e){
    if(e===pairs.length){
      const U=[...u],W=[...w];
      pairs.forEach(([i,j],j2)=>{U[i]-=idx[j2];W[j]-=idx[j2];});
      if(U.some((x,i)=>x<0||(!free[0][i]&&x!==0))||W.some((x,i)=>x<0||(!free[1][i]&&x!==0))) return;
      out.push({U,W,e:[...idx],capOK:Number.isFinite(M)?idx.every(x=>x<=M)&&U.every((x,i)=>x<=M*free[0][i])&&W.every((x,i)=>x<=M*free[1][i]):true});
      return;
    }
    for(let t=0;t<=Math.min(u[pairs[e][0]],w[pairs[e][1]]);t++){idx[e]=t;rec(e+1);}
  }
  rec(0);
  return out;
}
function verify(C788) {
  const c131={};
  for(const k of ['AS','AT','BS','BT']){
    const x=C788[k], n=x.placements;
    if(x.gapPassMinOneCappedOrWide.some(y=>y!==n)||x.gapPassMinTwoCappedOrWide.some(y=>y!==n)||x.wideEqualityFeasible!==n||x.fullEqualityFeasibleMinTwo!==0||x.mandatoryOverTwelve.some(y=>y!==n)) throw new Error('scope mismatch '+k);
    c131[k]={caseCount:n,fullSpellingWideFeasible:n,minimumTwoWideFullSpellingFeasible:0,minimumOneCappedFullSpellingFeasible:0,lengthOnlyStatus:null};
  }
  const toy={};
  for(const kind of ['free','shared']){
    const z=fixture(kind), g=[...z.m.L,...z.m.R], graph=moments(z.m);
    const rows=[[1,12],[1,Infinity],[2,12],[2,Infinity],[3,12],[3,Infinity],[4,12],[4,Infinity]];
    const got=rows.map(([lo,hi])=>[widths(z.m,lo,hi),solutionStats(z,lo,hi).valid]);
    const sol=solutionStats(z,1,Infinity).design;
    if(!sol||graph.n!==8||sum(g.map(x=>x.f))!==87||g.length!==15) throw new Error('invalid fixture');
    const forced=got.slice(0,4);
    if(JSON.stringify(forced)!==JSON.stringify([[true,false],[true,true],[true,false],[true,false]])) throw new Error('wrong toy margins');
    const trans=[[1,13].filter(v=>sol.seq.includes(v)),[1,13].filter(v=>sol.xs.some((x,i)=>g[i].f===1&&x===v))];
    if(JSON.stringify(trans)!==JSON.stringify(kind==='free'?[[],[1,13]]:[[1,13],[]])) throw new Error('wrong toy localization');
    toy[kind]={gaps:g.length,shared:graph.n,free:sum(g.map(x=>x.f)),perWidthGapAndEquality:got,exampleExtremeLocations:{shared:trans[0],free:trans[1]}};
  }
  let short=0,long=0,shortD=0,longD=0;
  const dims=[2,2];
  for(const es of subsets(4)){
    const E=es.map(e=>[e>>1,e%2]);
    for(let f=0;f<16;f++){
      const F=[[f&1,f>>1&1],[f>>2&1,f>>3&1]];
      for(let v=0;v<256;v++){
        const R=[v&3,v>>2&3,v>>4&3,v>>6&3],u=R.slice(0,2),w=R.slice(2);
        const W=ground(dims,E,F,u,w,1);
        if(R.every(x=>x<=2)){
          const S=proofShort(dims,E,F,u,w);
          if((S.length===0)!==(W.length>0)) throw new Error('short mismatch');
          short++;
          for(const b of S){const ed=b.side==='L'?E:E.map(([i,j])=>[j,i]);const K=ed.map(([i,j],k)=>!b.S.includes(i)&&b.N.includes(j)?k:-1).filter(k=>k>=0);
            // Verify the quantitative statement against width-one solutions: add one unit per incident slot to shift the origin from min two to min one.
            const v1=[...u],w1=[...w]; E.forEach(([i,j])=>{v1[i]++;w1[j]++;});F[0].forEach((d,i)=>{v1[i]+=d;});F[1].forEach((d,i)=>{w1[i]+=d;});
            for(const a of ground(dims,E,F,v1,w1,Infinity)){
              const end=b.side==='L'?a.W:a.U,freeEnd=b.side==='L'?F[1]:F[0];
              const count=K.filter(k=>a.e[k]===0).length+b.N.filter(j=>freeEnd[j]===1&&end[j]===0).length;
              if(count<b.d) throw new Error('short deficit not located');
              shortD++;
            }
          }
        }
        for(const M of [1,2]){
          const C=proofLong(dims,E,F,u,w,M);
          const exists=W.some(z=>z.e.every(x=>x<=M)&&z.U.every((x,i)=>x<=M*F[0][i])&&z.W.every((x,i)=>x<=M*F[1][i]));
          if((C.length===0)!==exists) throw new Error('long mismatch');
          long++;
          for(const b of C) for(const z of W){
            const P=b.side==='L'?z.U:z.W;
            const ext=sum(b.es.map(k=>Math.max(0,z.e[k]-M)))+sum(b.A.map(i=>Math.max(0,P[i]-M)));
            if(ext<b.d) throw new Error('long deficit not located');
            longD++;
          }
        }
      }
    }
  }
  return [{C847:toy},{C848:{oldFullSpellingScopeOnly:c131,smallExactFeasibilityCases:short,smallExactWitnessSolutionChecks:shortD}},{C850:{noActualLengthCutInferred:true,smallExactFeasibilityCases:long,smallExactWitnessSolutionChecks:longD}},{C851:spellingToy()}];
}
function spellingToy(){
  // Artificial characters only. x is prefix on both left/right short strings.
  // y is a prefix of the left long string, a suffix of the right long string.
  const s=['aqrr','asww'];
  const t=['zabcdefghijklmmn','vvpzabcdefghijkl'];
  const z=model({L:[[4,[0],1],[16,[1],1],[12,[2,3,4,5,6,7],0]],R:[[4,[0],1],[16,[1],1],[12,[2,3,4,5,6,7],0]]});
  const moreG=15-z.L.length-z.R.length, moreF=87-4;
  for(let i=0;i<moreG;i++){const f=Math.floor(moreF/moreG)+(i<moreF%moreG?1:0); (i%2?z.R:z.L).push({t:2*f,ids:[],f});}
  const shortGood=[1,2,3].filter(k=>s[0].slice(0,k)===s[1].slice(0,k));
  const longGood=Array.from({length:15},(_,k)=>k+1).filter(k=>t[0].slice(0,k)===t[1].slice(-k));
  if(s.some(a=>a.length!==4)||t.some(a=>a.length!==16)||String(shortGood)!=='1'||String(longGood)!=='13') throw new Error('artificial strings malformed');
  const modes=[[1,12],[1,Infinity],[2,12],[2,Infinity],[3,12],[3,Infinity],[4,12],[4,Infinity]];
  const nums=[...z.L,...z.R];
  const score=modes.map(([lo,hi])=>{
    const globalWidth=solutionStats({m:z,w:[2,4,2,2,2,2,2,2]},lo,hi).valid;
    const compatibleWidth=(length,total)=>length>=lo&&length<=hi&&total-length>=lo&&total-length<=hi;
    // Padding uses the same artificial two-character-run on both shared sides,
    // and segments of width 2 in each free slot; all width modes above 2 fail
    // even the single short gap on their own.
    const equalLetters=lo<=2&&hi>=2&&shortGood.some(k=>compatibleWidth(k,4))&&longGood.some(k=>compatibleWidth(k,16));
    return [widths(z,lo,hi),globalWidth,equalLetters];
  });
  if(score[0].join(',')!=='true,true,false'||score[1].join(',')!=='true,true,true'||score[2].join(',')!=='true,true,false'||score[3].join(',')!=='true,true,false'||score.slice(4).some(p=>p.some(Boolean))) throw new Error('artificial spelling result mismatch');
  return {gaps:nums.length,shared:moments(z).n,free:sum(nums.map(g=>g.f)),shortStringMatchWidths:shortGood,longStringMatchWidths:longGood,perWidthGapLengthAndSpelling:score};
}

for(const row of verify(old.C788)) console.log(JSON.stringify(row));

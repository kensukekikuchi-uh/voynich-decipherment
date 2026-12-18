'use strict';
const fs=require('node:fs'),crypto=require('node:crypto');
const pin='371b6872f2f3336ee793620df1985e272f724273ba902e42900bad07e1a1098d';
const wanted=["ddcb17c86805d9494ba9e64ff28e257e4490e544c937ce3527d41d40946cb0ab","959c84a6bc8177554d5c52dbc5260165c3a168c59aa5580cae205f7fbac916ab","7a32586b5707f3d5a168ba5ea22a1be48ff2badc24c7fbe399c75bd87ea94e9e","edae19408de181fa988ca64efec6a54730cf151bac721701faca7d9313e5df74"];
if(process.argv.length!==6) throw new Error('expected, method, expected, method');
const inputs=process.argv.slice(2).map((p,i)=>{
  const b=fs.readFileSync(p);
  if(crypto.createHash('sha256').update(b).digest('hex')!==wanted[i])throw new Error('wrong pinned archive file at '+i);
  return b.toString('utf8');
});
if(!inputs[1].includes(pin)||!inputs[3].includes(pin))throw new Error('different canonical cohorts');
function sum(x){return x.reduce((a,b)=>a+b,0);}
function factorial(n){return n<=1?1:n*factorial(n-1);}
function only(xs){if(xs.length!==1)throw new Error('expected exactly one matching archive row');return xs[0];}
function partitions(n,cap=n,prior=[]){
  if(n===0)return [prior];
  let out=[];
  for(let i=Math.min(n,cap);i>=1;i--)out=out.concat(partitions(n-i,i,[...prior,i]));
  return out;
}
function localTemplates(length,orders,minL){
  const patterns=[];
  for(let l=minL;l<=length-3*minL;l++)for(const p of partitions(l)){
    const o=factorial(l)/p.reduce((a,b)=>a*factorial(b),1);
    if(o<=orders-3&&p.length<=11)patterns.push({l,o,p});
  }
  const out=[];
  function collect(i,pre,n,o){
    if(pre.length===4){if(n===length&&o===orders)out.push(pre);return;}
    const rem=3-pre.length;
    for(let j=i;j<patterns.length;j++){
      const z=patterns[j];
      if(n+z.l*(rem+1)>length)break;
      if(o+z.o+rem>orders)continue;
      collect(j,[...pre,z],n+z.l,o+z.o);
    }
  }
  collect(0,[],0,0);
  return out;
}
function signatures(p,q,wantedWays){
  const got=new Map();
  function rec(x,v,remaining){
    if(x===p.length){
      const lists=[...v,...remaining.map(y=>[0,y])].sort((a,b)=>a[0]-b[0]||a[1]-b[1]);
      const by=new Map();
      for(const b of lists){const s=b.join(',');by.set(s,(by.get(s)||0)+1);}
      const ways=[...by.values()].reduce((u,n)=>u*factorial(n),1);
      if(ways===wantedWays)got.set(JSON.stringify(lists),lists);
      return;
    }
    rec(x+1,[...v,[p[x],0]],remaining);
    for(let i=0;i<remaining.length;i++)if(i===0||remaining[i]!==remaining[i-1]){
      rec(x+1,[...v,[p[x],remaining[i]]],remaining.filter((_,j)=>j!==i));
    }
  }
  rec(0,[],q);
  return [...got.values()];
}
function factors(n){
  const out=[];
  function m(i,x,p){
    if(x===1){out.push(p);return;}
    for(let j=i;factorial(j)<=x;j++)if(x%factorial(j)===0)m(j,x/factorial(j),[...p,j]);
  }
  m(2,n,[]);return out;
}
function counts(a){const map=new Map();for(const z of a){const k=z.join(',');map.set(k,(map.get(k)||0)+1);}return map;}
function verify(a,b){
  const first=only(a.trim().split('\n').map(JSON.parse).filter(x=>x.c379&&x.c380));
  const slots=first.c379.multi.L[0][0], length=first.c379.multi.L[0][1], trig=first.c379.multi.L[2][1], ord=first.c380.multi.trigram[3];
  if(slots!==4||length!==17||trig!==length-2*slots||ord!==402||first.c380.multi.bigram[3]!==ord)throw new Error('bad aggregate');
  const old=only(b.trim().split('\n').map(JSON.parse).filter(x=>x.c388&&x.c386_387));
  const aRow=only(old.c388.phrases.filter(x=>x[2]===11)),bRow=only(old.c388.phrases.filter(x=>x[2]===7));
  if(old.c388.status!=='scored'||aRow[4]!==0||bRow[4]!==0||old.c388.activeMapsWithJointExtension!==0)throw new Error('wrong phrase scope');
  const f=A=>A[3]/A[2], fA=f(aRow), fB=f(bRow);
  if(fA!==144||fB!==6||JSON.stringify(old.c386_387.tests.exposure)!=='[2,0,2,4]')throw new Error('bad map projection');
  const shape=localTemplates(length,ord,2);
  const results=[];
  for(const t of shape){
    const allocations=[];
    for(let i=0;i<4;i++)for(let j=i+1;j<4;j++){
      const u=[0,1,2,3].filter(k=>k!==i&&k!==j);
      const A=signatures(t[i].p,t[j].p,fA), B=signatures(t[u[0]].p,t[u[1]].p,fB);
      if(!A.length||!B.length)continue;
      const h=[t[i],t[j]], g=u.map(k=>t[k]), la=h.map(x=>x.l), lb=g.map(x=>x.l);
      for(const m of A){
        const m0=counts(m);
        if(m0.get('1,0')!==3||m0.get('0,1')!==4||(m0.get('0,2')||0)!==+(la[1]===6))throw new Error('unexpected high maps profile');
      }
      allocations.push({highLengths:la,lowLengths:lb,highProfiles:A.length,lowProfiles:B.length,highDistinctTypes:[...new Set(A.map(x=>x.length))].sort((a,b)=>a-b),lowDistinctTypes:[...new Set(B.map(x=>x.length))].sort((a,b)=>a-b),highSharedTypes:[...new Set(A.map(m=>m.filter(([x,y])=>x*y>0).length))].sort((a,b)=>a-b),lowSharedTypes:[...new Set(B.map(m=>m.filter(([x,y])=>x*y>0).length))].sort((a,b)=>a-b)});
    }
    results.push({template:t.map(x=>x.p),allocations});
  }
  const onlyOK=only(results.filter(x=>x.allocations.length));
  if(shape.length!==3||JSON.stringify(onlyOK.allocations.map(x=>[x.highLengths,x.lowLengths]))!=='[[[3,4],[4,6]],[[3,6],[4,4]]]')throw new Error('phrase shape mismatch');
  const minCross=[];
  for(const k of [4,6]){
    const ns=new Set();
    for(let fill=0;fill<(1<<k);fill++){
      if([...Array(k).keys()].filter(x=>fill>>x&1).length!==4)continue;
      const from=[...Array(k).keys()].filter(x=>fill>>x&1);
      ns.add(2+from[2]+1);
    }
    minCross.push([k,[...ns].sort((a,b)=>a-b)]);
  }
  return [
    {C862:{letterPositions:length,wordSlots:slots,minimumWordLength:2,localCandidateMapsPerBag:[fA,fB],nonSingletonFactorizationsOnly:[factors(fA),factors(fB)],fitsAfterBasicLengthExclusion:[[3,4],[3]],actualLettersRecovered:false}},
    {C863:{localPermutationSum:ord,anonymousTemplates:results,originalWordOrderRecovered:false}},
    {C864:{highPhraseMinimumIndividualAlignedPositions:5,highPhraseMinimumAlignedWholeWords:2,shortestCrossBoundaryByLongWordLength:minCross,independentTargetsKnown:false}},
    {C865:{highPhraseDistinctSymbolsWithinCompatibleTemplates:[7,8],lowPhraseDistinctSymbolsWithinCompatibleTemplates:[[6,7],[6]],bothPhrasesWithAtLeastOneInactiveOccurrence:true,totalInactiveOccurrences:4,maximumInactiveOccurrencesInEitherPhrase:3,minimumPreviouslyExposedDistinctSymbolsInHighPhraseByLength:[[7,4],[9,5]],withinWordPairOverlapCounts:{high:[0],lowByPhraseLength:[[10,[1,2]],[8,[1]]]},exactlyOnePhraseHasWithinPairOverlapUnderAnInjection:true,jointOldExtensionCount:0,actualInactiveSymbolIdentitiesKnown:false}}
  ];
}

for(const r of verify(inputs[0],inputs[2]))console.log(JSON.stringify(r));

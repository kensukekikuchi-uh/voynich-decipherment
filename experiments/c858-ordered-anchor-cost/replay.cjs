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
function orders6(ms){
  const fq=new Map();
  for(const x of [...ms,...Array(6-ms.length).fill(0)])fq.set(x,(fq.get(x)||0)+1);
  const out=[];
  function f(pre){
    if(pre.length===6){out.push(pre);return;}
    for(const [x,n] of fq)if(n){fq.set(x,n-1);f([...pre,x]);fq.set(x,n);}
  }
  f([]);
  return out;
}
function classBags(template){
  const opts=template.map(({p})=>{
    const r=[], pool=[0,...new Set(p)];
    for(const a of pool)for(const b of pool){
      let q=[...p],ok=true;
      for(const [u,degree] of [[a,3],[b,2]])if(u)for(let c=0;c<degree;c++){
        const i=q.indexOf(u);if(i<0)ok=false;else q.splice(i,1);
      }
      if(ok&&q.length<=6)r.push({a,b,rest:orders6(q)});
    }
    return r;
  });
  const feasible=[];
  function load(c,cs){
    if(c<4){for(const x of opts[c])load(c+1,[...cs,x]);return;}
    const A=cs.map(s=>s.a),B=cs.map(s=>s.b),ak=A.join(','),bk=B.join(',');
    if(!A.some(Boolean)||!B.some(Boolean)||ak===bk)return;
    function valid(j,partial){
      if(j===4){
        const ss=partial.map(s=>s.join(','));
        return new Set(ss).size===6&&!ss.includes('0,0,0,0')&&!ss.includes(ak)&&!ss.includes(bk);
      }
      for(const row of cs[j].rest){
        // Permuting indistinguishable prefix columns changes nothing; order their next entries canonically.
        if(partial.some((v,i)=>i>0&&v.join(',')===partial[i-1].join(',')&&row[i]<row[i-1]))continue;
        if(valid(j+1,partial.map((v,i)=>[...v,row[i]])))return true;
      }
      return false;
    }
    if(valid(0,Array.from({length:6},()=>[]))){
      const x=[A.filter(Boolean).length,B.filter(Boolean).length,A.filter((a,i)=>a&&B[i]).length];
      feasible.push(x);
    }
  }
  load(0,[]);
  return feasible;
}
function permutations(a){
  if(a.length===0)return [[]];
  return a.flatMap((x,i)=>permutations(a.filter((_,j)=>j!==i)).map(p=>[x,...p]));
}
function maskPositions(pattern,j,len){
  const hit=pattern.slice(j,j+len).split('').filter(x=>x==='A').length;
  return hit>=2&&len-hit>=1;
}
function hamming(a,b){return a.filter((x,i)=>b[i]!==x).length;}
function verify(a,b){
  const original=a.trim().split('\n').map(JSON.parse);
  const z=only(original.filter(x=>x.c379&&x.c380));
  const total=z.c379.one.L[0][1],trigram=z.c379.one.L[2][1],count=z.c379.one.L[0][0];
  const numOrders=z.c380.one.bigram[3];
  if(numOrders!==z.c380.one.trigram[3]||trigram!==total-2*count||count!==4)throw new Error('length scope mismatch');
  const d=only(b.trim().split('\n').map(JSON.parse).filter(x=>x.c386_387&&x.c385));
  const {symbolClasses,mapsPerBag,distinctBagTuples,distinctSupportedMaps}=d.c386_387.trainSummary;
  if(symbolClasses!==8||mapsPerBag!=='12'||d.c385.labelCount!==4||total!==20||numOrders!==420)throw new Error('group scope mismatch');
  if(distinctBagTuples!==3705||distinctSupportedMaps!=='44460'||BigInt(distinctBagTuples)*BigInt(mapsPerBag)!==BigInt(distinctSupportedMaps))throw new Error('bag totals mismatch');
  const bagSizes=[3,2,1,1,1,1,1,1];
  if(bagSizes.reduce((p,n)=>p*factorial(n),1)!==Number(mapsPerBag))throw new Error('multiplicity mismatch');
  const tpl=localTemplates(total,numOrders,2);
  const lengths=[],opt=new Set();
  for(const t of tpl){
    const good=classBags(t);
    lengths.push({lengths:t.map(x=>x.l),multiplicities:t.map(x=>x.p),feasibleMarkedClassPlacementChoices:good.length});
    for(const g of good)opt.add(g.join(','));
  }
  const ss=[...opt].sort().map(s=>s.split(',').map(Number));
  if(tpl.length!==8||ss.length!==11||!ss.some(x=>x[2]===0)||!ss.some(x=>x[2]===1)||ss.some(x=>x[2]>1))throw new Error('joint classes check mismatch');
  for(const t of lengths){
    const localCan=t.multiplicities.some(p=>[...new Set(p)].some(a=>[...new Set(p)].some(b=>p.filter(c=>c===a).length>=(a===b?5:3)&&p.filter(c=>c===b).length>=(a===b?5:2))));
    if(localCan!==t.lengths.every(x=>x===5))throw new Error('unexpected local joint template');
  }
  const binom2=n=>n*(n-1)/2;
  const covers=ss.map(([x,y,z])=>6-binom2(4-x)-binom2(4-y)+binom2(4-x-y+z));
  const arrangements=[...new Set(permutations('AAABB'.split('')).map(p=>p.join('')))];
  const fixed3=[0,1,2].map(i=>arrangements.filter(p=>maskPositions(p,i,3)).length);
  const fixed4=[0,1].map(i=>arrangements.filter(p=>maskPositions(p,i,4)).length);
  const adaptive=arrangements.filter(p=>[0,1,2].some(i=>maskPositions(p,i,3))).length;
  const keys=permutations([0,1,2]).flatMap(A=>permutations([3,4]).map(B=>[...A,...B]));
  let dist=5;
  for(let i=0;i<keys.length;i++)for(let j=0;j<i;j++)dist=Math.min(dist,hamming(keys[i],keys[j]));
  const erasedMasks=Array.from({length:5},(_,i)=>new Set(keys.map(key=>key.filter((_,j)=>j!==i).join(','))).size);
  const a0=keys[0],b0=keys.find(k=>hamming(k,a0)===2),mixed=[...a0],changed=a0.findIndex((v,i)=>v!==b0[i]);mixed[changed]=b0[changed];
  if(hamming(mixed,a0)!==1||hamming(mixed,b0)!==1||arrangements.length!==10||adaptive!==10||fixed4.some(n=>n!==10)||fixed3.some(n=>n>=10)||dist!==2||erasedMasks.some(n=>n!==12))throw new Error('aligned test mismatch');
  return [
    {C858:{canonicalCohortPin:'371b6872f2f3336ee793620df1985e272f724273ba902e42900bad07e1a1098d',characters:total,withinWordOrderSum:numOrders,classSizes:bagSizes,mayCoverBothOnSingleSlot:true,mayNeedTwoSlots:true,maximumJointSlots:1,actualJointSlotCount:null}},
    {C859:{templates:lengths,possibleSupportTriples:ss,possibleCoveringTwoSlotSubsetCounts:[...new Set(covers)].sort((a,b)=>a-b),twoSlotSubsets:6,actualSupportTriples:null}},
    {C860:{ifJointSlotWithIndependentlyAlignedPositions:{patterns:arrangements.length,adaptive3Success:adaptive,fixed3SuccessesByStart:fixed3,fixed4SuccessesByStart:fixed4,fullSlotMinWrongPositionsBetweenMaps:dist,oneErasedPositionRemainingDistinctMaps:erasedMasks,oneUnknownErrorCanConfuse:true},actualAlignedAnswers:null}},
    {C861:{frozenOrderedBagTuples:distinctBagTuples,frozenActiveMaps:Number(distinctSupportedMaps),hypotheticalCompatibleUpperBounds:{bothClasses:distinctBagTuples,onlyTriple:factorial(2)*distinctBagTuples,onlyPair:factorial(3)*distinctBagTuples,neither:Number(distinctSupportedMaps)},actualMatchesAfterIndependentAlignment:null}}
  ];
}

for(const r of verify(inputs[0],inputs[2]))console.log(JSON.stringify(r));

'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),wanted=["1e95a2a054ed877bd3a62512902650fde85fd3ed47e576ef92a5dc4ce5a5e077","dc2d4f53bf0f050c1adce6eb1eee4e55ba8f6521e1e827f80f9c636734cc08e1"];
if(process.argv.length!==4) throw new Error('pass exact two prior expected.jsonl files');
const files=process.argv.slice(2).map((p,i)=>{const b=fs.readFileSync(p);if(crypto.createHash('sha256').update(b).digest('hex')!==wanted[i])throw new Error('wrong prior aggregate '+i);return b.toString('utf8');});
function perm(x){return x.length?x.flatMap((v,i)=>perm(x.filter((_,j)=>j!==i)).map(w=>[v,...w])):[[]];}
function pop(x){let n=0;for(;x;x&=x-1)n++;return n;}
function all(k){return Array.from({length:k},(_,i)=>i);}
function fixed(k){
  const P=perm(all(k)).map(row=>row.reduce((q,j,i)=>q|1<<(k*i+j),0));
  const differences=[...new Set(P.flatMap((a,i)=>P.slice(0,i).map(b=>a^b)))];
  const minQ=[k*k,k*k,k*k], counts=[0,0,0];
  for(let Q=0;Q<1<<(k*k);Q++){
    let dis=Infinity;
    for(const m of differences){dis=Math.min(dis,pop(m&Q));if(dis===0)break;}
    const c=pop(Q);
    for(const [i,d] of [1,2,3].entries()) if(dis>=d) {
      if(c<minQ[i]){minQ[i]=c;counts[i]=0;}
      if(c===minQ[i]) counts[i]++;
    }
  }
  return {classSize:k,questionSets:1<<(k*k),minQ,optimalQuestionSets:counts};
}
function adaptive(sizes,lie){
  let P=[[]];const ks=[];
  for(const [g,k] of sizes.entries()){
    P=P.flatMap(a=>perm(all(k)).map(row=>[...a,row]));
    for(const i of all(k))for(const j of all(k))ks.push([g,i,j]);
  }
  if(P.length>=31)throw new Error('small enumerator only');
  const masks=ks.map(([g,i,j])=>P.reduce((a,p,n)=>p[g][i]===j?a|1<<n:a,0));
  const full=(1<<P.length)-1,memo=new Map;
  function can(z,o,d){
    if(pop(z|o)<=1)return true;
    if(d<=0||(d+1)*pop(z)+pop(o)>2**d)return false;
    const key=z+','+o+','+d;
    if(memo.has(key))return memo.get(key);
    for(const v of masks){
      const yes=[z&v,(o&v)|(z&~v)], no=[z&~v,(o&~v)|(z&v)];
      if(yes[0]===z&&yes[1]===o||no[0]===z&&no[1]===o)continue;
      if(can(...yes,d-1)&&can(...no,d-1)){memo.set(key,true);return true;}
    }
    memo.set(key,false);
    return false;
  }
  const sign=[];
  for(let d=0;d<=16;d++){
    const ans=can(lie?full:0,lie?0:full,d);sign.push(ans);
    if(ans)return {sizes,plantedErrorLimit:lie?1:0,permutations:P.length,sufficientAtDepthFrom0:sign,minimumWorstCase:d};
  }
  throw new Error('small experiment did not finish');
}
function localProfiles(p,q,wanted){
  const out=new Map;
  function rec(i,used,remaining){
    if(i===p.length){
      const full=[...used,...remaining.map(x=>[0,x])].sort((a,b)=>a[0]-b[0]||a[1]-b[1]);
      const f=new Map();
      for(const w of full){const k=w.join(',');f.set(k,(f.get(k)||0)+1);}
      const fat=n=>n<=1?1:n*fat(n-1);
      if([...f.values()].reduce((q,n)=>q*fat(n),1)===wanted)out.set(JSON.stringify(full),full);
      return;
    }
    rec(i+1,[...used,[p[i],0]],remaining);
    for(let j=0;j<remaining.length;j++)if(j===0||remaining[j]!==remaining[j-1])rec(i+1,[...used,[p[i],remaining[j]]],remaining.filter((_,u)=>u!==j));
  }
  rec(0,[],q);return [...out.values()].map(x=>x.map(([a,b])=>a+b));
}
function exposures(ws){
  const seen=new Set;
  for(let m=0;m<1<<ws.length;m++){
    const sum=ws.reduce((a,w,i)=>a+(m>>i&1?w:0),0);
    if(sum>=1&&sum<=3)seen.add([sum,pop(m)].join(','));
  }
  return [...seen].map(s=>s.split(',').map(Number));
}
function unionRanges(wordMargins){
  const tab=[], pooled=new Set(), split=[];
  for(const [A,B] of [[[[1,1,1],[1,1,1,1]],[[2,1,1],[2,1,1,1,1]]],[[[1,1,1],[2,1,1,1,1]],[[2,1,1],[1,1,1,1]]]]){
    const p=localProfiles(...A,144),q=localProfiles(...B,6);
    const rows=new Set;
    for(const a of p)for(const b of q)for(const [eA,uA] of exposures(a))for(const [eB,uB] of exposures(b)){
      if(eA+eB!==wordMargins.totalInactiveOccurrences)continue;
      const kA=a.length-uA,kB=b.length-uB;
      for(const i of all(Math.min(uA,uB)+1))for(const j of all(Math.min(kA,kB)+1)){
        const kp=kA+kB-j,up=uA+uB-i;if(kp>11)continue;
        rows.add([up,kp,kp+up,i,j].join(','));
      }
    }
    const rl=[...rows].map(s=>s.split(',').map(Number));
    for(const x of rows)pooled.add(x);
    split.push(rl);
    const fields=['distinctUnseen','distinctPreviouslyExposed','unionTypeCount','unseenSharedBetweenPhrases','previouslyExposedSharedBetweenPhrases'];
    const R=Object.fromEntries(fields.map((w,i)=>[w,[Math.min(...rl.map(r=>r[i])),Math.max(...rl.map(r=>r[i]))]]));
    tab.push({highPhraseLength:A.flat().reduce((x,y)=>x+y,0),range:R,possibleIntegerTuples:rl.length});
  }
  const P=[...pooled].map(x=>x.split(',').map(Number));
  const domain=(xs,coord)=>[Math.min(...xs.map(y=>y[coord])),Math.max(...xs.map(y=>y[coord]))];
  const at=(i,j)=>P.filter(x=>x[0]===i&&x[3]===j);
  return {byLength:tab,ifHighLength9AndExactlyOneUnseen:{sharedExposed:domain(split[1].filter(x=>x[0]===1),4),union:domain(split[1].filter(x=>x[0]===1),2)},sharedExposedTypeRangeByDistinctUnseen:[1,2,3,4].map(i=>[i,domain(P.filter(x=>x[0]===i),4)]),ifUnion14:{distinctUnseen:domain(P.filter(x=>x[2]===14),0),sharedUnseen:domain(P.filter(x=>x[2]===14),3),sharedExposed:domain(P.filter(x=>x[2]===14),4)},ifUnion7:{sharedExposed:domain(P.filter(x=>x[2]===7),4)},conditionalUnionByDistinctAndSharedUnseen:[[2,0],[2,2],[3,1]].map(([i,j])=>[i,j,domain(at(i,j),2)])};
}
function verify(c858,c862){
  const pa=Object.assign({},...c858.trim().split('\n').map(JSON.parse));
  const pb=Object.assign({},...c862.trim().split('\n').map(JSON.parse));
  const a=pa.C858.classSizes.filter(s=>s>1),b=pb.C862.fitsAfterBasicLengthExclusion[0].sort((u,v)=>v-u);
  if(a.join(',')!=='3,2'||b.join(',')!=='4,3'||pb.C865.totalInactiveOccurrences!==4||!pb.C865.bothPhrasesWithAtLeastOneInactiveOccurrence)throw new Error('wrong model scope');
  const F=[1,2,3,4].map(fixed);
  for(const {classSize:k,minQ:m} of F)if(k>=2&&String(m)!==String([(k-1)**2,k*k-2*k+2,k*k-1]))throw new Error('fixed mismatch');
  const t=[1,2,3,4].map(k=>adaptive([k],false));
  for(const x of t){const j=x.sizes[0];if(x.minimumWorstCase!==j*(j-1)/2)throw new Error('adaptive mismatch');}
  const total=(classes,fn)=>classes.reduce((n,k)=>n+fn(k),0);
  const pairs=[a,b].map(c=>({classes:c,adaptiveTruthful:total(c,k=>k*(k-1)/2),fixedDistinctTruthful:total(c,k=>(k-1)**2),fixedDistinctOneKnownMissing:total(c,k=>k*k-2*k+2),fixedDistinctOneUnknownWrong:total(c,k=>k*k-1)}));
  const err=[[2],[3],[4],a].map(x=>adaptive(x,true));
  if(err.map(x=>x.minimumWorstCase).join(',')!=='3,6,10,8')throw new Error('error-adaptive mismatch');
  return [
    {C866:{perClassVerifiedTruthful:t,classPairDesigns:pairs.map(({classes,adaptiveTruthful,fixedDistinctTruthful})=>({classes,adaptiveTruthful,fixedDistinctTruthful})),noActualAnswerCollected:true}},
    {C867:{fixedDistinctExhaustive:F,classPairDesigns:pairs,knownMissingIsPositionDisclosed:true}},
    {C868:{artificialAdaptiveAtMostOneIncorrectAnswer:err,repetitionsAllowed:true,adaptiveFourPlusThreeNotAssignedAnExactResult:true}},
    {C869:{anonymousWordUnionRanges:unionRanges(pb.C865),conditionedOnExistingC863MarginalProfilesAndElevenPriorTypes:true,actualInactiveTypeCountOrIdentities:null}}
  ];
}

for(const x of verify(...files))console.log(JSON.stringify(x));

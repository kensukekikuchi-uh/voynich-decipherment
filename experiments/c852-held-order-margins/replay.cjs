'use strict';
const fs=require('node:fs'),crypto=require('node:crypto');
if(process.argv.length!==3) throw new Error('pass C243–246 pinned expected.jsonl');
const prior=fs.readFileSync(process.argv[2]);
if(crypto.createHash('sha256').update(prior).digest('hex')!=='4f01f3aad3ff6580511668b9bd855e234fbbd7b835587b00533cfd61cdacb0b0') throw new Error('prior hash mismatch');
function ints(n){return Array.from({length:n+1},(_,i)=>i);}
function range(low,high){return Array.from({length:high-low+1},(_,i)=>i+low);}
function ratio(n,d){return {numerator:n,denominator:d};}
function minOrthogonal(C,b) {
  return Math.max(0,C.a-C.h-b);
}
function verify(old) {
  const p=old.trim().split('\n').map(JSON.parse).map(row=>[row[0],row[2]]);
  if(p.length!==3||p.some(([,rows])=>rows.length!==2||rows.some(x=>x[0]!==true||x[2]!==0))) throw new Error('wrong herbal projection');
  let checked=0;
  for(const [n,h] of [[2,0],[22,1]]) for(const a of ints(n)) for(const b of ints(n)) {
    const possible=[];
    for(const inside of range(Math.max(0,a-(n-h)),Math.min(h,a))) for(const missed of ints(Math.min(a-inside,b))) possible.push(a-inside-missed);
    if(Math.min(...possible)!==minOrthogonal({a,h},b)) throw new Error('herbal margin mismatch');
    checked++;
  }
  const A={n:37,p:[18,20]}, B={n:47,p:[12,17]};
  const minNum=A.p[0]*B.n-B.p[1]*A.n, maxNum=A.p[1]*B.n-B.p[0]*A.n, den=A.n*B.n;
  const paired=[];
  for(const k of ints(Math.min(A.n,B.n))){
    const ss=(o)=>new Set(range(...o.p).flatMap(c=>range(Math.max(0,c-(o.n-k)),Math.min(k,c))));
    const ds=new Set([...ss(A)].flatMap(x=>[...ss(B)].map(y=>x-y)));
    const lo=Math.max(0,k-19)-Math.min(k,17), hi=Math.min(k,20)-Math.max(0,k-35);
    if(Math.min(...ds)!==lo||Math.max(...ds)!==hi||ds.size!==hi-lo+1) throw new Error('wrong paired margin');
    paired.push([k,lo,hi]);
  }
  const oneDir=(o)=>{
    const [l,h]=o.p, sharedLow=Math.max(0,l+h-o.n), sharedHigh=l;
    const series=range(sharedLow,sharedHigh).map(x=>l+h-2*x);
    // A third allowed smaller correct set can avoid every common hit for at least one pair of endpoint sets.
    return {sameQueryIDsRequired:true,commonSuccesses:[sharedLow,sharedHigh],differentSuccessStates:[Math.min(...series),Math.max(...series)],possibleDifferentSuccessStates:series.reverse(),threeTableCommonCanBeZero:o.n-sharedLow>=l};
  };
  return [
    {C852:{directC246TwoQueryObservationsByEdition:p.map(([edition,rows])=>[edition,rows.length,rows.filter(x=>x[2]>0).length]),separateReportedExample:[22,1],thresholdVerifiedConfigurations:checked,sameReferentAndMissedPositiveCounts:null}},
    {C853:{metadataPin:'efeb66a2bd4d5fb6430227bf5bf2145866645766',knownEditorialControl:[A,B],rateDifferenceMathematicalEndpoints:[ratio(minNum,den),ratio(maxNum,den)],manuscriptBranches:36,manuscriptHeldPairMembership:0,manuscriptSemanticTruthUnknown:true,fullScopeCNotHoldout:true}},
    {C856:{conceptualOverlapAssumptions:true,pairedDifferenceByK:paired,actualOverlap:null}},
    {C857:{fixedCommonIDsNotEstablishedByOurSummary:true,ifCommonIDs:[oneDir(A),oneDir(B)],actualOverlapOfCorrectStates:null}}
  ];
}

for(const v of verify(prior.toString('utf8'))) console.log(JSON.stringify(v));

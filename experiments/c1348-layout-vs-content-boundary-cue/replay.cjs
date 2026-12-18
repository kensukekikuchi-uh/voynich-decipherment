'use strict';
function score(n10,m10,n01,m01){
  if([n10,m10,n01,m01].some(x=>!Number.isSafeInteger(x)||x<0)||m10>n10||m01>n01)throw Error('invalid cell');
  return 2*(m10-m01)+n01-n10;
}
function balls(a,b,s,e){
  let overlap=0;
  for(let mask=0;mask<2**a.length;mask++){
    if(mask.toString(2).replace(/0/g,'').length>s)continue;
    for(let obs=0;obs<2**a.length;obs++){
      if(obs&mask)continue; let da=0,db=0;
      for(let i=0;i<a.length;i++)if(!(mask>>i&1)){
        const x=obs>>i&1; da+=x!==a[i]; db+=x!==b[i];
      }
      overlap+=(da<=e&&db<=e);
    }
  }
  return overlap;
}
function groupDistance(rows){
  return new Set(rows.filter(x=>x[1]!==x[2]).map(x=>x[0])).size;
}
const threshold=[]; for(let d=1;d<=5;d++){
  const a=Array(d).fill(0), b=Array(d).fill(1);
  for(let s=0;s<=d;s++)for(let e=0;e<=2;e++){
    const distinguishable=balls(a,b,s,e)===0;
    if(distinguishable!==(d>s+2*e))throw Error('bound');
    threshold.push([d,s,e,distinguishable]);
  }
}
// Each row is [physical layout L, known content C, cue Y]. The same
// independently registered content has C=0 in both copies of each pair.
const copies=[[[1,0,1],[0,0,0]],[[0,0,0],[1,0,1]]];
const output=[
  {id:'C1348',model:'two fixed deterministic cues on registered gaps',scoreWeights:[0,-1,1,0],scores:'signed exact-match advantage'},
  {id:'C1349',rows:[4,2],cuePresent:[2,1],bothCellCueRates:[0.5,0.5],signedAdvantage:score(4,2,2,1)},
  {id:'C1350',threshold:'d > s + 2e',exhaustiveCases:threshold.length,distinguishable:threshold.filter(x=>x[3]).length},
  {id:'C1351',cueBitFlipMaxImpact:2,oneRoleBitFlipMaxImpact:1,requiresFrozenScopeAndAttachment:true},
  {id:'C1352',discordantRows:4,oneSharedGroup:groupDistance(Array.from({length:4},()=>[0,0,1])),fourGroups:groupDistance(Array.from({length:4},(_,i)=>[i,0,1]))},
  {id:'C1353',layoutStaysConfoundedWithCopyForOnlyOneOrientation:true,bothOrientationsWitnessCueTotals:[0,1].map(i=>copies.reduce((n,pair)=>n+pair[i][2],0)),discordantPerPair:copies.map(pair=>pair.filter(([L,C])=>L!==C).length)},
  {id:'C1354',knownRoleSourceRequired:true,unregisteredGapIsNotACueErasure:true,positiveMarkerAssociationIsAnAssumption:true,mechanismNotIdentifiedByAssociation:true},
  {id:'C1355',C433:'editorial cohort and cue, not external two-role truth',C88:'same-token edited expansion, not two-role truth',C89:'not assessed',eligibleHistoricalTrials:0,verifiedManuscriptReadings:0}
];
for(const line of output) console.log(JSON.stringify(line));

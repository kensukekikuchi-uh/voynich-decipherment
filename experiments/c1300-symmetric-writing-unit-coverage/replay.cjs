'use strict';
const base={"H":{"records":46,"bad":0,"all":{"occ":[17,28,0,98],"types":[10,9,0,55]},"g4":{"occ":[6,25,0,78],"types":[4,7,0,47]}},"C":{"records":46,"bad":0,"all":{"occ":[15,20,0,91],"types":[8,9,0,55]},"g4":{"occ":[6,19,0,75],"types":[4,8,0,46]}}};
const U=['a','e','s','n','ee','in','iin','sh'];
const rev=s=>[...s].reverse().join('');
const V=[...new Set([...U,...U.map(rev)])];
function accepted(s,L){
 const d=[true,...Array(s.length).fill(false)];
 for(let p=0;p<s.length;p++)if(d[p])for(const u of L)if(s.startsWith(u,p))d[p+u.length]=true;
 return d.at(-1);
}
function canMatch(options){
 const chosen=new Set();
 function dfs(j){
  if(j===options.length)return true;
  for(const k of options[j])if(!chosen.has(k)){chosen.add(k);if(dfs(j+1))return true;chosen.delete(k);}
  return false;
 }
 return dfs(0);
}
function availability(s){
 if(/[^aesnhi]/.test(s))return false;
 const h=[],I=[];
 for(let j=0;j<s.length;j++){
  if(s[j]==='h')h.push([j-1,j+1].filter(k=>s[k]==='s'));
  if(s[j]==='i'&&s[j-1]!=='i'){
   let t=j;while(s[t]==='i')t++;
   const len=t-j;if(len>4)return false;
   const adj=[j-1,t].filter(k=>s[k]==='n');
   I.push(adj);if(len>=3)I.push(adj);
  }
 }
 return canMatch(h)&&canMatch(I);
}
let total=0;
function synthetic(s){
 const p=accepted(s,U)||accepted(rev(s),U), q=accepted(s,V);
 if((p&&!q)||(q!==accepted(rev(s),V))||(s.length<4&&p!==q)||(q!==availability(s)))throw Error('artificial equivalences');
 total++;if(s.length===6)return;for(const ch of 'aesnhix')synthetic(s+ch);
}
synthetic('');
function split(w,k){
 const a=base[w].all[k],g=base[w].g4[k];
 const sum=A=>A.reduce((s,n)=>s+n,0);
 const pos=A=>sum(A.slice(0,3));
 const shortN=sum(a)-sum(g),shortP=pos(a)-pos(g),shortMiss=shortN-shortP;
 return {shortN,exactShortSymmetricAccepted:shortP,exactShortSymmetricMisses:shortMiss,allN:sum(a),allSymmetricAcceptedBounds:[pos(a),sum(a)-shortMiss]};
}
const H=[split('H','occ'),split('H','types')],C=[split('C','occ'),split('C','types')];
if(H[0].exactShortSymmetricAccepted!==14||C[0].exactShortSymmetricAccepted!==10||H[1].exactShortSymmetricAccepted!==8||C[1].exactShortSymmetricAccepted!==5)throw Error('old margin parsing');
if(accepted('shni',U)||accepted(rev('shni'),U)||!accepted('shni',V)||accepted('hsh',V)||!accepted('niiin',V))throw Error('synthetic witnesses');
const out={
 C1300:{augmentUByAllReversedUnits:true,newCoverageClosedUnderReversal:true,originalTwoDirectionUnionContained:true},
 C1301:{syntheticStrictExpansionExists:true,syntheticSharingConflictExists:true,syntheticIThreeRunNowPossible:true},
 C1302:{minimumLengthOfNewAcceptanceOutsideOriginalUnion:4,literalTranscriptionCharactersNotPhysicalGlyphs:true},
 C1303:{historicalHOccurrences:H[0],historicalCOccurrences:C[0]},
 C1304:{historicalHDistinctForms:H[1],historicalCDistinctForms:C[1],actualAddedLongCoverageUnobserved:true},
 C1305:{hPartnerMatching:'each h to an adjacent s, with capacity one',iRunMatching:'length 1/2 demand one adjacent n, length 3/4 demand two, longer fails'},
 C1306:{artificialStringsVerified:total,reversedUnitsOnlySubsetsCannotExceedSymmetricUpperBounds:true},
 C1307:{originalDataRead:false,oldReplayExecuted:false,manuscriptReadings:0}
};
process.stdout.write(JSON.stringify(out)+'\n');

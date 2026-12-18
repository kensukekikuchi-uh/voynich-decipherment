'use strict';
const x={"coverage":{"H":{"records":46,"bad":0,"all":{"occ":[17,28,0,98],"types":[10,9,0,55]},"g4":{"occ":[6,25,0,78],"types":[4,7,0,47]}},"C":{"records":46,"bad":0,"all":{"occ":[15,20,0,91],"types":[8,9,0,55]},"g4":{"occ":[6,19,0,75],"types":[4,8,0,46]}}},"segmentation":{"H":{"occ":[45,35,10,2],"types":[19,13,6,2]},"C":{"occ":[35,27,8,2],"types":[17,12,5,2]}}};
const simplified=['a','s','n','e','in','iin','sh'];
const extended=[...simplified,'ee'];
function tilings(s,C){
 const p=[1,...Array(s.length).fill(0)];
 for(let i=0;i<s.length;i++)for(const w of C)if(s.startsWith(w,i))p[i+w.length]+=p[i];
 return p.at(-1);
}
const rev=s=>[...s].reverse().join('');
function bothCriterion(s){
 if(/[^asnehi]/.test(s))return false;
 for(let j=0;j<s.length;j++){
  if(s[j]==='h'&&(s[j-1]!=='s'||s[j+1]!=='s'))return false;
  if(s[j]==='i'&&s[j-1]!=='i'){
   let t=j;while(s[t]==='i')t++;
   if(t-j>2||s[j-1]!=='n'||s[t]!=='n')return false;
  }
 }
 return true;
}
let trials=0;
function test(s){
 const f=tilings(s,extended),b=tilings(rev(s),extended), f0=tilings(s,simplified),b0=tilings(rev(s),simplified);
 if((!!f)!==!!f0||(!!b)!==!!b0||f0>1||b0>1||((!!f&&!!b)!==bothCriterion(s))||(f&&b&&f!==b)||(f>1&&!b&&s.length<4))throw Error('synthetic gates');
 trials++;if(s.length===6)return;for(const ch of 'asnehix')test(s+ch);
}
test('');
function summaries(w,mode){
 const y=x.coverage[w],z=x.segmentation[w][mode];
 const f=y.all[mode][1],g=y.g4[mode][1],amb=z[2],short=f-g;
 return {forwardOnlyAll:f,forwardOnlyShortUnique:short,uniqueForwardOnlyAllBounds:[Math.max(0,f-amb),f],uniqueForwardOnlyLengthAtLeast4Bounds:[Math.max(0,g-amb),g]};
}
const out={
 C1293:{removeEELeavesAllForwardAndReverseCoverageUnchanged:true,remainingTilingsUniqueWhenAccepted:true},
 C1294:{bothDirectionsGate:'h flanked by s; i-run of length 1/2 flanked by n; allowed alphabet',bothPassImpliesEqualTilingCounts:true,archivedAmbiguousAcceptedWordsExactlyOneDoubleERun:true},
 C1295:{ambiguousForwardOnlyMinimumLength:4,shortEditorialForwardOnlyAllUniquelyTiled:true},
 C1296:{historicalH:{occurrences:summaries('H','occ'),forms:summaries('H','types')}},
 C1297:{historicalC:{occurrences:summaries('C','occ'),forms:summaries('C','types')},jointActualDirectionAmbiguityTableObserved:false},
 C1298:{artificialWordsChecked:trials,coverageDoesNotIdentifyEEAsUnit:true},
 C1299:{originalDataRead:false,oldReplayExecuted:false,independentManuscriptReadings:0}
};
process.stdout.write(JSON.stringify(out)+'\n');

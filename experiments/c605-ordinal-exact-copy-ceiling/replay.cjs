'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const pins=["ca16f3ef3e06ddc174564302baa6e6f9d90bed28dfdeacb2966266a44d45bc4c","a9de1027d06f5b610195c110f3d0338e869466e5a8b47a10af331089efbd2f7d","5a30591ce007cb4af33dd574fd083408a74d3a7e11747f74973cb016fc76bf09","a90d72c5ac899ca0a251ec8c10e416bada766598b679c17e540b48841ce77dc9"];
if(process.argv.length!==6)throw Error('pass C239–242 and C507–510 archived outputs and methods');
const bytes=process.argv.slice(2).map((p,i)=>{const b=fs.readFileSync(p);if(sha(b)!==pins[i])throw Error('wrong prior witness');return b.toString('utf8')});
const old=bytes[0].trim().split('\n').map(x=>JSON.parse(x)), q=JSON.parse(bytes[2]).C510;
if(!bytes[1].includes('u.words[i]===u.words[j]'))throw Error('prior comparator admissibility changed');
const max=a=>Math.max(...a), sum=a=>a.reduce((x,y)=>x+y,0);
const C605=[], C606=[], C607=[];
for(const [i,[ed,p]] of old.entries())for(let j=0;j<2;j++){
 const rows=p.ordinal.map(g=>g[j+1]), meta=[1,2,3].map(g=>q.cellsByGap[g][2*i+j]);
 if(rows.some(([N,L,R],k)=>meta[k].ed!==ed||meta[k].opportunities!==N||meta[k].left!==L||meta[k].right!==R||L+R>N))throw Error('archive aggregate mismatch');
 const lowerQuireParity=meta[1].lowerQuireParity, [ng,L,R,nRows,nFaces]=rows[1], good=L+R;
 const N=max(rows.map(r=>r[0])), hits=sum(rows.map(r=>r[1]+r[2]));
 const pmax=max(rows.map(r=>r[3])), fmax=max(rows.map(r=>r[4]));
 C605.push({edition:ed,lowerQuireParity,gap:2,rightMinusLeft:R-L,
  exactCopyOracleMatchesOutOfEligible:[good,ng],slotsMatchingNeither:ng-good});
 C606.push({edition:ed,lowerQuireParity,admittedGaps:[1,2,3],
  differentEligibleLowerSlotsAtLeast:N,matchingEligibleLowerSlotsAtMost:hits,
  exactOracleCoverageUpperBound:[Math.min(hits,N),N],differentLowerSlotsWithNoAdmittedExactCopyAtLeast:Math.max(0,N-hits)});
 C607.push({edition:ed,lowerQuireParity,
  gap2:{eligibleLowerRows:nRows,eligibleFaceOrPanelIds:nFaces,lowerRowsWithNoAdmittedHitAtLeast:Math.max(0,nRows-good),faceOrPanelIdsWithNoAdmittedHitAtLeast:Math.max(0,nFaces-good)},
  anyAdmittedGap:{lowerRowsWithNoAdmittedHitAtLeast:Math.max(0,pmax-hits),faceOrPanelIdsWithNoAdmittedHitAtLeast:Math.max(0,fmax-hits)}});
}
console.log(JSON.stringify({C605,C606,C607,scope:'edition-specific eligible editorial lower slots; not all words and not physical distances',originalDataRead:false,independentlyVerifiedManuscriptReadings:0}));

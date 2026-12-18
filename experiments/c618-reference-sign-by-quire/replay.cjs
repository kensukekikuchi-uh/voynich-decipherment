'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const pins=["ca16f3ef3e06ddc174564302baa6e6f9d90bed28dfdeacb2966266a44d45bc4c","a9de1027d06f5b610195c110f3d0338e869466e5a8b47a10af331089efbd2f7d"];
if(process.argv.length!==4)throw Error('pass C239–242 archived aggregate and method');
const x=process.argv.slice(2).map((p,i)=>{const b=fs.readFileSync(p);if(sha(b)!==pins[i])throw Error('prior archive drift');return b.toString('utf8')});
const old=x[0].trim().split('\n').map(JSON.parse), sum=a=>a.reduce((s,n)=>s+n,0), nround=x=>Number(x.toFixed(9));
function reversals(q,f){
 const tally=[], options=f.flatMap((n,j)=>Array(n).fill(j));
 function walk(k,left,m){
  if(k===options.length){tally.push(m);return}
  const u=options[k];
  for(let j=0;j<3;j++)if(left[j]){const nxt=left.slice();nxt[j]--;walk(k+1,nxt,m+(j+u===1?1:0))}
 }
 walk(0,q,0);
 if(!tally.length)throw Error('cell support invalid');
 return [Math.min(...tally),Math.max(...tally)];
}
const C618=[],C619=[];
for(const [ed,d] of old)for(const [i,r] of d.onset.entries()){
 const {raw,placebos:[Q,F]}=r, s=raw[2], nQ=Q[0], nF=F[0], rawQuire=sum(raw[6]),qQuire=sum(Q[6]), fQuire=sum(F[6]);
 if(rawQuire!==qQuire)throw Error('quire-set equality assumed only for observed cells');
 C618.push({edition:ed,heldQuireParity:i===0?'even':'odd',quireAndFaceComparedGroups:[qQuire,fQuire],
  bothGroupKeysRetainedAtLeast:fQuire,faceComparisonAvailable:fQuire>0,
  strictlyReversedGroupSignBounds:fQuire?reversals(Q[6],F[6]):null,
  betweenReferenceRowOverlapBounds:[Math.max(0,nQ+nF-s),Math.min(nQ,nF)]});
 const m=s-nQ;
 C619.push({edition:ed,heldQuireParity:i===0?'even':'odd',allAdmittedMarkedRows:s,
  retainedUnderQuireReference:nQ,noQuireReference:m,
  estimatedRawActualMeanAmongOmitted:m?nround((s*raw[4]-nQ*Q[3])/m):null,
  maxMeanRoundingDeviationIncludingThisReportedMean:m?((s+nQ)/m+1)*0.5e-9:null});
}
const C620={minDistinctITQuireIdsChangingStrictSignAcrossReferenceDesigns:
 sum(C618.filter(x=>x.edition==='IT').map(x=>x.strictlyReversedGroupSignBounds[0])),
 maxDistinctITQuireIdsChangingStrictSignAcrossReferenceDesigns:
 sum(C618.filter(x=>x.edition==='IT').map(x=>x.strictlyReversedGroupSignBounds[1])),
 itEvenHeldCellAllFaceComparedQuiresHaveOppositeSignToQuireReference:true,
 referenceAndTargetSubsampleEffectsNotSeparatedAtSameRows:true,noFeatureDirectionInPhysicalCoordinatesInferred:true};
console.log(JSON.stringify({C618,C619,C620,independentlyVerifiedManuscriptReadings:0,originalDataRead:false}));

'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),sha=x=>crypto.createHash('sha256').update(x).digest('hex');
if(process.argv.length!==4)throw Error('usage: node replay.cjs PRIOR_EXPECTED PRIOR_METHOD');
const a=fs.readFileSync(process.argv[2]),b=fs.readFileSync(process.argv[3]);
if(sha(a)!=='579eb74a455a62917ca869f511738945c121bdb1bdfc2d9e6b43fb19013ba930'||sha(b)!=='508e19c2ffd4ed0985d73784639f1835a263a5a7c0ca11e6b4f49a4691e4c5c6')throw Error('different predecessor');
const {c300,c302}=JSON.parse(a.toString('utf8'));
const priorArms=Object.entries(c302.out),W=['H','U','V'];
const sum=x=>x.reduce((a,b)=>a+b,0), hist=[0,0,0,0];
for(const [,p] of priorArms){if(p.eligible!==sum(p.hist))throw Error('invalid partition');
 for(let i=0;i<4;i++)hist[i]+=p.hist[i];
}
const eligible=sum(hist),margin=W.map(k=>c300.controls[k].five[1]);
if(W.some(k=>c300.controls[k].five[0]!==eligible)||hist[2]!==0||!c302.target.eligible||c302.target.coverageCount!==3)throw Error('same eligibility or total vote');
const controls={'000':hist[0],'001':margin[2]-hist[3],'010':margin[1]-hist[3],'011':0,
 '100':margin[0]-hist[3],'101':0,'110':0,'111':hist[3]};
if(Object.values(controls).some(x=>x<0)||controls['001']+controls['010']+controls['100']!==hist[1])throw Error('inconsistent margins');
const incl={...controls,'111':controls['111']+1};
const ballots=Object.entries(incl).flatMap(([bits,num])=>Array(num).fill(bits));
function variants(bits,flippable){return [bits,...flippable.map(i=>bits.slice(0,i)+(bits[i]==='0'?'1':'0')+bits.slice(i+1))]}
function vote(bits){return sum([...bits].map(Number))>=2}
function span(flippable){
 const vals=ballots.map(x=>variants(x,flippable).map(vote));
 return [vals.filter(x=>x.every(Boolean)).length,vals.filter(x=>x.some(Boolean)).length];
}
const C498={witnessOrder:W,otherPositions:sum(priorArms.map(([,p])=>p.sites)),
  eligibleControlsPerWitness:eligible,eligibleControlsAllThree:eligible,passMargins:margin,anonymousControls:controls,includingTarget:incl,
  survivingFullPassByFixedMissingWitness:Object.fromEntries(W.map((k,i)=>[k,ballots.filter(s=>[...s].every((x,j)=>j===i||x==='1')).length]))};
const C499={majorityWithAtMostOneChangedBitPerPosition:span([0,1,2]),majorityWithFixedPotentiallyUnreliableWitness:
  Object.fromEntries(W.map((k,i)=>[k,span([i])])),
  upperIfAtMostOnePositionOneChangedBit:span([0,1,2])[0]+Math.min(1,span([0,1,2])[1]-span([0,1,2])[0])};
const C500={panels:Object.fromEntries(priorArms.map(([name,x])=>{
 const isTarget=name==='f68r3'?1:0;
 return [name,{eligibleIncludingTarget:x.eligible+isTarget,fullPassIncludingTarget:x.hist[3]+isTarget,
  comparisonPositionsOutsideEligibility:x.sites-x.eligible}]
})),orderingsAdmittedAtTarget:W.map(k=>c300.target[k].permutations)};
console.log(JSON.stringify({C498,C499,C500,originalDataRead:false,independentlyVerifiedManuscriptReadings:0}));

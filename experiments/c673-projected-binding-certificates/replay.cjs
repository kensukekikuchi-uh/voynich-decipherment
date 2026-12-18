'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const pins=["fbe0e585cea25fb1c685efdc204f1aa104df5c3db34257cab1bf7c1d42c5776b","c456e2eb7b7654c016dd6fca55c212c120c4bf54e580cabc80e3208e384e5232"];
if(process.argv.length!==4)throw Error('pass C659–665 archive output/method');
const old=JSON.parse(process.argv.slice(2).map((p,i)=>{const b=fs.readFileSync(p);if(sha(b)!==pins[i])throw Error('upstream drift');return b.toString('utf8')})[0]);
if(old.C660.forFixedExactlyTwoAlternativeUpperWordsPerRow!=='2-SAT')throw Error('wrong predecessor');
function local(s,t){
 if(s.length!==t.length)return null;
 const u=new Map(),v=new Map();
 for(let i=0;i<s.length;i++){
  const a=s[i],b=t[i];
  if((u.has(a)&&u.get(a)!==b)||(v.has(b)&&v.get(b)!==a))return null;
  u.set(a,b);v.set(b,a);
 }return [...u];
}
function projected(rows){
 const bind=new Map(), atoms=[], arcs=[], clean=[];
 function atom(x,y){
  const k=x+':'+y;
  if(!bind.has(k)){const i=arcs.length;arcs.push([],[]);bind.set(k,i);atoms.push([x,y,i]);}
  return bind.get(k);
 }
 const size=(xs)=>xs?.length??0;
 function clause(a,b,origin){
  arcs[a^1].push([b,origin]);arcs[b^1].push([a,origin]);
 }
 for(const [i,[a,b,t]] of rows.entries()){
  const L=local(a,t),R=local(b,t);
  if(L===null&&R===null)return {status:'incompatible',localEmpty:true,proof:new Set([i]),M:null};
  const A=L?.map(([x,y])=>atom(x,y)),B=R?.map(([x,y])=>atom(x,y));
  if(A&&B){for(const a of A)for(const b of B)clause(a,b,i);}
  else for(const c of A??B)clause(c,c,i);
  clean.push([size(A),size(B)]);
 }
 for(const [i,[a,b,x]] of atoms.entries())for(const [c,d,y] of atoms.slice(i+1))
  if((a===c&&b!==d)||(a!==c&&b===d))clause(x^1,y^1,null);
 function path(a,b){
  const Q=[a], prev=new Map([[a,null]]);
  for(let i=0;i<Q.length;i++){
   const u=Q[i];if(u===b)break;
   for(const [v,r] of arcs[u])if(!prev.has(v)){prev.set(v,[u,r]);Q.push(v)}
  }
  if(!prev.has(b))return null;
  let u=b,count=0,rs=new Set();
  while(u!==a){
   const [v,r]=prev.get(u);count++;if(r!==null)rs.add(r);
   if((u&1)===(v&1)||((r!==null)!==((v&1)===1)))throw Error('expected alternating sign provenance');
   u=v;
  }
  return {count,rs};
 }
 for(let a=0;a<arcs.length;a+=2){
  const p=path(a,a^1);if(!p)continue;
  const q=path(a^1,a);if(!q)continue;
  const proof=new Set([...p.rs,...q.rs]),M=atoms.length;
  if(proof.size>2*M-1||p.rs.size>M-1||q.rs.size>M)throw Error('bound on projected proof not satisfied');
  return {status:'incompatible',localEmpty:false,proof,M};
 }
 return {status:'compatible',localEmpty:false,proof:null,M:atoms.length};
}
const s=['a','b','c'],t=['w','x','y','z'], maps=[];
for(const a of t)for(const b of t)for(const c of t)if(a!==b&&a!==c&&b!==c)maps.push({a,b,c});
const apply=(s,k)=>[...s].map(a=>k[a]).join('');
const brute=(R)=>maps.some(m=>R.every(([a,b,c])=>apply(a,m)===c||apply(b,m)===c));
let seed=99713;
function rnd(k){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return (seed>>>9)%k}
function word(letter,n){return Array.from({length:n},()=>letter[rnd(letter.length)]).join('')}
let pass=0, fail=0, localEmpty=0, nonlocal=0,max=0, r=0;
for(let i=0;i<1536;i++){
 const sample=[], k=maps[rnd(maps.length)], n=i%31===0?0:1+rnd(8);
 for(let j=0;j<n;j++){
   const L=1+rnd(3),a=word(s,L),b=word(s,i%4?L:1+rnd(3)),
    target=i%3?apply(rnd(2)?a:b,k):word(t,L);
   sample.push([a,b,target]);
 }
 if(i%12===5&&n>=2){
  const j=rnd(n),k=(j+1+rnd(n-1))%n;
  [sample[j][2],sample[k][2]]=[sample[k][2],sample[j][2]];
 }
 const z=projected(sample), yes=brute(sample);
 if((z.status==='compatible')!==yes)throw Error('projected formula disagrees with brute injections');
 if(yes)pass++;else{
  fail++;
  if(brute([...z.proof].map(i=>sample[i])))throw Error('reported subset was not a full contradiction');
  if(z.localEmpty)localEmpty++;else{nonlocal++;max=Math.max(max,z.proof.size);r=Math.max(r,z.M);}
 }
}
if(!nonlocal||!localEmpty||!pass)throw Error('method test lacks coverage');
const C673={twoValidArmsProjectedViaAllCrossPairPositiveClauses:true,oneValidArmYieldsPositiveUnits:true,
 noValidArmIsLocalContradiction:true,globalInjectionConflictsRemainNegative:true};
const C674={atMostTwoBindingArmsRequired:true,observedAtomsInProposedComparison:'M',
 certificateRowsAtMostForNonlocalContradiction:'2M-1',
 maxRowEdgesPerPath:['M-1 positive to negative','M negative to positive']};
const C675={possibleProjectedRowClauseCountWithTwoArms:'product of distinct bindings per arm',
 selectorVersionUse:'linear in sum of distinct bindings per arm',
 projectedUsefulForCertificatesButNotAlwaysSmaller:true};
const C676={syntheticTables:pass+fail,compatible:pass,incompatible:fail,
 localEmptyBranchOnly:localEmpty,nonlocalProofsCheckedOnSubsetByBrute:nonlocal,
 largestNonlocalProofSizeInTheseFixtures:max,largestBindingCountAcrossNonlocalFixtures:r,
 actualManuscriptCertificateOrMapObserved:false};
const C677={ifBothAlphabetSizesAreAtMost26:{maxBindingAtoms:26*26,
 provenNonlocalContradictionCertificateRowCeiling:2*26*26-1},
 worstCaseCeilingsUsingEarlierOpportunityCounts:old.C659.map(row=>({
  editionOfCountTemplate:row.editionOfCountTemplate,lowerQuireParity:row.lowerQuireParity,
  maximumRowsNeededInSomeCertificateIfModelIncompatible:Math.min(row.observedCountTemplate[0],2*26*26-1)
 })),proofBoundNotClaimedSharp:true,historicalContradictionNotMeasured:true};
console.log(JSON.stringify({C673,C674,C675,C676,C677,originalDataRead:false,independentlyVerifiedManuscriptReadings:0}));

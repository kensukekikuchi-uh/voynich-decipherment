'use strict';
const N=359,R=276,I=330,old={V:{m:[330,329,330],r:[126,113,129]},U:{m:[330,330,330],r:[168,128,139]}};
const sum=a=>a.reduce((a,b)=>a+b,0);
function usedSets(m,overlap){
 let offset=0;
 return m.map(n=>{
  const first=overlap?0:offset;
  offset+=N-n;
  return Array.from({length:N},(_,i)=>i).filter(x=>x<first||x>=first+N-n);
 });
}
function multiplicityWitness(a,need){
 const [r,p,q]=a; const T=sum(a);
 for(let w=0;w<=Math.min(...a);w++)for(let d12=0;d12<=Math.min(r,p)-w;d12++)for(let d13=0;d13<=Math.min(r-w-d12,q-w);d13++){
   const d23=need-w-d12-d13;
   if(d23<0||d23>Math.min(p-w-d12,q-w-d13))continue;
   if(T-2*w-d12-d13-d23<=N)return true;
 }
 return false;
}
function noPairWitness(m,r){
 const sets=usedSets(m,false),forbidden=new Set(),anchored=[];
 sets.forEach((list,i)=>{
   const blocked=new Set(); let assigned=0;
   for(const ref of list.slice(0,r[i])){
    let j=0;while(blocked.has(j)||forbidden.has(ref*R+j))j++;
    if(j>=R)throw Error('too few anonymous slots');
    blocked.add(j); forbidden.add(ref*R+j); assigned++;
   }
   anchored.push(assigned);
 }); return {anchoredAssigned:anchored,duplicateRefAndStart:[0,0,0]};
}
const all={};for(const [tag,{m,r}] of Object.entries(old)){
 const lower=Math.max(0,sum(m)-2*N),upper=Math.min(...m),pairs=[];
 for(const [i,j] of [[0,1],[0,2],[1,2]])pairs.push([Math.max(0,m[i]+m[j]-N),Math.min(m[i],m[j])]);
 const aranges=r.map((a,i)=>[Math.max(0,a-(I-m[i])),a]);
 const bands=aranges[1].map(n=>{
  const a=[r[0],n,r[2]],s=sum(a),d=Math.max(0,Math.ceil((s-N)/2)),u=Math.min(Math.floor(s/2),s-Math.max(...a));
  if(!multiplicityWitness(a,d)||!multiplicityWitness(a,u))throw Error('invalid multiplicity witness');
  return {assignedAtAnchor:a,atLeastTwoAnchoredEditions:[d,u]};
 });
 const models=[false,true].map(k=>{const s=usedSets(m,k);return s[0].filter(x=>s[1].includes(x)&&s[2].includes(x)).length;});
 if(models[0]!==lower||models[1]!==upper)throw Error('invalid index inclusion extrema');
 all[tag]={allIndexUse:[lower,upper],pairs,aranges,sameAnchorSameIndexAtMost:Math.min(...r),sharedIndexNotTriplyAnchoredBound:lower-Math.min(...r),bands,witness:bands.filter((y,i,b)=>i===0||JSON.stringify(y)!==JSON.stringify(b[0])).map(a=>noPairWitness(m,a.assignedAtAnchor))};
}
const out={
 C1368:Object.fromEntries(Object.entries(all).map(([k,x])=>[k,{three:x.allIndexUse,pairs:x.pairs}])),
 C1369:Object.fromEntries(Object.entries(all).map(([k,x])=>[k,{assignedAtAnchors:x.aranges,sameAnchorSameIndexAtMost:x.sameAnchorSameIndexAtMost}])),
 C1370:{V:all.V.sharedIndexNotTriplyAnchoredBound,conditionalVIfITUnmatchedRetainedAnchor:all.V.allIndexUse[0]-all.V.aranges[1][0],U:all.U.sharedIndexNotTriplyAnchoredBound},
 C1371:Object.fromEntries(Object.entries(all).map(([k,x])=>[k,x.bands.filter((y,i,b)=>i===0||JSON.stringify(y)!==JSON.stringify(b[0]))])),
 C1372:Object.fromEntries(Object.entries(all).map(([k,x])=>[k,x.witness])),
 C1373:{actualReferenceIDOverlap:'unreleased',actualSameStartAndReferenceID:'unreleased',RFRegistrationIndependent:false,verifiedManuscriptReadings:0}
};
for(const [k,v] of Object.entries(out))console.log(JSON.stringify({[k]:v}));

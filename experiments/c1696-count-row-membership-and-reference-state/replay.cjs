'use strict';
const check=(q,h,delta,M)=>{
 let left=[], right=[], n=0, id=0, oldOnlyIDs=[], newOnlyIDs=[];
 const block=(L,R,len,share)=>{
  const out=[];
  const v=L.map((s,i)=>({s:n+s,e:n+(L[i+1]??len),id:null}));
  const w=R.map((s,i)=>({s:n+s,e:n+(R[i+1]??len),id:null}));
  for(const [i,j] of share)v[i].id=w[j].id=id++;
  oldOnlyIDs.push(...v.filter(x=>x.id===null));newOnlyIDs.push(...w.filter(x=>x.id===null));
  left.push(...v);right.push(...w);n+=len;
 };
 const seq=(k,start=0,step=1)=>Array.from({length:k},(_,i)=>start+i*step);
 let drop;
 if(h<=q&&q>0){
  for(let b=0;b<h;b++){
   const m=b===0?q-h+1:1;
   block(seq(m+1,0,2),[0,...seq(m,1,2)],2*m+1,seq(m+1).map(i=>[i,i]));
  }
  if(delta)drop=0;
 }else if(q>0){
  for(let b=0;b<2*q-h;b++)block([0,1],[0,2],3,[[0,0],[1,1]]);
  for(let b=0;b<h-q;b++){if(b===0&&delta)drop=left.length+1;block([0,1],[0],2,[[0,0]]);}
  for(let b=0;b<h-q;b++)block([0],[0,1],2,[[0,0]]);
 }
 while(left.length<M)block([0],[0],1,[[0,0]]);
 if(q===0&&delta)drop=0;
 if(oldOnlyIDs.length!==newOnlyIDs.length)throw Error('unbalanced reference pool');
 for(let j=0;j<oldOnlyIDs.length;j++)oldOnlyIDs[j].id=newOnlyIDs[j].id=id++;
 if(id!==M)throw Error('more IDs than interval total');
 if(delta)left[drop].id=null;
 if(left.length!==M||right.length!==M||left.some(x=>x.e-x.s>2)||right.some(x=>x.e-x.s>2))throw Error('invalid construction');
 const unique=a=>new Set(a.map(x=>x.id).filter(x=>x!==null)).size;
 if(unique(left)!==M-delta||unique(right)!==M)throw Error('duplicate reference');
 let changedEndpoints=0, changedID=0;
 for(let r=0;r<n;r++){
  const a=left.find(x=>x.s<=r&&r<x.e), b=right.find(x=>x.s<=r&&r<x.e);
  changedEndpoints+=Number(a.s!==b.s||a.e!==b.e);changedID+=Number(a.id!==b.id);
 }
 const startsChangedEnd=left.filter(x=>right.some(y=>x.s===y.s&&x.e!==y.e)).length;
 if(changedEndpoints!==2*q+h||startsChangedEnd!==h||changedID!==Math.max(q+delta,h))throw Error(JSON.stringify([q,h,delta,changedEndpoints,changedID]));
 return [changedEndpoints,changedID];
};
let cases=0;
for(let q=0;q<=6;q++)for(let h=q?1:0;h<=(q?2*q:0);h++)for(const delta of [0,1]){
 check(q,h,delta,Math.max(1,q+h)+1);cases++;
}
const certifiedOnly=[
 ['ZL',42,0],['IT',15,1],['RF',10,0]
].map(([w,q,delta])=>({w,minOldNewPrivateStarts:q,knownOldUnassigned:delta,minRowsWithChangedIntervalEndpoints:2*q+1,minRowsWithChangedReferenceOrAssignmentState:q+delta}));
console.log(JSON.stringify({certifiedOnly,syntheticTightnessCases:cases,referencePoolInConstruction:'one_id_per_interval_of_either_partition',actualChangedRowKeysOrHistoricalTruthVerified:false}));

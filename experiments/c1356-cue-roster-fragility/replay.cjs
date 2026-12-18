'use strict';
const data={"strict_H":{"4":[1,0,0,4,0,0],"5":[5,4,3,4,0,0],"6":[2,1,1,6,1,0],"7":[1,1,1,5,4,1],"8":[3,2,1,5,3,0],"10":[1,1,1,1,0,0]},"strict_agreed":{"4":[1,0,0,4,0,0],"5":[2,1,1,3,0,0],"6":[1,1,1,5,1,0],"7":[1,1,1,2,2,0],"8":[1,1,0,4,2,0]},"bang_H":{"4":[1,0,0,4,0,0],"5":[5,4,3,4,0,0],"6":[2,1,1,8,1,0],"7":[1,1,1,6,4,1],"8":[3,2,1,5,3,0],"10":[1,1,1,1,0,0]},"bang_agreed":{"4":[1,0,0,4,0,0],"5":[2,1,1,3,0,0],"6":[1,1,1,6,1,0],"7":[1,1,1,2,2,0],"8":[1,1,0,4,2,0]}};
function gcd(a,b){return b?gcd(b,a%b):a;}
function frac(a,b){const g=gcd(a,b); return [a/g,b/g];}
function choose(n,r){if(r>n||r<0)return 0;let v=1;for(let j=1;j<=r;j++)v=v*(n-j+1)/j;return v;}
function rank(rows){
 let z=1,a=1;
 for(const [l,n,x,m,y] of rows){
  if(x!==Math.min(n,x+y))throw Error('not maximum: '+l);
  z*=choose(n+m,n);a*=choose(x+y,x)*choose(n+m-x-y,n-x);
 }
 return {labeledAllocations:z,maximalTies:a,share:frac(a,z)};
}
function makeRows(k,mode,sharedLength){
 return Object.entries(data[k]).map(([len,[np,cp,x,ns,cs,y]])=>{
  const L=+len,sub=+(L===sharedLength);
  return [L,mode==='any'?np-sub:cp,x,mode==='any'?ns-sub:cs,y];
 }).filter(([,n,,m])=>n>0&&m>0);
}
const cmp=([,n,x,m,y])=>x/n-y/m;
function calc(rows){
 const keep=rows.filter(([,n,,m])=>n&&m);
 return {types:keep.reduce((n,[,p,,s])=>n+p+s,0),positive:keep.filter(r=>cmp(r)>1e-9).length,negative:keep.filter(r=>cmp(r)<-1e-9).length,mean:keep.length?keep.reduce((z,r)=>z+cmp(r),0)/keep.length:null};
}
function deletion(rows,mode){
 const all=[];
 for(let i=0;i<rows.length;i++){
   const [l,n,x,m,y]=rows[i];
   if(mode==='stratum'){all.push(calc(rows.filter((_,j)=>j!==i)));continue;}
   for(const [legal,row] of [[x,[l,n-1,x-1,m,y]],[n-x,[l,n-1,x,m,y]],[y,[l,n,x,m-1,y-1]],[m-y,[l,n,x,m-1,y]]]){
    if(legal)all.push(calc(rows.map((r,j)=>j===i?row:r)));
   }
 }
 const range=k=>[Math.min(...all.map(o=>o[k])),Math.max(...all.map(o=>o[k]))];
 const rational=v=>{for(let b=1;b<=144;b++){const a=Math.round(v*b);if(Math.abs(a/b-v)<1e-10)return frac(a,b);}throw Error('no exact report');};
 return {types:range('types'),positiveStrata:range('positive'),negativeStrata:range('negative'),equalLengthMean:range('mean').map(rational)};
}
function perturb(rows){
 const down=[];
 for(const [,n,x,m,y] of rows){for(let j=0;j<x;j++)down.push(1/n);for(let j=y;j<m;j++)down.push(1/m);}
 let s=rows.reduce((v,r)=>v+cmp(r),0),nonpositive=null,negative=null;
 for(const [i,d] of down.sort((a,b)=>b-a).entries()){
  s-=d;if(nonpositive===null&&s<=1e-9)nonpositive=i+1;if(negative===null&&s<-1e-9)negative=i+1;
 }
 return [nonpositive,negative];
}
const keys=Object.keys(data),both=['strict_H','strict_agreed'];
const out={
 C1356:Object.fromEntries(both.map(k=>[k,makeRows(k,'cue')])),
 C1357:Object.fromEntries(both.map(k=>[k,rank(makeRows(k,'cue'))])),
 C1358:Object.fromEntries(keys.map(k=>[k,[4,5].map(l=>rank(makeRows(k,'any',l)).share)])),
 C1359:Object.fromEntries(both.map(k=>[k,{oneType:deletion(makeRows(k,'cue'),'type'),oneStratum:deletion(makeRows(k,'cue'),'stratum')}])),
 C1360:Object.fromEntries(both.map(k=>[k,perturb(makeRows(k,'cue'))])),
 C1361:{strictAndBangCueRowsIdentical:both.every(k=>JSON.stringify(makeRows(k,'cue'))===JSON.stringify(makeRows(k.replace('strict','bang'),'cue'))),heldPhysicalLeavesScored:0,sameCounterpartVersionInBothAgreementRoles:false,verifiedManuscriptReadings:0}
};
for(const [k,v] of Object.entries(out))console.log(JSON.stringify({[k]:v}));

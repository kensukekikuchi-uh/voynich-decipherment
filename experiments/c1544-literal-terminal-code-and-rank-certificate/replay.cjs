'use strict';
// Exact artificial fixture check. No manuscript records are available to this replay.
function certificate(H,V){
 const A=new Set(H.filter(x=>x!==null)),B=new Set(V.filter(x=>x!==null));
 const C=new Set([...A,...B]),same=H.filter((x,k)=>x!==null&&x===V[k]),S=new Set(same);
 const N=H.filter(x=>x!==null).length+V.filter(x=>x!==null).length;
 const I=A.size+B.size-C.size;
 return {N,DH:A.size,DV:B.size,I,S:S.size,R:same.length,keepSeparate:A.size+B.size,keepShared:C.size+S.size,dropSeparate:N-A.size-B.size,dropShared:N-C.size-S.size};
}
function brute(rows){
 const n=rows[0].length, f=[0,0,0];let keep=-1;
 const go=i=>{if(i<3){for(let j=0;j<n;j++){f[i]=j;go(i+1);}return;}
   let q=0;for(const r of rows)for(let j=0;j<n;j++)if(r[j]!==null&&f[r[j]]===j)q++;
   keep=Math.max(keep,q);
 };
 go(0);return keep;
}
function verify(){
 let fixtures=0,exactShared=0,exactSeparate=0,RnotS=0;
 for(let h=0;h<64;h++)for(let v=0;v<64;v++){
   const make=n=>Array.from({length:3},(_,j)=>{const x=(n>>(2*j))&3;return x===3?null:x;});
   const H=make(h),V=make(v),c=certificate(H,V);
   fixtures++;
   if(brute([H,V])===c.keepShared)exactShared++;
   if(brute([H])+brute([V])===c.keepSeparate)exactSeparate++;
   if(c.R>c.S)RnotS++;
 }
 const differentS=[certificate([0,0,1,null],[0,0,null,1]),certificate([0,1,0,null],[0,1,null,0])];
 return {conditionalLiteralCode:{requiredJointSites:[49,50],maxDistinctSharedTerminalTypes:36,recordExceptionsAtLeast:[13,14]},
  fixtures,exactShared,exactSeparate,RnotS,differentS,observedTerminalCertificate:null};
}
console.log(JSON.stringify(verify()));

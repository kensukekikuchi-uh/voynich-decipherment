'use strict';
// Source-free enumeration of conditional edit envelopes.
function exceptions() {
 const L=[29,24,10],orders=['123','132','213','231','312','321'],cols=[];
 const cost=(d,m,s)=>{const v=Math.max(0,d-m);return 2*v-Math.min(v,s);};
 for(const o of orders)for(let b=19;b<=26;b++){
  const D=Array.from({length:b},()=>[0,0,0]);let p=0;
  for(const ch of o){const j=Number(ch)-1;for(let i=0;i<L[j];i++)D[(p++)%b][j]++;}
  const k=b-19,h=[{},{}];let total=0;
  function go(i,n,a,c,d){
    if(!n){const tail=cost(c,3,3)+cost(d,1,2);const vals=[cost(a,1,4)+tail,cost(a,2,2)+tail];for(let j=0;j<2;j++)h[j][vals[j]]=(h[j][vals[j]]||0)+1;total++;return;}
    for(;i+n<=D.length;i++){const z=D[i];go(i+1,n-1,a+z[0],c+z[1],d+z[2]);}
  }go(0,k,0,0,0);
  cols.push({order:o,b,sets:total,byR1SharedOmissions:h});
 }return cols;
}
console.log(JSON.stringify({rows:exceptions(),wrongOriginalLettersObserved:0}));

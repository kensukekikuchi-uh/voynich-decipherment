'use strict';
// Source-free enumeration of literal mixed-radix strings on anonymous rank intervals.
function checkMixed(){
 const size=[29,24,10], quotas=[25,10,5], out=[];
 const setUnion=(sets,mask)=>new Set(sets.flatMap((s,j)=>(mask&(1<<j))?[...s]:[])).size;
 const tokens=(s,L,b)=>Array.from({length:L},(_,i)=>(s+i).toString(b));
 const bad=Array(8).fill(0), goodR1=new Set(), goodR3=new Set(), goodByStart=Array(8).fill(0), goodByBases=[];
 let tested=0,good=0;
 for(let b1=3;b1<=26;b1++)for(let b3=2;b3<=26;b3++){
  let c=0;
  for(let a=0;a<=1;a++)for(let b=0;b<=1;b++)for(let d=0;d<=1;d++){
   const starts=[a,b,d], bases=[b1,2,b3];
   const terms=starts.map((z,j)=>tokens(z,size[j],bases[j]));
   const five=terms[1].filter(t=>t.length===5).length;
   const sets=terms.map(t=>new Set(t.filter(x=>x.length!==5)));
   if(five<8)throw Error('five');
   tested++;
   let feasible=true;
   for(let mask=1;mask<=7;mask++){
    const q=quotas.reduce((n,x,j)=>n+((mask&(1<<j))?x:0),0);
    if(setUnion(sets,mask)<q){bad[mask]++;feasible=false;}
   }
   if(feasible){c++;good++;goodByStart[a*4+b*2+d]++;goodR1.add(b1);goodR3.add(b3);}
  }
  goodByBases.push([b1,b3,c]);
 }
 return {tested,good,goodR1:[...goodR1],goodR3:[...goodR3],goodByStart,bad,sameR1R3Base:goodByBases.filter(x=>x[0]===x[1]&&x[2]),r2Binary:true};
}
console.log(JSON.stringify(checkMixed()));

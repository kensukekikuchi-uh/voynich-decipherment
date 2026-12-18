'use strict';
// Anonymous rank counts and artificial zero-restricted flow only.
function evaluateZeroRestricted(allAdmitted){
 const N=[29,24,10], lo=[25,18,5],hi=[26,19,7], result=[];
 function feasible(base,starts,P,q){
   const nodes=[],names=new Map();
   const node=()=>{nodes.push([]);return nodes.length-1;};
   const s=node(),gates=N.map(()=>node()), A=node(), B=node(),t=node();
   function edge(a,b,cap){const x={to:b,c:cap,r:nodes[b].length},y={to:a,c:0,r:nodes[a].length};nodes[a].push(x);nodes[b].push(y);}
   const target=q.reduce((a,b)=>a+b,0);edge(A,t,8);edge(B,t,target-8);
   for(let j=0;j<3;j++){
     edge(s,gates[j],q[j]);
     for(let i=0;i<N[j];i++){
       const rank=starts[j]+i;if(rank%base===0)continue;
       const p=node();edge(gates[j],p,1);const x=rank.toString(base);
       for(let z=0;z<=P;z++){
         const word='0'.repeat(z)+x;let id=names.get(word);
         if(id===undefined){id=node();names.set(word,id);edge(id,word.length===5?A:B,1);}
         edge(p,id,1);
       }
     }
   }
   let flow=0;
   for(;;){
     const lev=new Int16Array(nodes.length).fill(-1),Q=[s];lev[s]=0;
     for(let i=0;i<Q.length;i++)for(const e of nodes[Q[i]])if(e.c&&lev[e.to]===-1){lev[e.to]=lev[Q[i]]+1;Q.push(e.to);}
     if(lev[t]===-1)break;
     const I=new Int16Array(nodes.length);
     function send(a,k){if(a===t)return k;for(;I[a]<nodes[a].length;I[a]++){
       const e=nodes[a][I[a]];if(e.c&&lev[e.to]===lev[a]+1){const v=send(e.to,Math.min(k,e.c));if(v){e.c-=v;nodes[e.to][e.r].c+=v;return v;}}
     }return 0;}
     let d;while((d=send(s,target-flow))>0)flow+=d;
     if(flow===target)break;
   }
   return flow===target;
 }
 for(let b=2;b<=26;b++){
   const minimum=[],certs=[];
   for(let code=0;code<8;code++){
     const st=[(code>>2)&1,(code>>1)&1,code&1];let best=null,quota=null;
     const zeroRanks=N.map((n,j)=>Math.floor((st[j]+n-1)/b)-Math.floor((st[j]-1)/b));
     if(allAdmitted&&zeroRanks.some((z,j)=>z>N[j]-hi[j])){minimum.push(null);certs.push(null);continue;}
     for(let P=0;P<=5&&best===null;P++){
       const uniqueFive=new Set();
       for(let j=0;j<3;j++)for(let i=0;i<N[j];i++){
         const rank=st[j]+i;if(rank%b===0)continue;
         const x=rank.toString(b),z=5-x.length;
         if(z>=0&&z<=P)uniqueFive.add('0'.repeat(z)+x);
       }
       if(uniqueFive.size<8)continue;
       stop:for(let a=lo[0];a<=hi[0];a++)for(let d=lo[1];d<=hi[1];d++)for(let c=lo[2];c<=hi[2];c++){
         if(feasible(b,st,P,[a,d,c])){best=P;quota=[a,d,c];break stop;}
       }
     }
     minimum.push(best);certs.push(quota);
   }
   result.push({base:b,minimum,certs});
 }
 return result;
}
const single=evaluateZeroRestricted(false),all=evaluateZeroRestricted(true);
function view(a){return {feasible:a.reduce((z,q)=>z+q.minimum.filter(x=>x!==null).length,0),caps:a.map(q=>[q.base,q.minimum])};}
console.log(JSON.stringify({pureOnly:view(single),allVTerminal:view(all),minNonemptyPaddingRecords:18,minIfEqualStarts:19,observedDigitOrActualZeroIdentity:null}));

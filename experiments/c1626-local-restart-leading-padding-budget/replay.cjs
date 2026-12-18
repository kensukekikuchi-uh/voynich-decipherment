'use strict';
// Two exact flows on invented candidate padded numeral words; no source data.
function evaluate(){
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
       const p=node();edge(gates[j],p,1);const x=(starts[j]+i).toString(base);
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
     for(let P=0;P<=5&&best===null;P++){
       const uniqueFive=new Set();
       for(let j=0;j<3;j++)for(let i=0;i<N[j];i++){
         const x=(st[j]+i).toString(b),z=5-x.length;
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
function totals(){
 const L=[29,24,10], low=[25,18,5], high=[26,19,7];
 function cost(base,starts,P,quotas){
  const G=[],names=new Map();
  const node=()=>{G.push([]);return G.length-1;};
  const s=node(), panels=L.map(node), five=node(), rest=node(), t=node();
  const F=quotas.reduce((a,b)=>a+b,0);
  const edge=(a,b,c,w)=>{
    const x={to:b,c,w,r:G[b].length},y={to:a,c:0,w:-w,r:G[a].length};
    G[a].push(x);G[b].push(y);
  };
  edge(five,t,8,0);edge(rest,t,F-8,0);
  for(let j=0;j<3;j++){
    edge(s,panels[j],quotas[j],0);
    for(let i=0;i<L[j];i++){
      const pos=node(),value=(starts[j]+i).toString(base);
      edge(panels[j],pos,1,0);
      for(let k=0;k<=P;k++){
        const w='0'.repeat(k)+value;let id=names.get(w);
        if(id===undefined){id=node();names.set(w,id);edge(id,w.length===5?five:rest,1,0);}
        edge(pos,id,1,k);
      }
    }
  }
  let total=0;
  for(let j=0;j<F;j++){
    const dist=Array(G.length).fill(Infinity), prev=Array(G.length).fill(null), active=new Uint8Array(G.length);
    const Q=[s];dist[s]=0;active[s]=1;
    for(let k=0;k<Q.length;k++){
      const v=Q[k];active[v]=0;
      for(const e of G[v])if(e.c&&dist[e.to]>dist[v]+e.w){
        dist[e.to]=dist[v]+e.w;prev[e.to]=[v,e];
        if(!active[e.to]){active[e.to]=1;Q.push(e.to);}
      }
    }
    if(!prev[t])return null;
    total+=dist[t];
    for(let u=t;u!==s;){const [a,e]=prev[u];e.c--;G[e.to][e.r].c++;u=a;}
  }
  return total;
 }
 const result=[];
 for(let b=2;b<=26;b++) {
   const optimal=[];
   for(let i=0;i<8;i++){
     const starts=[(i>>2)&1,(i>>1)&1,i&1];let min=Infinity, quota=null;
     for(let a=low[0];a<=high[0];a++)for(let z=low[1];z<=high[1];z++)for(let c=low[2];c<=high[2];c++){
       const q=[a,z,c],w=cost(b,starts,5,q);
       if(w!==null&&w<min){min=w;quota=q;}
     }optimal.push({min,quota});
   }result.push({b,optimal});
 }
 return result;
}
const caps=evaluate(),sums=totals();
console.log(JSON.stringify({startsOrder:['000','001','010','011','100','101','110','111'],rows:caps.map((q,j)=>({base:q.base,minMaxPad:q.minimum,minTotalPad:sums[j].optimal.map(v=>v.min),capWitnessQuotasAllMinimum:q.certs.every(x=>x.join()==='25,18,5'),totalWitnessQuotasAllMinimum:sums[j].optimal.every(x=>x.quota.join()==='25,18,5')})),actualLeadingZeroOrRankVerified:false}));

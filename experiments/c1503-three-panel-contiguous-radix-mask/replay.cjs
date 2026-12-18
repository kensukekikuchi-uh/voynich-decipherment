'use strict';
// New deterministic source-free calculation. No data access.
function compute() {
  const panels=[29,24,10], orders=[[0,1,2],[0,2,1],[1,0,2],[1,2,0],[2,0,1],[2,1,0]];
  const choose=(n,k)=>{if(k<0||k>n)return 0;let z=1;for(let i=1;i<=k;i++) z=z*(n-i+1)/i;return z;};
  function combinations(a,k) {if(k===0)return [[]];const z=[];for(let i=0;i+k<=a.length;i++) for(const y of combinations(a.slice(i+1),k-1)) z.push([a[i],...y]);return z;}
  const rows=[];
  for(const o of orders)for(const b of [19,20,21,22])for(const d1 of [1,2]){
    const sizes=[d1,3,1],q=b-19,pats=Array.from({length:b},()=>[0,0,0]);let t=0;
    for(const i of o)for(let v=0;v<panels[i];v++)pats[t++%b][i]++;
    const total=panels.reduce((x,n,i)=>x*choose(n,sizes[i]),1);const sum=[];
    for(let j=1;j<=Math.min(b,d1+4);j++) {
      let s=0, pairs=0;for(const S of combinations(pats,j)) {
        const a=[0,0,0];for(const v of S)for(let i=0;i<3;i++)a[i]+=v[i];
        const n=panels.reduce((x,p,i)=>x*choose(p-a[i],sizes[i]-a[i]),1);
        s+=n; if(n>0)pairs++;
      }
      sum.push([s,pairs]);if(s===0)break;
    }
    let pass=q===0?total:0;for(let j=q;j<=sum.length&&q>0;j++) pass+=((j-q)%2===0?1:-1)*choose(j-1,q-1)*sum[j-1][0];
    rows.push({order:o.map(x=>x+1).join(''),b,d1,total,pass,subsetCounts:sum.filter(v=>v[0]!==0)});
  }
  return rows;
}
function fixture21() {
const L=[29,24,10], orders=[[0,1,2],[0,2,1],[1,0,2],[1,2,0],[2,0,1],[2,1,0]],r={};
for(const o of orders){let n=0;const Q=Array.from({length:21},()=>[[],[],[]]); for(const j of o) for(let k=0;k<L[j];k++)Q[n++%21][j].push(k);
const a=[];for(let q=0;q<21;q++)for(let t=q+1;t<21;t++){const m=Q[q].map((v,j)=>v.concat(Q[t][j]).sort((x,y)=>x-y));if(m.map(x=>x.length).join()==='2,3,1')a.push(m.map(x=>x.join(',')).join('|'));}
r[o.map(x=>x+1).join('')]=a.sort();}
const keys=Object.keys(r);return {sizes:Object.values(r).map(a=>a.length),intersections:keys.map(k=>keys.map(t=>r[k].filter(a=>r[t].includes(a)).length)),uniqueMasks:new Set(Object.values(r).flat()).size,reverseTransform:r['123'].map(s=>s.split('|').map((p,j)=>p.split(',').map(x=>L[j]-1-Number(x)).sort((a,b)=>a-b).join(',')).join('|')).sort().join('\n')===r['132'].join('\n')};
}
const byBase = compute();
const {sizes, intersections, uniqueMasks, reverseTransform} = fixture21();
console.log(JSON.stringify({byBase,base21:{sizes, intersections, uniqueMasks, reverseTransform},verifiedManuscriptReadings:0}));

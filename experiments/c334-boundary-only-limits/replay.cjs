'use strict'; const fs=require('node:fs'),{createHash}=require('node:crypto');if(process.argv.length!==3)throw Error('Use the cited two-line PDF text extraction as input');
const i=fs.readFileSync(process.argv[2],'utf8').trim().split(/\r?\n/);if(i.length!==2)throw Error('Need exactly 2 lines');
const source=i[0].trim().split(/\s+/),target=i[1].trim().replace(/\.$/,'').split(/\s+/);
if(!source.every(w=>/^[A-Z0-9]+$/.test(w))||!target.every(w=>/^[\u05d0-\u05eaN]+$/.test(w)))throw Error('unexpected extraction');
const pin=ws=>createHash('sha256').update(ws.map(w=>[...w].sort().join('')).join('\n')+'\n','utf8').digest('hex');
if(pin(source)!=='3c565b296112ae9d99c5496adc6c0712e883f052384f1014314ff7b09b0550b2'||pin(target)!=='6302d3898c176385c46a79a98adb37f8be24d158faa9b9660af0194cb4b10b1a')throw Error('ordered PDF text-layer bags differ');
const rev=(function compare(source,target) {
 const rows=source.length,len=a=>a.reduce((s,w)=>s+w.length,0);
 if(rows!==10||target.length!==rows||len(source)!==36||len(target)!==36)throw Error("Input dimensions");
 const a=[...new Set(source.join(""))].sort(), b=[...new Set(target.join("").replace("N",""))].sort();
 if(a.length!==14||b.length!==14||target.join("").split("N").length!==2)throw Error("Input categories");
 const freq=(s,cs)=>cs.map(c=>[...s].filter(k=>k===c).length);
 const src=source.map(w=>freq(w,a)), sa=source.map(w=>w.length), sb=target.map(w=>w.length);
 const same=p=>p.every((t,i)=>sa[i]===sb[t]);
 const identity=Array.from({length:rows},(_,i)=>i), rev=identity.slice().reverse(), all=[];
 function perms(z,used){const i=z.length;if(i===rows){all.push(z.slice());return}for(let j=0;j<rows;j++)if(sa[i]===sb[j]&&!(used&(1<<j))){z.push(j);perms(z,used|(1<<j));z.pop()}}
 perms([],0);
 // Integer Hungarian minimization. Max weight is negative min cost with unused last column if rectangular.
 function maxMatch(w){
   let n=w.length,m=w[0].length,U=Array(n+1).fill(0),V=Array(m+1).fill(0),P=Array(m+1).fill(0),Way=Array(m+1).fill(0);
   for(let i=1;i<=n;i++){P[0]=i;let j0=0,min=Array(m+1).fill(Infinity),used=Array(m+1).fill(false);do{used[j0]=true;let i0=P[j0],delta=Infinity,j1=0;for(let j=1;j<=m;j++)if(!used[j]){let cost=-w[i0-1][j-1]-U[i0]-V[j];if(cost<min[j]){min[j]=cost;Way[j]=j0}if(min[j]<delta){delta=min[j];j1=j}}for(let j=0;j<=m;j++){if(used[j]){U[P[j]]+=delta;V[j]-=delta}else min[j]-=delta}j0=j1}while(P[j0]);do{let j1=Way[j0];P[j0]=P[j1];j0=j1}while(j0)}let v=0;for(let j=1;j<=m;j++)if(P[j])v+=w[P[j]-1][j-1];return v;
 }
 const paths={ordered:same(identity)?[identity]:[],reverse:same(rev)?[rev]:[],unordered:[]};
 const result={alignments:{},summary:{},hiddenReverse:[]};for(const[k,plans]of Object.entries(paths)){result.alignments[k]=plans.length;result.summary[k]=plans.length?{minimum:Infinity,hist:{},atMost:[0,0,0]}:null;}
 for(const c of [...b,"?"]){const bs=c==="?"?[...b,c]:b,tt=target.map(w=>freq(w.replace("N",c),bs));
 for(const[k,pp]of Object.entries(paths)){if(!pp.length)continue;let best=Infinity;for(const p of pp){const m=Array.from({length:a.length},()=>Array(bs.length).fill(0));for(let i=0;i<rows;i++)for(let x=0;x<a.length;x++)if(src[i][x])for(let y=0;y<bs.length;y++)if(tt[p[i]][y])m[x][y]+=Math.min(src[i][x],tt[p[i]][y]);best=Math.min(best,36-maxMatch(m))}
 if(k==='reverse')result.hiddenReverse.push(best);const g=result.summary[k];g.minimum=Math.min(g.minimum,best);g.hist[best]=(g.hist[best]||0)+1;for(let z=1;z<=3;z++)g.atMost[z-1]+=+(best<=z)}}
 return result
}),globalLower=(function bound(source,target,score){function multiplicities(w){const m=new Map();for(const c of w)m.set(c,(m.get(c)||0)+1);return [...m.values()].sort((a,b)=>b-a)}const cs=[...new Set(target.join('').replace('N',''))].sort();cs.push('?');const s=multiplicities(source.join('')),fixed=score(source,target).hiddenReverse;const r={cases:cs.length,global:{},joint:{},withExtra:0,zeroBeforeBoundaries:0};for(let i=0;i<cs.length;i++){const t=multiplicities(target.join('').replace('N',cs[i])),d=source.join('').length-s.reduce((v,x,j)=>v+Math.min(x,t[j]??0),0);r.global[d]=(r.global[d]||0)+1;const k=r.joint[d]||(r.joint[d]={});k[fixed[i]]=(k[fixed[i]]||0)+1;r.withExtra+=+(d<fixed[i]);r.zeroBeforeBoundaries+=+(d===0);if(d>fixed[i])throw Error('lower bound exceeds word fit')}return r}),shift=(function boundary(source,target){
 const reverse=[...target].reverse();if(source.length!==10||reverse.length!==10||source.some((w,i)=>w.length!==reverse[i].length))throw Error("not the pinned word order");
 function counts(ws){const f=new Map();for(const c of ws.join(""))f.set(c,(f.get(c)||0)+1);return [...f.values()].sort((a,b)=>a-b).join(',')}
 function signature(ws){return [...new Set(ws.join(""))].map(c=>ws.map(w=>[...w].filter(x=>x===c).length).join(',')).sort().join('|')}
 function variant(w,a,b,c){let z=w.slice();z[a]=w[a].replace(c,'');z[b]=w[b]+c;return z}
 const sCounts=counts(source),cats=[...new Set(reverse.join('').replace('N','')),'?'];
 const o={cases:0,globallyPossible:0,casesWithFit:0,opportunities:0,hits:0,directedBoundarySettingsWithFit:0,feasibleCases:[],settingsHistogram:{}};
 for(const c of cats){let t=reverse.map(w=>w.replace('N',c)),gl=counts(t)===sCounts,n=0,h=0,g=0;for(let i=0;i<9;i++)for(const side of [0,1]){const a=i+side,b=i+1-side;if(source[a].length<=1)continue;let fit=false,src=[...new Set(source[a])],tar=[...new Set(t[a])];for(const x of src){let v=signature(variant(source,a,b,x));for(const y of tar){n++;if(gl&&v===signature(variant(t,a,b,y))){h++;fit=true}}}g+=+fit}
 o.cases++;o.globallyPossible+=+gl;o.casesWithFit+=+(h>0);o.opportunities+=n;o.hits+=h;o.directedBoundarySettingsWithFit+=g;if(gl)o.feasibleCases.push([n,h,g]);o.settingsHistogram[g]=(o.settingsHistogram[g]||0)+1}
 // Return only histogram aggregations, not identity or source order of the viable fill.
 o.feasibleCases=Object.entries(o.feasibleCases.reduce((m,arr)=>{const k=arr.join(',');m[k]=(m[k]||0)+1;return m},{})).sort();return o}),merge=(function mergeTest(source,target){const r=[...target].reverse(),n=source.length;if(n!==10||r.length!==n||source.some((w,i)=>w.length!==r[i].length))throw Error('requires the matched lengths in reverse order');function v(w){const c=[...new Set(w.join(''))];return c.map(k=>w.map(t=>[...t].filter(ch=>ch===k).length).join(',')).sort().join('|')}
 const options=[...new Set(r.join('').replace('N','')),'?'];function glue(ws,mask){let out=[],buf=ws[0];for(let j=1;j<n;j++){if(mask&(1<<(j-1)))buf+=ws[j];else{out.push(buf);buf=ws[j]}}out.push(buf);return out}
 const sub=1<<(n-1),sc=Array.from({length:sub},(_,m)=>v(glue(source,m))),bits=new Uint16Array(sub);for(let p=1;p<sub;p++)bits[p]=bits[p>>1]+(p&1);
 const out={cases:options.length,noExactFit:0,minBoundariesRemoved:{},numberOfOptimalPartitionsAtEachMinimum:{}};for(const c of options){const q=r.map(w=>w.replace('N',c));if(sc[sub-1]!==v(glue(q,sub-1))){out.noExactFit++;continue}let min=10,s=0;for(let p=0;p<sub;p++)if(bits[p]<=min&&sc[p]===v(glue(q,p))){if(bits[p]<min){min=bits[p];s=0}s++}if(min>9)throw Error('global sanity');out.minBoundariesRemoved[min]=(out.minBoundariesRemoved[min]||0)+1;let k=out.numberOfOptimalPartitionsAtEachMinimum[min]||(out.numberOfOptimalPartitionsAtEachMinimum[min]={});k[s]=(k[s]||0)+1;}return out});
console.log(JSON.stringify({c334:globalLower(source,target,rev),c335:shift(source,target),c337:merge(source,target)}));

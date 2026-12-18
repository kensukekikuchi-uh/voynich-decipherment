'use strict';
const fs=require('node:fs'),{createHash}=require('node:crypto');if(process.argv.length!==3)throw Error('Use the cited two-line PDF text extraction as input');
const input=fs.readFileSync(process.argv[2],'utf8').trim().split(/\r?\n/);if(input.length!==2)throw Error('Need exactly 2 lines');
const source=input[0].trim().split(/\s+/),target=input[1].trim().replace(/\.$/,'').split(/\s+/);
if(!source.every(w=>/^[A-Z0-9]+$/.test(w))||!target.every(w=>/^[\u05d0-\u05eaN]+$/.test(w)))throw Error('unexpected extraction');
const pin=ws=>createHash('sha256').update(ws.map(w=>[...w].sort().join('')).join('\n')+'\n','utf8').digest('hex');
if(pin(source)!=='3c565b296112ae9d99c5496adc6c0712e883f052384f1014314ff7b09b0550b2'||pin(target)!=='6302d3898c176385c46a79a98adb37f8be24d158faa9b9660af0194cb4b10b1a')throw Error('ordered text-layer bags differ from the cited PDF extraction');
const score=(function compare(source,target) {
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
 const paths={ordered:same(identity)?[identity]:[],reverse:same(rev)?[rev]:[],unordered:all};
 const result={alignments:{},summary:{}};for(const[k,plans]of Object.entries(paths)){result.alignments[k]=plans.length;result.summary[k]=plans.length?{minimum:Infinity,hist:{},atMost:[0,0,0]}:null;}
 for(const c of [...b,"?"]){const bs=c==="?"?[...b,c]:b,tt=target.map(w=>freq(w.replace("N",c),bs));
 for(const[k,pp]of Object.entries(paths)){if(!pp.length)continue;let best=Infinity;for(const p of pp){const m=Array.from({length:a.length},()=>Array(bs.length).fill(0));for(let i=0;i<rows;i++)for(let x=0;x<a.length;x++)if(src[i][x])for(let y=0;y<bs.length;y++)if(tt[p[i]][y])m[x][y]+=Math.min(src[i][x],tt[p[i]][y]);best=Math.min(best,36-maxMatch(m))}
 const g=result.summary[k];g.minimum=Math.min(g.minimum,best);g.hist[best]=(g.hist[best]||0)+1;for(let z=1;z<=3;z++)g.atMost[z-1]+=+(best<=z)}}
 return result
});
const scoreReverse=(function compare(source,target) {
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
 const result={alignments:{},summary:{}};for(const[k,plans]of Object.entries(paths)){result.alignments[k]=plans.length;result.summary[k]=plans.length?{minimum:Infinity,hist:{},atMost:[0,0,0]}:null;}
 for(const c of [...b,"?"]){const bs=c==="?"?[...b,c]:b,tt=target.map(w=>freq(w.replace("N",c),bs));
 for(const[k,pp]of Object.entries(paths)){if(!pp.length)continue;let best=Infinity;for(const p of pp){const m=Array.from({length:a.length},()=>Array(bs.length).fill(0));for(let i=0;i<rows;i++)for(let x=0;x<a.length;x++)if(src[i][x])for(let y=0;y<bs.length;y++)if(tt[p[i]][y])m[x][y]+=Math.min(src[i][x],tt[p[i]][y]);best=Math.min(best,36-maxMatch(m))}
 const g=result.summary[k];g.minimum=Math.min(g.minimum,best);g.hist[best]=(g.hist[best]||0)+1;for(let z=1;z<=3;z++)g.atMost[z-1]+=+(best<=z)}}
 return result
});
const ties=(function ambiguity(source, target){
 if(source.length!==10||target.length!==10)throw Error('Expected 10 words per line');
 const t=[...target].reverse();if(t.some((w,i)=>w.length!==source[i].length)||source.join('').length!==36)throw Error('Order mismatch');
 const si=[...new Set(source.join(''))].sort(),ti=[...new Set(t.join('').replace('N',''))].sort();if(si.length!==14||ti.length!==14||t.join('').split('N').length!==2)throw Error('Expected alphabet classes');
 const freq=(word,alphabet)=>alphabet.map(c=>[...word].filter(v=>v===c).length);
 const s=source.map(w=>freq(w,si)), hist={};const objective={};const quotientHist={};const tieCheck={};for(const unknown of [...ti,'?']){
  const ts=unknown==='?'?[...ti,unknown]:ti;const tt=t.map(w=>freq(w.replace('N',unknown),ts));
  const w=si.map((_,i)=>ts.map((_,j)=>s.reduce((n,v,k)=>n+Math.min(v[i],tt[k][j]),0)));
  const count=1<<ts.length, bits=new Uint8Array(count), values=new Int16Array(count).fill(-1), number=new Float64Array(count);values[0]=0;number[0]=1;
  for(let m=1;m<count;m++)bits[m]=bits[m>>1]+(m&1);
  let best=-1,ties=0;for(let m=0;m<count;m++){if(values[m]<0)continue;const row=bits[m];if(row===si.length){if(values[m]>best){best=values[m];ties=0}if(values[m]===best)ties+=number[m];continue}
   for(let j=0;j<ts.length;j++)if(!(m&(1<<j))){const n=m|(1<<j),v=values[m]+w[row][j];if(v>values[n]){values[n]=v;number[n]=0}if(v===values[n])number[n]+=number[m]}
  }if(!Number.isSafeInteger(ties)||ties<1||ties>10000)throw Error('Count limit');
  const sourceClass=si.map((_,i)=>s.map(v=>v[i]).join(',')),targetClass=ts.map((_,j)=>tt.map(v=>v[j]).join(',')), sc=[...new Set(sourceClass)].sort(),tc=[...new Set(targetClass)].sort();
  const indices=sourceClass.map(v=>sc.indexOf(v)),jnd=targetClass.map(v=>tc.indexOf(v)),view=new Set();let enumerated=0;
  function trace(mask,counts){if(!mask){view.add(counts.join(','));enumerated++;return}const i=bits[mask]-1;for(let j=0;j<ts.length;j++)if(mask&(1<<j)){let prior=mask^(1<<j);if(values[prior]>=0&&values[prior]+w[i][j]===values[mask]){const k=indices[i]*tc.length+jnd[j];counts[k]++;trace(prior,counts);counts[k]--}}}
  for(let m=0;m<count;m++)if(bits[m]===si.length&&values[m]===best)trace(m,new Array(sc.length*tc.length).fill(0));
  if(enumerated!==ties)throw Error('backtrace count');const diff=36-best;const hq=quotientHist[diff]||(quotientHist[diff]={});hq[view.size]=(hq[view.size]||0)+1;objective[diff]=(objective[diff]||0)+1;const h=hist[diff]||(hist[diff]={});h[ties]=(h[ties]||0)+1;}
 return {histOptimalCosts:objective,optimalMappingsByCost:hist,quotientMappingsByCost:quotientHist};
});
const alternatives=(function neighbours(source,target,score){const key=ws=>ws.map(w=>[...w].sort().join('')).join('|'),raw=new Map();let switches=0;for(let i=0;i<target.length;i++)for(let j=i+1;j<target.length;j++){let a=target[i],b=target[j];for(const x of new Set(a))for(const y of new Set(b)){if(x==='N'||y==='N'||a.includes(y)||b.includes(x))continue;const qa=[...a].filter(c=>c===x).length,qb=[...b].filter(c=>c===y).length;if(qa!==qb)continue;let q=target.slice();q[i]=a.split(x).join(y);q[j]=b.split(y).join(x);switches++;raw.set(key(q),q)}}
 const out={switches,distinct:raw.size,minimumHistogram:{},allScenariosAtMostTwo:0,bestCaseAtMostOne:0,minimumOfControls:null,equivalent:[0,0,0,0],nonEquivalent:[0,0,0,0]};
 function vector(words){const chars=[...new Set(words.join('').replace('N',''))];return chars.map(c=>words.map(w=>[...w].filter(v=>v===c).length).join(',')).sort().join('|')};const baseVector=vector(target);function pat(s){const m={};for(const c of s)m[c]=(m[c]||0)+1;return Object.values(m).sort((a,b)=>a-b).join(',')}
 const full=ws=>[...ws.join('')].sort().join('');
 for(const v of raw.values()){if(full(v)!==full(target)||v.some((w,i)=>pat(w)!==pat(target[i])))throw Error('perturbation fails to preserve');const rr=score(source,v).summary.reverse,m=rr.minimum;out.minimumHistogram[m]=(out.minimumHistogram[m]||0)+1;out.allScenariosAtMostTwo+=+(rr.atMost[1]===15);out.bestCaseAtMostOne+=+(m<=1);const r=vector(v)===baseVector?out.equivalent:out.nonEquivalent;r[0]++;r[1]+=+(m<=1);r[2]+=+(rr.atMost[1]===15);r[3]+=+(m<=1&&rr.atMost[1]===15);out.minimumOfControls=out.minimumOfControls===null?m:Math.min(out.minimumOfControls,m)}
 return out});
console.log(JSON.stringify({c329:score(source,target),c330c333:ties(source,target),c331c332:alternatives(source,target,scoreReverse)}));

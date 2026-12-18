'use strict';const fs=require('node:fs'),crypto=require('node:crypto');if(process.argv.length!==4)throw Error('Use F75R MACER_JSON');const sha=s=>crypto.createHash('sha256').update(s).digest('hex');
const lines=fs.readFileSync(process.argv[2],'utf8').replace(/^\uFEFF/,'').replace(/\r\n/g,'\n').replace(/\n$/,'').split('\n');
function canonical(lines){let rows=[],owner=false;for(const l of lines){if(/^\s*$/.test(l)||l.startsWith('#')){owner=false;continue}if(l.startsWith('<')){owner=false;const m=l.match(/^(<f75r\.([PL])\.\d+;[HV]>)(.*)$/);if(!m)continue;rows.push([m[1],m[3].trim()]);owner=m[2]==='P'}else if(owner)rows.push(['+',l.trim()])}return JSON.stringify(rows)+'\n'}



if(lines.length!==385||sha(canonical(lines))!=='371b6872f2f3336ee793620df1985e272f724273ba902e42900bad07e1a1098d')throw Error('wrong normalized source file');const data=fs.readFileSync(process.argv[3]);if(data.length!==127299||sha(data)!=='652b9ad8e415a1341b68cc40299c9f1eb881cb9894320a8801de7b726fcea2b6')throw Error('wrong pinned Macer bytes');
const normalize=s=>s.toLowerCase().normalize('NFD').replace(/\p{M}/gu,'').replace(/v/g,'u').replace(/j/g,'i').match(/[a-z]+/g)||[];
const names=JSON.parse(data.toString('utf8')).chapters.map(q=>{const a=normalize(q.name);if(a[0]==='de')a.shift();if(a.length!==1)throw Error('not a normalized single title');return a[0]});
const c374=(function offTopic(lines,names){
 const rows={H:new Map(),V:new Map()};for(const l of lines){const m=l.match(/^<f75r\.L\.(\d+);([HV])>\s*(.*)$/);if(!m)continue;let k=+m[1],b=rows[m[2]],word=m[3].replace(/\{[^{}]*\}/g,'').trim();if(b.has(k))throw Error('duplicate');const s=/^[a-z!]+=$/.test(word)&&/[a-z]/.test(word)?word.slice(0,-1).replace(/!/g,''):null;b.set(k,s)}
 if(rows.H.size!==7||rows.V.size!==7)throw Error('record count');const obs=[...rows.H].filter(([n,s])=>s&&s===rows.V.get(n)).sort((a,b)=>a[0]-b[0]).map(([,v])=>v);
 function count(w){const z={};for(const c of w)z[c]=(z[c]||0)+1;return z}const shp=w=>Object.values(count(w)).sort((a,b)=>a-b).join(',');
 const names0=[...new Set(names)],pools=obs.map(s=>names0.filter(t=>shp(t)===shp(s)));let all=0,fit=0,remaining=0,cut=false;
 const sig=ws=>[...new Set(ws.join(''))].map(c=>ws.map(w=>count(w)[c]||0).join(',')).sort().join('|'),s=sig(obs);
 let product=pools.reduce((a,p)=>a*p.length,1);if(product<=1e7){function solve(z){if(z.length===obs.length){all++;fit+=+(sig(z)===s);return}for(const k of pools[z.length])if(!z.includes(k))solve(z.concat(k))}solve([])}else cut=true;
 const relation={};for(const p of pools)relation[p.length]=(relation[p.length]||0)+1;
 return {commonSingleL:obs.length,referenceWords:names0.length,candidateSizeHistogram:relation,productBeforeDistinct:product,distinctAssignments:cut?null:all,fit:cut?null:fit,unresolvedForScale:cut}}),c375=(function offTopic(lines,names){
 const rows={H:new Map(),V:new Map()};for(const l of lines){const m=l.match(/^<f75r\.L\.(\d+);([HV])>\s*(.*)$/);if(!m)continue;let k=+m[1],b=rows[m[2]],word=m[3].replace(/\{[^{}]*\}/g,'').trim();if(b.has(k))throw Error('duplicate');const s=/^[a-z!]+=$/.test(word)&&/[a-z]/.test(word)?word.slice(0,-1).replace(/!/g,''):null;b.set(k,s)}
 if(rows.H.size!==7||rows.V.size!==7)throw Error('record count');const obs=[...rows.H].filter(([n,s])=>s&&s===rows.V.get(n)).sort((a,b)=>a[0]-b[0]).map(([,v])=>v);
 function count(w){const z={};for(const c of w)z[c]=(z[c]||0)+1;return z}const shp=w=>Object.values(count(w)).sort((a,b)=>a-b).join(',');
 const names0=[...new Set(names)],pools=obs.map(s=>names0.filter(t=>shp(t)===shp(s)));let all=0,fit=0,remaining=0,cut=false;
 const sig=ws=>[...new Set(ws.join(''))].map(c=>ws.map(w=>count(w)[c]||0).join(',')).sort().join('|'),s=sig(obs);

 function maxMatch(w){
   let n=w.length,m=w[0].length,U=Array(n+1).fill(0),V=Array(m+1).fill(0),P=Array(m+1).fill(0),Way=Array(m+1).fill(0);
   for(let i=1;i<=n;i++){P[0]=i;let j0=0,min=Array(m+1).fill(Infinity),used=Array(m+1).fill(false);do{used[j0]=true;let i0=P[j0],delta=Infinity,j1=0;for(let j=1;j<=m;j++)if(!used[j]){let cost=-w[i0-1][j-1]-U[i0]-V[j];if(cost<min[j]){min[j]=cost;Way[j]=j0}if(min[j]<delta){delta=min[j];j1=j}}for(let j=0;j<=m;j++){if(used[j]){U[P[j]]+=delta;V[j]-=delta}else min[j]-=delta}j0=j1}while(P[j0]);do{let j1=Way[j0];P[j0]=P[j1];j0=j1}while(j0)}let v=0;for(let j=1;j<=m;j++)if(P[j])v+=w[P[j]-1][j-1];return v;
 }

 const S=[...new Set(obs.join(''))],l=obs.join('').length;let pairs=0,best=null,hist={},atMost=[0,0];
 function compare(z){const T=[...new Set(z.join(''))],m=Math.max(S.length,T.length),weights=Array.from({length:m},()=>Array(m).fill(0)),sc=obs.map(count), tc=z.map(count);for(let i=0;i<S.length;i++)for(let j=0;j<T.length;j++)weights[i][j]=sc.reduce((s,v,k)=>s+Math.min(v[S[i]]||0,tc[k][T[j]]||0),0);return l-maxMatch(weights)}
 function enumFit(z){if(z.length===obs.length){const d=compare(z);pairs++;hist[d]=(hist[d]||0)+1;best=best===null?d:Math.min(best,d);atMost[0]+=+(d<=1);atMost[1]+=+(d<=2);return}for(const k of pools[z.length])if(!z.includes(k))enumFit(z.concat(k))}
 if(pools.reduce((a,p)=>a*p.length,1)>1e7)throw Error('too many');enumFit([]);return{pairs,best,hist,atMost}}),c376=(function offTopic(lines,names){
 const rows={H:new Map(),V:new Map()};for(const l of lines){const m=l.match(/^<f75r\.L\.(\d+);([HV])>\s*(.*)$/);if(!m)continue;let k=+m[1],b=rows[m[2]],word=m[3].replace(/\{[^{}]*\}/g,'').trim();if(b.has(k))throw Error('duplicate');const s=/^[a-z!]+=$/.test(word)&&/[a-z]/.test(word)?word.slice(0,-1).replace(/!/g,''):null;b.set(k,s)}
 if(rows.H.size!==7||rows.V.size!==7)throw Error('record count');const obs=[...rows.H].filter(([n,s])=>s&&s===rows.V.get(n)).sort((a,b)=>a[0]-b[0]).map(([,v])=>v);
 function count(w){const z={};for(const c of w)z[c]=(z[c]||0)+1;return z}const shp=w=>Object.values(count(w)).sort((a,b)=>a-b).join(',');
 const names0=[...new Set(names)],pools=obs.map(s=>names0.filter(t=>shp(t)===shp(s)));let all=0,fit=0,remaining=0,cut=false;
 const sig=ws=>[...new Set(ws.join(''))].map(c=>ws.map(w=>count(w)[c]||0).join(',')).sort().join('|'),s=sig(obs);
const out={conditionCount:0,allThreeAssignments:0,structuralPrefixHits:0,prefixWithNoHeldExtension:0,remainingFourLabelChoices:0,anonymousScenarioHistogram:{}};
 for(let hold=0;hold<obs.length;hold++){const ids=obs.map((_,i)=>i).filter(i=>i!==hold),s3=sig(ids.map(i=>obs[i]));let c=0,fit=0,ext=0;
 function prefix(z){if(z.length===ids.length){c++;if(sig(z)!==s3)return;fit++;for(const alt of pools[hold])if(!z.includes(alt)){const whole=z.slice();whole.splice(hold,0,alt);if(sig(whole)===s)ext++}return}
 for(const k of pools[ids[z.length]])if(!z.includes(k))prefix(z.concat(k))}
 prefix([]);const h=[c,fit,ext].join(',');out.anonymousScenarioHistogram[h]=(out.anonymousScenarioHistogram[h]||0)+1;out.conditionCount++;out.allThreeAssignments+=c;out.structuralPrefixHits+=fit;out.prefixWithNoHeldExtension+=fit;out.remainingFourLabelChoices+=ext;
 }if(out.remainingFourLabelChoices!==0)throw Error('Expected C374 sanity');return out}),c377=(function offTopic(lines,names){
 const rows={H:new Map(),V:new Map()};for(const l of lines){const m=l.match(/^<f75r\.L\.(\d+);([HV])>\s*(.*)$/);if(!m)continue;let k=+m[1],b=rows[m[2]],word=m[3].replace(/\{[^{}]*\}/g,'').trim();if(b.has(k))throw Error('duplicate');const s=/^[a-z!]+=$/.test(word)&&/[a-z]/.test(word)?word.slice(0,-1).replace(/!/g,''):null;b.set(k,s)}
 if(rows.H.size!==7||rows.V.size!==7)throw Error('record count');const obs=[...rows.H].filter(([n,s])=>s&&s===rows.V.get(n)).sort((a,b)=>a[0]-b[0]).map(([,v])=>v);
 function count(w){const z={};for(const c of w)z[c]=(z[c]||0)+1;return z}const shp=w=>Object.values(count(w)).sort((a,b)=>a-b).join(',');
 const names0=[...new Set(names)],pools=obs.map(s=>names0.filter(t=>shp(t)===shp(s)));let all=0,fit=0,remaining=0,cut=false;
 const sig=ws=>[...new Set(ws.join(''))].map(c=>ws.map(w=>count(w)[c]||0).join(',')).sort().join('|'),s=sig(obs);
const o={conditionCount:0,totalAssignments:0,compatibleAssignments:0,subsetWithCompatibility:0,anonymousScenarioHistogram:{}};for(let i=0;i<obs.length;i++)for(let j=i+1;j<obs.length;j++){const q=sig([obs[i],obs[j]]);let total=0,fit=0;for(const a of pools[i])for(const b of pools[j])if(a!==b){total++;fit+=+(sig([a,b])===q)}o.conditionCount++;o.totalAssignments+=total;o.compatibleAssignments+=fit;o.subsetWithCompatibility+=+(fit>0);const k=total+','+fit;o.anonymousScenarioHistogram[k]=(o.anonymousScenarioHistogram[k]||0)+1;}return o});console.log(JSON.stringify({c374:c374(lines,names),c375:c375(lines,names),c376:c376(lines,names),c377:c377(lines,names)}));

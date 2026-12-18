'use strict'; const fs=require('node:fs'),{createHash}=require('node:crypto');if(process.argv.length!==3)throw Error('Use fixed MACER_JSON');
const bytes=fs.readFileSync(process.argv[2]);
if(bytes.length!==127299||createHash('sha256').update(bytes).digest('hex')!=='652b9ad8e415a1341b68cc40299c9f1eb881cb9894320a8801de7b726fcea2b6')throw Error('wrong Macer edition');
const words=s=>s.toLowerCase().normalize('NFD').replace(/\p{M}/gu,'').replace(/v/g,'u').replace(/j/g,'i').match(/[a-z]+/g)||[];
const rows=JSON.parse(bytes.toString('utf8')).chapters.map(ch=>words(ch.text.split('About this digital edition')[0]).slice(1));
const analyze=(function calibration(rows){
 if(!Array.isArray(rows)||rows.length!==77||rows.flat().length!==13901)throw Error('edition normalisation mismatch');
 const sig=w=>{const bag=new Map();for(let i=0;i<w.length;i++)for(const c of w[i]){if(!bag.has(c))bag.set(c,new Array(w.length).fill(0));bag.get(c)[i]++}return [...bag.values()].map(a=>a.join(',')).sort().join('|')};
 const extend=(w,k,c,d)=>{const r=[...w];r[k]=r[k].replace(c,'');r[d]+=c;return r};
 const fuse=(w,j)=>[...w.slice(0,j),w[j]+w[j+1],...w.slice(j+2)];
 function wrapped(w){if(w.length===1)return null;let j=Math.floor(w.length/2)-1;if(w[j+1].length>1)return extend(w,j+1,w[j+1][0],j);if(w[j].length>1)return extend(w,j,w[j].at(-1),j+1);return null}
 function repairs(w){const all=[sig(w)];for(let j=0;j<w.length-1;j++)for(const ban of [0,1]){const i=j+ban,d=j+1-ban;if(w[i].length>1)for(const c of new Set(w[i]))all.push(sig(extend(w,i,c,d)))}return [...new Set(all)]}
 const groups={};for(const n of [1,2,3,4,10]){
 const QS=[];const exact=new Map(),trim=Array.from({length:n-1},()=>new Map());let windows=0;
 function add(index,key,rec){let t=index.get(key);if(!t)index.set(key,t=[]);t.push(rec)}
 for(let k=0;k<rows.length;k++){const a=rows[k];if(a.length<n)continue;const source=a.slice(0,n),q=wrapped(source),res=Object.fromEntries('ENSM'.split('').map(k=>[k,new Set()]));let row={k,q,res};QS.push(row);
 add(exact,sig(source),res.E);if(q){add(exact,sig(q),res.N);add(exact,sig(q),res.M);for(const s of repairs(q))add(exact,s,res.S);for(let j=0;j<n-1;j++)add(trim[j],sig(fuse(q,j)),res.M)}
 }
 for(let k=0;k<rows.length;k++){const a=rows[k];for(let i=0;i+n<=a.length;i++){windows++;const w=a.slice(i,i+n),id=k*65536+i,base=exact.get(sig(w));if(base)for(const b of base)b.add(id);for(let j=0;j<n-1;j++){const z=trim[j].get(sig(fuse(w,j)));if(z)for(const b of z)b.add(id)}}}
 const out={windows,clean:QS.length,noisy:QS.filter(t=>t.q).length};
 for(const c of (n===1?'E':'ENSM')){let loc=[0,0,0,0,0],ch=[0,0,0,0,0];for(const r of QS){if(c!=='E'&&!r.q)continue;const a=r.res[c],p=a.has(r.k*65536),b=new Set([...a].map(x=>Math.floor(x/65536))),t=b.has(r.k);loc[p?(a.size===1?0:1):(a.size?2:3)]++;loc[4]+=a.size-Number(p);ch[t?(b.size===1?0:1):(b.size?2:3)]++;ch[4]+=b.size-Number(t);if((c==='E'||c==='S'||c==='M')&&!p)throw Error('must recover by construction')};out[c]={locations:loc,chapters:ch}}
 groups[n]=out
 }return groups});console.log(JSON.stringify(analyze(rows)));

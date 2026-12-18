'use strict'; const fs=require('node:fs'),{createHash}=require('node:crypto');if(process.argv.length!==3)throw Error('Use f075r_tr.txt');
const sha=s=>createHash('sha256').update(s,'utf8').digest('hex');
const rows=fs.readFileSync(process.argv[2],'utf8').replace(/^\uFEFF/,'').replace(/\r\n/g,'\n').replace(/\n$/,'').split('\n');
function canonical(lines){let rows=[],owner=false;for(const l of lines){if(/^\s*$/.test(l)||l.startsWith('#')){owner=false;continue}if(l.startsWith('<')){owner=false;const m=l.match(/^(<f75r\.([PL])\.\d+;[HV]>)(.*)$/);if(!m)continue;rows.push([m[1],m[3].trim()]);owner=m[2]==='P'}else if(owner)rows.push(['+',l.trim()])}return JSON.stringify(rows)+'\n'}


if(sha(canonical(rows))!=='371b6872f2f3336ee793620df1985e272f724273ba902e42900bad07e1a1098d')throw Error('f75r canonical numbered opening and continuation records differ');
const exact=(function compareRows(lines){if(lines.length!==385)throw Error('source dimensions');
 const split=(s)=>{let cleaned='',d=0;for(const c of s){if(c==='{'){if(!d)cleaned+='#';d++}else if(c==='}'){if(!d)return [];d--}else if(!d)cleaned+=c}return d?[]:cleaned.split('.').slice(1,-1).map(x=>/^[a-z]+$/.test(x)?x:null)};
 const series={H:new Map(),V:new Map()};let buf=null;
 for(const l of lines){if(l.startsWith('#')||/^\s*$/.test(l)){buf=null;continue}if(l.startsWith('<')){buf=null;const m=l.match(/^<f75r\.P\.(\d+);([HV])>\s*(.*)$/);if(!m)continue;const a=series[m[2]],n=+m[1];if(a.has(n))throw Error('dup');buf=[];a.set(n,buf);buf.push(split(m[3]))}else if(buf)buf.push(split(l))}
 if(series.H.size!==46||series.V.size!==46)throw Error('record counts');
 const cache=(fs,n)=>{let a=[];for(const f of fs)for(let k=0;k+n<=f.length;k++){const p=f.slice(k,k+n);if(p.every(Boolean))a.push(p)}return a};
 const key=ws=>{let m=new Map();for(let i=0;i<ws.length;i++)for(const c of ws[i]){let a=m.get(c);if(!a)m.set(c,a=Array(ws.length).fill(0));a[i]++}return [...m.values()].map(v=>v.join(',')).sort().join('|')};
 const fuse=(w,j)=>[...w.slice(0,j),w[j]+w[j+1],...w.slice(j+2)];
 function repairs(q){let s=new Set([key(q)]);for(let i=0;i<q.length;i++)for(const d of [i-1,i+1])if(d>=0&&d<q.length&&q[i].length>=2)for(const c of new Set(q[i])){let v=q.slice();v[i]=v[i].replace(c,'');v[d]+=c;s.add(key(v))}return [...s]}
 const out={};
 for(const n of [2,3,4,10]){
 const rows={};for(const [k,a]of Object.entries(series))rows[k]=new Map([...a].map(([i,fs])=>[i,cache(fs,n)]));
 let t={};for(const [h,v]of [['H','V'],['V','H']]){
 const index={L:new Map(),E:new Map(),M:Array.from({length:n-1},()=>new Map())};
 function add(m,k,i){let a=m.get(k);if(!a)m.set(k,a=new Set());a.add(i)}
 for(const [j,ls]of rows[v])for(const w of ls){add(index.L,w.join('.'),j);add(index.E,key(w),j);for(let z=0;z<n-1;z++)add(index.M[z],key(fuse(w,z)),j)}
 const sources=[...rows[h]].filter(([_,a])=>a.length),exposure=sources.filter(([i])=>rows[v].get(i)?.length).length;
 const summary={denominators:[sources.length,exposure,[...rows[v].values()].reduce((p,a)=>p+a.length,0),[...rows[v].values()].filter(a=>a.length).length],L:{all:[0,0,0,0,0],exposed:[0,0,0,0,0]},E:{all:[0,0,0,0,0],exposed:[0,0,0,0,0]},S:{all:[0,0,0,0,0],exposed:[0,0,0,0,0]},M:{all:[0,0,0,0,0],exposed:[0,0,0,0,0]}};
 function summarize(k,i,v){let g=rows[vv].get(i)?.length;let b=summary[k],pass=v.has(i),idx=pass?(v.size===1?0:1):(v.size?2:3),wrong=v.size-Number(pass);b.all[idx]++;b.all[4]+=wrong;if(g){b.exposed[idx]++;b.exposed[4]+=wrong}}
 const vv=v;for(const [i,ls]of sources){const q=ls[0],l=index.L.get(q.join('.'))||new Set(),e=index.E.get(key(q))||new Set(),s=new Set(),m=new Set(e);for(const k of repairs(q))for(const j of index.E.get(k)||[])s.add(j);for(let z=0;z<n-1;z++)for(const j of index.M[z].get(key(fuse(q,z)))||[])m.add(j);for(const [tag,bag]of [['L',l],['E',e],['S',s],['M',m]])summarize(tag,i,bag)}
 t[h+'>'+v]=summary}
 out[n]=t
 }return out});const flexible=(function compareRows(lines){if(lines.length!==385)throw Error('source dimensions');
 const split=(s)=>{let cleaned='',d=0;for(const c of s){if(c==='{'){if(!d)cleaned+='#';d++}else if(c==='}'){if(!d)return [];d--}else if(!d)cleaned+=c}return d?[]:cleaned.split('.').slice(1,-1).map(x=>/^[a-z]+$/.test(x)?x:null)};
 const series={H:new Map(),V:new Map()};let buf=null;
 for(const l of lines){if(l.startsWith('#')||/^\s*$/.test(l)){buf=null;continue}if(l.startsWith('<')){buf=null;const m=l.match(/^<f75r\.P\.(\d+);([HV])>\s*(.*)$/);if(!m)continue;const a=series[m[2]],n=+m[1];if(a.has(n))throw Error('dup');buf=[];a.set(n,buf);buf.push(split(m[3]))}else if(buf)buf.push(split(l))}
 if(series.H.size!==46||series.V.size!==46)throw Error('record counts');
 const cache=(fs,n)=>{let a=[];for(const f of fs)for(let k=0;k+n<=f.length;k++){const p=f.slice(k,k+n);if(p.every(Boolean))a.push(p)}return a};
 const key=ws=>{let m=new Map();for(let i=0;i<ws.length;i++)for(const c of ws[i]){let a=m.get(c);if(!a)m.set(c,a=Array(ws.length).fill(0));a[i]++}return [...m.values()].map(v=>v.join(',')).sort().join('|')};
 const fuse=(w,j)=>[...w.slice(0,j),w[j]+w[j+1],...w.slice(j+2)];
 function repairs(q){let s=new Set([key(q)]);for(let i=0;i<q.length;i++)for(const d of [i-1,i+1])if(d>=0&&d<q.length&&q[i].length>=2)for(const c of new Set(q[i])){let v=q.slice();v[i]=v[i].replace(c,'');v[d]+=c;s.add(key(v))}return [...s]}

 function maxMatch(w){
   let n=w.length,m=w[0].length,U=Array(n+1).fill(0),V=Array(m+1).fill(0),P=Array(m+1).fill(0),Way=Array(m+1).fill(0);
   for(let i=1;i<=n;i++){P[0]=i;let j0=0,min=Array(m+1).fill(Infinity),used=Array(m+1).fill(false);do{used[j0]=true;let i0=P[j0],delta=Infinity,j1=0;for(let j=1;j<=m;j++)if(!used[j]){let cost=-w[i0-1][j-1]-U[i0]-V[j];if(cost<min[j]){min[j]=cost;Way[j]=j0}if(min[j]<delta){delta=min[j];j1=j}}for(let j=0;j<=m;j++){if(used[j]){U[P[j]]+=delta;V[j]-=delta}else min[j]-=delta}j0=j1}while(P[j0]);do{let j1=Way[j0];P[j0]=P[j1];j0=j1}while(j0)}let v=0;for(let j=1;j<=m;j++)if(P[j])v+=w[P[j]-1][j-1];return v;
 }

 function distance(a,b){if(a.length!==b.length||a.some((w,i)=>w.length!==b[i].length))return null;const ax=[...new Set(a.join(''))],bx=[...new Set(b.join(''))],n=Math.max(ax.length,bx.length),w=Array.from({length:n},()=>Array(n).fill(0));for(let k=0;k<a.length;k++){for(let i=0;i<ax.length;i++){let ac=[...a[k]].filter(x=>x===ax[i]).length;if(ac)for(let j=0;j<bx.length;j++)w[i][j]+=Math.min(ac,[...b[k]].filter(y=>y===bx[j]).length)}}return a.join('').length-maxMatch(w)}
 const n=4,out={};const rows={};for(const[k,a]of Object.entries(series))rows[k]=new Map([...a].map(([i,f])=>[i,cache(f,n)]));
 for(const[aa,bb]of[['H','V'],['V','H']]){const sm={exposure:[0,0,0,0],E0:{all:[0,0,0,0,0],exposed:[0,0,0,0,0]},E1:{all:[0,0,0,0,0],exposed:[0,0,0,0,0]},M0:{all:[0,0,0,0,0],exposed:[0,0,0,0,0]},M1:{all:[0,0,0,0,0],exposed:[0,0,0,0,0]}};
 for(const[i,qw]of rows[aa]){if(!qw.length)continue;const q=qw[0],buckets={E0:new Set(),E1:new Set(),M0:new Set(),M1:new Set()};let hasEShape=false,hasMShape=false,exp=(rows[bb].get(i)?.length??0)>0;sm.exposure[0]++;sm.exposure[1]+=+exp;
 for(const[j,ts]of rows[bb])for(const v of ts){let d=distance(q,v),m=d;for(let k=0;k<n-1;k++){const dx=distance(fuse(q,k),fuse(v,k));if(dx!==null)m=m===null?dx:Math.min(m,dx)}if(j===i){hasEShape||=d!==null;hasMShape||=m!==null}if(d===0)buckets.E0.add(j);if(d!==null&&d<=1)buckets.E1.add(j);if(m===0)buckets.M0.add(j);if(m!==null&&m<=1)buckets.M1.add(j)}
 sm.exposure[2]+=+hasEShape;sm.exposure[3]+=+hasMShape;for(const[k,a]of Object.entries(buckets)){let pass=a.has(i),p=pass?(a.size===1?0:1):(a.size?2:3);sm[k].all[p]++;sm[k].all[4]+=a.size-Number(pass);if(exp){sm[k].exposed[p]++;sm[k].exposed[4]+=a.size-Number(pass)}}}
 out[aa+'>'+bb]=sm}
 return out});console.log(JSON.stringify({c341:exact(rows),c342:flexible(rows)}));

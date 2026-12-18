"use strict";
const fs=require("node:fs"),{createHash}=require("node:crypto");
if(process.argv.length!==3)throw Error("Usage: node replay.cjs /path/to/f075r_tr.txt");
const lines=fs.readFileSync(process.argv[2],"utf8").replace(/\r\n/g,"\n").replace(/\n$/,"").split("\n");
const digest=s=>createHash("sha256").update(s,"utf8").digest("hex");
function canonical(lines){return lines.map(s=>s.replace(/\r$/,"")).filter(l=>/^<f75r\.P\.\d+;[HC]>/.test(l)).map(l=>{const m=l.match(/^(<f75r\.P\.\d+;[HC]>)(.*)$/);return m[1]+m[2].trim()}).join("\n")+"\n"}
if(digest(canonical(lines))!=="79e3768ad9b73cb784a7cf26614c91b69aa751123c9bbe17b4c8a388bde3c9a3")throw Error("canonical numbered historical source record mismatch");
const us=["a","d","e","ee","iin","in","k","m","n","o","r","s","sh","y"];
if(digest(us.join("\n")+"\n")!=="b405d02806d77395d37f991ba26198148472a6813084ec04f3f3fcbf80d62b1c")throw Error("inventory mismatch");
function formula(w){if(/[^adekmnorsyih]/.test(w)||/(?<!s)h/.test(w))return 0;for(const m of w.matchAll(/i+/g)){if(m[0].length>2||w[m.index+m[0].length]!=='n')return 0}let q=1;for(const [run] of w.matchAll(/e+/g)){let a=1,b=1;for(let i=1;i<run.length;i++)[a,b]=[b,a+b];q*=b}return q}
function dp(w,us){const d=Array(w.length+1).fill(0);d[0]=1;for(let i=0;i<w.length;i++)if(d[i])for(const u of us)if(w.startsWith(u,i))d[i+u.length]+=d[i];return d[w.length]}
const evaluate=(function c290(lines, units) {
 if(!Array.isArray(lines)||lines.length!==385 || units.length!==14||new Set(units).size!==14||units.some(x=>!(/^[a-z]+$/.test(x))))throw Error("input");
 const st={H:{rows:0,malformed:0,keys:new Set(),ws:[]},C:{rows:0,malformed:0,keys:new Set(),ws:[]}};
 for(const l of lines){const h=l.match(/^<f75r\.P\.(\d+);([HC])>/);if(!h)continue;const z=st[h[2]],n=BigInt(h[1]).toString();if(z.keys.has(n))throw Error("duplicate");z.keys.add(n);z.rows++;
 let d=0,a="",bad=false;for(const c of l.slice(h[0].length)){if(c==="{"){if(!d)a+="#";++d}else if(c==="}"){if(!d){bad=true;break}--d}else if(!d)a+=c}if(bad||d){z.malformed++;continue}
 const ss=a.split(".");for(let i=1;i<ss.length-1;++i)if(/^[a-z]+$/.test(ss[i]))z.ws.push(ss[i]);
 }
 const ok=w=>{let d=new Array(w.length+1).fill(false);d[0]=true;for(let i=0;i<w.length;++i)if(d[i])for(const u of units)if(w.startsWith(u,i))d[i+u.length]=true;return d[w.length]};const count=ws=>{let a=[0,0,0,0];for(const w of ws){let f=ok(w),r=ok([...w].reverse().join(""));a[f?(r?0:1):(r?2:3)]++}return a};
 const out={};for(const [k,z] of Object.entries(st)){if(z.rows!==46)throw Error("records");let group=ws=>({occ:count(ws),types:count([...new Set(ws)])});out[k]={records:z.rows,bad:z.malformed,all:group(z.ws),g4:group(z.ws.filter(w=>w.length>=4))}}const countParses=words=>{let x=[0,0,0,0];for(const w of words){let ff=formula(w),dd=dp(w,units);if(ff!==dd)throw Error("closed-form parse count differs");if(dd){x[0]++;x[dd===1?1:2]++;x[3]=Math.max(x[3],dd)}}return x};const amb=Object.fromEntries(Object.entries(st).map(([k,z])=>[k,{occ:countParses(z.ws),types:countParses([...new Set(z.ws)])}]));return {coverage:out,segmentation:amb}
});
console.log(JSON.stringify(evaluate(lines,us)));

'use strict'
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto')
const hash=x=>crypto.createHash('sha256').update(x).digest('hex'),read=(...p)=>fs.readFileSync(path.join(__dirname,...p),'utf8')
const engine=(hash=>{
'use strict'
const ok=q=>{if(!q)throw Error('C205 consistency')},js=x=>JSON.stringify(x),sum=a=>a.reduce((x,y)=>x+y,0)
const upper=(n,c,a,k,p,j,u)=>Math.min(n,p+n-(c-a-k)+k+j+u)
function validate(s,r,l){
 ok(hash(s)==='ae81b570ced11d5371c30d5a84fe759c875cbab78efaddac5bd539561527c1aa')
 ok(hash(r)==='5ca314e1fdea95970ffbc62301b739ee26747bdf37879a4b39d858edd17ec16c')
 ok(hash(l)==='1a19ade936a9714cae28ca1d2b202dfe769cbb5b39efbc960ba45ec4f82033cd')
 const [start,profile]=s.trimEnd().split('\n').slice(2,4).map(JSON.parse),[[,items],demands]=r.trimEnd().split('\n').map(JSON.parse)
 const [,[z,i,c],starts]=JSON.parse(l.split('\n')[0])
 ok(z===i&&z===283&&c===276)
 let hist=items.W1[2],n=330
 ok(sum(hist)===359)
 const target=n-hist[0]
 let branches=[]
 for(let v of ['ZL','IT','RF']){
  let id=v+'L'+(v==='IT'?'I0':'Z0'),face=v+'LF0',g=start[id],t=start[face],m=profile[0][id],f=profile[0][face]
  ok(js(g.slice(0,3))==='[283,0,283]'&&js(t.slice(0,3))==='[23,0,23]')
  ok(js(starts[v].slice(0,4))==='[283,283,276,23]')
  ok(js(g.slice(3,6))===js(t.slice(3,6)))
  ok(m[3]===sum(m.slice(0,3))&&m[4]<=m[5]&&m[4]<=m[0]&&m[5]<=m[3])
  if(v!=='RF')ok(js(m.slice(0,4))===js(f.slice(0,4)))
  for(let w of ['S','V','U']){
   let m0=m[w==='S'?4:5],u=w==='U'?g[5]:0
   let rec=demands['W1'+v+(w==='U'?'U':'V')+'18'][2]
   ok(rec[0][0]===n&&rec[1][0]===target)
   branches.push([v,w,m0,u,target])
  }
 }
 return branches
}
function run(s,r,l){
 let branches=validate(s,r,l),ans=[]
 for(let row of branches){
  let [v,w,m,u,target]=row,grid=[]
  for(let [a,k]of [[0,0],[10,0],[0,7],[0,22]]){
   let extra=v==='RF'?7+a:0
   const hi=upper(330,276,a,k,m,extra,u)
   grid.push([a,k,hi,Math.max(0,target-hi)])
  }
  ans.push([...row,grid])
 }
 return js(ans)+'\n'
}
function tests(){
 let counts=Array(11).fill(0)
 // Two four-slot faces, arbitrary internal boundaries. Include blank slots.
 for(let s of ['aba#abbx','abababab','abbaabbb','abba#aba','a#abbbaa','ab#b#aaa','ba#abba#','##abba##','a_bb__a_','____aaab']){
  let slots=[...s].map(x=>x==='_'?'':x),n=slots.length
  for(let order of [0,1]){
   let a=order?[...slots.slice(4),...slots.slice(0,4)]:slots
   function parts(mask){
    let t=[]
    for(let i=0;i<n;i++)if(mask>>i&1)t.push(a[i]);else t[t.length-1]+=a[i]
    return t
   }
   function occ(s){let u=0;for(let j=0;j<s.length;j++)if(s.startsWith('ab',j)||s.startsWith('aba',j))u++;return u}
   let states=Array.from({length:256},(_,m)=>m%2?parts(m):null),sums=states.map(t=>t?sum(t.map(occ)):null)
   let good=states.map(t=>t&&[t.filter(x=>occ(x)).length,t.filter(x=>occ(x)||x.includes('#')).length])
   for(let orig=17;orig<256;orig+=2)if(orig&16){
    let b=states[orig].length,p=good[orig][0],same=sums[17]===sums[orig],u=a.filter(x=>x==='#').length
    for(let dest=1;dest<256;dest+=2){
     let size=states[dest].length,remain=states[dest&orig].length,k=dest&16?0:1,j=b-remain-k
     for(let unknown=0;unknown<2;unknown++){
      const x=good[dest][unknown],ud=unknown*u
      const generic=upper(size,b,j,k,p,j,ud)
      ok(x<=generic)
      counts[0]++
      if(k)counts[1]++
      if(j)counts[2]++
      if(same){
       const exact=upper(size,b,j,k,p,0,ud)
       ok(x<=exact)
       counts[3]++
       if(x===exact&&exact<size)counts[4]++
      }else if(x>upper(size,b,j,k,p,0,ud))counts[5]++
      if(k&&x>Math.min(size,p+size-remain+(same?0:j)+ud))counts[6]++
      if(unknown&&x>upper(size,b,j,k,p,j,0))counts[7]++
      if(size>b)counts[8]++
      if(order)counts[9]++
      if(s.includes('_'))counts[10]++
     }
    }
   }
  }
 }
 ok(counts.every(x=>x>0))
 return counts
}
return {run,tests,validate}
})(hash)
const mode=process.argv[2]
if(!['--toys','--full'].includes(mode))throw Error('use --toys or --full')
const a=engine.tests()
if(JSON.stringify(a)!=='[327680,163840,269360,133120,7248,12575,900,5912,95200,163840,65536]')throw Error('toy mismatch')
if(mode==='--toys')console.log('C205 synthetic checks OK')
else {
 const s=engine.run(read('..','c100-cohort','expected.jsonl'),read('..','c102-capacity','expected-b.jsonl'),read('..','c115-editorial','expected.jsonl'))
 if(hash(s)!=='c9ce9fccce42a480e85ec8ed6e919f697e3d286469385f504e88db5d62964bdc'||read('expected.jsonl')!==s)throw Error('C205 mismatch')
 console.log('C205 aggregate replay OK')
}

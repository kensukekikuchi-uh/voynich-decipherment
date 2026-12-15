// Max number of positions whose entire argument string maps to an extant Hebrew pair.
// Standard library only. Input consists entirely of numeric IDs. Witness rows for a query adjacent.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <iostream>
#include <vector>
#include <utility>
#include <chrono>
using namespace std;
using U=unsigned;
const int M=22;
int N,L,matched=0,lower=0,cap=0,best=-1;
long long nodes=0,total=0;
array<int,M> chosen{},answer{};
struct W{U sx,sy;array<unsigned char,M> t;int row;};
vector<W> records;
vector<int> work[23]; long long depths[23]{};
inline int idx(U bits){return __builtin_ctz(bits);}
inline int ones(U mask){return __builtin_popcount(mask);}
void improve(int val, U avail){
 if(val<=best)return;
 best=val;answer=chosen;
 for(int x=0;x<L;x++)if(!answer[x]){answer[x]=idx(avail)+1;avail&=avail-1;}
 assert(!avail);
 if(cap&&best>=cap){cerr<<"threshold witness "<<best<<"\n";exit(3);}
}
void visit(int depth,U freeX,U freeY){
 auto& a=work[depth];nodes++;depths[depth]++;total+=a.size();
 if((int)a.size()<=best)return;
 // Joint upper relaxation for one further sign. Rows not containing x are counted regardless of its image.
 int present[M]={}, support[M][M]={{}};
 int count=0,settled=0;U active=0;
 for(int i=0;i<(int)a.size();){
   int j=i+1;const W& w=records[a[i]];
   while(j<(int)a.size()&&records[a[j]].row==w.row)j++;
   count++;U required=w.sx&freeX;active|=required;
   if(!required)settled++;
   for(U c=required;c;c&=c-1){
     int x=idx(c);present[x]++;
     U to=0;
     for(int k=i;k<j;k++)to |= 1u<<records[a[k]].t[x];
     for(U r=to;r;r&=r-1)support[x][idx(r)]++;
   }
   i=j;
 }
 if(count<=best)return;
 if(settled>best)improve(settled,freeY);
 if(!active||count<=best)return;
 int branch=-1,loss=-1,mass=-1;
 for(U c=active;c;c&=c-1){
  int x=idx(c),hi=0;for(U r=freeY;r;r&=r-1)hi=max(hi,support[x][idx(r)]);
  if(count-present[x]+hi<=best)return;
  if(present[x]-hi>loss||(present[x]-hi==loss&&present[x]>mass)){
   branch=x;loss=present[x]-hi;mass=present[x];
  }
 }
 const int x=branch;U mask=1u<<x;
 pair<int,int> opts[M];int nr=0;
 for(U r=freeY;r;r&=r-1){
  int y=idx(r),ub=count-present[x]+support[x][y]; if(ub>best)opts[nr++]={ub,y};
 }
 sort(opts,opts+nr,greater<pair<int,int>>());
 for(int l=0;l<nr&&opts[l].first>best;l++){
  int y=opts[l].second;U dst=1u<<y;
  auto &child=work[depth+1];child.clear();int rowcount=0,prev=-1;
  for(int id:a){
   const W& w=records[id];
   if((w.sx&mask)?(w.t[x]!=y):bool(w.sy&dst))continue;
   child.push_back(id);
   if(w.row!=prev){rowcount++;prev=w.row;}
  }
  if(rowcount<=best)continue;
  chosen[x]=y+1;visit(depth+1,freeX^mask,freeY^dst);chosen[x]=0;
 }
}
int main(int argc,char**argv){
 ios::sync_with_stdio(false);cin.tie(nullptr);
 if(argc>1)matched=atoi(argv[1]);if(argc>2)lower=atoi(argv[2]);if(argc>3)cap=atoi(argv[3]);
 assert(cin>>N>>L);assert(1<=L&&L<=M&&N>0);
 for(int i=0;i<N;i++){
  int row,sel,q,n;assert(cin>>row>>sel>>q>>n);assert(row==i&&q<=L);
  int xx[M];U sm=0;
  for(int j=0;j<q;j++){assert(cin>>xx[j]);--xx[j];assert(xx[j]>=0&&xx[j]<L);sm|=1u<<xx[j];}
  assert(ones(sm)==q);
  for(int k=0;k<n;k++){
   W w{};w.sx=sm;w.row=row;
   for(int j=0;j<q;j++){int y;assert(cin>>y);assert(y>=1&&y<=L);--y;w.t[xx[j]]=y;w.sy|=1u<<y;}
   assert(ones(w.sy)==q);
   if(!matched||sel){work[0].push_back(records.size());records.push_back(w);}
  }
 }
 if(lower>0)best=lower-1;
 auto start=chrono::steady_clock::now();
 visit(0,(1u<<L)-1,(1u<<L)-1);
 double t=chrono::duration<double>(chrono::steady_clock::now()-start).count();
 cerr<<t<<" sec\n";cout<<best<<" "<<nodes<<" "<<total<<"\n";
 for(int i=0;i<L;i++)cout<<answer[i]<<" ";cout<<"\n";
 for(int i=0;i<=L;i++)cout<<depths[i]<<" ";cout<<"\n";
}

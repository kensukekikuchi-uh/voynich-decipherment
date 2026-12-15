// Exhaustive, exact masks. Integer-scaled n log2 n avoids accumulated float drift.
// Use only same-line links. Descending removal frequency minimizes toggles of frequent types.
#include <iostream>
#include <iomanip>
#include <vector>
#include <array>
#include <string>
#include <algorithm>
#include <cmath>
#include <cassert>
#include <numeric>
using namespace std;
using ll=long long;
const ll SCALE=100000000000LL;
const int K=23;
struct best_t{
  int deleted=0,pairs=0,mask=0;
  ll cost=-1;
  void tryit(int removed,int n,int m,ll c){
    if(n<1)return;
    __int128 diff=(__int128)c*pairs-(__int128)cost*n;
    if(cost<0||diff>0||(diff==0&&(removed<deleted||(removed==deleted&&m<mask)))){
      deleted=removed;pairs=n;mask=m;cost=c;
    }
  }
};
struct Search{
  int A, N,links=0;
  unsigned long long count=0,empty=0;
  array<int,6> limits{};
  array<best_t,6> best{};
  array<int,K> order{},leftfreq{};
  int joint[K][K]={};
  vector<int> x{0},left{0},right{0};
  array<vector<int>,K> byletter;
  vector<ll> increment;
  ll cost=0;
  inline void change(int i,int j,int d){
    if(!i||!j)return;
    int a=x[i],b=x[j];
    int &n=leftfreq[a],&m=joint[a][b];
    if(d>0)cost+=increment[++n]-increment[++m];
    else {assert(n>0&&m>0);cost+=increment[m--]-increment[n--];}
    links+=d;
  }
  inline void cut(int i){
    int a=left[i],b=right[i];
    change(a,i,-1);change(i,b,-1);change(a,b,1);
    if(a)right[a]=b;
    if(b)left[b]=a;
  }
  inline void restore(int i){
    int a=left[i],b=right[i];
    if(a)right[a]=i;
    if(b)left[b]=i;
    change(a,b,-1);change(a,i,1);change(i,b,1);
  }
  void walk(int k,int mask,int removed){
    if(k==A){
      count++;
      if(!links){empty++;return;}
      for(int t=5;t>=0&&removed<=limits[t];t--)best[t].tryit(removed,links,mask,cost);
      return;
    }
    int p=order[k];auto &v=byletter[p];
    walk(k+1,mask,removed);
    int savedlinks=links;ll savedcost=cost;
    for(int i:v)cut(i);
    walk(k+1,mask|(1<<p),removed+v.size());
    for(auto it=v.rbegin();it!=v.rend();it++)restore(*it);
    assert(savedlinks==links&&savedcost==cost);
  }
  void run(){
    if(!(cin>>A)||A<1||A>K)throw 1;
    string s;
    while(cin>>s){
      int prev=0;
      for(char c:s){
        int u=c-'a';if(u<0||u>=A)throw 2;
        int i=x.size();x.push_back(u);left.push_back(prev);right.push_back(0);
        if(prev)right[prev]=i;
        byletter[u].push_back(i);prev=i;
      }
    }
    N=x.size()-1;assert(N>1&&N<=100000);
    limits={0,N/20,N/10,N/5,N/3,N};
    increment.resize(N+1);ll last=0;
    for(int i=1;i<=N;i++){
      ll value=llround((long double)i*log2l((long double)i)*SCALE);
      increment[i]=value-last;last=value;
    }
    for(int i=1;i<=N;i++)change(i,right[i],1);
    assert(links>0);
    iota(order.begin(),order.end(),0);
    stable_sort(order.begin(),order.begin()+A,[&](int a,int b){return byletter[a].size()>byletter[b].size();});
    walk(0,0,0);
    assert(count==(1ULL<<A));
    cout<<N<<" "<<A<<" "<<count<<" "<<empty<<"\n";
    for(int t=0;t<6;t++){
      auto &z=best[t];
      cout<<limits[t]<<" "<<z.deleted<<" "<<z.mask<<" "<<z.pairs<<" "
          <<setprecision(16)<<((long double)z.cost/z.pairs/SCALE)<<"\n";
    }
  }
};
int main(){Search s;s.run();}


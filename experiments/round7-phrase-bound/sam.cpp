// Independent fixed-interval witness checker via incrementally built suffix automaton.
// Reads a comparator once, then queries [a,b), reverse flag. No sharing across ranges.
#include <algorithm>
#include <cassert>
#include <iostream>
#include <utility>
#include <vector>
using namespace std;
struct State{
 int link=-1,length=0;
 vector<pair<int,int>> arcs;
 int step(int x)const{for(auto z:arcs)if(z.first==x)return z.second;return -1;}
 void set(int x,int to){for(auto&z:arcs)if(z.first==x){z.second=to;return;}arcs.emplace_back(x,to);}
};
struct SAM{
 vector<State>v;int end=0;
 explicit SAM(int n){v.reserve(2*n+1);v.emplace_back();}
 void put(int c){
  int i=v.size();v.emplace_back();v[i].length=v[end].length+1;
  int p=end;end=i;
  while(p!=-1&&v[p].step(c)<0){v[p].set(c,i);p=v[p].link;}
  if(p==-1){v[i].link=0;return;}
  int q=v[p].step(c);if(v[q].length==v[p].length+1){v[i].link=q;return;}
  int j=v.size();v.push_back(v[q]);v[j].length=v[p].length+1;
  while(p!=-1&&v[p].step(c)==q){v[p].set(c,j);p=v[p].link;}
  v[i].link=v[q].link=j;
 }
};
int countz(const vector<int>&a){
 int n=a.size();SAM s(n);int z=0;
 for(int i=0;i<n;){
  int p=0,j=i;
  while(j<n){
   p=s.v[p].step(a[j]);if(p<0)break;
   j++;
  }
  if(j==i)j++;
  while(i<j)s.put(a[i++]);
  z++;
 }
 return z;
}
int main(){
 ios_base::sync_with_stdio(false);cin.tie(nullptr);
 int n,m;
 while(cin>>n>>m){
  assert(n>=0&&m>=0);vector<int>raw(n);
  for(int&c:raw)cin>>c;
  for(int i=0;i<m;i++){
   int a,b,rev;cin>>a>>b>>rev;assert(0<=a&&a<=b&&b<=n&&bool(cin));
   vector<int>frag(raw.begin()+a,raw.begin()+b);
   if(rev)reverse(frag.begin(),frag.end());
   cout<<countz(frag)<<'\n';
  }
 }
 return 0;
}

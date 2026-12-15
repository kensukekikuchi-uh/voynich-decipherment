// Certificate by partition of the set of permutations into disjoint cylinders.
// Fixed 1-origin array; no search heuristic from solve.cpp, no single-symbol support bound.
// At every split use most frequent remaining argument and ALL remaining target values.
// Stop only with strictly too few compatible positions, or no remaining constrained variable.
#include <array>
#include <algorithm>
#include <iostream>
#include <cstdlib>
#include <vector>
#include <cassert>
using namespace std;
struct image_t{
  int row;
  unsigned int domain;
  unsigned char map[23]; 
  unsigned char inverse[23];
};
static vector<image_t> raw;
static vector<int> possible[23];
static long long visits[23],below[23],equal_best[23];
static int target,M;
static void dfs(const int left,const unsigned source,const unsigned dest){
 visits[left]++;
 int freq[23]={};int prev=-1,cnt=0;
 const auto &a=possible[left];
 for(int q:a){
  const auto& r=raw[q];
  if(prev==r.row)continue;
  prev=r.row;cnt++;
  for(unsigned v=(r.domain&source);v;v-=v&(-v))freq[__builtin_ctz(v)]++;
 }
 if(cnt<target){below[left]++;return;}
 int next=int(max_element(freq+1,freq+M+1)-freq);
 if(freq[next]==0){
   if(cnt>target){cerr<<"unexpected superior completion at "<<left<<"\n";exit(37);}
   equal_best[left]++;return;
 }
 assert(left>0&&(source&(1u<<next)));
 for(unsigned to=dest;to;to&=to-1){
  unsigned y=__builtin_ctz(to);
  auto &child=possible[left-1];child.clear();
  for(int q:a){
   auto &r=raw[q];
   if((!r.map[next]||r.map[next]==y)&&(!r.inverse[y]||r.inverse[y]==next))child.push_back(q);
  }
  dfs(left-1,source&~(1u<<next),dest&~(1u<<y));
 }
}
int main(int argc,char**argv){
 ios::sync_with_stdio(false);cin.tie(nullptr);
 int n; if(argc!=2||!(cin>>n>>M))return 2;
 target=atoi(argv[1]);assert(M>0&&M<=22&&target>=0);
 for(int j=0;j<n;j++){
  int row,included,cols,choices;cin>>row>>included>>cols>>choices;
  assert(j==row);vector<int> domain(cols);
  for(auto &v:domain){cin>>v;assert(v>=1&&v<=M);}
  for(int c=0;c<choices;c++){
   image_t r={};r.row=row;
   for(int x:domain){
     int y;cin>>y;assert(y>=1&&y<=M&&r.map[x]==0&&r.inverse[y]==0);
     r.map[x]=y;r.inverse[y]=x;r.domain|=1u<<x;
   }
   possible[M].push_back(raw.size());raw.push_back(r);
  }
 }
 assert(cin);
 const unsigned all=(2u<<M)-2;
 dfs(M,all,all);
 for(int i=0;i<=M;i++)cout<<i<<" "<<visits[i]<<" "<<below[i]<<" "<<equal_best[i]<<"\n";
}

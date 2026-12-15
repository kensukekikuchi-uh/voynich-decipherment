#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <set>
#include <string>
#include <unordered_set>
#include <vector>

using namespace std;
struct Result {
 uint64_t count=0, tails=0;
 int longest=0;
 array<int,8> example{};
};
Result exhaustive(const string &A,const string &B,const string &C) {
 const int na=A.size(),nb=B.size(),nc=C.size();
 vector<vector<int>> ac(na+1,vector<int>(nc+1));
 vector<vector<int>> bc(nb+1,vector<int>(nc+1));
 int max_ac=0;
 for(int i=na-1;i>=0;--i) for(int j=nc-1;j>=0;--j)
   if (A[i]=='?' || A[i]==C[j]) max_ac=max(max_ac,ac[i][j]=1+ac[i+1][j+1]);
 for(int i=nb-1;i>=0;--i) for(int j=nc-1;j>=0;--j)
   if (B[i]==C[j]) bc[i][j]=1+bc[i+1][j+1];
 vector<vector<vector<int>>> occ(nc,vector<vector<int>>(max_ac+1));
 for(int a=0;a<na;++a) for(int c=0;c<nc;++c)
   for(int l=1;l<=ac[a][c];++l) occ[c][l].push_back(a);
 vector<vector<pair<int,int>>> cut2(nc);
 for(int c=2;c<nc;++c) for(int b=max(1,c-max_ac);b<c;++b)
   if(!occ[b][c-b].empty()) cut2[c].emplace_back(b,occ[b][c-b][0]+c-b);
 array<vector<int>,26> letter;
 for(int c=2;c<nc;++c) letter[C[c]-'a'].push_back(c);
 Result r;
 for(int f=5;f<=nc-2;++f) {
   unordered_set<uint64_t> tail;
   for(int j=2;j<=nb-5;++j) { // two preceding filler IDs, four matching IDs, one final filler
    for(int l6=1;l6<=min({max_ac,bc[j][f],nb-4-j,nc-1-f});++l6) {
      if(occ[f][l6].empty()) continue;
      const int g=f+l6, last6=occ[f][l6].back(), p3=j+l6;
      for (int c:letter[B[p3]-'a']) {
       if(c>f-3) break;
       if(cut2[c].empty()) continue;
       for(int l3=1;l3<=min({bc[p3][c],f-2-c,nb-3-p3});++l3) {
        const int d=c+l3, p7=p3+l3;
        for(int l7=1;l7<=min({bc[p7][g],nb-2-p7,nc-g});++l7) {
         if(last6<=l7+3 || l7>max_ac || occ[g][l7].empty()) continue;
         const int h=g+l7, p4=p7+l7;
         for(int l4=max(1,f-d-max_ac);l4<=min({bc[p4][d],f-1-d,nb-1-p4});++l4) {
          const int e=d+l4, l5=f-e;
          if(occ[e][l5].empty()) continue;
          const uint64_t key=(uint64_t(c)<<40)|(uint64_t(d)<<30)|(uint64_t(e)<<20)|(uint64_t(g)<<10)|uint64_t(h);
          if(!tail.insert(key).second) continue;
          ++r.tails;
          set<pair<int,int>> witnesses;
          for(int u:occ[e][l5]) {
            const int middle=u+l5, max1=min({c-1,max_ac,last6-1-middle-l7});
            if(max1<1) break;
            for (int l1=1;l1<=max1;++l1) {
              if (ac[middle+l1][g]<l7) continue;
              for(const auto [b,first2end]:cut2[c]) {
                const int a=b-l1;
                if(a<0 || first2end+1>u || ac[middle][a]<l1) continue;
                if(witnesses.emplace(a,b).second) {
                  ++r.count;
                  if(h-a>r.longest) {r.longest=h-a; r.example={a,b,c,d,e,f,g,h};}
                }
              }
            }
          }
         }
        }
       }
      }
    }
   }
 }
 return r;
}
int main() {
 ios::sync_with_stdio(false);
 string A,B,C;
 while(cin>>A>>B>>C) {
  if(C.size()>=1024 || C.find_first_not_of("abcdefghijklmnopqrstuvwxyz")!=string::npos ||
     B.find_first_not_of("abcdefghijklmnopqrstuvwxyz")!=string::npos) return 2;
  auto r=exhaustive(A,B,C);
  cout<<r.count<<' '<<r.longest<<' '<<r.tails;
  for(int e:r.example) cout<<' '<<e;
  cout<<endl;
 }
}

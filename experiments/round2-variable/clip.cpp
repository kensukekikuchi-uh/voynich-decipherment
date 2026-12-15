// Necessary bound for clipped left & right edges. The start may be either position 0 or 1.
// A final incomplete doublet is not charged. The intersection of the *types* from
// those two deterministic parses on a line is required in every solution. Unused de-facto
// heads are possible here; do not treat survivors alone as legitimate recovered tables.
#include <array>
#include <string>
#include <vector>
#include <bitset>
#include <algorithm>
#include <iostream>
using namespace std;
const string ABC="dseayqoirlnmfpktgchCQS";
const int R=22;
using B=bitset<R*(R+1)>;
using I=vector<int>;
B walk(const I &s, int mask, int pos) {
  B used;
  while (pos<(int)s.size()){
    int a=s[pos++];
    if(mask & (1<<a)){ if(pos==(int)s.size())break;used.set(R+a*R+s[pos++]);}
    else used.set(a);
  }
  return used;
}
int main(int argc,char **argv){
  int n=atoi(argv[1]),cap=atoi(argv[2]);string t;vector<I> rows;
  if(n>R||n<1)return 2;
  while(cin>>t){
    I seq;
    for(char c:t){int x=(int)ABC.find(c);if(x<0||x>=n)return 3;seq.push_back(x);}
    rows.push_back(seq);
  }
  if(rows.empty())return 4;
  stable_sort(rows.begin(),rows.end(),[](const I&a,const I&b){return a.size()>b.size();});
  for(int mask=0;mask<(1<<n);mask++){
    B must;
    for(const auto &s:rows){
      must|=walk(s,mask,0)&walk(s,mask,1);
      if((int)must.count()>cap)break;
    }
    if((int)must.count()<=cap)cout<<mask<<" "<<must.count()<<"\n";
  }
}

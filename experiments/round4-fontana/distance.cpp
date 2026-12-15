// Unit Levenshtein with '?' = one arbitrary sign and '*' = one or more sign(s).
#include <vector>
#include <string>
#include <algorithm>
#include <iostream>
#include <sstream>
using namespace std;
// '*' always consumes at least one symbol. Other signs may be deleted/inserted.
int D(const string &q,const string &p){
 const int m=p.size(); vector<int>a(m+1),b(m+1);
 for(int j=0;j<=m;++j)a[j]=j;
 for(char c:q){
  if(c=='*'){
   b[0]=100000;for(int j=1;j<=m;++j)b[j]=min(b[j-1],a[j-1]);
  }else{
   b[0]=a[0]+1;for(int j=1;j<=m;++j)b[j]=min(min(a[j]+1,b[j-1]+1),a[j-1]+int(c!='?'&&c!=p[j-1]));
  }
  a.swap(b);
 }
 return a[m];
}
int main(){
 string line;
 int n,start,correct,rounds;
 while(getline(cin,line)){
  istringstream data(line);data>>n>>start>>correct>>rounds;
  vector<string> pages(n);for(auto&p:pages)getline(cin,p);
  for(int r=0;r<rounds;++r){
   string q;getline(cin,q);int best=100000,gold=-1;
   for(int k=0;k<(r==0?n:start);++k){
    int d=D(q,pages[k]);if(r==0)cout<<d<<" ";if(k<start)best=min(best,d);if(k==correct)gold=d;
   }
   if(r)cout<<gold<<" "<<best;
   cout<<"\n";
  }
 }
}

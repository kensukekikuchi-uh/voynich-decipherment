// Exhaustive scan of prefix-code frontiers over a fixed 19-character input alphabet.
// For each mask the parse is unique: an expanded first glyph always consumes two.
// Every nonempty stream is included. No language model or target key is supplied.
#include <iostream>
#include <vector>
#include <string>
#include <array>
#include <algorithm>
#include <numeric>
#include <cstdint>
using namespace std;
const string raw="dseayqoirlnmfpktgch";
const int R=19;
using I=vector<int>;
int main(int argc,char **argv){
    int cap=(argc>1?stoi(argv[1]):23);
    vector<I> y; string s;
    while(cin>>s){
       I z;
       for(char x:s){auto k=raw.find(x);if(k==string::npos)return 2;z.push_back(int(k));}
       y.push_back(z);
    }
    if(y.empty())return 3;
    // Short streams first to expose a missing terminal transition as early as possible.
    stable_sort(y.begin(),y.end(),[](auto&a,auto&b){return a.size()<b.size();});
    int seen[R*(R+1)]={}; int bad=0,over=0,feas=0;
    for(int mask=0;mask<(1<<R);mask++){
        bool fail=false;int n=0,pairs=0,active=0,heads=0;
        for(auto &line:y){
            for(int j=0;j<(int)line.size();){
                int a=line[j++],id=a;
                heads|=1<<a;
                if((mask>>a)&1){
                    if(j==(int)line.size()){bad++;fail=true;break;}
                    id=R+a*R+line[j++];pairs++;active|=1<<a;
                }
                if(seen[id]!=mask+1){seen[id]=mask+1;n++;}
                if(n>cap){over++;fail=true;break;}
            }
            if(fail)break;
        }
        if(!fail){feas++;cout<<mask<<" "<<n<<" "<<pairs<<" "<<active<<" "<<heads<<'\n';}
    }
    if((bad+over+feas)!=(1<<R))return 4;
}

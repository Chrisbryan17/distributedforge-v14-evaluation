#define DF_NO_MAIN
#include "engine.cpp"
#include <cassert>
int main(){
 State s; s.alloc=1;
 Event e{{3,1},{1,0},{7,1}};
 auto r=service(s,e);
 assert(r.commits[0]==1 && r.commits[1]==0);
 assert(r.urgent[0]==1);
 assert(s.q[0][0][1]==3 && s.q[0][1][0]==0);
 assert(s.q[1][0][1]==1);
 assert(s.alloc==1);
 choose(s,2);
 Event f{{0,0},{0,0},{7,7}};
 auto x=service(s,f);
 assert(x.commits[0]==2 && x.commits[1]==1);
 assert(x.expired[0]==0 && x.expired[1]==0);
 assert(s.q[0][0][0]==1);
 Event z{{0,0},{0,0},{1,7}};
 auto y=service(s,z);
 assert(y.expired[0]==1 && y.commits[0]==0);
 assert(s.alloc==2);
 for(int n=0;n<100;n++){auto w=world(n);for(auto v:w){for(int k=0;k<2;k++)assert(v.normal[k]>=0&&v.normal[k]<=4&&v.urgent[k]>=0&&v.urgent[k]<=1);}}
}

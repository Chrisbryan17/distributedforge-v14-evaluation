#include <array>
#include <vector>
#include <algorithm>
#include <cstdint>
#include <cmath>
#include <fstream>
#include <iostream>
#include <iomanip>
#include <string>
using namespace std;
constexpr int T=48, NSTATE=5*5*3*3*5*5*3*4, K=3;
struct RNG{uint64_t x; uint64_t next(){x+=0x9e3779b97f4a7c15ULL;uint64_t z=x;z=(z^(z>>30))*0xbf58476d1ce4e5b9ULL;z=(z^(z>>27))*0x94d049bb133111ebULL;return z^(z>>31);}int draw(int n){return next()%n;}};
struct Event{array<int,2> normal,urgent,links;};
using World=array<Event,T>;
int countbits(int x){return __builtin_popcount((unsigned)x);}
constexpr int normalP[3][5]={{50,350,500,100,0},{0,150,450,350,50},{0,0,100,450,450}};
constexpr int urgentP[3]={150,300,550};
int level(int r,int k){return r==0?1:(r==k+1?2:0);}
int sample_normal(RNG&r,int l){int x=r.draw(1000);for(int n=0;n<5;n++){x-=normalP[l][n];if(x<0)return n;}return 4;}
Event event(RNG&r,int regime,array<int,2>&links){
 Event e;
 for(int k=0;k<2;k++){
  int l=level(regime,k);e.normal[k]=sample_normal(r,l);e.urgent[k]=r.draw(1000)<urgentP[l];
  for(int j=0;j<3;j++){int bit=1<<j;if(links[k]&bit){if(r.draw(1000)<(l==2?75:35))links[k]^=bit;}else if(r.draw(1000)<450)links[k]^=bit;}
  e.links[k]=links[k];
 }
 return e;
}
int transition(RNG&r,int reg){int d=r.draw(100);return d<86?reg:(reg+1+(d>=93))%3;}
World world(uint64_t seed){RNG r{seed};World w;int regime=r.draw(3);array<int,2> L{7,7};for(int t=0;t<T;t++){regime=transition(r,regime);w[t]=event(r,regime,L);}return w;}
struct State{int q[2][2][3]={};int b[3]={334,333,333};array<int,2> links{7,7};int alloc=2;};
struct Result{int reward=0;array<int,2> commits{},urgent{},expired{},urgent_expired{};};
void filter(State&s,Event const&e){
 int64_t weight[3]={},total=0;
 for(int r=0;r<3;r++){int64_t w=86*s.b[r]+7*(1000-s.b[r]);for(int k=0;k<2;k++){int l=level(r,k);w*=normalP[l][e.normal[k]];w/=10;w*=e.urgent[k]?urgentP[l]:1000-urgentP[l];w/=10;
  // link transitions supply public evidence too
  for(int j=0;j<3;j++){int bit=1<<j;int p=(s.links[k]&bit)?((e.links[k]&bit)?1000-(l==2?75:35):(l==2?75:35)):((e.links[k]&bit)?450:550);w=w*p/1000;}
 }weight[r]=w;total+=w;}
 if(total){int sum=0;for(int r=0;r<2;r++){s.b[r]=weight[r]*1000/total;sum+=s.b[r];}s.b[2]=1000-sum;}
 s.links=e.links;
}
Result service(State&s,Event const&e){
 Result r;filter(s,e);
 for(int k=0;k<2;k++){
  s.q[k][0][2]+=e.normal[k];s.q[k][1][1]+=e.urgent[k];
  int cap=countbits(e.links[k])>=2?(k==0?s.alloc:4-s.alloc):0;
  for(int d=0;d<3;d++)for(int c=1;c>=0;c--){int n=min(cap,s.q[k][c][d]);cap-=n;s.q[k][c][d]-=n;r.commits[k]+=n;r.urgent[k]+=(c?n:0);r.reward+=n*(c?10:4);}
  for(int c=0;c<2;c++){int n=s.q[k][c][0];r.expired[k]+=n;r.urgent_expired[k]+=(c?n:0);r.reward-=n*(c?12:5);for(int d=0;d<2;d++){s.q[k][c][d]=s.q[k][c][d+1];r.reward-=s.q[k][c][d];}s.q[k][c][2]=0;}
 }
 return r;
}
int choose(State&s,int a){int reward=a==s.alloc?0:-2;s.alloc=a;return reward;}
int pressure(State const&s,int k){return min(4,s.q[k][0][0]+s.q[k][0][1]+s.q[k][1][0]);}
int due(State const&s,int k){return min(2,s.q[k][0][0]+2*s.q[k][1][0]);}
int beliefbin(State const&s,int k){return min(4,s.b[k+1]/200);}
int stateid(State const&s){int z=pressure(s,0);z=z*5+pressure(s,1);z=z*3+due(s,0);z=z*3+due(s,1);z=z*5+beliefbin(s,0);z=z*5+beliefbin(s,1);z=z*3+s.alloc-1;z=z*4+2*(countbits(s.links[0])>=2)+(countbits(s.links[1])>=2);return z;}
int expectedN(int l){int n=0;for(int i=0;i<5;i++)n+=i*normalP[l][i];return n;}
int forecast(State const&s,int k){int n=0;for(int r=0;r<3;r++){int b=86*s.b[r]+7*(1000-s.b[r]);int l=level(r,k);n+=b*(expectedN(l)+urgentP[l]);}return n/100000;}
int heuristic(State const&s,int id){
 int best=1,bv=-10000000;
 for(int a=1;a<=3;a++){
  int v=0;
  for(int k=0;k<2;k++){int c=k==0?a:4-a;int q=pressure(s,k);int d=due(s,k);int f=forecast(s,k);int risk=countbits(s.links[k])>=2?10:5;
  // Integer max-weight, expected arrivals and departure urgency
  if(id==0)v+=risk*c*(q*100+120*d);
  if(id==1)v+=risk*(min(c*100,q*100+f)*100+min(c,d)*1800)-abs(c*100-q*100-f)*5;
  if(id==2)v+=risk*c*(q*90+120*d+f)-abs(c-2)*300;
  if(id==3)v+=risk*(min(c*100,q*100+f)*100+min(c,d)*1800)-abs(c*100-q*100-f)*5;
  }
  if(id==3&&a!=s.alloc)v-=18000;
  if(v>bv){bv=v;best=a;}
 }
 return best;
}
int sample_reg(RNG&r,State const&s){int x=r.draw(1000);return x<s.b[0]?0:(x<s.b[0]+s.b[1]?1:2);}
int mpc(State const&s,int horizon,int scenarios){
 int scores[3]={}; RNG rng{0x14cddeULL+uint64_t(stateid(s))*1777};
 for(int j=0;j<scenarios;j++){
  int reg=sample_reg(rng,s);auto links=s.links;vector<Event> ev;
  for(int h=0;h<horizon;h++){reg=transition(rng,reg);ev.push_back(event(rng,reg,links));}
  for(int a=1;a<=3;a++){State x=s;int val=choose(x,a);for(int h=0;h<horizon;h++){val+=service(x,ev[h]).reward;if(h+1<horizon)val+=choose(x,heuristic(x,1));}scores[a-1]+=val;}
 }
 return 1+int(max_element(scores,scores+3)-scores);
}
using Table=vector<array<float,3>>;
int greedy(Table const&q,State const&s){auto v=q[stateid(s)];return 1+int(max_element(v.begin(),v.end())-v.begin());}
int act(State const&s,int policy,Table const*q){if(policy<3)return policy+1;if(policy<7)return heuristic(s,policy-3);if(policy==7)return mpc(s,4,12);if(policy==8)return mpc(s,8,12);return greedy(*q,s);}
int episode(World const&w,int p,Table const*q=nullptr,ostream*out=nullptr){
 State s;int reward=0;
 for(int t=0;t<T;t++){auto r=service(s,w[t]);reward+=r.reward;int a=t<T-1?act(s,p,q):s.alloc;int cost=choose(s,a);reward+=cost;
 if(out){*out<<t<<','<<a<<','<<r.reward+cost<<','<<r.commits[0]<<','<<r.commits[1]<<','<<r.urgent[0]<<','<<r.urgent[1]<<','<<r.expired[0]<<','<<r.expired[1]<<','<<r.urgent_expired[0]<<','<<r.urgent_expired[1]<<','<<s.b[0]<<','<<s.b[1]<<','<<s.b[2]<<'\n';}}
 return reward;
}
#ifndef DF_NO_MAIN
int main(int argc,char**argv){
 if(argc<2)return 2;string mode=argv[1];
 if(mode=="train"){
  uint64_t ms=stoull(argv[2]),start=stoull(argv[3]);int n=stoi(argv[4]);RNG rng{ms};Table q(NSTATE),q2(NSTATE);vector<array<int,3>> visits(NSTATE);
  for(int i=0;i<n;i++){
   World w=world(start+i);State s;int oldid=-1,olda=0,cost=0;float eps=max(.025f,.35f*(1.f-float(i)/n));
   for(int t=0;t<T;t++){
    auto r=service(s,w[t]);int id=stateid(s);int a=1;float next=0;
    if(t+1<T){float bv=-1e9;for(int j=0;j<3;j++){float v=q[id][j]+q2[id][j];if(v>bv){bv=v;a=j+1;}}}
    if(oldid>=0){
     bool flip=rng.draw(2);auto& x=flip?q:q2;auto& y=flip?q2:q;int j=int(max_element(x[id].begin(),x[id].end())-x[id].begin());if(t+1<T)next=y[id][j];float alpha=.55f/pow(1.f+visits[oldid][olda]/35.f,.55f);x[oldid][olda]+=alpha*(cost+r.reward+.98f*next-x[oldid][olda]);visits[oldid][olda]++;
    }
    if(t+1<T){if(rng.draw(10000)<eps*10000)a=1+rng.draw(3);oldid=id;olda=a-1;cost=choose(s,a);}
   }
  }
  ofstream f(argv[5]);f<<NSTATE<<"\n";for(int i=0;i<NSTATE;i++){for(int a=0;a<3;a++)f<<llround(1000*(q[i][a]+q2[i][a]))<<(a==2?'\n':' ');}return 0;
 }
 if(mode=="diag"||mode=="eval"){
  int start=stoi(argv[2]),n=stoi(argv[3]);Table q,q2;
  if(mode=="eval"){for(int z=0;z<2;z++){ifstream f(argv[4+z]);int ns;f>>ns;if(ns!=NSTATE)return 3;auto&dest=z?q2:q;dest.resize(ns);for(auto&v:dest)for(auto&a:v)f>>a;}}
  cout<<"seed,constant1,constant2,constant3,maxweight,expected,forecast,hysteresis,mpc4,mpc8";
  if(mode=="eval")cout<<",rl1,rl2";else cout<<",oracle4";cout<<"\n";
  for(int i=0;i<n;i++){auto w=world(start+i);cout<<start+i;for(int p=0;p<9;p++)cout<<','<<episode(w,p);
   if(mode=="eval")cout<<','<<episode(w,9,&q)<<','<<episode(w,9,&q2);
   else{State s;int v=0;for(int t=0;t<T;t++){v+=service(s,w[t]).reward;if(t+1==T)break;int h=min(4,T-1-t),best=-10000000,ba=1;int plans=1;for(int j=0;j<h;j++)plans*=3;
    for(int plan=0;plan<plans;plan++){State x=s;int p=plan,val=0;for(int j=0;j<h;j++){int a=1+p%3;p/=3;val+=choose(x,a)+service(x,w[t+j+1]).reward;}if(val>best){best=val;ba=1+plan%3;}}
    v+=choose(s,ba);
   }cout<<','<<v;}
   cout<<'\n';cout.flush();
  }return 0;
 }
 if(mode=="trace"){int seed=stoi(argv[2]),p=stoi(argv[3]);Table q;if(p>=9){ifstream f(argv[4]);int ns;f>>ns;if(ns!=NSTATE)return 3;q.resize(ns);for(auto&v:q)for(auto&a:v)f>>a;}episode(world(seed),p,&q,&cout);return 0;}
 return 2;
}
#endif

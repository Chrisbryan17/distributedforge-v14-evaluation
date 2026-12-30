#define DF_NO_MAIN
#include "engine.cpp"
#include <chrono>
#include <sstream>
int main(int argc,char**argv){
 if(argc!=5)return 1;
 int start=stoi(argv[1]),n=stoi(argv[2]);Table q[2];for(int i=0;i<2;i++){ifstream f(argv[3+i]);int ns;f>>ns;if(ns!=NSTATE)return 3;q[i].resize(ns);for(auto&v:q[i])for(auto&a:v)f>>a;}
 ofstream traces("traces.csv");traces<<"seed,policy,t,action,reward,c0,c1,u0,u1,x0,x1,ux0,ux1,b0,b1,b2\n";
 for(int i=0;i<n;i++){auto w=world(start+i);for(int p=0;p<11;p++){ostringstream buf;episode(w,p,p<9?nullptr:&q[p-9],&buf);istringstream f(buf.str());string row;while(getline(f,row))traces<<start+i<<','<<p<<','<<row<<'\n';}}
 traces.close();
 ofstream timing("timing.csv");timing<<"policy,repeat,seconds,checksum\n";
 for(int repeat=0;repeat<5;repeat++)for(int p: {8,9,10}){int64_t sum=0;
 auto before=chrono::steady_clock::now();for(int i=0;i<n;i++)sum+=episode(world(start+i),p,p<9?nullptr:&q[p-9]);
 auto after=chrono::steady_clock::now();timing<<p<<','<<repeat<<','<<setprecision(12)<<chrono::duration<double>(after-before).count()<<','<<sum<<'\n';
 }
}

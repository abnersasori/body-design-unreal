// Mide un paso: cuantas veces aguanta con temblores nuevos y como es. mide pesos T n llega exc dobles
#include "Camina.h"
#include <cstdio>
#include <cstdlib>
#include <thread>
using namespace Camina;
struct R{FNota n;double lp[2]={},ap[2]={},ro[2]={},to[2]={},so[2]={};int np[2]={};};
int main(int c,char**a){ std::vector<double>x(2*NP,1.);int q=0;FILE*f=fopen(a[1],"r");for(;f&&q<2*NP;q++)if(fscanf(f,"%lf",&x[q])!=1)break;for(;q>=NP&&q<2*NP;q++)x[q]=x[q-NP]; const double T=atof(a[2]);const int N=atoi(a[3]); if(c>4){Dano.lado=0;Dano.llega=atof(a[4]);Dano.exc=atof(a[5]);if(c>6)Dano.mez=atof(a[6]);if(c>7)Cansadas=atof(a[7]);Dobles=true;}
 std::vector<R>r(N);std::vector<std::thread>h;for(int t=0;t<4;t++)h.emplace_back([&,t]{for(int i=t;i<N;i+=4){Azar_()=7777u+i*31337u;Cansa_()=Cansadas;FPiernas P;FMedula M;Carga(M,x.data());R&z=r[i];bool aire[2]={};int K=0;z.n=Anda(P,M,T,[&](int k,FPiernas&P,FMedula&){if(k<2000)return;K++;for(int s=0;s<2;s++){const bool ap=P.suelo[s][0].y+P.suelo[s][1].y>40;z.ap[s]+=ap;if(!ap){aire[s]=true;z.ro[s]=std::max(z.ro[s],P.Ang(s,1)*57.3);}else if(aire[s]){const double e=P.Tobillo(s).x-P.Tobillo(1-s).x;if(e>.1){z.lp[s]+=e;z.np[s]++;aire[s]=false;}}z.so[s]=std::max(z.so[s],P.F[s][SOL]);}});for(int s=0;s<2;s++){z.ap[s]*=100./std::max(1,K);z.lp[s]/=std::max(1,z.np[s]);}}});for(auto&t:h)t.join();
 int ok=0;double t=0,v=0,e=0,pu=0,tr=0;R m;for(auto&z:r){ok+=!z.n.cae;t+=z.n.t/N;v+=z.n.dist/z.n.t/N;e+=z.n.esf/N;pu+=z.n.punta/N;tr+=z.n.tronco/N*57.3;for(int s=0;s<2;s++){m.lp[s]+=z.lp[s]/N;m.ap[s]+=z.ap[s]/N;m.ro[s]+=z.ro[s]/N;m.so[s]+=z.so[s]/N;}}
 printf("%s: aguanta %d/%d (media %.1f s) v %.2f esf %.2f punta %.0f%% tronco %.0f | izq/der: paso %.2f/%.2f m apoyo %.0f/%.0f%% rodilla %.0f/%.0f soleo %.0f/%.0f N\n",a[1],ok,N,t,v,e,pu*100,tr,m.lp[0],m.lp[1],m.ap[0],m.ap[1],m.ro[0],m.ro[1],m.so[0],m.so[1]); }

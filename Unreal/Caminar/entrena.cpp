#include "Camina.h"
#ifdef _WIN32
#include <windows.h>
#else
#include <sys/resource.h>
#endif
#include <thread>
#include <atomic>
#include <random>
#include <numeric>
#include <chrono>
#include <cstdio>
#include <string>
#include <cstdlib>
using namespace Camina; typedef std::vector<double> V;
static void Eig(std::vector<V>A,std::vector<V>&B,V&d){const int n=(int)A.size();B.assign(n,V(n,0));for(int i=0;i<n;i++)B[i][i]=1;for(int it=0;it<30;it++){double o=0;for(int i=0;i<n;i++)for(int j=0;j<i;j++)o+=A[i][j]*A[i][j];if(o<1e-18)break;for(int p=0;p<n;p++)for(int q=p+1;q<n;q++){if(std::abs(A[p][q])<1e-15)continue;const double th=(A[q][q]-A[p][p])/(2*A[p][q]),t=(th>=0?1:-1)/(std::abs(th)+std::sqrt(th*th+1)),c=1/std::sqrt(t*t+1),s=t*c;for(int k=0;k<n;k++){const double a=A[k][p],b=A[k][q];A[k][p]=c*a-s*b;A[k][q]=s*a+c*b;}for(int k=0;k<n;k++){const double a=A[p][k],b=A[q][k];A[p][k]=c*a-s*b;A[q][k]=s*a+c*b;}for(int k=0;k<n;k++){const double a=B[k][p],b=B[k][q];B[k][p]=c*a-s*b;B[k][q]=s*a+c*b;}}}d.resize(n);for(int i=0;i<n;i++)d[i]=std::sqrt(std::max(1e-14,A[i][i]));}
// Prioridad mínima: puede correr horas sin estorbar a lo demás.
static void PrioridadBaja(){
#ifdef _WIN32
	SetPriorityClass(GetCurrentProcess(),IDLE_PRIORITY_CLASS);
#else
	setpriority(PRIO_PROCESS,0,19);
#endif
}
int main(int c,char**a){ PrioridadBaja(); const int sem=atoi(a[1]),hilos=atoi(a[2]); const double seg=atof(a[3]),T=atof(a[4]); double sg=atof(a[5]); const char* sal=a[6];
 if(c>8)Temblores=atoi(a[8]); if(c>11){Dano.lado=0;Dano.llega=atof(a[9]);Dano.exc=atof(a[10]);Dobles=atoi(a[11]);if(c>12)Dano.mez=atof(a[12]);} if(c>13)Cansadas=atof(a[13]); const int n=Dobles?2*NP:NP,la=32,mu=16; std::mt19937 g(sem); std::normal_distribution<double> N; V m(n,1.); if(c>7){FILE*f=fopen(a[7],"r");if(f){int q=0;for(;q<n;q++)if(fscanf(f,"%lf",&m[q])!=1)break;for(;q>=NP&&q<n;q++)m[q]=m[q-NP];fclose(f);}}
 V w(mu);double sw=0,s2=0;for(int i=0;i<mu;i++)sw+=w[i]=std::log(mu+.5)-std::log(i+1.);for(double&x:w){x/=sw;s2+=x*x;}const double me=1/s2,cc=(4+me/n)/(n+4+2*me/n),cs=(me+2)/(n+me+5),c1=2/((n+1.3)*(n+1.3)+me),cm=std::min(1-c1,2*(me-2+1/me)/((n+2.)*(n+2)+me)),dm=1+2*std::max(0.,std::sqrt((me-1)/(n+1))-1)+cs,ch=std::sqrt((double)n)*(1-1./(4*n)+1./(21.*n*n));
 std::vector<V>C(n,V(n,0)),B;for(int i=0;i<n;i++)C[i][i]=1;V d(n,1),pc(n,0),ps(n,0);Eig(C,B,d);double mejor=1e9;V mx=m;auto t0=std::chrono::steady_clock::now();auto Seg=[&]{return std::chrono::duration<double>(std::chrono::steady_clock::now()-t0).count();};
 int gen=0;for(;Seg()<seg;gen++){std::vector<V>x(la),y(la);std::vector<FNota>r(la);for(int i=0;i<la;i++){V z(n);for(double&q:z)q=N(g);y[i].assign(n,0);for(int k=0;k<n;k++)for(int j=0;j<n;j++)y[i][k]+=B[k][j]*d[j]*z[j];x[i]=m;for(int k=0;k<n;k++)x[i][k]+=sg*y[i][k];}
  std::atomic<int>q{0};std::vector<std::thread>h;for(int t=0;t<hilos;t++)h.emplace_back([&]{for(int i;(i=q++)<la;){r[i]=Anda(x[i].data(),T);double neg=0;for(double v:x[i])neg+=std::max(0.,-v);r[i].J+=5*neg;}});for(auto&t:h)t.join();
  std::vector<int>o(la);std::iota(o.begin(),o.end(),0);std::sort(o.begin(),o.end(),[&](int p,int q){return r[p].J<r[q].J;});if(r[o[0]].J<mejor){mejor=r[o[0]].J;mx=x[o[0]];FILE*f=fopen(sal,"w");for(double v:mx)fprintf(f,"%.6f\n",std::max(0.,v));fclose(f);}
  V yw(n,0);for(int i=0;i<mu;i++)for(int k=0;k<n;k++)yw[k]+=w[i]*y[o[i]][k];for(int k=0;k<n;k++)m[k]+=sg*yw[k];V z(n,0);for(int j=0;j<n;j++){double v=0;for(int k=0;k<n;k++)v+=B[k][j]*yw[k];z[j]=v/d[j];}double np=0;for(int k=0;k<n;k++){double v=0;for(int j=0;j<n;j++)v+=B[k][j]*z[j];ps[k]=(1-cs)*ps[k]+std::sqrt(cs*(2-cs)*me)*v;np+=ps[k]*ps[k];}np=std::sqrt(np);const bool hs=np/std::sqrt(1-std::pow(1-cs,2.*(gen+1)))<(1.4+2./(n+1))*ch;for(int k=0;k<n;k++)pc[k]=(1-cc)*pc[k]+(hs?std::sqrt(cc*(2-cc)*me)*yw[k]:0);
  for(int i=0;i<n;i++)for(int j=0;j<=i;j++){double v=0;for(int k=0;k<mu;k++)v+=w[k]*y[o[k]][i]*y[o[k]][j];C[i][j]=C[j][i]=(1-c1-cm)*C[i][j]+c1*pc[i]*pc[j]+cm*v;}sg*=std::exp(cs/dm*(np/ch-1));sg=std::min(sg,.6);Eig(C,B,d);const FNota&b=r[o[0]];if(gen%5==0){printf("s%d g%d %.0fs J %.1f mejor %.1f | t %.1f pasos %d v %.2f esf %.2f punta %.2f tronco %.2f tope %.0f sg %.3f\n",sem,gen,Seg(),b.J,mejor,b.t,b.pasos,b.vel,b.esf,b.punta,b.tronco,b.tope,sg);fflush(stdout);}}
 {std::string q=std::string(sal)+".media";FILE*f=fopen(q.c_str(),"w");for(double v:m)fprintf(f,"%.6f\n",std::max(0.,v));fclose(f);} FNota b=Anda(mx.data(),T);printf("FIN s%d gen %d mejor %.1f: t %.1f pasos %d v %.2f esf %.2f punta %.2f tronco %.2f tope %.0f %s\n",sem,gen,mejor,b.t,b.pasos,b.vel,b.esf,b.punta,b.tronco,b.tope,b.cae?"cae":"ANDA"); }

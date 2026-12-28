// Que musculo tira en cada decima del ciclo (de talon a talon), % de su fuerza, media de los pasos. ciclo pesos llega exc
#include "Camina.h"
#include <array>
#include <cstdio>
#include <cstdlib>
using namespace Camina;
int main(int c,char**a){std::vector<double>x(2*NP,1.);int q=0;FILE*f=fopen(a[1],"r");for(;q<2*NP;q++)if(fscanf(f,"%lf",&x[q])!=1)break;for(;q>=NP&&q<2*NP;q++)x[q]=x[q-NP];Dano.lado=0;Dano.llega=atof(a[2]);Dano.exc=atof(a[3]);if(c>4)Dano.mez=atof(a[4]);Dobles=true;
 double B[2][10][NM+4]={};int nc[2]={};double dur=0;for(int i=0,ok=0;i<16&&ok<4;i++){Azar_()=7777u+i*31337u;FPiernas P;FMedula M;Carga(M,x.data());std::vector<std::array<float,NM+4>>v[2];std::vector<int>g[2];int ai[2]={};FNota n=Anda(P,M,14,[&](int k,FPiernas&P,FMedula&){for(int s=0;s<2;s++){std::array<float,NM+4>r;for(int m=0;m<NM;m++)r[m]=float(100*P.F[s][m]/Tab[m].F);r[NM]=float(P.Ang(s,0)*57.3);r[NM+1]=float(P.Ang(s,1)*57.3);r[NM+2]=float(P.Ang(s,2)*57.3);const double N=P.suelo[s][0].y+P.suelo[s][1].y;r[NM+3]=float(N/7.85);v[s].push_back(r);if(N<40)ai[s]++;else{if(ai[s]>150&&k>3000)g[s].push_back(k);ai[s]=0;}}});if(n.cae)continue;ok++;
  for(int s=0;s<2;s++)for(size_t j=0;j+1<g[s].size();j++){const int L=g[s][j+1]-g[s][j];if(L<700||L>2200)continue;nc[s]++;if(!s)dur+=L*.001;for(int t=0;t<L;t++)for(int m=0;m<NM+4;m++)B[s][t*10/L][m]+=v[s][g[s][j]+t][m]*10./L;}}
 const char*N[NM+4]={"gluteo","psoas","recto","isquios","vastos","gemelo","soleo","tibial","CADERA","RODILLA","TOBILLO","PESO %"};printf("%s ciclo %.2f s\n",a[1],dur/std::max(1,nc[0]));for(int s=0;s<2;s++){printf("lado %d, %d pasos\n",s,nc[s]);for(int m=0;m<NM+4;m++){printf("%-8s",N[m]);for(int b=0;b<10;b++)printf("%5.0f",B[s][b][m]/std::max(1,nc[s]));printf("\n");}}}

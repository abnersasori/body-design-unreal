// Vuelca un paseo a 60 por segundo: tronco, muslo/cana/pie izq y der (rad), peso en talon y punta de cada pie, fuerza de los 16 musculos (0 a 1), caido
#include "Camina.h"
#include <array>
#include <cstdio>
#include <cstdlib>
using namespace Camina;
int main(int c,char**a){std::vector<double>x(2*NP,1.);int q=0;FILE*f=fopen(a[1],"r");for(;q<2*NP;q++)if(fscanf(f,"%lf",&x[q])!=1)break;for(;q>=NP&&q<2*NP;q++)x[q]=x[q-NP];Dano.lado=0;Dano.llega=atof(a[2]);Dano.exc=atof(a[3]);Dobles=true;const double T=atof(a[4]);const bool cae=atoi(a[5]);if(c>6)Dano.mez=atof(a[6]);
 for(int i=0;i<24;i++){Azar_()=7777u+i*31337u;FPiernas P;FMedula M;Carga(M,x.data());std::vector<std::array<double,28>>v;auto G=[&](FPiernas&P){std::array<double,28>r{};for(int j=0;j<7;j++)r[j]=P.q[2+j];for(int s=0;s<2;s++)for(int k=0;k<2;k++)r[7+2*s+k]=P.suelo[s][k].y;for(int s=0;s<2;s++)for(int m=0;m<NM;m++)r[11+8*s+m]=P.F[s][m]/Tab[m].F;r[27]=P.caido;v.push_back(r);};
  FNota n=Anda(P,M,T,[&](int k,FPiernas&P,FMedula&){if(k%16==0)G(P);}); if(n.cae!=cae)continue; if(cae)for(int k=0;k<4500;k++){for(int s=0;s<2;s++)for(int m=0;m<NM;m++)P.pide.a[s][m]=std::max(.02,P.pide.a[s][m]*.995);P.Paso(.001);if(k%16==0)G(P);} for(auto&r:v){for(double d:r)printf("%.4f ",d);printf("\n");}return 0;}return 1;}

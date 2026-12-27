#include "Camina.h"
#include <cstdio>
#include <cstdlib>
using namespace Camina;
int main(int c,char**a){std::vector<double>x(2*NP,1.);int q=0;FILE*f=fopen(a[1],"r");for(;q<2*NP;q++)if(fscanf(f,"%lf",&x[q])!=1)break;for(;q>=NP&&q<2*NP;q++)x[q]=x[q-NP];Dano.lado=0;Dano.llega=atof(a[2]);Dano.exc=atof(a[3]);if(c>4)Dano.mez=atof(a[4]);Dobles=true;int ok=0;for(int i=0;i<12&&ok<3;i++){Azar_()=7777u+i*31337u;FPiernas P;FMedula M;Carga(M,x.data());std::vector<float>v;FNota n=Anda(P,M,12,[&](int k,FPiernas&P,FMedula&){if(k<3000||k%10)return;for(int s=0;s<2;s++)for(int m=0;m<NM;m++)v.push_back((float)P.m[s][m].act);});if(n.cae)continue;ok++;for(size_t j=0;j<v.size();j++)printf("%.4f%c",v[j],j%16==15?'\n':' ');}}

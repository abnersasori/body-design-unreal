#include "Camina.h"
#include <cstdio>
#include <cstdlib>
#include <chrono>
using namespace Camina;
int main(int c,char**a){ double x[NP];for(double&v:x)v=1; if(c>1){FILE*f=fopen(a[1],"r");for(double&v:x)if(!f||fscanf(f,"%lf",&v)!=1)break;} const double T=c>2?atof(a[2]):1.5; const int cada=c>3?atoi(a[3]):60; FPiernas P;FMedula M;for(int k=0;k<NP;k++)M.p[k]=Ini[k]*x[k]; auto t0=std::chrono::steady_clock::now();
 FNota n=Anda(P,M,T,[&](int k,FPiernas&P,FMedula&M){if(k%cada==0){printf("%.2f vx %.2f y %.2f tr %3.0f |",k*.001,P.VCentro().x,P.q[1],-P.q[2]*57.3);for(int s=0;s<2;s++){printf(" c%3.0f r%3.0f t%3.0f N%4.0f/%4.0f",P.Ang(s,0)*57.3,P.Ang(s,1)*57.3,P.Ang(s,2)*57.3,P.suelo[s][0].y,P.suelo[s][1].y);printf(" [");for(int m=0;m<NM;m++)printf("%2.0f ",P.F[s][m]/Tab[m].F*100);printf("] |");}printf("\n");}});
 printf("t %.2f pasos %d v %.2f %s; maquina %.2f s\n",n.t,n.pasos,n.vel,n.cae?"cae":"ANDA",std::chrono::duration<double>(std::chrono::steady_clock::now()-t0).count()); }

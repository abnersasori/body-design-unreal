// La médula que camina: una red pequeña que va de los sensores de la pierna (fuerza del tendón, largo de la fibra, giro del tronco, peso)
// a los 8 músculos. Dos juegos de pesos por pierna, apoyo y vuelo, y el suelo decide cuál manda. No hay reloj ni movimiento grabado.
// Punto de partida de los pesos: Geyer y Herr 2010 [GH]. Los pesos se aprenden (entrena.cpp).
#pragma once
#include "Esqueleto.h"
#include <vector>
namespace Camina
{
using namespace Esqueleto;
enum EP { A_SOL,G_SOL,A_TA,G_TA,L_TA,G_TASOL,A_GAS,G_GAS,A_VAS,G_VAS,G_ROD,F_ROD,K_PESO,A_CAD,KP_GLU,KP_HAM,KP_HFL,KD_CAD,T_REF,D_CAD, V_HFL,L_HFL,G_HAMHFL,L_HAM,K_LEAN,G_HAM,G_GLU,A_VUE,G_RF,L_RF,A_RF,K_PIE,PRE_V,PRE_G,DOBLA,T_V,T_S,T_G,NP };
static const char* const Nom[NP]={"tono soleo","fuerza soleo","tono tibial","largo tibial","umbral tibial","soleo frena tibial","tono gemelo","fuerza gemelo","tono vastos","fuerza vastos","rodilla estirada frena vastos","umbral rodilla","peso del otro lado","tono cadera","tronco a gluteo","tronco a isquios","tronco a psoas","giro del tronco","inclinacion","empuje de cadera al despegar","largo psoas","umbral psoas","isquios frenan psoas","umbral isquios","tronco a psoas en vuelo","fuerza isquios","fuerza gluteo","tono en vuelo","recto en vuelo","umbral recto","tono recto","velocidad a colocar el pie","muslo antes de pisar","gluteo antes de pisar","isquios doblan la rodilla al despegar","arranque vastos","arranque soleo","arranque gluteo"};
static const double Ini[NP]={.01,1.2,.01,1.1,.71,.3,.01,1.1,.09,1.15,2,.17,1.2,.05,1.3,1.9,1.9,.25,.105,.25,.35,.6,4,.85,1.15,.65,.4,.01,.3,.9,.02,.1,2,1,.2,.3,.25,.2};
struct FSen { double F[2][NM],l[2][NM],k[2],wk[2],tr,wt,N[2],x[2],vx; };
struct FMedula
{
	double p[NP], pm[NP]; int lado=-1; std::vector<FSen> h=std::vector<FSen>(64); int i=0; bool lleno=false; double S[2][NM]={}; double llega[2]={1,1};   // llega: parte de la orden del cerebro que llega a cada lado
	double mez[2]={0,0};   // control por separado perdido (0 a 1): esa parte de la orden ya no va a cada músculo sino al grupo entero, estirar o doblar
	double exc[2]={1,1};   // cuánto exagera el reflejo de estiramiento (espasticidad)
	FMedula(){for(int k=0;k<NP;k++)p[k]=pm[k]=Ini[k];}   // pm: los pesos del lado dañado, si lado es 0 o 1
	const FSen& D(int ms) const {return h[(i-ms+64*4)%64];}
	void Paso(FPiernas&P)
	{
		FSen z; for(int s=0;s<2;s++){for(int k=0;k<NM;k++){z.F[s][k]=P.F[s][k]/Tab[k].F;z.l[s][k]=P.m[s][k].lf;}z.k[s]=P.Ang(s,1);z.wk[s]=P.Vel(s,1);z.N[s]=(P.suelo[s][0].y+P.suelo[s][1].y)/(Masa*Gr);z.x[s]=P.Tobillo(s).x-P.q[0];} z.tr=-P.q[2];z.wt=-P.v[2];z.vx=P.v[0];
		i=(i+1)%64; h[i]=z; if(!lleno){for(auto&a:h)a=z;lleno=true;}
		const FSen&t=D(35),&r=D(20),&c=D(10);   // tobillo, rodilla y cadera: ida y vuelta del nervio a la médula, ms [s]
		auto M=[](double a){return std::max(0.,a);};
		for(int s=0;s<2;s++)
		{
			const double*pe=s==lado?pm:p; const int o=1-s; const bool ap=t.N[s]>.04, dos=ap&&t.N[o]>.04, atras=dos&&c.x[s]<c.x[o]; double u[NM]={}; const double e=exc[s];
			const double inc=pe[KP_GLU]*0+(c.tr-pe[T_REF]), g=pe[KD_CAD]*c.wt;
			u[TA]=pe[A_TA]+pe[G_TA]*M(t.l[s][TA]-pe[L_TA]);
			if(ap){
				const double w=std::min(1.2,t.N[s]);
				u[SOL]=pe[A_SOL]+e*pe[G_SOL]*t.F[s][SOL]; u[GAS]=pe[A_GAS]+e*pe[G_GAS]*t.F[s][GAS]; u[TA]-=pe[G_TASOL]*t.F[s][SOL];
				u[VAS]=pe[A_VAS]+e*pe[G_VAS]*r.F[s][VAS]-(r.k[s]<pe[F_ROD]&&r.wk[s]<0?pe[G_ROD]*(pe[F_ROD]-r.k[s]):0); u[RF]=pe[A_RF];
				u[GLU]=pe[A_CAD]+w*M(pe[KP_GLU]*inc+g); u[HAM]=pe[A_CAD]+w*M(pe[KP_HAM]*inc+g); u[HFL]=pe[A_CAD]+w*M(-pe[KP_HFL]*inc-g);
				if(atras){u[VAS]-=pe[K_PESO]*t.N[o]; u[GLU]-=pe[D_CAD]; u[HFL]+=pe[D_CAD]; u[RF]+=pe[D_CAD]*.3;}
			} else {
				u[SOL]=u[GAS]=u[VAS]=pe[A_VUE]; u[RF]=pe[A_VUE]+pe[G_RF]*M(c.l[s][RF]-pe[L_RF]);
				u[HFL]=pe[A_VUE]+pe[G_HFL_()]*M(c.l[s][HFL]-pe[L_HFL])-pe[G_HAMHFL]*M(c.l[s][HAM]-pe[L_HAM])+pe[K_LEAN]*inc+pe[K_PIE]*(c.vx-1.2); u[HAM]=pe[A_VUE]+pe[G_HAM]*c.F[s][HAM]; u[GLU]=pe[A_VUE]+pe[G_GLU]*c.F[s][GLU];
				{const double pre=M(c.l[s][HAM]-pe[L_HAM]);u[VAS]+=pe[PRE_V]*pre;u[GLU]+=pe[PRE_G]*pre;if(c.x[s]<0)u[HAM]+=pe[DOBLA]*M(.8-r.k[s]);}
				if(e>1){u[SOL]+=(e-1)*.4*M(t.l[s][SOL]-.8);u[VAS]+=(e-1)*.4*M(r.l[s][VAS]-1);}
			}
			if(mez[s]>0){ static const int gr[NM]={0,1,0,1,0,0,0,1};   // estiran: glúteo, recto, vastos, gemelo, sóleo; doblan: psoas, isquios, tibial
				double m[2]={},n[2]={}; for(int k=0;k<NM;k++){u[k]=std::max(.01,std::min(1.,u[k]));m[gr[k]]+=u[k];n[gr[k]]++;} for(int k=0;k<NM;k++)u[k]+=mez[s]*(m[gr[k]]/n[gr[k]]-u[k]); }
			for(int k=0;k<NM;k++){S[s][k]=std::max(.01,std::min(1.,u[k]))*llega[s];P.pide.a[s][k]=S[s][k];}
		}
	}
	static constexpr int G_HFL_(){return V_HFL;}
};
inline bool trampa=true; inline double Cansadas=0; inline double&Cansa_(){thread_local double c=0;return c;}   // con cuánto cansancio arranca, 0 a 1: a 1 cada fibra tira una quinta parte menos
inline unsigned&Azar_(){thread_local unsigned a=0;return a;}
inline void Arranca(FPiernas&P,double v,const double*pp)   // a mitad de un paso: la izquierda apoyada, la derecha delante, ya en marcha
{
	P.Inicia(); for(auto&f:P.m)for(auto&m:f){m.sem+=Azar_();m.precio=.5;m.alarga=.3;for(auto&u:m.u){u.g.calma=.5;const double c=Cansa_();if(c>0){u.g.lac=1+14*c;u.g.pcr=u.g.pcr0*(1-.6*c);u.an=u.g.Animo()*u.g.Paga();}}}   // a paso tranquilo el aire alcanza y no se junta lactato; en una persona sana el umbral anda por la mitad de su tope [s]. precio y alarga: puestos para que el total se acerque a lo medido, 2,4 +- 0,4 J por kilo y metro (Das Gupta 2019, a 1,2 m/s); el reparto entre los dos es supuesto
	 P.Pon(.1,0,0); P.q[2]=-.1; P.q[3]=.02;P.q[4]=-.08;P.q[5]=0; P.q[6]=.42;P.q[7]=.02;P.q[8]=.05; P.q[1]=0; P.q[1]=.08-P.Tobillo(0).y-.004;
	 
	double p[NJ]; for(int s=0;s<2;s++)for(int k=0;k<NM;k++){const double l=Largo(k,P.Ang(s,0),P.Ang(s,1),P.Ang(s,2),p);for(auto&u:P.m[s][k].u)u.lc=std::max(.5*Tab[k].lopt,std::min(1.5*Tab[k].lopt,l));}
	// los músculos ya vienen tensos: se le sostiene 0,25 s con la orden de media zancada, y se suelta en marcha
	for(double&w:P.v)w=0; double a[2][NM]={}; a[0][VAS]=pp[T_V];a[0][SOL]=pp[T_S];a[0][GLU]=pp[T_G];a[0][HAM]=.05;a[1][TA]=.15;a[1][VAS]=pp[T_V]*.6;a[1][HAM]=.1;a[1][GLU]=pp[T_G]*.5;
	double q0[9];for(int i=0;i<9;i++)q0[i]=P.q[i]; P.sujeto=true; for(int k=0;k<250;k++){for(int s=0;s<2;s++)for(int m=0;m<NM;m++)P.pide.a[s][m]=std::min(1.,a[s][m]);P.Paso(.001);} P.sujeto=false;
	for(int i=0;i<9;i++){P.q[i]=q0[i];P.v[i]=0;} P.v[0]=v; P.v[3]=P.v[4]=-v/.86; P.v[6]=.3; P.v[7]=.8;
}
struct FNota { double J=0,gasto=0,punta=0,tronco=0,tope=0,t=0,dist=0,vel=0,esf=0; int pasos=0; bool cae=false; };
template<class G> FNota Anda(FPiernas&P,FMedula&M,double T,G ver)
{
	FNota n; Arranca(P,1.25,M.p); double e0=0;for(auto&f:P.m)for(auto&m:f)e0+=m.atpTot; const double x0=P.Centro().x; double x5=x0,xp=0; bool aire[2]={false,true}; int ult=-1; double lej=0,ma=0,xs=x0;int tr[2]={};double sT=1,sP=0;
	const int K=int(T*1000); int k=0; for(;k<K;k++){ M.Paso(P); P.Paso(.001); const double x=P.Centro().x; if(!(x==x)||P.caido||P.q[1]<.6){n.cae=true;break;}
		for(int s=0;s<2;s++){const bool mal=P.suelo[s][0].y>200&&P.suelo[s][1].y<20&&P.Ang(s,2)<-33*Rad;tr[s]=mal?tr[s]+1:0;} if(trampa&&(tr[0]>120||tr[1]>120)){n.cae=true;break;}   // el pie trabado sobre el talón no es andar
		for(int s=0;s<2;s++){const bool ap=P.suelo[s][0].y+P.suelo[s][1].y>40; if(!ap)aire[s]=true; else if(aire[s]&&s!=ult){ const double e=P.Tobillo(s).x-P.Tobillo(1-s).x; aire[s]=false; if(e>.15){n.pasos++;ult=s;lej+=e;} }}
		for(int s=0;s<2;s++)for(int m=0;m<NM;m++)n.esf+=M.S[s][m]*M.S[s][m]*.001; ma=std::max(ma,std::abs(P.q[2]+.1)); for(int s=0;s<2;s++){sT+=P.suelo[s][0].y;sP+=P.suelo[s][1].y;for(int j=0;j<NJ;j++)n.tope+=std::abs(P.lig[s][j])*.001;} n.tronco-=P.q[2]*.001; if(k==K/2)x5=x; ver(k,P,M); xp=x; if(k%1000==999){if(x-xs<.35){n.cae=true;k++;break;}xs=x;} }   // quedarse parado o ir hacia atras no es andar
	n.t=k*.001; n.dist=xp-x0; n.vel=n.cae?n.dist/std::max(.2,n.t):(xp-x5)/(T/2); n.esf/=std::max(.2,n.t); n.tope/=std::max(.2,n.t); n.tronco/=std::max(.2,n.t); n.punta=sP/(sT+sP);
	{double e=-e0;for(auto&f:P.m)for(auto&m:f)e+=m.atpTot;n.gasto=e*90/80/std::max(.2,n.t);}   // W por kilo de cuerpo; 90 J por mmol de ATP
	const double feo=250*std::max(0.,.5-n.punta)+300*std::max(0.,std::abs(n.tronco-.05)-.05)+1.5*std::min(100.,n.tope);   // caerse, aunque sea al final, puntúa siempre peor que no caerse (antes no: una caída tardía sacaba mejor nota)
	   // en una persona, la punta lleva más o menos la mitad del apoyo; y nadie anda colgado de sus ligamentos [s]
	const double e15=std::min(1.,15/T); n.J=n.cae?1500-e15*(20*std::min(n.t,T)+30*std::min(double(n.pasos),2*T)+5*std::min(std::max(0.,n.dist),1.4*n.t)):100*std::abs(n.vel-1.25)+30*n.esf+12*n.gasto+20*std::max(0.,ma-.25)+(n.pasos<T*1.2?100:0)+feo; return n;
}
// Un paseo sin final, para verlo en vivo: arranca en marcha y sigue hasta que se cae. Si se cae, los músculos se van soltando.
struct FPaseo
{
	FMedula M; double t = 0;
	void Inicia(FPiernas& P, const double* x, double llega, double mez, unsigned sem) { for (int k = 0; k < NP; k++) { M.p[k] = Ini[k] * std::max(0., x[k]); M.pm[k] = Ini[k] * std::max(0., x[NP + k]); } M.lado = 0; M.llega[0] = llega; M.mez[0] = mez; t = 0; Azar_() = sem; Arranca(P, 1.25, M.p); }
	void Paso(FPiernas& P) { t += .001; if (!P.caido) M.Paso(P); else for (int s = 0; s < 2; s++) for (int m = 0; m < NM; m++) P.pide.a[s][m] = std::max(.02, P.pide.a[s][m] * .995); P.Paso(.001); }
	// Qué hace la pierna s ahora: 0 pisa, 1 aguanta sola, 2 empuja, 3 vuela detrás, 4 vuela delante
	static int Fase(const FPiernas& P, int s) { auto N = [&](int k) { return P.suelo[k][0].y + P.suelo[k][1].y; }; const bool ap = N(s) > 40, ot = N(1 - s) > 40, de = P.Tobillo(s).x > P.Tobillo(1 - s).x; return ap ? (ot ? (de ? 0 : 2) : 1) : (P.Tobillo(s).x < P.q[0] ? 3 : 4); }
};
struct FDano{int lado=-1;double llega=1,exc=1,mez=0;}; inline FDano Dano; inline int Temblores=2; inline bool Dobles=false;
inline void Carga(FMedula&M,const double*x){for(int k=0;k<NP;k++){M.p[k]=Ini[k]*std::max(0.,x[k]);M.pm[k]=Ini[k]*std::max(0.,x[Dobles?NP+k:k]);} M.lado=Dano.lado; if(Dano.lado>=0){M.llega[Dano.lado]=Dano.llega;M.exc[Dano.lado]=Dano.exc;M.mez[Dano.lado]=Dano.mez;}}
inline FNota Anda(const double*x,double T){FNota r;double J=0;for(int n=0;n<Temblores;n++){Azar_()=n*104729u;Cansa_()=Temblores>1?Cansadas*n/(Temblores-1.):0;FPiernas P;FMedula M;Carga(M,x);const FNota a=Anda(P,M,T,[](int,FPiernas&,FMedula&){});if(n==0&&a.cae&&a.t<4)return a;J+=a.J/Temblores;if(n==0||a.J>r.J)r=a;}
	Cansa_()=0;r.J=J;return r;}
}

// Circulación: corazón (elastancia) + árbol arterial 1D (masa y cantidad de movimiento) + lechos terminales. mmHg, ml, s, cm.
// Es el mismo cálculo de cuerpo/sangre.js y cuerpo/corazon.js. Sin dependencias de Unreal, para poder probarlo solo.
#pragma once
#include <vector>
#include <cmath>
#include <algorithm>
#include <queue>
#include <utility>
#include "Nervio.h"
namespace Sangre
{
typedef std::vector<double> VD; typedef std::vector<int> VI;
struct FRed { int n = 0; VD x, r, l, g; VI p, reg; };
// Elastancia normalizada humana de doble Hill
inline double En(double t) { if (t <= 0) return 0; const double a = std::pow(t / .7, 1.9), b = std::pow(t / 1.17, 21.9); return 1.55 * a / (1 + a) / (1 + b); }
struct FLatido { double sis = 0, dia = 1e9, edv = 0, esv = 1e9, sv = 0, fe = 0, gc = 0;
	// como bomba: trabajo útil (mmHg ml), trabajo del ventrículo, energía elástica al final de la sístole, presión media de la aorta (pm) y de llenado al final de la diástole (lm)
	double wu = 0, wv = 0, em = 0, pm = 0, lm = 0, pot = 0, H = 0, ef = 0; };
// Retardo puro: guarda la señal y la devuelve D segundos después
struct FDem { std::vector<float> b; size_t i = 0; double Pasa(double x, int n) { n = std::max(1, n); if ((int)b.size() != n) { b.assign(n, (float)x); i = 0; } const double y = b[i]; b[i] = (float)x; i = (i + 1) % b.size(); return y; } };
// Barorreflejo arterial: los receptores de la carótida y la aorta miden la presión y el cuerpo responde solo.
// Forma de Ursino, tal como la recoge Kana 2010 (ec. 1.7.11 y 1.7.16-1.7.18): sigmoide con adaptación,
// vías simpática y vagal, y cada efector con su retardo puro y su primer orden.
// Retardos medidos: el pulso empieza a moverse a los 2,5 s y termina 7,5 s después; las arterias, 5 s y 15 s.
struct FRefl
{
	bool on = true;
	// aferente: lo que sienten los receptores
	double Pn = 92, ka = 11.8, fmin = 2.5, fmax = 47.8, tp = 2, tz = 6;
	// simpático y vago
	double kes = .0675, fes0 = 16.11, fesI = 2.1, fesM = 60, fesm = 2.66, kev = 7.06, fev0 = 3.2, fevI = 6.3;
	// ganancias de cada efector (pendiente junto al reposo) y sus tiempos
	double GTs = -.3, GTv = .12, GE = .25, GEv = -.04, GR = .6, GV = 400;
	double DTs = 2.5, DTv = .2, DE = 2, DR = 5, DV = 5, tTs = 2.5, tTv = 1.5, tE = 8, tR = 7, tV = 14;
	// receptores de baja presión (aurículas y pulmón): notan el llenado antes de que caiga la arteria.
	// Mueven venas y lechos, casi nada el pulso: por eso al donar sangre el pulso apenas cambia.
	double GVb = 200, GRb = .15, tB = 3, sesgo = 0, lsd = 0, Lb = 0, Lb0 = 0, al = 0;
	double P = 92, Pa = 92, fab = 25, fsp = 0, fv = 0, dTs = 0, dTv = 0, dE = 0, dR = 0, dV = 0, s0 = 0, v0 = 0, f0 = 0;
	bool listo = false; double cal = 0, as_ = 0, av = 0; FDem qTs, qTv, qE, qR, qV;
	// Con neu, las tres señales (lo que aprieta, lo que frena y el llenado) no salen de una curva algebraica sino de
	// neuronas que disparan, en Nervio.h. Los efectores y sus ganancias no cambian: solo cambia de dónde viene la señal.
	// kNs y kNv convierten disparos por segundo en las unidades de señal de Ursino, que son las que esperan GTs...GV.
	//  kNs = 1: la cadena de neuronas da por sí sola -0,058 por mmHg donde la curva algebraica daba -0,055. No hace falta tocarla.
	//  kNv = 0,55: aquí está el límite de lo que he conseguido. La vía que frena tiene la pendiente medida pero un
	//    recorrido más ancho que el de la curva algebraica, así que al subirla para ganar sensibilidad el pulso se
	//    desboca al perder volumen. 0,55 es el valor más alto que aguanta la prueba de los 500 ml; con él la
	//    sensibilidad sube de 5,4-7,1 a 6,7-9,2 ms/mmHg, que sigue en la parte baja de la horquilla medida (5 a 55,
	//    media 18). Para llegar a la media hace falta que el receptor no sature tan pronto al caer la presión.
	//  kNl = 0,128: los receptores de llenado pasan de 35 disparos/s con 5,5 mmHg a callarse con 1. Convierte esa cuenta
	//    a los mmHg que esperaba la rama de llenado, para no volver a calibrar GVb y GRb.
	// Apagada de momento: sube la sensibilidad (7,8 y 9,1 ms/mmHg contra 5,4 y 7,1) pero de pie el pulso se va a 104 en vez de 80
	// y la media cae a 85. Bajar kNs o kNv lo empeora, así que lo que falta es el recorrido del receptor, no la ganancia.
	bool neu = false; double kNs = 1., kNv = .55, kNl = .128, dTvM = .19; Nervio::FTronco ner;
	double Sig(double p) const { const double e = std::exp((p - Pn) / ka); return (fmin + fmax * e) / (1 + e); }
	double Sim(double f) const { return std::min(fesM, fesI + (fes0 - fesI) * std::exp(-kes * f)); }
	double Vag(double f) const { const double e = std::exp((f - f0) / kev); return (fev0 + fevI * e) / (1 + e); }
	// el punto de ajuste es la presión media del cuerpo sano: en reposo el reflejo no cambia nada
	// cal = 16: los primeros 8 s son para que las neuronas y el estiramiento de las terminaciones (que tarda hasta 3 s)
	// lleguen a su ritmo; en los 8 siguientes mide su propio reposo. Si midiera desde el primer segundo tomaría por
	// reposo el arranque, y al soltar el lazo el cuerpo saldría corriendo.
	void Ajusta(double pm) { Pn = pm; P = Pa = pm; f0 = Sig(Pn); s0 = std::log(std::max(1e-9, Sim(f0) - fesm + 1)); v0 = Vag(f0); cal = neu ? 16 : 8; as_ = av = al = 0; Lb = -1; listo = true; }
	void Apaga() { dTs = dTv = dE = dR = dV = lsd = 0; P = Pa = Pn; Lb = Lb0; }
	void Paso(double dt, double pas, double lle)
	{
		if (!listo) Ajusta(Pn);
		double ls, lv, se;
		if (neu)
		{
			// la parte dinámica (responder al cambio y no solo al valor) ya está dentro del receptor, en los dos cuerpos
			// de Voigt de su terminación: aquí no se vuelve a derivar la presión. P y Pa solo se guardan para dibujar.
			P = Pa = pas; ner.Paso(dt, pas, pas, lle); fab = ner.fab; fsp = ner.fsp; fv = ner.fv; se = ner.fll;
			ls = std::log(std::max(.2, fsp - fesm + 1)); lv = fv;
		}
		else { P += (dt * (pas - P) + tz * (pas - Pa)) / tp; Pa = pas; fab = Sig(P); fsp = Sim(fab); fv = Vag(fab); se = lle; ls = std::log(std::max(1e-9, fsp - fesm + 1)); lv = fv; }
		Lb = Lb < 0 ? se : Lb + dt * (se - Lb) / tB;
		if (cal > 0) { if (cal <= 8) { as_ += dt * ls; av += dt * lv; al += dt * se; } cal -= dt; if (cal <= 0) { s0 = as_ / 8; v0 = av / 8; Lb = Lb0 = al / 8; } return; }   // 8 s midiendo su propio reposo
		ls = (ls - s0) * (neu ? kNs : 1.); lv = (lv - v0) * (neu ? kNv : 1.); lsd += dt * (ls - lsd) / 5;
		const double fb = 5 * std::tanh((neu ? kNl : 1.) * (Lb0 - Lb) / 5); const int n = int(1 / dt);
		dTs += dt * (GTs * qTs.Pasa(ls, int(DTs * n)) - dTs) / tTs;
		dTv += dt * (GTv * qTv.Pasa(lv, int(DTv * n)) - dTv) / tTv;
		// Quitar el freno no puede acelerar la bomba por encima del ritmo propio de su marcapasos: con las dos vías
		// bloqueadas el nodo late a unos 100 por minuto en un adulto joven (Jose y Collison 1970), o sea 0,60 s entre
		// latidos frente a los 0,86 de reposo. Aquí lo dejo en 0,19 s, que es el recorrido que la vía tenía en el modelo
		// algebraico (GTv por su horquilla de 1,55 disparos/s): subirlo hasta los 0,26 que darían los 100 por minuto vuelve
		// a desbocar el pulso al perder volumen. Más allá de eso solo llega la vía que
		// aprieta. Sin el tope, al caer la presión la vía que frena se vacía de golpe, el intervalo se va a su suelo y
		// la bomba deja de llenarse: el lazo se dispara solo. Es un dato medido que al modelo algebraico le faltaba.
		dTv = std::max(dTv, -dTvM);
		dE += dt * (GE * qE.Pasa(ls, int(DE * n)) + GEv * lv - dE) / tE;
		dR += dt * (qR.Pasa(GR * ls + GRb * fb, int(DR * n)) - dR) / tR;
		dV += dt * (qV.Pasa(GV * ls + GVb * fb, int(DV * n)) - dV) / tV;
	}
};
// Entre que la onda llega y que aparece la presion no habia nada: la fuerza era un numero puesto a mano. Esto lo llena.
// Una copia de esta maquina por cada zona del ventriculo (las 24 que activa el impulso). Al llegar la onda, el deposito
// interno suelta calcio; el calcio ocupa la troponina; la troponina deja que los puentes agarren y tiren; la bomba
// devuelve el calcio al deposito y eso tambien se paga. Calcio en micromolar, ATP en mmol por kg, fuerza de 0 a 1.
struct FMioc
{
	bool on = true; int nz = 0; VD ca, tn, pu;
	double caR = .12, kSal = 23.4, dPla = .2, kBom = 26;       // reposo, calcio que entra, cuanto dura la meseta, bomba que lo recoge
	double ca50 = .62, nH = 3.6, tSub = .24, tBaj = .075;       // mitad de fuerza y lo empinada que es la curva
	double kL = .35, esc = 2.2, ef = 0, vEx = .5, T0 = .87;   // vEx: la sistole se acorta como la raiz del periodo (Bazett), no en proporcion directa
	// El tiron no se adapta al pulso nuevo de un latido para otro: tarda unos segundos. Sin esa demora, el lazo
	// y la meseta se realimentan (mas pulso -> tiron mas corto -> menos volumen -> mas pulso) y la presion oscila.
	double veF = 1, tVe = 8;                        // estirada agarra mejor: de aqui sale la ley de Starling
	double gCa = 1.6, gBom = 2.2;   // lo que hace la adrenalina de verdad: abre mas canales de calcio y acelera la bomba que lo recoge (fosfolamban)
	double kPu = 3.24, kCa = 1.82, mus = .28;                     // mmol de ATP por unidad, y kg de musculo del ventriculo
	double apr = 0, atp = 0, lat = 0, latU = 0, qO2 = 0, ipu = 0, ica = 0, mCa = 0, mPu = 0, pkCa = 0, pkPu = 0, uCa = 0, uPu = 0;
	void Inicia(int n_) { nz = std::max(1, n_); ca.assign(nz, caR); tn.assign(nz, 0); pu.assign(nz, 0); }
	// est: cuanto esta estirada la fibra (1 = en reposo). paga: 1 si le sobra ATP, menos si le falta.
	double Paso(double dt, const VD& q, double t, double T1, double est, double paga, double sen = 0)
	{
		if (!nz || (int)q.size() != nz) Inicia((int)q.size());
		const double c50 = ca50 * std::max(.6, std::min(1.5, 1 - kL * (est - 1)));   // estirada, el mismo calcio da mas fuerza: la ley de Starling
		// La celula se queda encendida unos 200 ms (la meseta) y mientras tanto sigue entrando calcio; al apagarse, la bomba
	// lo recoge deprisa. De ahi que el tiron sea largo y cuadrado en vez de un pico, y que no se pueda tetanizar.
	// Cuanto mas rapido va, mas corta es la meseta: el deposito recoge el calcio mas deprisa y los puentes
		// se sueltan antes. Sin esto, al acelerarse el musculo no termina de relajarse, el ventriculo no se llena, y el
		// reflejo acelera mas para compensar: se desboca hasta 182 por minuto con la presion por el suelo.
		// La senal que aprieta no multiplica la fuerza por un numero: mete mas calcio y lo recoge antes, que es lo que
		// hace que de pie el ventriculo se vacie mas y no solo lata mas fuerte. Sin esto, de pie echaba 41 ml y la minima
		// se quedaba en 57; con esto echa 49 y sube a 62, con el mismo reposo.
		const double aK = 1 + gCa * sen, aB = 1 + gBom * sen;
		veF += dt * (std::pow(std::max(1., T0 / std::max(.2, T1)), vEx) - veF) / std::max(.1, tVe);
		const double ve = veF, pla = dPla / ve, bom = kBom * ve * aB, sub = tSub / ve / aB, baj = tBaj / ve / aB;
		double e = 0, sp = 0, sc = 0; mCa = 0;
		for (int i = 0; i < nz; i++) {
			double s = t - q[i]; if (s < 0) s += std::max(.2, T1);
			const double rec = bom * (ca[i] - caR);
			ca[i] += dt * ((s < pla ? kSal * aK : 0.) - rec); if (ca[i] < caR) ca[i] = caR;   // entra mientras dura la meseta, y al apagarse se recoge
			const double r = std::pow(ca[i] / c50, nH); tn[i] = r / (1 + r);   // curva en S: en reposo deja la troponina casi libre
			const double meta = tn[i] * paga; pu[i] += dt * (meta - pu[i]) / (meta > pu[i] ? sub : baj);
			e += pu[i]; sp += pu[i]; sc += std::max(0., rec); mCa = std::max(mCa, ca[i]);
		}
		sp /= nz; sc /= nz; mPu = sp; ipu += dt * sp; ica += dt * sc; pkCa = std::max(pkCa, mCa); pkPu = std::max(pkPu, sp);
		const double g = dt * (kPu * sp + kCa * sc * 1e-3); atp += g; lat += g;
		return ef = esc * e / nz;
	}
	// lo que cuesta un latido, llevado a vatios y a oxigeno: 48 kJ por mol de ATP, 5 ATP por molecula de oxigeno, 22,4 ml por mmol
	double Vatios(double T) const { return T > 0 ? latU * mus * 48 / T : 0; }           // lo que llega a ATP
	double Quema(double T) const { return Oxigeno(T) / 60 * 20; }                       // lo que de verdad se quema: 20 J por ml de oxigeno
	double Oxigeno(double T) const { return T > 0 ? latU * mus / 5 * 22.4 * 60 / T : 0; }   // ml por minuto
};
struct FCirc
{
	static constexpr double rho = 1.055, mu = .035, k1 = 2e7, k2 = -22.53, k3 = 8.65e5, Emin = .07, V0 = 10, Rm = .005, Rav = .004, Cper = .45, Cla = 4.4, tau = .008, m = 1333.22, dt = 1e-3;
	double EmN = 0; double Rtot = 1.02, Emax = 2.2, Pv = 8, plaF = 8; bool plaFija = false;
	// Circuito cerrado: volúmenes (ml) y presiones (mmHg) del lado derecho, pulmones y venas
	double Vla = 35, Vra = 25, Vrv = 125, Ppa = 15, Ppv = 9.2, Pra = 4, Pvd = 4, Cven = 100, Cpa = 4.3, Cpv = 8.4, Rpul = .09, EvdMax = .48, EvdMin = .035;
	// Fallas: fracción del ventrículo izquierdo sin riego, avance del daño, válvulas que no abren (x resistencia) o no cierran (fracción)
	double isq = 0, grado = 0, estM = 1, estA = 1, fugaM = 0, fugaA = 0;
	struct FVenas { double pra = 0, pvd = 0, pas = 0, pad = 1e9, pam = 0, ppv = 0, pc = 0, pla = 0, svd = 0; } Mv, venas;
	// Músculo sin riego: no aprieta, solo se estira. Curva de Klotz (2006) por el punto del corazón sano, 124 ml a 8 mmHg
	double kV30 = 124 * .552 + (124 - 124 * .552) / std::pow(8 / 27.78, 1 / 2.76), kB = std::log(8. / 30) / std::log(124 / kV30), kV0 = 124 * .552;
	double Vk(double pr) const { return pr <= .05 ? kV0 + (kV30 * std::pow(.05 / 30, 1 / kB) - kV0) * std::max(0., pr / .05) : kV30 * std::pow(pr / 30, 1 / kB); }
	// Presión del ventrículo izquierdo: dos músculos en el mismo hueco, uno que aprieta y otro que cede
	double PresVI(double v, double& Ef) const
	{
		const double fr = isq * grado; if (fr <= 0) { Ef = E; return E * (v - V0); } double lo = 0, hi = 400; for (int k = 0; k < 40; k++) { const double x = .5 * (lo + hi); ((1 - fr) * (V0 + x / E) + fr * Vk(x) < v ? lo : hi) = x; } const double x = .5 * (lo + hi), hh = std::max(.05, x * .01); Ef = 2 * hh / ((1 - fr) * 2 * hh / E + fr * (Vk(x + hh) - Vk(std::max(0., x - hh)))); return x;
	}
	// Aurículas: aprietan justo antes que los ventrículos
	double Eau(double s, double pas, double act) const { const double x = (s - .03) / .16; return pas + (x > 0 && x < 1 ? act * std::pow(std::sin(3.14159265 * x), 2) : 0); }
	int n = 0, tapado = -1, latidos = 0; VI p, rg; VD g, L, R, C, G, R1, R2, C2, Pc, Cd, P, Q, P2, b, d, f, Kt, q{ .16 }, WG;
	// cada lecho guarda su resistencia de reposo, cuánta sangre le toca y cuánto se ha abierto o cerrado solo
	VD Rb, Qb, Qb0, Aut; double tQ = 0; int nQ = 0, nQi = 0;
	// El reflejo no aprieta igual a todos: cerebro y corazón casi no se cierran; intestino y riñón son los que ceden.
	// Orden: cerebro, corazón, riñones, digestivo, piernas, brazos, cara, tronco.
	// De dónde sale cada peso de wS (cuánto cierra cada lecho por la misma orden; el orden es cerebro, corazón, riñón, digestivo,
	// piernas, brazos, cara, tronco). Es el orden lo que está medido; el valor absoluto lo fija la ganancia GR.
	//  piernas y brazos 1,4 y digestivo 1,3: Vatner 1974 (animal despierto), resistencia +102 % y +73 %, pero caudal -58 % y -56 %;
	//    Edouard 1994 (8 personas) ve caer los dos a la par, cerca de un tercio. Por eso van casi iguales y el músculo primero.
	//  riñón 0,8: su orden nerviosa es fuerte (Chalmers 1967, conejo), pero lo local la compensa: en personas cede poco (Edouard)
	//    y en perro hasta se abre (Vatner, -31 %). Esa apertura no se modela: aquí queda en ceder poco, como en personas.
	//  cara 0,7: la piel es la que menos responde (Chalmers). tronco 1,1: mezcla de músculo y piel, estimado.
	//  cerebro 0,05 y corazón 0,1: casi sin orden nerviosa. El corazón de Vatner pierde 39 % de caudal con una retirada mucho mayor.
	// wA del cerebro es 2 y no 6: de pie su caudal baja 5-10 % (PMC3524660), y la meseta de cada persona es corta (Brassard 2021).
	double wS[8] = { .05, .1, .8, 1.3, 1.4, 1.4, .7, 1.1 };
	// Autorregulación local: cada lecho mueve su propia resistencia para conservar su riego. wA es la ganancia: con 6 recupera
	// 6/7 de lo que falta; con .3 casi nada. No es un integrador: si lo fuera, todos volverían al 100 % y el reflejo no serviría.
	double wA[8] = { 2., 6., 3., .4, .3, .3, .3, .4 }, tA = 8; bool aut = true;
	FRefl Rf; double EmaxB = 2.2, RtotB = 0, VuA = 0, tR2 = 0, kAp = 0; int nCar = 0;
	FMioc Mi; double Vref = 125, Qcor = 0, nQc = 0, QcorB = 0, atpOk = 1, oxiDeb = 0; bool frena = false;
	// Desde el tejido (equilibrio de Starling). La presión del capilar es la de las venas más lo que cuesta vaciarlo: Pv + caudal x RvC.
	// En reposo son 17 mmHg. kRef es el coeficiente de filtración del cuerpo (ml/s por mmHg) y cTej cuánto líquido hace falta
	// mover para que la proteína diluida de la sangre equilibre 1 mmHg: por eso el aporte se frena solo.
	double Pcap = 0, Pcap0 = 0, kRef = .06, cTej = 75, RvC = 1.8, PvM = 0, PvS = 0, Relleno = 0, RelMax = 1200; bool refill = true;
	// De pie: el peso de la propia columna de líquido. 1 cm de sangre = 0,0775 kPa = 0,775 mmHg.
	// hz es la altura de cada nodo sobre el corazón, en cm. gpie va de 0 (tumbado) a 1 (de pie).
	VD hz, gza, gzv; double gpie = 0, gmeta = 0, tPie = 1.2, Charca = 0, ChMax = 600, tCh = 15;
	// Por encima del corazon la columna tiraria de la vena hasta dejarla por debajo de la atmosfera, y entonces se chupa:
	// se cierra, y mientras esta cerrada la columna deja de tirar. Es la cascada vascular (Permutt y Riley): aguas abajo
	// manda el punto donde se cierra, no la auricula. Dentro del craneo los senos no se cierran porque el liquido de
	// alrededor los sostiene, asi que el piso no es cero sino algo por debajo. Sin esto, el cerebro recibe MAS de pie
	// que acostado, que es justo al reves de lo medido.
	double piso = -5; bool colapso = true;
	// La elasticidad de una arteria no es la misma a todas las presiones: al estirarse entra el colageno y se endurece deprisa.
	// Ley medida en 45 aortas humanas (Langewouters 1984), en la forma que usan los modelos 1D (Reymond y Stergiopulos 2009):
	// C(P) = C0 * (a + b/(1+((P-Pm)/Pw)^2)), normalizada a 1 a 100 mmHg, con a=.4, b=5, Pm=20 y Pw=30 mmHg para todo el arbol.
	// Se recalcula una vez por latido con la presion filtrada en vez de cada paso con Newton, que es linealizar alrededor del
	// estado de referencia: menos del 2,1 % de error en presion segun lo publicado, y ahorra rearmar la matriz 2000 veces.
	VD C0; double cA = .4, cB = 5, cPm = 20, cPw = 30; bool cNol = false, cZc = true; /* cNol apagada: la ley de la aorta en todos los tramos baja la media de pie y el riego; encender solo con una ley por territorio */
	double Cp(double q_) const { const double z = (q_ - cPm) / cPw, z0 = (100. - cPm) / cPw; return (cA + cB / (1 + z * z)) / (cA + cB / (1 + z0 * z0)); }
	// Al cambiar la elasticidad cambia tambien la impedancia caracteristica del lecho, que es sqrt(L/C): si la arteria se
	// endurece, el mismo caudal genera mas presion. R2 no se toca aqui porque Lechos() lo reconstruye desde Rb cada paso.
	void Endurece()
	{
		if (!cNol || (int)C0.size() != n) return;
		for (int i = 0; i < n; i++) { C[i] = C0[i] * Cp(Pc[i]); Cd[i] = C[i] / (dt + tau); }
		if (cZc) for (int i = 0; i < n; i++) if (g[i] > 0) { const double Rt = Rtot / g[i]; R1[i] = std::min(std::sqrt(L[i] / C[i]), .2 * Rt); }
		Arma(tapado);
	}
	double Pvs(int i) const { const double x = Pv + gzv[i]; return colapso && x < piso ? piso : x; }
	// Músculos de las piernas: caudal extra que pide su gasto (ml/s), y adrenalina en la sangre (0 en reposo, 1 en esfuerzo fuerte).
	// La adrenalina sube y baja despacio: en la sangre se va a la mitad cada 2,4 minutos.
	double musc = 0, mAp = 0, Gpi = 0, adr = 0, tAdr = 208;
	double V = 108, Pla = 8, t = 0, fc = 70, E = .07, Qa = 0, Qm = 0, Plv = 8, T = 60. / 70, T1 = 60. / 70, resto = 0; FLatido M, ult; bool hay = false;
	void Inicia(const FRed& D)
	{
		n = D.n; p = D.p; g = D.g; rg = D.reg; Rb.assign(n, 0); Qb.assign(n, 0); Qb0.assign(n, 0); Aut.assign(n, 1);
		hz.assign(n, 0); gza.assign(n, 0); gzv.assign(n, 0); if ((int)D.x.size() >= 3 * n) { const double y0 = D.x[1]; for (int i = 0; i < n; i++) hz[i] = (D.x[i * 3 + 1] - y0) * 100; } for (VD* a : { &L, &R, &C, &G, &R1, &R2, &C2, &Cd, &Q, &b, &d, &f, &Kt, &WG }) a->assign(n, 0); Pc.assign(n, 85); P.assign(n, 85); P2.assign(n, 80); const double pi = 3.14159265358979323846;
		for (int i = 0; i < n; i++) { const double a = D.r[i] * 100, h = std::max(D.l[i] * 100, .02), A = pi * a * a, Y = k1 * std::exp(k2 * a) + k3; R[i] = (8 + 14 * std::min(1., std::max(0., (a - .1) / .1))) * mu * h / (pi * a * a * a * a) / m; L[i] = rho * h / A / m; C[i] = 1.5 * A * h / Y * m; Cd[i] = C[i] / (dt + tau); }
		for (int i = 0; i < n; i++) if (g[i] > 0) { const double Rt = Rtot / g[i]; R1[i] = std::min(std::sqrt(L[i] / C[i]), .2 * Rt); R2[i] = Rt - R1[i]; Rb[i] = R2[i]; C2[i] = Cper * g[i]; }
		C0 = C;
		Arma(-1);
	}
	// Cambia la resistencia de todos los lechos (para trazar la curva de la bomba)
	void Resiste(double k) { Rtot *= k; for (int i = 0; i < n; i++) if (g[i] > 0) { const double Rt = Rtot / g[i]; R1[i] = std::min(std::sqrt(L[i] / C[i]), .2 * Rt); R2[i] = Rt - R1[i]; Rb[i] = R2[i]; Aut[i] = 1; } Arma(tapado); }
	void Arma(int X)
	{
		for (int i = 0; i < n; i++) { G[i] = 1 / ((X == i ? 1e6 : 1) * R[i] + (X == i ? 1e4 : 0) + L[i] / dt); WG[i] = G[i] * L[i] / dt; d[i] = Cd[i]; if (g[i] > 0) { Kt[i] = C2[i] / dt + 1 / R1[i] + 1 / R2[i]; d[i] += 1 / R1[i] - 1 / (R1[i] * R1[i] * Kt[i]); } }
		for (int i = 1; i < n; i++) d[i] += G[i]; for (int i = 1; i < n; i++) d[p[i]] += G[i];
		for (int i = n - 1; i > 0; i--) { f[i] = G[i] / d[i]; d[p[i]] -= f[i] * G[i]; }
	}
	void Tapa(int i) { Arma(i); if (i >= 0) Q[i] = 0; tapado = i; }
	void Postura(double h)
	{
		if (gpie != gmeta) { const double pa = h / tPie; gpie += std::max(-pa, std::min(pa, gmeta - gpie)); if (std::abs(gpie - gmeta) < 1e-4) gpie = gmeta;
			for (int i = 0; i < n; i++) { gza[i] = .775 * gpie * (hz[p[i]] - hz[i]); gzv[i] = -.775 * gpie * hz[i]; } gza[0] = 0; }
		// las venas de abajo se estiran y guardan sangre; tarda unos segundos
		const double meta = ChMax * gpie, nu = Charca + (meta - Charca) * std::min(1., h / tCh);
		if (nu != Charca) { Pv -= (nu - Charca) / Cven; Charca = nu; }
	}
	// Rehace los lechos: resistencia de reposo x lo que el reflejo aprieta en ese órgano x lo que el lecho se abrió solo
	void Lechos(double k)
	{
		if (Gpi <= 0) for (int i = 0; i < n; i++) if (g[i] > 0 && rg[i] == 4) Gpi += g[i];
		for (int i = 0; i < n; i++) if (g[i] > 0) { const int r = rg[i] >= 0 && rg[i] < 8 ? rg[i] : 7; R2[i] = std::max(.002, Rb[i] * (1 + k * wS[r]) * Aut[i]); if (r == 4 && mAp > 0) R2[i] = 1 / (1 / R2[i] + mAp / 85 * g[i] / Gpi); }
		Arma(tapado);
	}
	// Cada lecho corrige su propia resistencia para volver a su riego de reposo. Tiene tope: no puede abrirse más de 3 veces.
	// Fija el reposo: cuánta sangre le toca a cada lecho y a qué presión quedan los capilares
	void LimpiaReposo() { for (double& q_ : Qb) q_ = 0; nQ = 0; }
	void GuardaReposo() { if (!nQ) return; for (int i = 0; i < n; i++) if (g[i] > 0) { Qb0[i] = Qb[i] / nQ; Aut[i] = 1; Rb[i] = R2[i]; } RvC = ult.gc > 0 ? (17 - PvM) / ult.gc : 1.8; Pcap = Pcap0 = 17; Relleno = 0; for (double& q_ : Qb) q_ = 0; nQ = 0; }
	void Autorregula()
	{
		if (!aut || !nQ) return; const double T_ = nQ;
		for (int i = 0; i < n; i++) if (g[i] > 0 && Qb0[i] > 0) { const int r = rg[i] >= 0 && rg[i] < 8 ? rg[i] : 7; const double e = Qb[i] / T_ / (Qb0[i] + (r == 4 && Gpi > 0 ? mAp * g[i] / Gpi : 0)) - 1; const double x = std::log(Aut[i]); Aut[i] = std::min(3., std::max(1 / 3., std::exp(x + std::min(1., T / tA) * (wA[r] * std::max(-1., std::min(1., e)) - x)))); }
		for (double& q_ : Qb) q_ = 0; nQ = 0;
	}
	double El(double s) const { const double Tm = .2 + .15 * T, Tn = .2 + .15 * T1; double e = 0; for (double a : q) e += En((s - a) / Tm) + En((s + T1 - a) / Tn); return Emin + (Emax - Emin) * e / q.size(); }
	void Paso(double total) { resto += total; while (resto >= dt * .5) { resto -= dt; Uno(); } }
	// El músculo, al acortarse, exprime las venas de la pantorrilla: ahí está un quinto de lo que baja al ponerse de pie,
	// y una contracción entera (30 % más corto) saca el 60 %. Las válvulas no lo dejan volver a bajar.
	void Bombea(double acorta) { const double dv = Charca * .2 * std::min(.6, .6 * acorta / .3); Charca -= dv; Pv += dv / Cven; }
	void Uno()
	{
		for (int i = 0; i < n; i++) { b[i] = Cd[i] * Pc[i]; if (g[i] > 0) b[i] += (C2[i] / dt * P2[i] + Pvs(i) / R2[i]) / Kt[i] / R1[i]; }
		for (int i = 1; i < n; i++) { const double w = WG[i] * Q[i] + G[i] * gza[i]; b[i] += w; b[p[i]] -= w; }
		for (int i = n - 1; i > 0; i--) b[p[i]] += f[i] * b[i];
		if (Mi.on) { const double est = std::pow(std::max(20., V) / Vref, 1. / 3), Eb = EmaxB > 0 ? EmaxB : Emax; E = Emin + (Eb - Emin) * Mi.Paso(dt, q, t, T1, est, atpOk, Mi.apr); EmN = Eb; }
		else E = El(t);
		const double fe = isq * grado; double Ef; const double Pi = PresVI(V, Ef); // presión con el volumen actual y rigidez efectiva
		const double Ea = Eau(t, 1 / Cla, .12), pa0 = Ea * Vla; Qm = std::max(0., (pa0 - Pi) / (Rm * estM + Ef * dt + dt * Ea)); if (fugaM > 0 && Pi > pa0) Qm = -(Pi - pa0) / (Rm / fugaM + Ef * dt + dt * Ea);
		const double a0 = b[0] / d[0], b0 = 1 / d[0], pv = Pi + Ef * dt * Qm; Qa = std::max(0., (pv - a0) / (Rav * estA + b0 + Ef * dt)); if (fugaA > 0 && a0 > pv) Qa = -(a0 - pv) / (Rav / fugaA + b0 + Ef * dt);
		V += dt * (Qm - Qa); Plv = PresVI(V, Ef); (void)fe; P[0] = a0 + b0 * Qa; for (int i = 1; i < n; i++) { const double w = WG[i] * Q[i] + G[i] * gza[i], pp = P[p[i]]; P[i] = b[i] / d[i] + f[i] * pp; Q[i] = G[i] * (pp - P[i]) + w; }
		double ret = 0; const double kc = dt / (dt + tau); const bool mide = (++nQi & 7) == 0; if (mide) nQ++;
		for (int i = 0; i < n; i++) { Pc[i] += (P[i] - Pc[i]) * kc; if (g[i] > 0) { P2[i] = (C2[i] / dt * P2[i] + P[i] / R1[i] + Pvs(i) / R2[i]) / Kt[i]; const double qi = (P2[i] - Pvs(i)) / R2[i]; ret += qi; if (mide) Qb[i] += qi; if (rg[i] == 1) Qcor += qi * dt; } }
		// Venas -> aurícula derecha -> ventrículo derecho -> pulmones -> aurícula izquierda. La sangre total no cambia.
		if (!plaFija) {
			const double Er = Eau(t, .16, .1), pad = Er * Vra, Ed = EvdMin + (EvdMax - EvdMin) * (E - Emin) / ((Mi.on && EmN > Emin ? EmN : Emax) - Emin), pvd = Ed * (Vrv - 10); Pvd = pvd; const double Qv = (Pv - pad) / .03, Qt = std::max(0., (pad - pvd) / .008), Qp = std::max(0., (pvd - Ppa) / .012), Qc = (Ppa - Ppv) / Rpul, Qi = (Ppv - Ea * Vla) / .015;
			Pv += dt * (ret - Qv) / Cven; Vra += dt * (Qv - Qt); Vrv += dt * (Qt - Qp); Ppa += dt * (Qp - Qc) / Cpa; Ppv += dt * (Qc - Qi) / Cpv; Vla += dt * (Qi - Qm); Pra = pad; Mv.pra += pad * dt; Mv.pvd = std::max(Mv.pvd, pvd); Mv.pas = std::max(Mv.pas, Ppa); Mv.pad = std::min(Mv.pad, Ppa); Mv.pam += Ppa * dt; Mv.ppv += Ppv * dt; Mv.pc += (Ppv + .4 * (Ppa - Ppv)) * dt; Mv.pla += Ea * Vla * dt; Mv.svd += Qp * dt;
		}
		Pla = Ea * Vla; if (plaFija) Vla = plaF * Cla; if (Ea * Vla < 0) Vla = 0;
		PvS += Pv * dt; Q[0] = Qa; M.sis = std::max(M.sis, P[0]); M.dia = std::min(M.dia, P[0]); if (V > M.edv) { M.edv = V; M.lm = Pla; } M.esv = std::min(M.esv, V); M.sv += Qa * dt; M.wu += (P[0] - Pla) * Qa * dt; M.wv += Plv * (Qa - Qm) * dt; M.em = std::max(M.em, E); M.pm += P[0] * dt;
		// el cuerpo se corrige solo: pulso, fuerza del corazón, arterias y venas
		Postura(dt);
		if (Rf.on) { if (RtotB <= 0) RtotB = Rtot; Rf.Paso(dt, P[nCar] + Rf.sesgo, .5 * (Pra + Ppv)); adr += dt * (std::min(1., .5 * std::max(0., Rf.lsd) + musc / 40) - adr) / tAdr; Emax = EmaxB * (1 + Rf.dE + .15 * adr); Mi.apr = Rf.dE + .15 * adr; Pv += (Rf.dV - VuA) / Cven; VuA = Rf.dV;
			tR2 += dt; if (tR2 >= .02) { tR2 = 0; if (std::abs(Rf.dR - kAp) > .002) { kAp = Rf.dR; Lechos(kAp); } } }
		if (std::abs(musc - mAp) > .02 + .01 * mAp) { mAp = musc < .05 ? 0 : musc; Lechos(kAp); }
		t += dt; if (t >= T) { t -= T;
			if (Mi.on) { const double lleva = T > 0 ? Qcor / T * .15 / 22.4 * 5 : 0;   // mmol de ATP por segundo que paga la sangre
				const double pide = T > 0 ? Mi.lat * Mi.mus / T : 0; oxiDeb += (pide - lleva) * T;
				oxiDeb = std::max(0., std::min(.3, oxiDeb)); atpOk = frena ? std::max(.5, 1 - 1.2 * oxiDeb) : 1; Mi.latU = Mi.lat; Mi.lat = 0; Mi.uCa = Mi.pkCa; Mi.uPu = Mi.pkPu; Mi.pkCa = Mi.pkPu = 0; Mi.qO2 = lleva / 5 * 22.4; Qcor = 0; } M.fe = 100 * M.sv / M.edv; M.gc = M.sv * 60 / T / 1000; M.pm /= T; Mv.pra /= T; Mv.pam /= T; Mv.ppv /= T; Mv.pc /= T; Mv.pla /= T; venas = Mv; Mv = FVenas(); M.pot = M.wu * 1.33322e-4 / T; M.H = M.sv > 0 ? M.wu / M.sv * 133.322 / (1055 * 9.81) : 0; { const double u = M.esv - V0; M.ef = 100 * M.wv / (M.wv + .5 * M.em * u * u); } ult = M; hay = true; latidos++; M = FLatido(); PvM = PvS / T; PvS = 0; Pcap = PvM + ult.gc * RvC; if (refill && Pcap0 > 0) { const double nu = std::min(RelMax, std::max(-RelMax, Relleno + kRef * (Pcap0 - Pcap - Relleno / cTej) * T)); Pv += (nu - Relleno) / Cven; Relleno = nu; } Autorregula(); Endurece(); T1 = T; T = Rf.on ? std::min(1.5, std::max(.33, 60 / fc + Rf.dTs + Rf.dTv - .06 * adr)) : 60 / fc; }
	}
};
// Impulso eléctrico: camino más corto en tiempo sobre el músculo real. 1 aurículas, 2-3 pared, 4-5 endocardio con Purkinje.
struct FElec
{
	int nx = 0, ny = 0, nz = 0, N = 0; double h = .002, lo[3], cvi[3], cvd[3], sa[3]; std::vector<unsigned char> g; std::vector<float> T; double v0 = 0, v1 = 0;
	void Inicia(const VI& rle) { N = nx * ny * nz; g.assign(N, 0); int k = 0; for (size_t i = 0; i + 1 < rle.size(); i += 2) for (int j = 0; j < rle[i + 1] && k < N; j++) g[k++] = (unsigned char)rle[i]; }
	int At(int x, int y, int z) const { return (x * ny + y) * nz + z; }
	template<class F> int Cerca(double x, double y, double z, F ok) const { int r = -1; double m = 1e9; for (int i = 0; i < N; i++) if (ok(g[i])) { const double a = lo[0] + (i / (ny * nz) + .5) * h - x, b = lo[1] + (i / nz % ny + .5) * h - y, c = lo[2] + (i % nz + .5) * h - z, e = a * a + b * b + c * c; if (e < m) { m = e; r = i; } } return r; }
	void Onda(const std::vector<std::pair<int, double>>& src, bool auri, double vm, double vp)
	{
		typedef std::pair<double, int> PD; std::priority_queue<PD, std::vector<PD>, std::greater<PD>> H; std::vector<double> D(N, 1e9); for (auto& s : src) if (s.first >= 0 && s.second < D[s.first]) { D[s.first] = s.second; H.push({ s.second, s.first }); }
		while (!H.empty()) { const PD e = H.top(); H.pop(); const int i = e.second; if (e.first > D[i]) continue; const int x = i / (ny * nz), y = i / nz % ny, z = i % nz;
			for (int a = -1; a < 2; a++) for (int b = -1; b < 2; b++) for (int c = -1; c < 2; c++) { const int X = x + a, Y = y + b, Z = z + c; if ((!a && !b && !c) || X < 0 || Y < 0 || Z < 0 || X >= nx || Y >= ny || Z >= nz) continue; const int j = At(X, Y, Z); if (auri ? g[j] != 1 : g[j] < 2) continue; const double s = e.first + std::sqrt(double(a * a + b * b + c * c)) * h / (g[i] > 3 && g[j] > 3 ? vp : vm); if (s < D[j]) { D[j] = s; H.push({ s, j }); } } }
		for (int i = 0; i < N; i++) if (D[i] < 1e8) T[i] = (float)D[i];
	}
	// devuelve los 24 instantes en que se activa el ventrículo izquierdo
	VD Activa(const double* e)
	{
		T.assign(N, 1e9f); auto vent = [](int c) { return c > 1; };
		if (e) Onda({ { Cerca(e[0], e[1], e[2], vent), 0. } }, false, .35, 1.5);
		else {
			Onda({ { Cerca(sa[0], sa[1], sa[2], [](int c) { return c == 1; }), 0. } }, true, 1.3, 1.3); const double s = cvd[0] > cvi[0] ? 1 : -1; auto c5 = [](int c) { return c == 5; }; auto c4 = [](int c) { return c == 4; };
			Onda({ { Cerca(cvi[0] + s * .02, cvi[1], cvi[2], c5), .16 }, { Cerca(cvi[0], cvi[1] + .02, cvi[2] + .02, c5), .162 }, { Cerca(cvi[0], cvi[1] - .02, cvi[2] - .02, c5), .165 }, { Cerca(cvd[0], cvd[1] - .01, cvd[2] + .02, c4), .165 } }, false, .35, 1.5);
		}
		VD a, q; v0 = 1e9; v1 = 0; for (int i = 0; i < N; i++) { if ((g[i] == 3 || g[i] == 5) && T[i] < 1e8) a.push_back(T[i]); if (g[i] > 1 && T[i] < 1e8) { v0 = std::min(v0, (double)T[i]); v1 = std::max(v1, (double)T[i]); } } std::sort(a.begin(), a.end()); for (int k = 0; k < 24 && !a.empty(); k++) q.push_back(a[int((k + .5) / 24 * a.size())]); return q;
	}
};
}

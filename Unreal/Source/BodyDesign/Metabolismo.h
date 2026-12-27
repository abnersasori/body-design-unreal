// Metabolismo: de la comida al ATP, con la masa cerrada.
// El estómago muele con ondas de verdad y acidifica con un balance de H+; el intestino las suyas; lo que sale se reparte
// por la sangre; los depósitos se llenan y se vacían; la respiración celular gasta oxígeno y suelta CO2.
// Cada mmol de carbono entra, se guarda o sale por el aliento: nada aparece ni desaparece. mmol, ml, g, s, W.
// Sin dependencias de Unreal, para poder probarlo solo. Pensado para pasos de .05 a 1 s y para correr horas en segundos.
//
// MEDIDO (de trabajos publicados, ver el informe) va marcado [m]; SUPUESTO o ajustado para que las pruebas salgan, [s].
//  [m] Marcapasos del estómago: 2,83 +- 0,35 ondas por minuto, iguales en todas las zonas (mapeo de alta resolución, O'Grady 2010).
//  [m] Velocidad de la onda: 8,0 mm/s donde nace, 3,0 en el cuerpo y 5,9 en el antro; amplitud .57, .25 y .52 mV.
//  [m] El ácido empieza a salir al momento de comer y va más rápido que nunca 90 min después.
//  [m] El estómago entrega al intestino a energía casi constante, del orden de 2 kcal/min: aquí sale del freno del duodeno, no de una constante.
//  [m] Producción de glucosa en ayunas ~2 mg/kg/min, mitad del depósito y mitad fabricada de nuevo a las 12 h (Petersen 1996, Landau 1996).
//  [m] Glucosa en ayunas 3,3 a 5,5 mmol/l; a las 2 h de tomar 75 g, por debajo de 7,8 (criterios del OGTT).
//  [m] Rendimientos y gases: glucosa 31 ATP y 6 O2 por mmol (cociente 1,00); palmitato 106 ATP y 23 O2 (cociente .696);
//      lactato 15 ATP y 3 O2; sin aire, la glucosa del depósito da 3 ATP. Weir: 1 g de proteína gasta .966 l de O2 y suelta .782 de CO2.
//  [m] En reposo y en ayunas el cociente respiratorio ronda .82; con glucosa sube hacia .95. El triglicérido de la sangre
//      llega a su tope 3 o 4 h después de comer.
//  [s] Volumen en que se reparte la glucosa, 1,6 dl/kg; depósitos llenos: hígado 100 g, músculo 400 g.
//  [s] Constantes de las hormonas, del reparto de combustible, de la lipólisis, del tampón de la proteína y del molido.
#pragma once
#include <algorithm>
#include <cmath>
namespace Metabolismo
{
// Lo que el resto del cuerpo le pide al metabolismo en este paso
struct FPide
{
	double atp = 0;        // mmol de ATP por segundo que gastan los demás músculos, los que no se resuelven fibra a fibra (aparte del gasto de fondo)
	// Los músculos de Musculo.h llevan su propio depósito. Aquí solo se cuenta lo que cruza de allí a la sangre y al aliento:
	double san = 0;        // mmol/s de ATP que pagan con grasa y glucosa de la sangre: sale de aquí
	double dep = 0;        // mmol/s de glucosa de su depósito que queman con aire: aquí solo cuentan el O2, el CO2 y el calor
	double lac = 0;        // mmol/s de lactato que echan a la sangre
	double falta = 0;      // mmol de glucosa que le faltan a su depósito, para rellenarlo
	double qDig = 900;     // ml/min de sangre al digestivo, al hígado y a las piernas
	double qHig = 400, qMus = 900;
	double adr = 0;        // adrenalina, de 0 a 1
	double trabajo = 0;    // vatios de trabajo que sale del cuerpo (lo que no acaba en calor)
};
// Un tubo que se aprieta por ondas que lo recorren. x va de 0 (entrada) a 1 (salida).
// La onda nace en el marcapasos y viaja; el tiempo que tarda en llegar a x es Tl(x), así que lo que se ve en x
// es la misma onda retrasada. De ese apretón salen la mezcla, el molido y el vaciado: no hay ninguna constante aparte.
struct FTubo
{
	double largo = 20, f = 2.83 / 60, v0 = 8, v1 = 5.9, a0 = .35, a1 = 1., ancho = .22;   // cm, Hz, mm/s, mm/s, -, -, -
	double Tl(double x) const { const double v = (v0 + (v1 - v0) * x) / 10; return v > 1e-9 ? largo * x / ((v0 + v1) / 20) : 0; }   // s hasta x
	double Onda(double x, double t, double lleno) const
	{
		if (lleno <= .01) return 0;                                                   // vacío no hay nada que apretar
		const double fase = (t - Tl(x)) * f, u = fase - std::floor(fase), d = std::min(u, 1 - u) / ancho;
		return std::exp(-d * d) * (a0 + (a1 - a0) * x) * std::min(1., .25 + .75 * lleno);    // tope de apriete, más fuerte cerca de la salida
	}
};
struct FMeta
{
	// ---- cuerpo
	double kg = 70, Vg = 11.2, Vf = 14;                                  // [s] peso; litros en que se reparten glucosa y grasa
	// ---- estómago: lo que aún es trozo y lo que ya es papilla, en gramos
	double sol[3] = { 0, 0, 0 }, liq[3] = { 0, 0, 0 };                   // 0 almidón, 1 grasa, 2 proteína
	double Vest = 30, Hest = .5, pH = 1.6, jugo = 0, abre = 1, mezcla = 0;   // ml, mmol de H+, -, ml/s, apertura 0 a 1, apretón 0 a 1
	double pepsina = 0, pepTot = 0;                                      // lo que la pepsina ha partido
	// ---- intestino: lo que va llegando, y lo que ya está suelto y listo para pasar a la sangre
	double proQ = 0, iTro[3] = { 0, 0, 0 }, iGlu = 0, iGra = 0, iPro = 0, Vint = 120, Hint = 0, pHint = 6.6, Eduo = 0;   // g, mmol, g, g, ml, mmol, -, kJ
	FTubo est, duo, yey;
	// ---- sangre y depósitos
	double sGlu = 5.0, sFFA = .45, sTG = 1.0, sLac = 1.0;                // mmol/l
	double gHig = 75, gMus = 350, grasa = 13000, prot = 12000, gHig0 = 100, gMus0 = 400;   // [s] g; prot es la proteína del propio cuerpo
	double ins = 1, glg = 1, insB = 1, gastrina = 0;                      // hormonas, en veces lo de reposo
	double aparte = 0;                                                   // mmol de glucosa mandados al depósito de Musculo.h; quien los recoge lo pone a cero
	double gngAtp = 0;                                                   // mmol/s de ATP que cuesta fabricar glucosa
	// ---- lo que sale
	double O2 = 0, CO2 = 0, RQ = 0, calor = 0, atpTot = 0, comb = 1, gasto = 0;   // ml/min, ml/min, -, W, mmol/s, 0 a 1, W
	double qCHO = 0, qGra = 0, qPro = 0, qLac = 0;                       // mmol/s de cada cosa (la proteína en g/s)
	double basal = .82;                                                  // [m] gasto de fondo: 245 ml/min de O2 y unos 82 W, lo de un adulto de 70 kg en reposo
	// ---- cuentas de control
	double cEntra = 0, cSale = 0, cG0 = -1, eEntra = 0, eSale = 0, eG0 = -1, resto = 0, reloj = 0;
	FMeta() { duo.largo = 25; duo.f = 12. / 60; duo.v0 = duo.v1 = 15; duo.a0 = duo.a1 = .55; yey.largo = 200; yey.f = 9. / 60; yey.v0 = yey.v1 = 12; }
	// Carbono por gramo [m, de las fórmulas]: el almidón y el glucógeno guardan la glucosa sin su agua (162 g por cada 6 C),
	// así que llevan 37,0 mmol de C por gramo; la grasa 62,5 (palmitato, 256 g y 16 C) y la proteína 41,6.
	// Por mol: glucosa 6 C, palmitato 16, lactato 3, triglicérido de la sangre 55. Al partir el almidón entra agua:
	// 1 g de almidón da 1,11 g de glucosa, con el mismo carbono.
	static constexpr double cAz = 37.04, cGr = 62.5, cPr = 41.6;
	// Saca de las cuentas los kilos que resuelve Musculo.h: su depósito (mmol) y su gasto de fondo (mmol/s de ATP)
	void Aparta(double mmol, double fondo) { gMus -= mmol * .162; gMus0 -= mmol * .162; basal -= fondo; cG0 = eG0 = -1; }
	double Comida() const { return sol[0] + sol[1] + sol[2] + liq[0] + liq[1] + liq[2]; }
	double Carbono() const
	{
		const double az = sol[0] + liq[0] + iTro[0], gr = sol[1] + liq[1] + iTro[1] + iGra, pr = sol[2] + liq[2] + iTro[2] + iPro;
		return 6 * (sGlu * Vg + iGlu) + 16 * sFFA * Vf + 55 * sTG * Vf + 3 * sLac * Vf
			+ cAz * (gHig + gMus + az) + cGr * (grasa + gr) + cPr * (pr + prot);
	}
	double Energia() const
	{
		const double az = sol[0] + liq[0] + iTro[0], gr = sol[1] + liq[1] + iTro[1] + iGra, pr = sol[2] + liq[2] + iTro[2] + iPro;
		return 17.3 * (az + gHig + gMus) + 2.80 * iGlu + 38.2 * (gr + grasa) + 18.2 * (pr + prot)
			+ 2.80 * sGlu * Vg + 9.79 * sFFA * Vf + 33.7 * sTG * Vf + 1.32 * sLac * Vf;
	}
	// solido: 1 comida de masticar (hay que molerla), 0 líquido que pasa ya
	void Come(double almidon_g, double grasa_g, double proteina_g, double solido = 1, double agua_ml = 250)
	{
		const double g[3] = { almidon_g, grasa_g, proteina_g }; for (int k = 0; k < 3; k++) { sol[k] += g[k] * solido; liq[k] += g[k] * (1 - solido); }
		Vest += agua_ml + (almidon_g + grasa_g + proteina_g) * .9;
		pH = -std::log10(std::max(1e-9, Acidez(Hest, Vest, sol[2] + liq[2]) / 1000));
		gastrina = std::min(3., gastrina + (proteina_g * .06 + 1.) * .5);
		cEntra += cAz * almidon_g + cGr * grasa_g + cPr * proteina_g;
		eEntra += 17.3 * almidon_g + 38.2 * grasa_g + 18.2 * proteina_g;
	}
	void Bebe(double ml) { Vest += ml; }
	// Lo que hay que dibujar: cuánto se estrecha la pared en x (0 entrada, 1 salida) y en este instante
	double Lleno(int organo) const { return organo == 0 ? std::min(1., (Vest - 25) / 200) : std::min(1., (Vint - 80) / 170); }   // [s]
	double Estrecha(int organo, double x) const
	{
		const double lleno = Lleno(organo);
		return std::min(1., (organo == 0 ? est : organo == 1 ? duo : yey).Onda(x, reloj, lleno));
	}
	double Apertura() const { return abre; }
	void Paso(double total, const FPide& p) { resto += total; while (resto >= .05) { const double h = std::min(1., resto); resto -= h; Uno(h, p); } }
	static double Sig(double x) { return 1 / (1 + std::exp(-x)); }
	// pH con el tampón de la proteína: los H+ libres y los pegados a la proteína reparten el total.
	// B son los sitios que pueden coger un H+: 1,0 mmol por gramo de proteína [s], con pKa 4,0 [s]. Por eso una comida
	// con 25 g de proteína se traga unos 30 mmol de ácido, que es lo que el estómago echa en una hora y media.
	static double Acidez(double Htot, double V, double prot)
	{
		const double B = 1.0 * prot, Ka = std::pow(10., -4.0) * 1000;   // mmol/l
		double lo = 1e-9, hi = 1e3;                                   // mmol/l de H+ libre
		for (int k = 0; k < 26; k++) { const double h = std::sqrt(lo * hi); (h * V / 1000 + B * h / (Ka + h) < Htot ? lo : hi) = h; }   // 26 vueltas parten el rango de 12 decadas hasta la precision del double
		return std::sqrt(lo * hi);
	}
	void Uno(double dt, const FPide& p)
	{
		reloj += dt; if (cG0 < 0) { cG0 = Carbono(); eG0 = Energia(); }
		const double comida = Comida();
		// ================= ESTÓMAGO =================
		{
			const double lleno = Lleno(0);
			// las ondas del antro: lo que aprietan ahora mismo, a la salida y un poco antes
			const double oA = est.Onda(1., reloj, lleno), oB = est.Onda(.8, reloj, lleno), oC = est.Onda(.55, reloj, lleno);
			mezcla = (oA + oB + oC) / 3;
			// el ácido: sale desde el primer momento y va más rápido 90 min después de comer [m]
			gastrina = std::max(0., gastrina - dt * gastrina / 2400);
			const double hMax = 22. / 3600, hBas = 2. / 3600;                                   // [m] mmol/s: 2 mmol/h de fondo, 22 a tope
			const double dH = hBas + (hMax - hBas) * std::min(1., gastrina / 1.1) * (1 - .4 * p.adr);
			jugo = dH * .55 + .008;                                                              // [s] ml/s de jugo: ~160 mmol/l de ácido
			Hest += dt * dH; Vest += dt * jugo;
			pH = -std::log10(std::max(1e-9, Acidez(Hest, Vest, sol[2] + liq[2]) / 1000));
			// la pepsina parte la proteína, y solo trabaja en ácido: su mejor pH está entre 1,8 y 3,5 [m]
			pepsina = std::exp(-std::pow((pH - 2.4) / 1.5, 2.)) * (pH < 5.5 ? 1 : 0);
			// moler: solo donde la onda aprieta de verdad, y cuesta más cuanto más trozo queda
			const double km = .0029 * mezcla * (1 + .5 * pepsina);                               // [s] fracción por segundo
			for (int k = 0; k < 3; k++) { const double a = sol[k] * std::min(.5, dt * km * (k == 2 ? .6 + .8 * pepsina : 1)); sol[k] -= a; liq[k] += a; if (k == 2) pepTot += a; }
			// vaciado: la onda del antro empuja, y el duodeno abre o cierra según la energía que ya tiene dentro [m]
			abre = std::max(.02, std::min(1., 1.35 - Eduo / 7.));                                   // [s] el freno del duodeno
			const double trozo = .9 * (sol[0] + sol[1] + sol[2]), libre = std::max(0., Vest - 25 - trozo);
			const double q = 28 * oA * oA * abre * std::min(1., (Vest - 25) / 200);              // [s] ml/s que pasan al duodeno
			if (libre > 0 && q > 0) {
				const double f = std::min(.4, dt * q / Vest);
				double kJ = 0; for (int k = 0; k < 3; k++) { const double a = liq[k] * f; liq[k] -= a; iTro[k] += a; kJ += a * (k == 0 ? 17.3 : k == 1 ? 38.2 : 18.2); }
				const double vol = std::min(Vest * f, libre), h = Hest * f; Vest -= vol; Hest -= h; Vint += vol; Hint += h; Eduo += kJ;
			}
			if (Vest > 28 && libre > 0 && q <= 0) { const double f = std::min(.2, dt * .035 / Vest * 30); const double vol = Vest * f, h = Hest * f; Vest -= vol; Hest -= h; Vint += vol; Hint += h; }
			Vest = std::max(25., Vest);
		}
		// ================= INTESTINO =================
		{
			Eduo = std::max(0., Eduo - dt * .085);                                               // [s] el duodeno va soltando a ~1,2 kcal/min
			// el bicarbonato neutraliza el ácido que llega, y el intestino se queda en 6,5 o 7 [m]
			const double bic = std::min(Hint / std::max(dt, 1e-9), .055);                        // [m] el páncreas y la bilis dan del orden de 200 mmol/h
			Hint = std::max(0., Hint - dt * bic);
			pHint = std::max(5.2, 6.9 - 1.6 * std::log10(1 + Hint / .30));                        // [m] el duodeno se queda entre 6 y 7; [s] la forma de la curva
			// las ondas del duodeno y del yeyuno mezclan y empujan; de ahí sale lo rápido que se absorbe
			const double mez = (duo.Onda(.5, reloj, Lleno(1)) + yey.Onda(.5, reloj, Lleno(1))) / 2;
			const double kEnz = (.0055 + .012 * mez) * std::min(1., p.qDig / 900);               // [s] trozo -> suelto
			for (int k = 0; k < 3; k++) { const double a = iTro[k] * std::min(.5, dt * kEnz * (k == 1 ? .8 : 1)); iTro[k] -= a;
				if (k == 0) iGlu += a / .162; else if (k == 1) iGra += a; else iPro += a; }
			// de la pared a la sangre
			const double ka = .023 / 60 * 6 * std::min(1., p.qDig / 900);                        // [m] kabs del modelo de comida de Dalla Man, x6: aquí el azúcar ya viene suelto
			const double a = iGlu * std::min(.5, dt * ka); iGlu -= a; sGlu += a / Vg;
			const double b = iGra * std::min(.5, dt * .00014); iGra -= b; sTG += b * cGr / 55 / Vf;   // [s] la mitad del camino en ~3,5 h
			const double c = iPro * std::min(.5, dt * .0005); iPro -= c; sGlu += c * cPr / 2 / 6 / Vg; proQ = c / std::max(dt, 1e-9);   // [s] medio aminoácido se hace glucosa; el otro medio se quema ya
			Vint = std::max(80., Vint - dt * 1.3);
		}
		// ================= HORMONAS =================
		{
			const double iT = (.25 + 4.6 * Sig((sGlu - 6.4) * 1.5)) * (1 - .5 * p.adr), gT = Sig((4.6 - sGlu) * 1.6) * 2.4 + .3 + p.adr;
			ins += dt * (iT - ins) / 240; insB += dt * (ins - insB) / 900; glg += dt * (gT - glg) / 300;   // [s] la insulina actúa con retraso (insB)
		}
		// ================= RESPIRACIÓN CELULAR =================
		// El cerebro gasta 120 g de glucosa al día pase lo que pase [m]: es parte del gasto de fondo, no algo aparte.
		const double cerebro = std::min(.0077 * kg / 70, std::max(0., sGlu - 1.2) * Vg / std::max(dt, 1e-9) * .3);
		sGlu -= dt * cerebro / Vg;
		const double demanda = basal * (1 + .35 * p.adr) + p.atp + p.san + gngAtp; atpTot = demanda + p.dep * 32; gasto = atpTot * 48;   // [m] ~48 kJ por mol de ATP dentro de la célula
		const double intens = std::min(1., (p.atp + p.san + p.dep * 32) / 11);
		cEntra += dt * p.dep * 6; eEntra += dt * p.dep * 2.80;
		// El lactato que mandan los músculos es combustible de primera: el corazón y el músculo lento lo queman antes que nada.
		sLac += dt * p.lac / Vf; cEntra += dt * p.lac * 3; eEntra += dt * p.lac * 1.32;   // viene del depósito del músculo, que lleva su propia cuenta
		const double quemaLac = std::min(std::max(0., sLac - .8) * Vf * .0060 * (1 + 2 * intens),
			std::max(0., demanda - cerebro * 31) / 15);
		sLac -= dt * quemaLac / Vf; const double cL = quemaLac * 15;                                          // [s] 11 mmol/s de ATP es el tope del cuerpo entero
		const double ffaN = std::min(1., sFFA / .45);
		// En reposo y en ayunas, un 37 % del ATP sale del azúcar (cociente .82); con insulina alta medio y medio, y a tope casi todo azúcar [m]
		double fC = std::min(1., std::max(.05, .37 + .42 * (insB - 1) + .25 * intens + .70 * intens * intens - .12 * (ffaN - 1)));
		if (sGlu < 3.5) fC = std::min(fC, .25 + .2 * intens);                                    // si falta azúcar, el cuerpo la guarda para el cerebro
		if (gHig + gMus < 10) fC = std::min(fC, .3);
		const double queda = std::max(0., demanda - cerebro * 31 - cL);                               // el ATP que el cerebro ya ha puesto
		const double pideC = queda * fC, pideF = queda - pideC;
		const double delDep = std::min(std::max(0., queda - p.san) * fC / 32, std::min(gMus / .162 / std::max(dt, 1e-9), (.095 * intens) * kg / 70 / .162));   // [s]
		double cC = delDep * 32; gMus -= dt * delDep * .162;
		const double deSangre = std::min(std::max(0., pideC - cC) / 31, std::max(0., sGlu - 2.2) * Vg / std::max(dt, 1e-9) * .5);
		cC += deSangre * 31; sGlu -= dt * deSangre / Vg;
		// grasa: la insulina frena la lipólisis y la adrenalina la suelta
		const double lip = (.0068 + .012 * p.adr + .030 * intens) / std::max(.35, insB) * kg / 70;   // [m] ~400 umol/min en reposo; [s] lo demás
		const double suelta = std::min(lip, grasa / .256 / std::max(dt, 1e-9)); grasa -= dt * suelta * .256; sFFA += dt * suelta / Vf;
		const double delFFA = std::min(pideF / 106, std::max(0., sFFA - .04) * Vf / std::max(dt, 1e-9) * .35);
		const double cF = delFFA * 106; sFFA -= dt * delFFA / Vf;
		const double vuelve = std::max(0., sFFA - .04) * Vf * .0013 * std::min(2.5, insB);        // [m] ~70 % del que sale vuelve a guardarse
		sFFA -= dt * vuelve / Vf; grasa += dt * vuelve * 16 / cGr;
		const double falta = std::max(0., queda - cC - cF), pro = std::min(falta / 45, .00004 * kg / 70);   // [s] ~45 ATP por gramo de proteína
		const double cP = pro * 45, falta2 = std::max(0., falta - cP);
		const double anae = std::min(falta2 / 3, std::max(0., gMus) / .162 / std::max(dt, 1e-9) * .2);
		gMus -= dt * anae * .162; sLac += dt * anae * 2 / Vf;                                     // sin aire: el carbono no se va, se queda como lactato
		comb = demanda > 1e-9 ? std::min(1., (cerebro * 31 + cC + cF + cL + cP + anae * 3) / demanda) : 1;
		// ================= HÍGADO =================
		{
			const double base = .0130 * kg / 70 * std::min(2.2, glg) / std::max(.45, insB);        // [m] 2 mg/kg/min = .78 mmol/min para 70 kg
			const double gluc = std::min(base * .45 * std::min(1., 2.5 * gHig / gHig0), gHig / .162 / std::max(dt, 1e-9));   // [m] el depósito pone el 45 %
			// Fabricar glucosa no la saca de la nada: 2 lactatos, 2 glicerinas (de la grasa) o proteína del propio cuerpo dan 1 glucosa.
			const double quiere = std::max(0., base - gluc);
			const double delLac = std::min(quiere * .55, std::max(0., sLac - .6) * Vf * .02) ;
			const double delGli = std::min(quiere * .25, grasa > 10 ? 1e9 : 0.);                                // [s] la grasa suelta 1 glicerina por cada 3 ácidos
			const double delPro = std::min(std::max(0., quiere - delLac - delGli), prot > 100 ? 1e9 : 0.);
			const double nueva = delLac + delGli + delPro;
			sLac -= dt * delLac * 2 / Vf; grasa -= dt * delGli * 6 / cGr; prot -= dt * delPro * 6 / cPr; gngAtp = nueva * 6;         // mismo carbono a un lado y a otro
			gHig -= dt * gluc * .162; sGlu += dt * (gluc + nueva) / Vg;
			if (sGlu > 6.0 && ins > 1.2) {                                                       // con insulina alta se rellenan los depósitos
				const double k = std::min(std::max(0., sGlu - 5.0) * Vg, dt * .040 * kg / 70 * (ins - 1));
				const double h = std::min(k * .35, std::max(0., gHig0 - gHig) / .162), fr = std::max(0., gMus0 - gMus) / .162, mt = std::min(k * .5, fr + p.falta), mp = fr + p.falta > 0 ? mt * p.falta / (fr + p.falta) : 0, m = mt - mp, f = std::max(0., k - h - mt);
				gHig += h * .162; gMus += m * .162; grasa += f * 4.5 / cGr; sGlu -= (h + mt + f) / Vg; aparte += mp; cSale += 6 * mp; eSale += 2.80 * mp;
				cSale += f * 1.5; eSale += f * (2.80 - 4.5 / cGr * 38.2);                         // 4,5 de los 6 carbonos se hacen grasa y 1,5 salen en CO2
				CO2 += f * 1.5 / std::max(dt, 1e-9) * 22.4 * 60;
			}
			const double tg = std::min(std::max(0., sTG - .9) * Vf * dt * (.00007 + .00026 * std::min(2., insB)), std::max(0., sTG - .1) * Vf);
			sTG -= tg / Vf; grasa += tg * 55 / cGr;   // 55 carbonos en cada triglicérido de la sangre
		}
		// ================= GASES Y CALOR =================
		const double mGlu = delDep + deSangre + cerebro + p.dep, mFFA = cF / 106, mLac = cL / 15;        // mmol/s de cada cosa
		qCHO = mGlu; qGra = mFFA; qLac = mLac; qPro = pro;
		const double o2 = 6 * mGlu + 23 * mFFA + 3 * mLac, co2 = 6 * mGlu + 16 * mFFA + 3 * mLac;
		O2 = o2 * 22.4 * 60; CO2 = co2 * 22.4 * 60;   // ml/min [m] 22,4 ml por mmol; proteína por Weir
		RQ = O2 > 1e-9 ? CO2 / O2 : 0;
		prot -= dt * pro; const double proX = proQ / 2 + pro;                                     // g/s de proteína que se queman (la de la comida y la del cuerpo)
		O2 += proX * .966 * 1000 * 60; CO2 += proX * .782 * 1000 * 60; RQ = O2 > 1e-9 ? CO2 / O2 : 0;
		const double kJ = (2.80 * mGlu + 9.79 * mFFA + 1.32 * mLac + 17 * proX + .16 * anae) * dt;
		eSale += kJ; cSale += dt * (co2 + proX * cPr); calor = kJ / dt * 1000 - p.trabajo; proQ = 0;
		sGlu = std::max(.5, sGlu); sFFA = std::max(.02, sFFA); sLac = std::max(.2, sLac); sTG = std::max(.05, sTG);
		gMus = std::max(0., gMus); gHig = std::max(0., gHig); (void)comida;
	}
	// Error de las cuentas, en tanto por ciento de todo lo que ha pasado por el cuerpo
	double ErrorC() const { const double mov = std::max(1., cEntra + cSale); return 100 * (cEntra - cSale - (Carbono() - cG0)) / mov; }
	double ErrorE() const { const double mov = std::max(1., eEntra + eSale); return 100 * (eEntra - eSale - (Energia() - eG0)) / mov; }
};
}

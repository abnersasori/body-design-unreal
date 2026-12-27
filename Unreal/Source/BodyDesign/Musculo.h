// Músculo: neuronas que disparan, fibras que se acortan contra su tendón y el combustible que gastan. El tobillo se mueve
// solo por la fuerza de esas fibras. N, cm, s, mmol por kg de músculo. Sin dependencias de Unreal, para poder probarlo solo.
#pragma once
#include <vector>
#include <cmath>
#include <algorithm>
namespace Musculo
{
// ATP: lo gasta la fibra y lo reponen tres vías a la vez.
//  - Fosfato de reserva (PCr): al instante; por eso el ATP casi no baja mientras quede PCr.
//  - Glucosa sin aire: 3 ATP por glucosa del depósito y 2 de lactato.
//  - Con aire: su ritmo crece con lo que falta de PCr (modelo lineal de Meyer) y necesita sangre. La paga a medias el depósito
//    (32 ATP por glucosa) y lo que trae la sangre, grasa y glucosa. Suave: casi todo de la sangre. En esfuerzo largo el depósito
//    pone cerca del 45 %, y en el fuerte es el principal (van Loon 2001, PMC2278845). La recta entre esos puntos es supuesta.
// Este depósito tiene un solo dueño: estos kilos de músculo. Metabolismo.h lleva el del resto del cuerpo y aparta estos.
struct FGasto
{
	double atp = 8.2, pcr = 26, glu = 85, lac = 1, pcr0 = 26, glu0 = 85, vGlu = 1.2, vOxi = .8, oxi = 0, sin = 0, gasta = 0, quemada = 0, oxS = 0, sale = 0, calma = 0;   // calma: umbral de lactato, parte de la reserva que puede faltar sin que haga falta glucosa sin aire (0 = como siempre); oxS: ATP pagado con lo de la sangre; sale: lactato que se va a la sangre
	double Paso(double dt, double pide, double act, double aire, double adr, double llega = 1)   // llega: cuánto combustible trae la sangre (0 a 1). Devuelve qué parte de lo pedido se pudo pagar
	{
		const double hay = Paga(); gasta = pide * hay;
		const double x = std::max(0., 1 - pcr / pcr0), top = vOxi * x * std::max(0., std::min(1., aire)), fD = std::min(.75, std::max(0., x - .2)), oxD = top * fD * (glu > .1); oxS = top * (1 - fD) * llega; oxi = oxD + oxS;
		sin = vGlu * act * (1 + .3 * adr) * std::min(1., 1.5 * std::max(0., 1 - pcr / pcr0 - calma) / (1 - calma)) * std::max(0., 1 - lac / 32) * (glu > .1);
		sale = std::max(0., lac - 1) * .0012 * std::min(1., aire); glu -= dt * (oxD / 32 + sin / 3); quemada += dt * (oxD / 32 + sin / 3); lac += dt * (sin / 1.5 - sale);
		atp += dt * (oxi + sin - gasta); const double q = pcr <= 0 && atp < 8.2 ? 0 : std::min(pcr, 8.2 - atp); atp += q; pcr = std::min(pcr0, pcr - q); return hay;
	}
	double Paga() const { return std::max(0., std::min(1., (atp / 8.2 - .5) / .35)); }   // la fibra se protege: nunca vacía su ATP del todo
	double Animo() const { return (1 - .45 * std::min(1., std::max(0., lac - 1) / 30)) * (.5 + .5 * std::min(1., 4 * pcr / pcr0)); }   // el lactato y el fosfato suelto quitan fuerza
};
// Neurona motora y su grupo de fibras. Fuglevand: primero entran las pequeñas y lentas, al final las grandes y rápidas.
struct FUnidad
{
	double umb = 0, f0 = 8, f1 = 35, CT = .09, F0 = 1, vmax = 8, caro = 1, fase = 0, y = 0, z = 0, a = 0, lc = 5, v = 0, F = 0, an = 1, pide = 0, aS = 0; bool pulso = false; FGasto g;   // an: ánimo de la fibra; pide y aS: lo gastado y lo apretado desde la última cuenta
};
struct FMusculo
{
	std::vector<FUnidad> u; double L0 = 5, dT = 1, F0 = 1000, kg = .4, F = 0, lf = 1, act = 0, comun = 0, pideO = 0, atp = 1, pcr = 1, lac = 1, glu = 1, W = 0, atpTot = 0, gluTot = 0, llega = 1, dep = 0, san = 0, ech = 0, tG = 0, aireS = 0, ruido = .16; int K = 0; unsigned sem = 7; bool grupo = false;   // grupo: cada unidad representa a decenas que no disparan a la vez, y recibe el promedio de sus pulsos
	// Lo que cambia una lesión (Lesion.h); así, neutro. holg: cm que el tendón ha quedado largo (negativo: encogido). nervio: parte de la
	// orden que llega. duele: N a partir de los que el dolor frena la orden; freno: cuánto la frena ahora.
	double holg = 0, nervio = 1, duele = 1e12, freno = 0;
	double precio = 1, alarga = 1;   // lo que cuesta tirar, y lo que cuesta mientras la fibra se estira frenando, en veces lo de siempre. Al caminar bajan (Camina.h)
	double Az() { sem = sem * 1664525u + 1013904223u; return (sem >> 8) / 16777216.; }
	double Gau() { double s = 0; for (int i = 0; i < 6; i++) s += Az(); return (s - 3) * 1.414; }
	void Inicia(int n, double L, double estira, double Fmax, double masa, double lentas, unsigned s)
	{
		L0 = L; dT = estira; F0 = Fmax; kg = masa; sem = s; u.assign(n, FUnidad()); double S = 0;
		for (int i = 0; i < n; i++) { FUnidad& q = u[i]; const double x = (i + .5) / n; q.umb = .6 * (std::exp(std::log(30.) * x) - 1) / 29; q.f1 = 25 + 20 * x; q.CT = .09 * std::pow(1 / 3., x); q.F0 = std::exp(std::log(lentas > .7 ? 12. : 40.) * x); S += q.F0;
			const double r = std::min(1., std::max(0., (x - lentas + .25) * 2)); q.vmax = L * (5 + 5 * r); q.caro = .95 + .9 * r; q.g.vOxi = 1. - .5 * r; q.g.vGlu = .45 + .85 * r; q.fase = Az(); q.lc = L; }
		for (FUnidad& q : u) q.F0 *= Fmax / S;
	}
	double Guarda() const { double s = 0; for (const FUnidad& q : u) s += kg * q.F0 / F0 * q.g.glu; return s; }        // mmol de glucosa en el depósito
	double Lactato() const { double s = 0; for (const FUnidad& q : u) s += kg * q.F0 / F0 * q.g.lac; return s; }
	double Falta() const { double s = 0; for (const FUnidad& q : u) s += kg * q.F0 / F0 * std::max(0., q.g.glu0 - q.g.glu); return s; }
	void Rellena(double parte) { for (FUnidad& q : u) q.g.glu += parte * std::max(0., q.g.glu0 - q.g.glu); }   // la misma parte de lo que le falta a cada una
	// Parado del todo no hace falta resolver las fibras: solo sigue saliendo el lactato y la sangre paga el gasto de fondo
	void Reposa(double dt) { san += dt * .008 * kg; lac = 1 + (lac - 1) * std::exp(-.0012 * dt); for (FUnidad& q : u) { const double e = std::max(0., q.g.lac - 1) * (1 - std::exp(-.0012 * dt)); q.g.lac -= e; ech += kg * q.F0 / F0 * e; } }
	static double Largo(double x) { const double z = (x - 1) / .45; return std::exp(-z * z); }
	// Hill: (F + a)(v + b) = b(F0 + a), con a = .25 F0. Al estirarse aguanta más, hasta 1,4 veces.
	static double Vel(double w) { return w >= 1 ? 0 : w >= 0 ? (1 - w) / (1 + 4 * w) : 1.4 - .4 * (1 + w) / (1 - 7.6 * w); }
	double Tendon(double s) const { if (s <= 0) return 0; const double x = s / dT; return x < 1.5 ? (std::exp(3 * x) - 1) / 19.0855 : 4.664 + 14.15 * (x - 1.5); }
	// Al apretar mucho, el músculo aplasta sus propios vasos: por encima de dos tercios de la fuerza no le entra sangre.
	// manda: orden que llega a la médula (0 a 1). L: largo del conjunto fibra + estiramiento del tendón, que impone el hueso (cm)
	void Paso(double dt, double manda, double L, double aire, double adr)
	{
		L -= holg; freno += dt / .05 * (std::max(0., F / duele - 1) - freno); manda *= nervio / (1 + 4 * freno);
		comun += dt * -comun / .05 + std::sqrt(2 * dt / .05) * Gau(); const double E = std::max(0., manda * (1 + ruido * comun)), paso = std::max(0., 1 - 1.5 * act), rL = 1 / L0, rT = 1 / dT; aire *= paso; aireS += aire * dt; tG += dt; int k0 = 0; double f0 = 0, a0 = 0, l0 = 0, S = 0;
		for (FUnidad& q : u)
		{
			const double rC = 1 / q.CT; q.pulso = false;
			if (E > q.umb) { const double f = std::min(q.f1, q.f0 + (q.f1 - q.f0) * (E - q.umb) / (.9 - q.umb)); if (grupo) { q.z += dt * f * 2.718 * rC; k0++; } else { q.fase += dt * f * (1 + 1.2 * Gau()); if (q.fase >= 1) { q.fase -= 1; q.pulso = true; k0++; } } }
			// cada pulso da una sacudida; si llegan seguidos se suman hasta fundirse
			if (q.pulso) q.z += 2.718 * rC;
			q.y += dt * q.z; q.z -= dt * rC * (2 * q.z + q.y * rC); if (q.y < 1e-9 && q.z < 1e-9) q.y = q.z = 0; const double y = std::max(0., q.y), s3 = y * y * y; q.a = std::min(1., 1.06 * s3 / (s3 + 4.9));
			const double r = q.lc * rL, fl = Largo(r), A = q.a * q.an * fl, pe = r > 1.05 ? .02 * (std::exp(5 * (r - 1.05)) - 1) : 0, x0 = (L - q.lc) * rT;
			// una fibra que no dispara y tiene el tendón flojo solo sigue al hueso: no hay nada que resolver
			if (q.a < 1e-4 && pe == 0 && x0 < .002 && x0 > -.05) { q.v = (q.lc - L) / dt; q.lc = L; q.F = 0; }
			else
			{
				// Velocidad a la que la fuerza de la fibra iguala a la de su tendón (implícito, así no salta). En 1 ms el tendón cambia
				// muy poco: su exponencial se calcula una vez y el resto es su desarrollo hasta la quinta. La raíz sale por Newton desde
				// la velocidad de hace 1 ms, sin dejarla salir del tramo donde se sabe que está.
				const double e0 = x0 < 1.8 ? std::exp(3 * x0) : 0, h = dt * q.vmax * rT; double dTe = 0;
				auto Ten = [&](double d) { const double x = x0 + d; if (x <= 0) { dTe = 0; return 0.; } if (x >= 1.5 || e0 == 0) { dTe = 14.15; return Tendon(x * dT); } const double z = 3 * d, e = e0 * (1 + z * (1 + z * (.5 + z * (1 / 6. + z * (1 / 24. + z * (1 / 120.)))))); dTe = 3 / 19.0855 * e; return (e - 1) * (1 / 19.0855); };
				double lo = -1, hi = 1, w = std::max(-.95, std::min(.95, q.v / q.vmax));
				for (int k = 0; k < 24; k++)
				{
					const double den = 1 / (w >= 0 ? 1 + 4 * w : 1 - 7.6 * w), V = w >= 0 ? (1 - w) * den : 1.4 - .4 * (1 + w) * den, dV = (w >= 0 ? -5 : -3.44) * den * den, g = A * V + pe - .05 * w - Ten(h * w); (g > 0 ? lo : hi) = w;
					double d = -g / (A * dV - .05 - dTe * h); if (d < 1e-4 && d > -1e-4) { w += d; break; } double n = w + d; if (n <= lo || n >= hi) n = .5 * (lo + hi); w = n;
				}
				q.v = w * q.vmax; const double l1 = std::max(.45 * L0, std::min(1.6 * L0, q.lc - dt * q.v)); q.F = q.F0 * Ten((q.lc - l1) * rT); q.lc = l1; if (q.v > 0) W += dt * q.F * q.v * .01;
			}
			q.pide += dt * (.008 + precio * q.caro * q.a * q.an * (.25 + .75 * fl) * (q.v > 0 ? 1 + .8 * q.v / q.vmax : alarga)); q.aS += dt * q.a;
			f0 += q.F; S += q.F0; a0 += q.F0 * q.a; l0 += q.F0 * q.lc;
		}
		F = f0; K = k0; act = a0 / S; lf = l0 * rL / S; if (tG < .0095) return;
		// El combustible cambia en segundos, no en milisegundos: se resuelve cada 10 ms con lo que se ha gastado en ellos
		const double T = tG, ai = aireS / T; tG = aireS = 0; pideO = atp = pcr = lac = glu = 0;
		for (FUnidad& q : u)
		{
			const double m = kg * q.F0 / F0; q.g.Paso(T, q.pide / T, q.aS / T, ai, adr, llega); q.pide = q.aS = 0; q.an = q.g.Animo() * q.g.Paga(); dep += T * m * (q.g.oxi - q.g.oxS) / 32; san += T * m * q.g.oxS; ech += T * m * q.g.sale;
			pideO += m * q.g.vOxi * std::max(0., 1 - q.g.pcr / q.g.pcr0); atpTot += T * m * q.g.gasta; gluTot += T * m * ((q.g.oxi - q.g.oxS) / 32 + q.g.sin / 3);
			atp += q.F0 * q.g.atp / 8.2; pcr += q.F0 * q.g.pcr / q.g.pcr0; lac += q.F0 * q.g.lac; glu += q.F0 * q.g.glu / q.g.glu0;
		}
		atp /= S; pcr /= S; lac /= S; glu /= S;
	}
};
// Pantorrilla y tobillo de una pierna (la otra hace lo mismo). El cerebro pide un ángulo; la médula lo compara con el que
// siente, 40 ms tarde, y reparte la orden: cuando empuja el de atrás, afloja el de delante.
struct FPierna
{
	FMusculo m[3]; double an = 0, om = 0, meta = 0, fase = 0, ritmo = .5, amp = .45, t = 0, orden = 0, adr = 0, resto = 0, M = 0, aire = 1, pideQ = 0, bombeo = 0, lfa = 1; bool on = false, pie = false; int nK = 0, bin = 0; std::vector<float> ra = std::vector<float>(40, 0.f), rw = std::vector<float>(40, 0.f); int ir = 0;
	std::vector<unsigned char> disp; int id = 0; static const int NB = 100;   // disparos de los últimos 2 s, en casillas de 20 ms
	void Inicia() { m[0].Inicia(60, 5.5, .9, 2200, .42, .5, 11); m[1].Inicia(60, 4.4, .9, 3500, .54, .85, 23); m[2].Inicia(30, 6.8, .7, 700, .16, .7, 37); disp.assign(NB * 150, 0); }
	double quieta = 0; void Reposa(double d) { quieta += d; if (quieta < .1) return; for (FMusculo& x : m) x.Reposa(quieta); quieta = 0; }
	void Paso(double total) { resto += total; while (resto >= .0005) { resto -= .001; Uno(.001); } }
	void Uno(double dt)
	{
		t += dt; if (on) { fase += dt * ritmo; if (fase >= 1) fase -= 1; } else fase = 0; const double q = on ? .5 - .5 * std::cos(6.28318530718 * fase) : 0; meta = amp * q; const double velo = on ? amp * 3.14159265 * ritmo * std::sin(6.28318530718 * fase) : 0;
		const double sa = ra[ir], sw = rw[ir]; ra[ir] = (float)an; rw[ir] = (float)om; ir = (ir + 1) % 40;
		// carga: de pie, el peso del cuerpo cae sobre la punta, 13 cm por delante del tobillo
		const double P = pie ? 35 * 9.81 * .13 * std::cos(an) : 0, I = pie ? .6 : .012, previo = on && pie ? (.17 + .5 * std::max(0., an)) * std::min(1., 8 * q) : 0;
		orden = !on ? 0 : previo + (pie ? .9 : .5) * (meta - sa) + (pie ? .12 : .03) * (velo - sw); const double atr = std::max(0., std::min(1., orden)), del = std::max(0., std::min(1., -orden));
		m[0].Paso(dt, atr, 5.6 - 5 * an, aire, adr); m[1].Paso(dt, atr, 4.5 - 5 * an, aire, adr); m[2].Paso(dt, del, 6.8 + 4 * an, aire, adr);
		M = .05 * (m[0].F + m[1].F) - .04 * m[2].F; double T = M - P - (pie ? 3. : .25) * om; if (an > .75) T -= 400 * (an - .75); if (pie && an < 0) T += 6000 * -an - 60 * om; if (!pie && an < -.3) T += 60 * (-.3 - an); if (!pie) T -= 1.5 * an;
		om += dt * T / I; an += dt * om;
		const double l = (m[0].lf * 2 + m[1].lf * 3) / 5; bombeo += std::max(0., lfa - l); lfa = l;                    // lo que se ha acortado; lo recoge la circulación
		// oxígeno: 5 ATP por molécula, 22,4 ml por mmol, y la sangre deja 0,15 ml por ml. Dos piernas.
		pideQ += dt * (2 * (m[0].pideO + m[1].pideO + m[2].pideO) / 5 * 22.4 / .15 - pideQ) / 5;
		if (++bin >= 20) { bin = 0; id = (id + 1) % NB; for (int i = 0; i < 150; i++) disp[id * 150 + i] = 0; } int i = 0; for (const FMusculo& x : m) for (const FUnidad& u : x.u) { if (u.pulso) disp[id * 150 + i] = 1; i++; }
	}
};
}

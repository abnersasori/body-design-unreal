// Lesiones del aparato que se mueve y su recuperación con fisioterapia. Educativo.
// Una lesión cambia una propiedad de la pieza: rigidez, largo o resistencia del tendón, sección del músculo, unidades motoras a
// las que llega la orden, dolor que la frena, recorrido o roce de la articulación. El movimiento sale después de Esqueleto.h.
// Dos relojes separados: aquí el tejido cambia por DÍAS (AvanzaDias) según la carga que recibe; el cuerpo se mueve por MILISEGUNDOS.
//
// MEDIDO [m], AJUSTADO a una medida que se dice al lado [a], SUPUESTO [s].
//  [WA] Wall 2014: rodilla inmóvil, sección del cuádriceps -3,5 % a 5 días y -8,4 % a 14; fuerza -9,0 y -22,9 %. PubMed 24168489.
//  [SU] Suetta 2009: tras 2 semanas inmóvil, 4 de entrenamiento devuelven la fuerza de partida. J Appl Physiol 107:1172.
//  [DB] de Boer 2007, citado en revisiones: rigidez del tendón rotuliano -10 % a 14 días sin carga y -30 % a 23.
//  [HE] Heikkinen 2017: Aquiles sin coser, a 18 meses, 19 mm más largo que cosido y 10-18 % menos fuerza.
//  [WR] Wren 2001: el Aquiles rompe a 86 MPa. Otra serie rompe a 5649 +- 566 N (n = 5, cita de segunda mano).
//  [AS] Askling 2013: isquiotibiales, vuelta al deporte a los 28 días con ejercicios en alargamiento y 51 con los corrientes.
//  [MA] Maniar 2016: fuerza y amplitud de los isquiotibiales vuelven entre 20 y 50 días.
//  [BR] Breda 2021: rotuliano, a 24 semanas +28 puntos (de 100) con carga progresiva y +18 con excéntricos dolorosos.
//  [RI] Rio 2015: una tanda de isométricos sube la fuerza un 18,7 % y calma al menos 45 min (6 personas). PubMed 25979840.
//  [FR] Fransen 2015: artrosis, el ejercicio quita 12 puntos de dolor (de 100). [ME] Messier 2021: no cambia la carga de la rodilla.
//  [PE] Artrosis: al cuádriceps le falta entre un 10 y un 56 % de fuerza. PMC3435919.
//  [NE] Nervio peroneo comprimido: más del 90 % se recupera en unas 9 semanas; si hay axones rotos, 6 a 18 meses; crecen 1 mm al día.
#pragma once
#include "Esqueleto.h"
#include <cstdio>
#include <string>
namespace Lesion
{
using namespace Esqueleto;
enum ELesion { NINGUNA, AQUILES, ISQUIOS, ROTULIANO, CUADRICEPS, ARTROSIS, PERONEO, NL };
enum ETrat { REPOSO, MOVILIDAD, ISOMETRICO, EXCENTRICO, PESADA, GRADUAL, INMEDIATA, NT };
static const char* const NomLesion[NL] = { "Sin lesión", "Rotura del tendón de Aquiles", "Desgarro de isquiotibiales", "Tendón rotuliano irritado", "Cuádriceps débil tras inmovilizar", "Artrosis de rodilla", "Nervio peroneo que no conduce" };
static const char* const QueEs[NL] = { "Todo en su sitio.",
	"El cable que une la pantorrilla con el talón está cortado en parte o del todo. Aunque el músculo tire, el pie no empuja.",
	"Parte de las fibras de detrás del muslo se ha roto. Duele al tirar y al estirar.",
	"El tendón de debajo de la rótula aguanta menos carga de la que se le pide y el dolor frena al cuádriceps.",
	"Sin carga, el músculo pierde sección y al cerebro le cuesta usarlo. La gravedad son las semanas inmóvil: 1 son cuatro.",
	"El cartílago gastado roza más, quita recorrido y el dolor frena al cuádriceps. El cartílago no vuelve; la fuerza y el dolor sí mejoran.",
	"La orden no llega al músculo que levanta la punta del pie. Hasta 0,5 es compresión; por encima hay axones que tienen que volver a crecer." };
static const char* const NomTrat[NT] = { "Reposo", "Movilidad pasiva", "Isométricos", "Excéntricos", "Carga pesada y lenta", "Carga gradual", "Volver a todo desde el primer día" };
static const char* const QueHace[NT] = { "Sin carga ni movimiento.", "Otra persona mueve la articulación, sin fuerza propia.", "Apretar sin moverse, a media carga.", "Frenar el peso mientras el músculo se alarga.",
	"Mucho peso, despacio, tres días por semana.", "La carga sube a la vez que la resistencia del tejido, sin pasar de tres cuartos de lo que aguanta.", "Carga máxima sin mirar cuánto aguanta el tejido." };
// Una articulación tiene dos sentidos: 0 = extensión de cadera o rodilla y punta arriba; 1 = flexión y punta abajo
struct FMedida
{
	double dia = 0, dolor = 0, resiste = 1, rigidez = 1, seccion = 1, orden = 1, largo = 0;   // dolor 0 a 100; resistencia, rigidez, sección y orden en veces lo sano; cm que ha quedado largo el tendón
	double fuerza[NJ][2] = {}, sana[NJ][2] = {}, recorrido[NJ][2] = {}, recSano[NJ][2] = {};    // Nm; grados en cada sentido
	double tendon = 0, tendonSano = 0, rotura = 0, margen = 0, carga[NJ] = {}, cargaSana[NJ] = {}, fondo = 0;   // picos en N al agacharse, lado malo y bueno; N a los que rompe; rotura / pico; grados de rodilla alcanzados
	bool probado = false, enPie = false, sentadilla = false; int roturas = 0;
	double Pct(int j, int s) const { return sana[j][s] > 0 ? 100 * fuerza[j][s] / sana[j][s] : 0; }
};
struct FCaso
{
	ELesion les = NINGUNA; ETrat tra = GRADUAL; double g = 0, dia = 0; int lado = 0, roturas = 0; bool cosido = false, recien = false;   // recien: justo después de una tanda de isométricos (45 min)
	// Tejido: I resistencia, K rigidez, M sección, N orden, D dolor (0 a 1), H cm de más en el tendón, A cuánto se ha adaptado el músculo a eso, C recorrido perdido (grados)
	double I = 1, K = 1, M = 1, N = 1, D = 0, D0 = 0, H = 0, A = 0, C = 0, prensa = 0, corte = 0;   // prensa y corte: parte del nervio comprimida y con axones rotos
	FPiernas sano; bool listo = false;
	void Toca(bool (&t)[NM]) const { for (bool& b : t) b = false; switch (les) { case AQUILES: t[GAS] = t[SOL] = true; break; case ISQUIOS: t[HAM] = true; break; case ROTULIANO: case CUADRICEPS: case ARTROSIS: t[VAS] = t[RF] = true; break; case PERONEO: t[TA] = true; break; default: break; } }
	// N a los que rompe el tendón sano. Aquiles 5650 [m]; rotuliano, 86 MPa [WR] por 1,1 cm2 [s]; isquiotibiales y tibial, el doble de la fuerza del músculo [s]
	double RompeSano() const { return les == AQUILES ? 5650 : les == ISQUIOS ? 6000 : les == PERONEO ? 3200 : 9460; }
	void Pon(ELesion l, double gravedad, int pierna = 0, bool cosida = false)
	{
		if (!listo) { sano.Inicia(); listo = true; }
		les = l; g = l == NINGUNA ? 0 : std::max(0., std::min(1., gravedad)); lado = pierna; cosido = cosida; dia = 0; roturas = 0; recien = false; I = K = M = N = 1; D = D0 = H = A = C = prensa = corte = 0;
		switch (les)
		{
		case AQUILES: I = K = std::max(.03, 1 - g); D = .5 * g; H = (cosido ? .7 : 2.6) * g * g * g; break;      // 19 mm entre cosido y sin coser [HE]; los 0,7 de partida [s]
		case ISQUIOS: I = 1 - .75 * g; D = .8 * g; C = 40 * g; break;                                              // [s], para que el déficit y su vuelta caigan en [MA]
		case ROTULIANO: I = 1 - .5 * g; K = 1 - .3 * g; D = .75 * g; break;                                        // con 0,6 parte de 55 puntos de 100, como en [BR]
		case CUADRICEPS: { const ETrat t0 = tra; tra = REPOSO; Dias(28 * g); tra = t0; dia = 0; break; }              // no se pone a mano: sale de pasar esos días sin carga
		case ARTROSIS: I = 1 - .4 * g; D = .8 * g; M = 1 - .2 * g; N = 1 - .15 * g; C = 12 * g; break;             // déficit de fuerza entre 10 y 56 % según la gravedad [PE] [a]
		case PERONEO: corte = std::max(0., 2 * g - 1); prensa = std::min(1., 2 * g) - corte; break;
		default: break;
		}
		D0 = D;
	}
	void Trata(ETrat t) { tra = t; recien = false; }
	// Carga del día, en veces la fuerza máxima sana. Las que miran el tejido piden una parte de lo que aguanta hoy; las otras no.
	double Carga() const
	{
		switch (tra)
		{
		case MOVILIDAD: return .05; case ISOMETRICO: return std::min(.7, .6 * I);              // 70 % del máximo [RI]
		case EXCENTRICO: return std::min(1.1, (les == ROTULIANO ? 1.2 : 1.) * I);               // en el rotuliano se hacen con dolor, a propósito [BR]
		case PESADA: return std::min(.85, .95 * I); case GRADUAL: return std::min(.9, .75 * I); case INMEDIATA: return 1.3; default: return 0; }
	}
	void AvanzaDias(double d) { recien = false; if (les != NINGUNA) Dias(d); }
	void HazTanda() { recien = tra == ISOMETRICO; }
	void Dias(double d) { while (d > 1e-9) { const double h = std::min(.25, d); d -= h; Dia(h); } }
	static double Va(double x, double meta, double tau, double h) { return meta + (x - meta) * std::exp(-h / tau); }
	void Dia(double h)
	{
		dia += h; const double lleg = Conduce(), c = Carga() * lleg, r = c / std::max(.03, I), pasa = std::max(0., r - 1.25), vida = tra == REPOSO ? 0 : .28 * lleg * std::min(1., 1.3 * I), cm = std::max(c, vida);   // vida: andar y estar de pie, si el tejido deja [s]
		// Carga justa: por debajo de media resistencia estimula poco; por encima de ella irrita. A 1,2 vale la mitad que a 0,75 [a a BR]
		const double S = r < 1 ? std::min(1., r / .7) : std::max(0., 1 - (r - 1) / .42), alarga = tra == EXCENTRICO ? 1 : tra == GRADUAL ? .15 : tra == PESADA ? .4 : 0;
		// --- músculo: sin carga baja hacia un suelo; con carga sube, y con mucha pasa de donde estaba
		const double uso = std::min(1., cm / .28), extra = std::max(0., std::min(1., (cm - .45) / .4)) * std::max(0., 1 - 6 * pasa), mM = .7 + .3 * uso + .1 * extra, mN = .6 + .4 * uso;
		M = Va(M, mM, mM < M ? 40 : 45 - 22 * extra, h);                                                              // bajada [a a WA]; subida [a a SU]
		N = Va(N, mN, mN < N ? 30 : 22 - 13 * extra, h);
		// --- tejido
		double kI = 0, kD = 0, sD = 0, tope = 1;
		switch (les)
		{
		case AQUILES: kI = .011; kD = .03; tope = .9; break;                                                          // [s]: la cicatriz no llega a ser el tendón de antes
		case ISQUIOS: kI = .026 * (1 + .8 * alarga); kD = .035 * (1 + .6 * alarga); break;                          // [a a AS]: estirar bajo carga es lo que los separa
		case ROTULIANO: kI = .006; kD = .0063; break;                                                                 // [a a BR]
		case ARTROSIS: kI = 0; tope = I; kD = .02; sD = .73 * D0; break;                                              // baja 12 puntos y ahí se queda [a a FR]
		default: kI = .01; kD = .02; break;
		}
		const double b = les == ROTULIANO || les == ARTROSIS ? .05 : .35;                                             // lo que cura sin carga: mucho en un desgarro, casi nada en un tendón irritado [s]
		I += h * (kI * std::max(0., tope - I) * (b + (1 - b) * S) - .02 * pasa * I); I = std::max(.03, I);
		D += h * (-kD * std::max(0., D - sD) * (b + (1 - b) * S) + .03 * pasa * (1 - D)); D = std::max(0., std::min(1., D));
		{ const bool roto = les == AQUILES || les == ISQUIOS; const double base = les == AQUILES ? I : 1, meta = roto ? base * (tra == REPOSO ? .8 : 1) : (cm < .1 ? .5 : 1 + .15 * extra); K = les == AQUILES && meta < K ? meta : Va(K, meta, roto ? 10 : meta < K ? 45 : 70, h); }   // rigidez sin carga entre las dos medidas de [DB]; con carga alta sube [s]
		// --- tendón que queda largo: la cicatriz blanda cede si se tira de ella; el músculo pierde sarcómeros en serie y recupera parte de la tensión
		if (les == AQUILES) { H = std::min(5., H + h * .02 * std::max(0., r - .8) * (1 - I) * (H > .2)); A = Va(A, .84, 60, h); }   // .84 [a a HE]
		// --- recorrido: se pierde sin mover y vuelve moviendo [s]
		{ const double fijo = les == ARTROSIS ? 10 * g : 0, quieto = tra == REPOSO ? 1 : 0; if (quieto > 0 && les != ISQUIOS) C = Va(C, std::max(fijo, 20.), 60, h); else C = Va(C, fijo, (les == ISQUIOS ? 20 : 25) / (tra == REPOSO ? .5 : 1 + .6 * alarga + .3 * (tra == MOVILIDAD)), h); }
		// --- se vuelve a romper: la carga pasa de 2,5 veces la que el tejido tolera a diario [s]
		if ((les == AQUILES || les == ISQUIOS) && r > 2.5 && I < .5) { if (I > .2 || roturas == 0) roturas++; I = les == AQUILES ? .03 : .15; if (les == AQUILES) K = I; if (les == AQUILES) H = std::min(5., H + .5 * h); D = std::max(D, .5); }
	}
	// Parte de las unidades motoras a las que llega la orden. La compresión se quita sola en unas 9 semanas; el axón roto espera un
	// mes [s] y crece 1 mm al día por 10 a 45 cm, que con el retraso da los 6 a 18 meses de [NE]. La fisioterapia no lo acelera.
	// x: sitio de la unidad en la fila (0 a 1), y así cada una vuelve en su día.
	bool Llega(double x) const { if (les != PERONEO) return true; if (x < corte) return dia > 30 + 100 + 350 * x; if (x < corte + prensa) return dia > 63 * (x - corte) / std::max(1e-9, prensa) + 3; return true; }
	double Conduce() const { if (les != PERONEO) return 1; double n = 0; for (int i = 0; i < 24; i++) n += Llega((i + .5) / 24); return n / 24; }   // un músculo sin nervio no se carga por más que se le pida, y adelgaza
	double Freno() const { return recien || les == ISQUIOS ? 0 : .35 * D; }   // con 55 puntos el dolor quita un 16 %, y una tanda de isométricos lo devuelve: +18,7 % [a a RI]
	// Pone la lesión en las piernas que se mueven. Se puede llamar en cualquier momento; siempre parte de lo sano. La masa del músculo no se toca, para no abrir la cuenta de Combustible.h.
	void Aplica(FPiernas& P)
	{
		if (!listo) { sano.Inicia(); listo = true; }
		bool t[NM]; Toca(t);
		for (int s = 0; s < 2; s++)
		{
			for (int k = 0; k < NM; k++)
			{
				Musculo::FMusculo& m = P.m[s][k]; const Musculo::FMusculo& o = sano.m[0][k]; const bool mal = s == lado && t[k]; const double f = mal ? M : 1; m.F0 = o.F0 * f; const int n = (int)m.u.size();
				for (int i = 0; i < n; i++) { m.u[i].F0 = o.u[i].F0 * f; m.u[i].umb = mal && !Llega((i * 7 % n + .5) / n) ? 1e9 : o.u[i].umb; }   // las unidades cortadas van salteadas entre pequeñas y grandes
				// el tendón es el mismo aunque el músculo adelgace: a su nuevo tope estira lo que antes estiraba con esa fuerza
				m.dT = o.dT; m.holg = 0; m.nervio = 1; m.duele = 1e12;
				if (mal) { if (f != 1 || K != 1) m.dT = o.dT * std::log(1 + 19.0855 * f) / std::log(20.0855) / K; m.holg = les == AQUILES ? H * (1 - A) : les == ISQUIOS ? -C * Rad * 5.6 : 0; m.nervio = Orden(o, N * (1 - Freno())); if (les == ISQUIOS) m.duele = o.F0 * 1.3 * I * (1 - .6 * D); }   // la fibra rota duele al tirar: a los pocos días falta más de un tercio de la fuerza [a a MA]
			}
			P.cambiada[s] = les != NINGUNA && s == lado; for (int j = 0; j < NJ; j++) P.dlo[s][j] = P.dhi[s][j] = P.roce[s][j] = 0;
		}
		if (les == AQUILES || les == PERONEO) P.dlo[lado][TOBILLO] = C * Rad;                                          // punta arriba
		if (les == ROTULIANO || les == CUADRICEPS || les == ARTROSIS) { P.dlo[lado][RODILLA] = .3 * C * Rad; P.dhi[lado][RODILLA] = C * Rad; }
		if (les == ARTROSIS) P.roce[lado][RODILLA] = 3 * g;                                                             // Nm por rad/s de más [s]
	}
	// Parte de la fuerza que da la fibra con una orden sostenida (la misma cuenta que Musculo.h en régimen)
	static double Activa(const Musculo::FMusculo& m, double E) { double a = 0; for (const auto& u : m.u) if (E > u.umb) { const double f = std::min(u.f1, u.f0 + (u.f1 - u.f0) * (E - u.umb) / (.9 - u.umb)), y = 2.718 * u.CT * f, c = y * y * y; a += u.F0 * std::min(1., 1.06 * c / (c + 4.9)); } return a / m.F0; }
	// Orden con la que el músculo da solo esa parte de su fuerza: lo que se mide al comparar la orden propia con un pulso eléctrico
	static double Orden(const Musculo::FMusculo& m, double parte) { if (parte >= 1) return 1; const double T = parte * Activa(m, 1); double a = 0, b = 1; for (int k = 0; k < 30; k++) { const double x = .5 * (a + b); (Activa(m, x) < T ? a : b) = x; } return b; }
	// Fuerza que da un músculo quieto a orden máxima, contando nervio, dolor y holgura
	static double Quieta(const Musculo::FMusculo& m, double l, double manda)
	{
		auto Fz = [&](double E) { const double a = Activa(m, E); double c0 = .3 * m.L0, c1 = 1.8 * m.L0; for (int k = 0; k < 40; k++) { const double c = .5 * (c0 + c1); (a * Musculo::FMusculo::Largo(c / m.L0) + .02 * (std::exp(5 * std::max(0., c / m.L0 - 1.05)) - 1) > m.Tendon(l - m.holg - c) ? c1 : c0) = c; } return m.F0 * m.Tendon(l - m.holg - .5 * (c0 + c1)); };
		const double E = manda * m.nervio; double F = Fz(E); if (F <= m.duele || E <= 0) return F; double a = 0, b = E; for (int k = 0; k < 20; k++) { const double x = .5 * (a + b); F = Fz(x); (x < E / (1 + 4 * std::max(0., F / m.duele - 1)) ? a : b) = x; } return F;
	}
	// Par máximo de una pierna: el mejor ángulo de una articulación en un sentido, con los músculos que empujan en él. Se descuenta lo que tiran sin orden, como en el aparato de medir
	static double Fuerza(const FPiernas& P, int s, int j, int sen)
	{
		const double sg = j == TOBILLO ? (sen ? 1 : -1) : sen ? 1 : -1; double mejor = 0;
		for (double x = j == TOBILLO ? -15 : 0; x <= (j == CADERA ? 90 : j == RODILLA ? 100 : 30); x += 5)
		{
			const double q[NJ] = { j == CADERA ? x * Rad : 80 * Rad, j == RODILLA ? x * Rad : j == CADERA ? x * Rad : 30 * Rad, j == TOBILLO ? x * Rad : 0 }; if (q[j] < P.lo[j] + P.dlo[s][j] - .01 - (j == RODILLA ? 2 * Rad : 0) || q[j] > P.hi[j] - P.dhi[s][j]) continue;
			double p[NJ], T = 0; for (int k = 0; k < NM; k++) { const double l = Largo(k, q[0], q[1], q[2], p); if (p[j] * sg > 0) T += p[j] * sg * .01 * std::max(0., Quieta(P.m[s][k], l, 1) - Quieta(P.m[s][k], l, 0)); } mejor = std::max(mejor, T);
		}
		return mejor;
	}
	// Hasta dónde deja llegar otra persona, empujando con 15 Nm [s]: músculos sin orden más ligamentos. Cadera con la rodilla recta: la prueba de la pierna recta.
	static double Recorrido(const FPiernas& P, int s, int j, int sen)
	{
		const double d = (sen ? 1 : -1) * .5 * Rad; double q[NJ] = { j == RODILLA ? 60 * Rad : 0, j == CADERA ? 5 * Rad : j == TOBILLO ? 40 * Rad : 60 * Rad, 0 }; if (j == CADERA && !sen) q[RODILLA] = 20 * Rad;
		for (int i = 0; i < 400; i++) { q[j] += d; double p[NJ], T = 0, kd = 0; for (int k = 0; k < NM; k++) { const double l = Largo(k, q[0], q[1], q[2], p); T += p[j] * .01 * Quieta(P.m[s][k], l, 0); } T += Ligamento(q[j], P.lo[j] + P.dlo[s][j], P.hi[j] - P.dhi[s][j], kd); if (T * (sen ? -1 : 1) > 15) break; }
		return q[j] / Rad;
	}
	// Todas las medidas. Con mueve se le pide de verdad: 3 s de pie, agacharse a 60 grados y subir (14 s de cuerpo, de 0,4 a 1,3 s de máquina: llamarlo fuera del hilo del dibujo).
	FMedida Mide(bool mueve = true)
	{
		FPiernas P; P.Inicia(); Aplica(P); FMedida z; z.dia = dia; z.dolor = 100 * D * (recien ? .3 : 1); z.resiste = I; z.rigidez = K; z.seccion = M; z.orden = N * (1 - Freno()); z.largo = H; z.roturas = roturas; z.rotura = RompeSano() * I; const int s = lado, b = 1 - lado; bool t[NM]; Toca(t);
		if (les == PERONEO) { double n = 0; for (const auto& u : P.m[s][TA].u) n += u.umb < 1; z.orden *= n / P.m[s][TA].u.size(); }
		for (int j = 0; j < NJ; j++) for (int e = 0; e < 2; e++) { z.fuerza[j][e] = Fuerza(P, s, j, e); z.sana[j][e] = Fuerza(P, b, j, e); z.recorrido[j][e] = Recorrido(P, s, j, e); z.recSano[j][e] = Recorrido(P, b, j, e); }
		if (!mueve) return z;
		// tres intentos con distinto temblor: cerca del límite, una caída suelta no dice que no pueda
		z.probado = true; for (unsigned vez = 0; vez < 3 && !z.sentadilla; vez++) { P = FPiernas(); P.Inicia(); Aplica(P); for (auto& f : P.m) for (auto& m : f) m.sem += vez * 7919u; Prueba(P, t, z); }
		z.margen = z.tendon > 1 ? z.rotura / z.tendon : 0; return z;
	}
	void Prueba(FPiernas& P, const bool (&t)[NM], FMedida& z) const
	{
		const int s = lado, b = 1 - lado; z.enPie = true; z.tendon = z.tendonSano = z.fondo = 0; for (int j = 0; j < NJ; j++) z.carga[j] = z.cargaSana[j] = 0;
		FPostura C1; P.Coloca(C1.rodilla, 0, C1.avance); P.sujeto = true; for (int i = 0; i < 600; i++) { C1.Paso(.001, P); P.Paso(.001); } P.sujeto = false; bool cae = false;
		for (int i = 0; i < 14000; i++)
		{
			const double x = i * .001; auto S = [](double u) { u = std::max(0., std::min(1., u)); return u * u * (3 - 2 * u); }; const double u = S((x - 3) / 2) - S((x - 7) / 2); C1.rodilla = (5 + 55 * u) * Rad; C1.tronco = -30 * u * Rad; C1.Paso(.001, P); P.Paso(.001);
			if (P.caido || P.q[1] < .45 || !(P.q[1] < 3)) { cae = true; if (x < 3) z.enPie = false; break; }
			if (x > .5) { double f = 0, h = 0; for (int k = 0; k < NM; k++) if (t[k]) { f += P.F[s][k]; h += P.F[b][k]; } z.tendon = std::max(z.tendon, f); z.tendonSano = std::max(z.tendonSano, h); for (int j = 0; j < NJ; j++) { z.carga[j] = std::max(z.carga[j], P.hueso[s][j]); z.cargaSana[j] = std::max(z.cargaSana[j], P.hueso[b][j]); } z.fondo = std::max(z.fondo, P.Ang(s, RODILLA) / Rad); }
		}
		z.sentadilla = !cae && z.fondo > 50 && P.Ang(s, RODILLA) < 25 * Rad;
	}
	// Los dos sentidos de fuerza que hay que mirar en cada lesión
	void Clave(int& j, int& e) const { j = les == AQUILES || les == PERONEO ? TOBILLO : RODILLA; e = les == AQUILES || les == ISQUIOS ? 1 : 0; }
	// Listo para volver: fuerza al 90 % del otro lado, dolor por debajo de 10 y sin recorrido perdido (el criterio corriente) [s]
	bool Vuelve(const FMedida& z) const { int j, e; Clave(j, e); return z.Pct(j, e) >= 90 && z.dolor < 10 && C < 6 + (les == ARTROSIS ? 10 * g : 0); }
	// Qué está pasando, en una frase, mirando la carga de hoy contra lo que aguanta
	std::string Consejo() const
	{
		if (les == NINGUNA) return "Sin lesión.";
		const double r = Carga() * Conduce() / std::max(.03, I);
		if (roturas > 0 && tra == INMEDIATA) return "Se ha vuelto a romper: la carga pasa de lo que el tejido aguanta.";
		if (r > 1.25) return "Demasiada carga: el tejido se daña más rápido de lo que se repara.";
		if (les == PERONEO) return tra == REPOSO ? "El nervio vuelve a su ritmo, pero el tobillo se queda rígido por no moverlo." : "El nervio marca el tiempo. Mover el tobillo evita que quede rígido mientras tanto.";
		if (tra == REPOSO) return "Sin carga, el músculo pierde sección y orden, y la articulación se queda rígida.";
		if (r > 1.05) return "Carga justo por encima de lo tolerado: mejora, pero más despacio y con dolor.";
		if (r < .3) return "Carga muy baja: conserva el recorrido, pero no pide al tejido que se haga más fuerte.";
		return "Carga adecuada: el tejido gana resistencia y el músculo se conserva o crece.";
	}
	std::string Texto(const FMedida& z) const
	{
		int j, e; Clave(j, e); char t[400]; std::snprintf(t, sizeof t, "Día %.0f. Fuerza %.0f %% del otro lado, dolor %.0f de 100, el tejido aguanta el %.0f %% de lo sano.%s", z.dia, z.Pct(j, e), z.dolor, 100 * z.resiste, !z.probado ? "" : !z.enPie ? " No se tiene de pie." : z.sentadilla ? " Hace la sentadilla de 60 grados." : " De pie aguanta, la sentadilla no."); return t;
	}
};
}

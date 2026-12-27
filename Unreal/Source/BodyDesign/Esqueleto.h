// Esqueleto: dos piernas y un brazo como cuerpos rígidos movidos solo por la fuerza de sus músculos, el peso y el suelo.
// Plano sagital. x adelante, y arriba, ángulos absolutos en contra del reloj con 0 = de pie. m, kg, N, rad; los largos de
// músculo en cm porque así los usa Musculo.h. Sin dependencias de Unreal.
//
// DE DÓNDE SALE CADA TABLA
//  [GH] Geyer y Herr 2010, "A muscle-reflex model...", IEEE TNSRE 18(3):263, tablas II y III: fuerza, fibra, tendón, palancas.
//  [SG] Song y Geyer 2013, EMBC, tabla I: segmentos de una persona de 1,80 m y 80 kg. Es la misma tabla II de músculos.
//  [GP] Garner y Pandy 2001, tal como la reproduce PMC3797962: fuerza, fibra y tendón del brazo.
//  [TS] Seth 2019, PMC6856649: deltoides. [MU] Murray 2000, J Biomech 33:943, tabla 2: palancas medidas del codo.
//  [s] supuesto, [a] ajustado a una medida que se dice al lado.
#pragma once
#include "Musculo.h"
#include <cmath>
#include <vector>
#include <algorithm>
namespace Esqueleto
{
static constexpr double Pi_ = 3.14159265358979, Gr = 9.81, Rad = Pi_ / 180;
struct FV { double x = 0, y = 0; FV operator+(FV b) const { return { x + b.x, y + b.y }; } FV operator-(FV b) const { return { x - b.x, y - b.y }; } FV operator*(double k) const { return { x * k, y * k }; } double Mod() const { return std::sqrt(x * x + y * y); } };
inline FV Gira(FV v, double a) { const double c = std::cos(a), s = std::sin(a); return { c * v.x - s * v.y, s * v.x + c * v.y }; }
inline FV Perp(FV v) { return { -v.y, v.x }; }
// Resuelve A x = b con A simétrica definida positiva (Cholesky). A y b se pisan.
template<int N> void Cholesky(double (&A)[N][N], double (&b)[N])
{
	for (int j = 0; j < N; j++) { for (int k = 0; k < j; k++) A[j][j] -= A[j][k] * A[j][k]; A[j][j] = std::sqrt(std::max(1e-12, A[j][j])); for (int i = j + 1; i < N; i++) { for (int k = 0; k < j; k++) A[i][j] -= A[i][k] * A[j][k]; A[i][j] /= A[j][j]; } }
	for (int i = 0; i < N; i++) { for (int k = 0; k < i; k++) b[i] -= A[i][k] * b[k]; b[i] /= A[i][i]; }
	for (int i = N - 1; i >= 0; i--) { for (int k = i + 1; k < N; k++) b[i] -= A[k][i] * b[k]; b[i] /= A[i][i]; }
}
// Ligamento: flojo dentro del recorrido y cada vez más duro fuera. 2 Nm a los 2 grados pasados y unos 130 a los 6. [s]
// Devuelve el par que lo devuelve al recorrido y suma su rigidez a kd, para integrarlo sin saltos.
inline double Ligamento(double q, double lo, double hi, double& kd)
{
	const double e = q > hi ? q - hi : q < lo ? lo - q : 0; if (e <= 0) return 0;
	const double x = std::min(e, .2), t = std::exp(40 * x) - 1 + (e - x) * 40 * std::exp(8.); kd += 40 * std::exp(40 * x); return q > hi ? -t : t;
}
// De la fuerza que se quiere a la orden que hay que mandar. Con las neuronas de Musculo.h en régimen, cada pulso deja un
// área de 2,718 CT, así que la activación media sale en fórmula y la tabla se hace una vez por músculo.
struct FOrden
{
	double t[33] = {};
	void Haz(const Musculo::FMusculo& m) { double S = 0; for (const auto& u : m.u) S += u.F0; for (int k = 0; k < 33; k++) { const double E = k / 32.; double s = 0; for (const auto& u : m.u) if (E > u.umb) { const double f = std::min(u.f1, u.f0 + (u.f1 - u.f0) * (E - u.umb) / (.9 - u.umb)), y = 2.718 * u.CT * f, c = y * y * y; s += u.F0 * std::min(1., 1.06 * c / (c + 4.9)); } t[k] = S > 0 ? s / S : 0; } }
	double De(double a) const { if (a <= t[0]) return 0; for (int k = 1; k < 33; k++) if (a <= t[k]) return (k - 1 + (a - t[k - 1]) / std::max(1e-9, t[k] - t[k - 1])) / 32; return 1; }
};
// Masa a partir de la fuerza: 25 N por cm2 [GH] y 1,06 g/cm3. Así cada kilo tiene la sección que su fuerza necesita.
inline double Kilos(double F, double lopt) { return F / 25 * lopt * 1.06 / 1000; }
// Reparte pares entre músculos: la mezcla de activaciones, todas entre 0 y 1, que da el par pedido con el menor esfuerzo
// (suma de cuadrados). C[m][j] es el par que hace el músculo m a tope en la articulación j. a trae la solución anterior.
template<int M, int J> void Reparte(const double (&C)[M][J], const double (&T)[J], double (&a)[M], double base, int vueltas = 12)
{
	double r[J]; for (int j = 0; j < J; j++) { r[j] = T[j]; for (int m = 0; m < M; m++) r[j] -= C[m][j] * a[m]; }
	const double lam = 1;    // Nm2: cuánto pesa el esfuerzo frente al error de par; pequeño, para que el par salga casi entero [s]
	for (int v = 0; v < vueltas; v++) for (int m = 0; m < M; m++) { double g = -lam * a[m], h = lam; for (int j = 0; j < J; j++) { g += C[m][j] * r[j]; h += C[m][j] * C[m][j]; } const double n = std::max(base, std::min(1., a[m] + g / h)), d = n - a[m]; a[m] = n; for (int j = 0; j < J; j++) r[j] -= C[m][j] * d; }
}
// Cuánto tiembla la orden que llega a cada músculo. Con .02 la fuerza sostenida varía entre 0,5 % (a 5 % de fuerza) y 3 % (a 50 %) [s].
// FPierna usa .16, elegido por la sincronía entre neuronas; ahí la fuerza varía un 8-17 %, y con eso el brazo se movía 12 grados.
static constexpr double Ruido = .02;
// ================================================= PIERNAS =================================================
enum EMusc { GLU, HFL, RF, HAM, VAS, GAS, SOL, TA, NM };
enum EArt { CADERA, RODILLA, TOBILLO, NJ };   // flexión de cadera, flexión de rodilla, punta hacia abajo: los tres son 0 de pie
static const char* const NomMusc[NM] = { "gluteo mayor", "psoas iliaco", "recto femoral", "isquiotibiales", "vastos", "gemelo", "soleo", "tibial anterior" };
struct FTabla { double F, lopt, slack, lentas; int n; };   // N, cm, cm, parte de fibras lentas, unidades
// F, lopt y slack de [GH]. Recto femoral: 854 N, 9,2 y 39 cm, juego de J Biomech 2009 (PMC2671570). Tibial: 1600 y no 800 N,
// porque lleva también a los extensores de los dedos, y con 800 da la mitad del par medido [a]. Fibras lentas: 6 largos por
// segundo el sóleo y 12 los demás en [GH]; aquí la velocidad sale de esa parte de lentas [s].
static const FTabla Tab[NM] = { { 1500, 11, 13, .5, 8 }, { 2000, 11, 10, .5, 8 }, { 854, 9.2, 39, .4, 8 }, { 3000, 10, 31, .45, 8 }, { 6000, 8, 23, .45, 10 }, { 1500, 5, 40, .5, 60 }, { 4000, 4, 26, .85, 60 }, { 1600, 6, 24, .7, 30 } };
// Largo de cada músculo (fibra + estiramiento del tendón, cm) y su palanca (cm) en cada articulación, con -dL/dq = palanca.
// La inclinación de la fibra (rho) entra igual en el largo y en el par. [GH] solo la mete en el largo, y así el músculo haría
// más trabajo del que gasta; metida en los dos la energía cuadra y además los pares caen cerca de los medidos.
inline double Sen(double g) { return std::sin(g * Rad); }
inline double Cos_(double g) { return std::cos(g * Rad); }
inline double Largo(int m, double cad, double rod, double tob, double (&p)[NJ])
{
	const double h = 180 - cad / Rad, k = 180 - rod / Rad, a = 90 + tob / Rad; p[0] = p[1] = p[2] = 0; const double L0 = Tab[m].lopt;
	switch (m)
	{
	case GLU: p[CADERA] = -.5 * 10; return L0 - .5 * 10 * (h - 150) * Rad;
	case HFL: p[CADERA] = .5 * 10; return L0 + .5 * 10 * (h - 180) * Rad;
	case HAM: p[CADERA] = -.7 * 8; p[RODILLA] = .7 * 5 * Cos_(k - 180); return L0 - .7 * 8 * (h - 155) * Rad + .7 * 5 * Sen(k - 180);
	// palanca en la rodilla de 3 a 3,6 cm, medida con imagen en movimiento (PMC3705857); en la cadera 4 cm [s]
	case RF: p[CADERA] = 4; p[RODILLA] = -3.6 * Cos_(k - 140); return L0 + 4 * (h - 160) * Rad - 3.6 * (Sen(k - 140) - Sen(125 - 140));
	case VAS: p[RODILLA] = -.7 * 6 * Cos_(k - 165); return L0 - .7 * 6 * (Sen(k - 165) - Sen(125 - 165));
	case GAS: p[RODILLA] = .7 * 5 * Cos_(k - 140); p[TOBILLO] = .7 * 5 * Cos_(a - 110); return L0 + .7 * 5 * (Sen(k - 140) - Sen(165 - 140)) - .7 * 5 * (Sen(a - 110) - Sen(80 - 110));
	case SOL: p[TOBILLO] = .5 * 5 * Cos_(a - 110); return L0 - .5 * 5 * (Sen(a - 110) - Sen(80 - 110));
	default: p[TOBILLO] = -.7 * 4 * Cos_(a - 80); return L0 + .7 * 4 * (Sen(a - 80) - Sen(110 - 80));
	}
}
// Segmentos [SG], medidos desde la articulación de arriba: el centro de masa y la articulación (o el punto de apoyo) de abajo.
static constexpr double mTr = 53.5, iTr = 2.5, hTr = .35, mMu = 8.5, iMu = .15, mPi = 3.5, iPi = .05, mPe = 1.25, iPe = .005, Lh = .46, cH = .18;
static constexpr double Masa = mTr + 2 * (mMu + mPi + mPe);
// Lo que entra y lo que sale. Una red que aprenda a caminar usaría esto y nada más.
struct FOrdenes { double a[2][NM] = {}; };                                    // activación pedida a cada músculo, 0 a 1
struct FSale { double q[2][NJ] = {}, w[2][NJ] = {}, talon[2] = {}, punta[2] = {}, roce[2] = {}; double tronco = 0, wTronco = 0, x = 0, y = 0, vx = 0, vy = 0, cx = 0, cvx = 0, tob = 0; };   // ángulos y velocidades, N, centro de masa y su velocidad, x media de los tobillos
struct FPiernas
{
	// q: cadera x, y, tronco; y de cada pierna muslo, caña y pie, todos en ángulo absoluto
	double q[9] = {}, v[9] = {}; Musculo::FMusculo m[2][NM]; FOrden ord[NM]; FOrdenes pide; double aire = 1, adr = 0, t = 0;
	double F[2][NM] = {}, L[2][NM] = {}, pal[2][NM][NJ] = {}, par[2][NJ] = {}, lig[2][NJ] = {}, hueso[2][NJ] = {}, trab = 0; double ancla[2][2] = {}; bool toca[2][2] = {}; FV suelo[2][2]; double empuje = 0; double anclaC[5] = {}; bool tocaC[5] = {}, caido = false; FV sueloC[5];   // C: rodillas (0, 1), cadera, espalda y cabeza contra el suelo; caido: ya apoya con algo que no es el pie
	// empuje: N que alguien le hace en el pecho
	static constexpr double lo[NJ] = { -20 * Rad, 2 * Rad, -39 * Rad }, hi[NJ] = { 120 * Rad, 145 * Rad, 40 * Rad };   // punta hacia arriba 39: medido de pie con la rodilla doblada, 38,8 +- 5,2 (PMC3362988) y 40,6 +- 5,2 (PMC4387727); [GH] pone 20, que solo vale para andar. Punta hacia abajo 40 y rodilla < 175 en [GH]; cadera y rodilla doblada, recorrido corriente [s]
	void Inicia()
	{
		for (int s = 0; s < 2; s++) for (int k = 0; k < NM; k++) m[s][k].Inicia(Tab[k].n, Tab[k].lopt, .04 * Tab[k].slack, Tab[k].F, Kilos(Tab[k].F, Tab[k].lopt), Tab[k].lentas, 101 + 37 * k + 1009 * s), m[s][k].grupo = Tab[k].n < 30, m[s][k].ruido = Ruido;   // el tendón cede un 4 % a tope [GH]
		for (int k = 0; k < NM; k++) ord[k].Haz(m[0][k]);
	}
	double Ang(int s, int j) const { const double* a = q + 3 + 3 * s; return j == CADERA ? a[0] - q[2] : j == RODILLA ? a[0] - a[1] : a[1] - a[2]; }
	double Vel(int s, int j) const { const double* a = v + 3 + 3 * s; return j == CADERA ? a[0] - v[2] : j == RODILLA ? a[0] - a[1] : a[1] - a[2]; }
	FV Rodilla(int s) const { return FV{ q[0], q[1] } + Gira({ 0, -Lh }, q[3 + 3 * s]); }
	FV Tobillo(int s) const { return Rodilla(s) + Gira({ 0, -Lh }, q[4 + 3 * s]); }
	static FV Apoyo(int c) { return c ? FV{ .16, -.08 } : FV{ -.04, -.08 }; }     // 0 talón, 1 punta, desde el tobillo [SG]
	// Postura inicial: pies planos en el suelo, tronco dado, rodillas dobladas rod y el centro de masa a dx delante del tobillo
	void Coloca(double rod, double tronco, double dx)
	{
		double a = -.5, b = 1.5; for (int k = 0; k < 50; k++) { const double c = .5 * (a + b); Pon(rod, tronco, c); (Centro().x - Tobillo(0).x < dx ? b : a) = c; }
		for (double& w : v) w = 0;
		for (auto& c : toca) c[0] = c[1] = false; for (bool& c : tocaC) c = false; caido = false;
		double p[NJ]; for (int s = 0; s < 2; s++) for (int k = 0; k < NM; k++) { const double l = Largo(k, Ang(s, 0), Ang(s, 1), Ang(s, 2), p); for (auto& u : m[s][k].u) u.lc = std::max(.5 * Tab[k].lopt, std::min(1.5 * Tab[k].lopt, l)); }
	}
	void Pon(double rod, double tronco, double muslo) { q[0] = q[1] = 0; q[2] = tronco; for (int s = 0; s < 2; s++) { q[3 + 3 * s] = muslo; q[4 + 3 * s] = muslo - rod; q[5 + 3 * s] = 0; } q[1] = .08 - Tobillo(0).y - .002; }
	FV Centro() const { FV c = (FV{ q[0], q[1] } + Gira({ 0, hTr }, q[2])) * mTr; for (int s = 0; s < 2; s++) c = c + (FV{ q[0], q[1] } + Gira({ 0, -cH }, q[3 + 3 * s])) * mMu + (Rodilla(s) + Gira({ 0, -cH }, q[4 + 3 * s])) * mPi + (Tobillo(s) + Gira({ .03, -.02 }, q[5 + 3 * s])) * mPe; return c * (1 / Masa); }
	FV VCentro() const { FV c = (FV{ v[0], v[1] } + Perp(Gira({ 0, hTr }, q[2])) * v[2]) * mTr; for (int s = 0; s < 2; s++) { const double* a = q + 3 + 3 * s; const double* w = v + 3 + 3 * s; FV u{ v[0], v[1] }; c = c + (u + Perp(Gira({ 0, -cH }, a[0])) * w[0]) * mMu; u = u + Perp(Gira({ 0, -Lh }, a[0])) * w[0]; c = c + (u + Perp(Gira({ 0, -cH }, a[1])) * w[1]) * mPi; u = u + Perp(Gira({ 0, -Lh }, a[1])) * w[1]; c = c + (u + Perp(Gira({ .03, -.02 }, a[2])) * w[2]) * mPe; } return c * (1 / Masa); }
	double Mecanica() const   // J: energía de movimiento y de altura, para comprobar que nada aparece
	{
		double e = .5 * iTr * v[2] * v[2]; auto Suma = [&](FV p, FV u, double ma) { e += ma * (Gr * p.y + .5 * (u.x * u.x + u.y * u.y)); }; const FV o{ q[0], q[1] }, vo{ v[0], v[1] }, r = Gira({ 0, hTr }, q[2]); Suma(o + r, vo + Perp(r) * v[2], mTr);
		for (int s = 0; s < 2; s++) { FV p = o, u = vo; const double ma[3] = { mMu, mPi, mPe }, in[3] = { iMu, iPi, iPe }; for (int k = 0; k < 3; k++) { const double a = q[3 + 3 * s + k], w = v[3 + 3 * s + k]; const FV c = Gira(k < 2 ? FV{ 0, -cH } : FV{ .03, -.02 }, a), l = Gira({ 0, -Lh }, a); Suma(p + c, u + Perp(c) * w, ma[k]); e += .5 * in[k] * w * w; p = p + l; u = u + Perp(l) * w; } } return e;
	}
	FSale Sale() const
	{
		FSale z; for (int s = 0; s < 2; s++) { for (int j = 0; j < NJ; j++) { z.q[s][j] = Ang(s, j); z.w[s][j] = Vel(s, j); } z.talon[s] = suelo[s][0].y; z.punta[s] = suelo[s][1].y; z.roce[s] = suelo[s][0].x + suelo[s][1].x; z.tob += .5 * Tobillo(s).x; }
		z.tronco = q[2]; z.wTronco = v[2]; z.x = q[0]; z.y = q[1]; z.vx = v[0]; z.vy = v[1]; z.cx = Centro().x; z.cvx = VCentro().x; return z;
	}
	double dlo[2][NJ] = {}, dhi[2][NJ] = {}, roce[2][NJ] = {}; bool cambiada[2] = {};   // lesiones (Lesion.h), solo si la pierna está cambiada: recorrido perdido por abajo y por arriba (rad) y roce de más (Nm por rad/s)
	bool musculos = true, sujeto = false;   // sujeto: alguien lo sostiene quieto mientras los músculos cogen tono
	void Paso(double dt)   // 1 ms
	{
		t += dt; double A[9][9] = {}, b[9] = {}, Q[9] = {};
		// --- músculos: su largo lo impone el hueso, su fuerza tira del hueso
		for (int s = 0; s < 2; s++)
		{
			for (int j = 0; j < NJ; j++) par[s][j] = 0;
			for (int k = 0; k < NM; k++) { L[s][k] = Largo(k, Ang(s, 0), Ang(s, 1), Ang(s, 2), pal[s][k]); if (musculos) { m[s][k].Paso(dt, ord[k].De(pide.a[s][k]), L[s][k], aire, adr); F[s][k] = m[s][k].F; } else F[s][k] = 0; for (int j = 0; j < NJ; j++) { const double T = F[s][k] * pal[s][k][j] * .01; par[s][j] += T; trab += T * Vel(s, j) * dt; } }
		}
		if (sujeto) return;
		// --- masas: el sitio de cada cuerpo es la cadera más una cadena de palos, cada uno con su ángulo
		auto Cuerpo = [&](const int* id, const FV* r, int n, double ma, double in) {
			FV ac; for (int i = 0; i < n; i++) ac = ac - r[i] * (v[id[i]] * v[id[i]]);
			A[0][0] += ma; A[1][1] += ma; Q[0] -= ma * ac.x; Q[1] -= ma * (ac.y + Gr); A[id[n - 1]][id[n - 1]] += in;
			for (int i = 0; i < n; i++) { const FV u = Perp(r[i]); A[id[i]][0] += ma * u.x; A[0][id[i]] += ma * u.x; A[id[i]][1] += ma * u.y; A[1][id[i]] += ma * u.y; Q[id[i]] -= ma * (u.x * ac.x + u.y * (ac.y + Gr)); for (int j = 0; j < n; j++) { const FV w = Perp(r[j]); A[id[i]][id[j]] += ma * (u.x * w.x + u.y * w.y); } } };
		{ const int id = 2; const FV r = Gira({ 0, hTr }, q[2]); Cuerpo(&id, &r, 1, mTr, iTr); Q[0] += empuje; Q[2] -= empuje * r.y; }
		FV rl[2][5]; for (int s = 0; s < 2; s++) { const int id[3] = { 3 + 3 * s, 4 + 3 * s, 5 + 3 * s }; const FV mu = Gira({ 0, -Lh }, q[id[0]]), ca = Gira({ 0, -Lh }, q[id[1]]); rl[s][0] = mu; rl[s][1] = ca;
			FV r[3] = { Gira({ 0, -cH }, q[id[0]]), {}, {} }; Cuerpo(id, r, 1, mMu, iMu); r[0] = mu; r[1] = Gira({ 0, -cH }, q[id[1]]); Cuerpo(id, r, 2, mPi, iPi); r[1] = ca; r[2] = Gira({ .03, -.02 }, q[id[2]]); Cuerpo(id, r, 3, mPe, iPe); }
		// --- articulaciones: pares de los músculos, ligamentos que se endurecen y el roce del cartílago y la carne (1 Nm por rad/s [s])
		for (int s = 0; s < 2; s++) for (int j = 0; j < NJ; j++)
		{
			const int ia = j == TOBILLO ? 4 + 3 * s : 3 + 3 * s, ib = j == CADERA ? 2 : j == RODILLA ? 4 + 3 * s : 5 + 3 * s; double kd = 0; const double w = Vel(s, j); double li = Ligamento(Ang(s, j), lo[j], hi[j], kd), c = 1 + .02 * kd; if (cambiada[s]) { kd = 0; li = Ligamento(Ang(s, j), lo[j] + dlo[s][j], hi[j] - dhi[s][j], kd); c = 1 + roce[s][j] + .02 * kd; } lig[s][j] = li;
			const double T = par[s][j] + li - c * w - dt * kd * w, e = dt * c + dt * dt * kd; Q[ia] += T; Q[ib] -= T; A[ia][ia] += e; A[ib][ib] += e; A[ia][ib] -= e; A[ib][ia] -= e;
		}
		// --- suelo [GH]: muelle de 81,5 kN/m que frena al hundirse (3 cm/s) y roce como muelle de 8,2 kN/m hasta 0,9 del peso
		double Fy0[2][2] = {}, By[2][2] = {}, Fx0[2][2] = {}, Bx[2][2] = {}; double J[2][2][2][9] = {};
		for (int s = 0; s < 2; s++) for (int c = 0; c < 2; c++)
		{
			const FV r = Gira(Apoyo(c), q[5 + 3 * s]), p = FV{ q[0], q[1] } + rl[s][0] + rl[s][1] + r; suelo[s][c] = {}; if (p.y >= 0) { toca[s][c] = false; continue; }
			double* jx = J[s][c][0]; double* jy = J[s][c][1]; jx[0] = jy[1] = 1; const FV rr[3] = { rl[s][0], rl[s][1], r }; for (int k = 0; k < 3; k++) { const FV u = Perp(rr[k]); jx[3 + 3 * s + k] = u.x; jy[3 + 3 * s + k] = u.y; }
			double vx = 0, vy = 0; for (int k = 0; k < 9; k++) { vx += jx[k] * v[k]; vy += jy[k] * v[k]; }
			const double fr = std::max(0., 1 - vy / .03), ky = 81500 * fr, by = fr > 0 ? 81500 * -p.y / .03 : 0; Fy0[s][c] = 81500 * -p.y * fr; By[s][c] = by + dt * ky;
			if (!toca[s][c]) { toca[s][c] = true; ancla[s][c] = p.x; } const double kx = 8200, bx = 600, fx = -kx * (p.x - ancla[s][c]) - bx * vx, tope = .9 * Fy0[s][c];   // bx, el freno del roce [s]
			if (std::abs(fx) <= tope) { Fx0[s][c] = fx; Bx[s][c] = bx + dt * kx; } else { Fx0[s][c] = fx > 0 ? tope : -tope; ancla[s][c] = p.x + (Fx0[s][c] + bx * vx) / kx; }
			for (int i = 0; i < 9; i++) { Q[i] += jy[i] * (Fy0[s][c] - dt * ky * vy) + jx[i] * (Fx0[s][c] - (Bx[s][c] > 0 ? dt * kx * vx : 0)); for (int k = 0; k < 9; k++) A[i][k] += dt * (By[s][c] * jy[i] * jy[k] + Bx[s][c] * jx[i] * jx[k]); }
			Fy0[s][c] -= dt * ky * vy; if (Bx[s][c] > 0) Fx0[s][c] -= dt * kx * vx;
		}
		// --- el resto del cuerpo también choca: bolas en rodillas, cadera, espalda alta y cabeza, con carne que cede (20 kN/m) y el mismo roce [s]
		double FyC[5] = {}, ByC[5] = {}, FxC[5] = {}, BxC[5] = {}, JC[5][2][9] = {};
		for (int c = 0; c < 5; c++)
		{
			static constexpr double Ra[5] = { .05, .05, .10, .11, .10 }; const int ib = c < 2 ? 3 + 3 * c : 2; const FV r = (c < 2 ? rl[c][0] : Gira(c == 2 ? FV{ 0, 0 } : c == 3 ? FV{ 0, .47 } : FV{ .03, .73 }, q[2])) + FV{ 0, -Ra[c] }, p = FV{ q[0], q[1] } + r;
			sueloC[c] = {}; if (p.y >= 0) { tocaC[c] = false; continue; }
			caido = true; double* jx = JC[c][0]; double* jy = JC[c][1]; const FV u = Perp(r); jx[0] = jy[1] = 1; jx[ib] = u.x; jy[ib] = u.y; const double vx = v[0] + u.x * v[ib], vy = v[1] + u.y * v[ib];
			const double fr = std::max(0., 1 - vy / .1), ky = 20000 * fr, by = fr > 0 ? 20000 * -p.y / .1 : 0; FyC[c] = 20000 * -p.y * fr; ByC[c] = by + dt * ky;
			if (!tocaC[c]) { tocaC[c] = true; anclaC[c] = p.x; } const double kx = 8200, bx = 600, fx = -kx * (p.x - anclaC[c]) - bx * vx, tope = .9 * FyC[c];
			if (std::abs(fx) <= tope) { FxC[c] = fx; BxC[c] = bx + dt * kx; } else { FxC[c] = fx > 0 ? tope : -tope; anclaC[c] = p.x + (FxC[c] + bx * vx) / kx; }
			FyC[c] -= dt * ky * vy; if (BxC[c] > 0) FxC[c] -= dt * kx * vx;
			for (int i = 0; i < 9; i++) { Q[i] += jy[i] * FyC[c] + jx[i] * FxC[c]; for (int k = 0; k < 9; k++) A[i][k] += dt * (ByC[c] * jy[i] * jy[k] + BxC[c] * jx[i] * jx[k]); }
		}
		for (int i = 0; i < 9; i++) b[i] = dt * Q[i];
		Cholesky(A, b);
		// --- lo que de verdad ha empujado el suelo, y la carga de cada articulación: lo que hace falta para mover y sostener
		// lo de abajo, menos lo que ya tiran los músculos que la cruzan. Tiran a lo largo del hueso (se dice cuál) [s].
		for (int c = 0; c < 5; c++) if (tocaC[c]) { double dx = 0, dy = 0; for (int k = 0; k < 9; k++) { dx += JC[c][0][k] * b[k]; dy += JC[c][1][k] * b[k]; } sueloC[c] = { FxC[c] - BxC[c] * dx, std::max(0., FyC[c] - ByC[c] * dy) }; }
		for (int s = 0; s < 2; s++)
		{
			FV red; for (int c = 0; c < 2; c++) if (toca[s][c]) { double dx = 0, dy = 0; for (int k = 0; k < 9; k++) { dx += J[s][c][0][k] * b[k]; dy += J[s][c][1][k] * b[k]; } suelo[s][c] = { Fx0[s][c] - Bx[s][c] * dx, std::max(0., Fy0[s][c] - By[s][c] * dy) }; red = red - suelo[s][c]; }
			const int i0 = 3 + 3 * s; const FV a0{ b[0] / dt, b[1] / dt }; auto Ac = [&](FV r, int i) { return Perp(r) * (b[i] / dt) - r * (v[i] * v[i]); };
			const FV aMu = a0 + Ac(Gira({ 0, -cH }, q[i0]), i0), aRo = a0 + Ac(rl[s][0], i0), aPi = aRo + Ac(Gira({ 0, -cH }, q[i0 + 1]), i0 + 1), aTo = aRo + Ac(rl[s][1], i0 + 1), aPe = aTo + Ac(Gira({ .03, -.02 }, q[i0 + 2]), i0 + 2);
			const FV uMu = Gira({ 0, 1 }, q[i0]), uPi = Gira({ 0, 1 }, q[i0 + 1]); const double* f = F[s];
			red = red + (aPe + FV{ 0, Gr }) * mPe; hueso[s][TOBILLO] = (red - uPi * (f[GAS] + f[SOL] + f[TA])).Mod();
			red = red + (aPi + FV{ 0, Gr }) * mPi; hueso[s][RODILLA] = (red - uPi * (f[VAS] + f[RF] + f[GAS]) - uMu * f[HAM]).Mod();   // rótula y gemelo a lo largo de la caña; isquiotibiales a lo largo del muslo
			red = red - sueloC[s] + (aMu + FV{ 0, Gr }) * mMu; hueso[s][CADERA] = (red - uMu * (f[GLU] + f[HFL] + f[RF] + f[HAM])).Mod();
		}
		for (int i = 0; i < 9; i++) { v[i] += b[i]; q[i] += dt * v[i]; }
	}
	// Par de cada articulación con las activaciones dadas y quieta (para la prueba de fuerza)
	double ParQuieto(const double (&ang)[NJ], const double (&act)[NM], int j) const { double T = 0, p[NJ]; for (int k = 0; k < NM; k++) { const double l = Largo(k, ang[0], ang[1], ang[2], p); T += p[j] * .01 * Quieta(m[0][k], l, act[k]); } return T; }
	static double Quieta(const Musculo::FMusculo& x, double l, double a) { double c0 = .3 * x.L0, c1 = 1.8 * x.L0; for (int k = 0; k < 40; k++) { const double c = .5 * (c0 + c1); (a * Musculo::FMusculo::Largo(c / x.L0) + .02 * (std::exp(5 * std::max(0., c / x.L0 - 1.05)) - 1) > x.Tendon(l - c) ? c1 : c0) = c; } return x.F0 * x.Tendon(l - .5 * (c0 + c1)); }
};
// Consigna suave: persigue la postura pedida sin saltos y dice a qué velocidad y aceleración va, para poder anticiparse
struct FMeta { double x = 0, v = 0, a = 0; void Paso(double dt, double meta, double w = 8) { a = w * w * (meta - x) - 2 * w * v; v += a * dt; x += v * dt; } };
// Mantenerse de pie. La médula recibe los ángulos con retraso; el cerebro pide una postura (rodilla y tronco) y puede cambiarla
// despacio: así se agacha. No reacciona al pasado: lleva un modelo del cuerpo (caña, muslo y tronco sobre el tobillo) con el
// que predice dónde estará cuando la fibra tire, y del que saca el par que hace falta en cada articulación.
struct FPostura
{
	double rodilla = 5 * Rad, tronco = 0, avance = .05, retraso = .04;   // 40 ms: lo mismo que la pantorrilla de Musculo.h
	double inercia = .05;                                       // s que tarda la fibra en dar la fuerza, según su CT de 30 a 90 ms
	double wX = 3, wR = 5, wT = 4, xi = 1, base = .02;          // rapidez con que corrige equilibrio, rodilla y tronco (rad/s) [a]
	bool huso = true; double topeI = 60, cruza = 1, piso = .03, pesa = 1, gCad = 1, tCad = .6, xA = .035, xB = .15, reparto[2] = { .5, .5 }; double ki = 10, iR = 0, iT = 0, sum = 0, sig = 0, a0[3] = {}, aM[3] = {}, aE[3] = {}, pedido[3] = {}, rinde[2][NM] = {}, act[2][NM] = {}, cop = 0; FMeta gR, gT; bool nuevo = true; std::vector<FSale> cola; int ic = 0;   // cop: dónde apoya el peso, m delante del tobillo
	void Paso(double dt, FPiernas& P)
	{
		const int n = std::max(1, int(retraso / dt + .5)); if ((int)cola.size() != n) { cola.assign(n, P.Sale()); ic = 0; }
		const FSale z = cola[ic]; cola[ic] = P.Sale(); ic = (ic + 1) % n; sig += dt; if (sig < .004) return; sig = 0;
		if (P.caido) { for (int s = 0; s < 2; s++) for (int k = 0; k < NM; k++) P.pide.a[s][k] = act[s][k] += (base - act[s][k]) * .004 / .2; return; }   // ya en el suelo deja de luchar por el equilibrio: solo queda el tono [s]
		if (nuevo) { nuevo = false; gR.x = rodilla; gT.x = tronco; } gR.Paso(.004, rodilla); gT.Paso(.004, tronco);
		// ángulos de la caña, el muslo y el tronco (media de las dos piernas), llevados al momento en que la orden tendrá efecto
		double f[3], w[3]; { const double hf = .5 * (z.q[0][0] + z.q[1][0]), k = .5 * (z.q[0][1] + z.q[1][1]), wh = .5 * (z.w[0][0] + z.w[1][0]), wk = .5 * (z.w[0][1] + z.w[1][1]); f[2] = z.tronco; w[2] = z.wTronco; f[1] = f[2] + hf; w[1] = w[2] + wh; f[0] = f[1] - k; w[0] = w[1] - wk; }
		const double tp = retraso + inercia; for (int i = 0; i < 3; i++) { aM[i] += .004 / tp * (aE[i] - aM[i]); f[i] += tp * w[i] + .5 * tp * tp * aM[i]; w[i] += tp * aM[i]; }   // aM: lo que ya ha mandado y aún no se nota
		const double l = Lh - cH, m1 = 2 * mPi, m2 = 2 * mMu, m3 = mTr, mt = m1 + m2 + m3, b[3] = { m1 * l + (m2 + m3) * Lh, m2 * l + m3 * Lh, m3 * hTr };
		const double c[3][3] = { { m1 * l * l + (m2 + m3) * Lh * Lh + 2 * iPi, (m2 * l + m3 * Lh) * Lh, m3 * hTr * Lh }, { (m2 * l + m3 * Lh) * Lh, m2 * l * l + m3 * Lh * Lh + 2 * iMu, m3 * Lh * hTr }, { m3 * hTr * Lh, m3 * Lh * hTr, m3 * hTr * hTr + iTr } };
		double x = 0, vx = 0, cx = 0, J[3]; for (int i = 0; i < 3; i++) { const double sn = std::sin(f[i]), cs = std::cos(f[i]); x -= b[i] * sn / mt; J[i] = -b[i] * cs / mt; vx += J[i] * w[i]; cx += b[i] * sn * w[i] * w[i] / mt; }
		// lo que quiere: el centro de masa sobre su sitio, la rodilla y el tronco en su postura
		sum = std::max(-.03, std::min(.03, sum + .004 * .3 * (x - avance)));
		const double alto = (b[0] * std::cos(f[0]) + b[1] * std::cos(f[1]) + b[2] * std::cos(f[2])) / mt, ax0 = -wX * wX * (x - avance + sum) - 2 * xi * wX * vx, lim = Gr / std::max(.3, alto), ax = std::max(-lim * std::max(0., xB - x), std::min(lim * std::max(0., x + xA), ax0));   // el suelo solo empuja entre el talón y la punta
		// lo que falta de forma sostenida (roce, músculo cansado, modelo inexacto) se va sumando despacio, con tope
		const double kM = .5 * (z.q[0][1] + z.q[1][1]); iR = std::max(-topeI, std::min(topeI, iR + .004 * ki * (kM - gR.x))); iT = std::max(-60., std::min(60., iT + .004 * ki * (z.tronco - gT.x)));   // en Nm
		const double falta = ax0 - ax, aT = -std::max(-25., std::min(25., gCad * falta)) * (std::abs(z.tronco - gT.x) < tCad ? 1 : 0) + gT.a - wT * wT * (f[2] - gT.x) - 2 * xi * wT * (w[2] - gT.v), aR = gR.a - wR * wR * (f[1] - f[0] - gR.x) - 2 * xi * wR * (w[1] - w[0] - gR.v);
		// tres condiciones, tres aceleraciones: caña = muslo - rodilla, y el centro de masa pone la que falta
		a0[2] = aT; const double den = J[0] + J[1]; a0[1] = (ax - cx - J[2] * aT + J[0] * aR) / (den < -.05 ? den : -.05); a0[0] = a0[1] - aR;
		// el movimiento que espera de lo mandado no incluye esa parte sostenida: solo compensa lo que falta
		aE[2] = aT; aE[1] = (ax + (std::abs(ax - ax0) < 1e-9 ? wX * wX * sum : 0) - cx - J[2] * aE[2] + J[0] * aR) / (den < -.05 ? den : -.05); aE[0] = aE[1] - aR; for (double& e : aE) e = std::max(-200., std::min(200., e));   // al caer, la cuenta de lo que espera se disparaba y daba un número imposible
		double Q[3]; for (int i = 0; i < 3; i++) { Q[i] = -Gr * b[i] * std::sin(f[i]); for (int j = 0; j < 3; j++) Q[i] += c[i][j] * (std::cos(f[i] - f[j]) * a0[j] + std::sin(f[i] - f[j]) * w[j] * w[j]); }
		const double tC = -Q[2] + iT, tR = Q[1] + Q[2] - iR, tT = Q[0] + Q[1] + Q[2]; cop = tT / (Masa * Gr); pedido[0] = .5 * tC; pedido[1] = .5 * tR; pedido[2] = .5 * tT; double C[2][NM][NJ], T[2][NJ], cap[2];
		for (int s = 0; s < 2; s++) { cap[s] = 0; for (int k : { (int)GAS, (int)SOL }) cap[s] += std::abs(P.pal[s][k][TOBILLO]) * .01 * Tab[k].F * (rinde[s][k] == 0 ? 1 : rinde[s][k]) * (P.cambiada[s] ? P.m[s][k].nervio : 1); }
		{ const double hace = 1.5 * std::max(40., std::abs(tT)); for (int s = 0; s < 2; s++) { double q = .5; if (pesa > 0) q = std::min(cap[s], hace) / std::max(1., std::min(cap[0], hace) + std::min(cap[1], hace)); reparto[s] += .004 / .15 * (.5 + pesa * (q - .5) - reparto[s]); } }
		for (int s = 0; s < 2; s++)
		{
			const double dif = z.q[s][1] - z.q[1 - s][1]; T[s][0] = reparto[s] * tC; T[s][1] = reparto[s] * tR - 40 * dif; T[s][2] = reparto[s] * tT;   // si una rodilla se dobla más que la otra, la iguala [s]
			for (int k = 0; k < NM; k++) {
				// el sensor de tensión del tendón (órgano de Golgi) dice cuánta fuerza sale de verdad por cada orden; se promedia en medio segundo [s]
				const Musculo::FMusculo& u = P.m[s][k]; // y el sensor de largo (huso) dice al momento cuánto puede dar la fibra a ese largo, sin esperar al promedio
				const double lar = huso ? std::max(.1, Musculo::FMusculo::Largo(u.lf)) : 1, g = u.act > .04 ? u.F / (u.act * Tab[k].F * lar) : huso ? 1 : Musculo::FMusculo::Largo(u.lf);
				rinde[s][k] += (rinde[s][k] == 0 ? 1 : .004 / .5) * (std::max(piso, std::min(1.2, g)) - rinde[s][k]); for (int j = 0; j < NJ; j++) C[s][k][j] = P.pal[s][k][j] * .01 * Tab[k].F * rinde[s][k] * lar * (P.cambiada[s] ? u.nervio / (1 + 4 * u.freno) : 1);   // y con una lesión nota que el músculo responde menos: manda más
			}
			Reparte(C[s], T[s], act[s], base);
		}
		// Reflejo cruzado: lo que una pierna no alcanza a dar se lo pide a la otra, sin que haga falta pensarlo (pasar el peso a la buena).
		// CRUZA dice qué parte pasa. Lo nota por la tensión de sus tendones (rinde), que ya llega promediada
		for (int v = 0; v < 2; v++) { double fal[2][NJ]; for (int s = 0; s < 2; s++) for (int j = 0; j < NJ; j++) { fal[s][j] = T[s][j]; for (int k = 0; k < NM; k++) fal[s][j] -= C[s][k][j] * act[s][k]; }
			for (int s = 0; s < 2; s++) if (std::abs(fal[1 - s][TOBILLO]) > 2) { T[s][TOBILLO] += cruza * fal[1 - s][TOBILLO]; T[1 - s][TOBILLO] -= cruza * fal[1 - s][TOBILLO]; Reparte(C[s], T[s], act[s], base); } }
		for (int s = 0; s < 2; s++) for (int k = 0; k < NM; k++) P.pide.a[s][k] = act[s][k];
	}
};
// ================================================= BRAZO =================================================
enum EMBra { BIC, BRA, TRI, DEA, DEP, NB };
static const char* const NomBra[NB] = { "biceps", "braquial", "triceps", "deltoides de delante", "deltoides de detras" };
// Bíceps, braquial y tríceps de [GP] (sumadas sus cabezas; fibra y tendón promediados por fuerza). Deltoides de [TS]: delante =
// porción anterior y media; detrás = posterior.
static const FTabla TabB[NB] = { { 854, 14.1, 29.7, .45, 12 }, { 853, 10.3, 9.8, .55, 12 }, { 2518, 8.1, 20.6, .35, 12 }, { 3306, 7.9, 6.9, .55, 12 }, { 1324, 9.5, 7.6, .55, 8 } };
struct FBrazo
{
	// q[0] húmero hacia delante (0 colgando), q[1] codo doblado. El hombro está fijo en hom.
	double q[2] = { 0, .1 }, v[2] = {}, carga = 0, agarre = .35; Musculo::FMusculo m[NB]; FOrden ord[NB]; double pide[NB] = {}, aire = 1, adr = 0, F[NB] = {}, L[NB] = {}, pal[NB][2] = {}, par[2] = {}; FV hombro, codo; double t = 0;
	// Largos y masas por proporción de Winter para 1,80 m y 80 kg [s: del libro, no releído]: 2,8 % el brazo y 2,2 % antebrazo y mano
	static constexpr double Lb = .335, mb = 2.24, cb = .146, ib = .026, ma = 1.76, ca = .179, ia = .0267;
	static constexpr double lo[2] = { -50 * Rad, 0 }, hi[2] = { 170 * Rad, 145 * Rad };
	void Inicia() { for (int k = 0; k < NB; k++) { m[k].Inicia(TabB[k].n, TabB[k].lopt, .04 * TabB[k].slack, TabB[k].F, Kilos(TabB[k].F, TabB[k].lopt), TabB[k].lentas, 5003 + 61 * k); m[k].grupo = true; m[k].ruido = Ruido; ord[k].Haz(m[k]); } double p[2]; for (int k = 0; k < NB; k++) for (auto& u : m[k].u) u.lc = std::min(1.4 * TabB[k].lopt, LargoB(k, q[0], q[1], p)); }
	// Bíceps y braquial van rectos de su origen a su inserción. La palanca máxima es la distancia de la inserción al eje:
	// 4,7 y 2,6 cm medidos [MU]. Con el codo casi estirado se apoyan en el hueso y la palanca no baja de un tercio de esa [s].
	static double Recto(double d, double o, double e, double& r) { const double c = std::cos(e), l = std::sqrt(d * d + o * o + 2 * d * o * c); r = d * o * std::sin(e) / l; return l; }   // o y d a los dos lados del codo
	static double Codo(double d, double o, double e, double& r) { double e0 = 0, e1 = Pi_ / 2, x; for (int k = 0; k < 24; k++) { const double c = .5 * (e0 + e1); Recto(d, o, c, x); (x < d / 3 ? e0 : e1) = c; } if (e >= e1) return Recto(d, o, e, r); const double l = Recto(d, o, e1, x); r = d / 3; return l + r * (e1 - e); }
	static double LargoB(int k, double s, double e, double (&p)[2])
	{
		p[0] = p[1] = 0; double r, z; const double L0 = TabB[k].lopt;
		switch (k)
		{
		case BIC: { const double l = Codo(4.7, 31, e, r) - Codo(4.7, 31, Pi_ / 2, z); p[1] = r; p[0] = 2; return L0 + l - 2 * s; }   // 2 cm en el hombro [s]
		case BRA: { const double l = Codo(2.6, 16, e, r) - Codo(2.6, 16, Pi_ / 2, z); p[1] = r; return L0 + l; }
		case TRI: p[1] = -2.3 * .966; return L0 + 2.3 * .966 * (e - 70 * Rad);                                  // 2,3 cm [MU]; .966 por la fibra inclinada [GP]
		case DEA: p[0] = 2.4; return L0 - 2.4 * (s - 50 * Rad);                                                 // 2,4 cm para dar los 77 Nm medidos a 90 grados, PMC12821543 [a]
		default: p[0] = -3; return L0 + 3 * (s - 10 * Rad);                                                     // [s]
		}
	}
	void Paso(double dt)
	{
		t += dt; par[0] = par[1] = 0; for (int k = 0; k < NB; k++) { L[k] = LargoB(k, q[0], q[1], pal[k]); m[k].Paso(dt, ord[k].De(pide[k]), L[k], aire, adr); F[k] = m[k].F; for (int j = 0; j < 2; j++) par[j] += F[k] * pal[k][j] * .01; }
		// ángulos absolutos: a = húmero, c = antebrazo; el antebrazo lleva la carga en la mano
		const double a = q[0], c = q[0] + q[1], wa = v[0], wc = v[0] + v[1], mt = ma + carga, S = ma * ca + carga * agarre, I2 = ia + ma * ca * ca + carga * agarre * agarre;
		double k0 = 0, k1 = 0; const double l0 = Ligamento(q[0], lo[0], hi[0], k0), l1 = Ligamento(q[1], lo[1], hi[1], k1), c0 = .3 + .02 * k0, c1 = .3 + .02 * k1;   // roce .3 Nm por rad/s [s]
		const double T0 = par[0] + l0 - c0 * v[0] - dt * k0 * v[0], T1 = par[1] + l1 - c1 * v[1] - dt * k1 * v[1];
		double A[2][2] = { { ib + mb * cb * cb + mt * Lb * Lb, Lb * S * std::cos(c - a) }, { Lb * S * std::cos(c - a), I2 } };
		double b[2] = { dt * (T0 - T1 + Lb * S * wc * wc * std::sin(c - a) - Gr * (mb * cb + mt * Lb) * std::sin(a)), dt * (T1 - Lb * S * wa * wa * std::sin(c - a) - Gr * S * std::sin(c)) };
		const double e0 = dt * c0 + dt * dt * k0, e1 = dt * c1 + dt * dt * k1; A[0][0] += e0 + e1; A[1][1] += e1; A[0][1] -= e1; A[1][0] -= e1; Cholesky(A, b);
		// cargas en las articulaciones: lo que sostiene y mueve lo de abajo, menos el tirón de cada tendón en su dirección
		const FV ub = Gira({ 0, -1 }, a), ua = Gira({ 0, -1 }, c); auto Ac = [&](FV r, double al, double w) { return Perp(r) * al - r * (w * w); }; const double al = b[0] / dt, ga = b[1] / dt;
		const FV aCo = Ac(ub * Lb, al, wa); FV red = (aCo + Ac(ua * ca, ga, wc) + FV{ 0, Gr }) * ma + (aCo + Ac(ua * agarre, ga, wc) + FV{ 0, Gr }) * carga;
		auto Dir = [&](double d, double o) { const FV z = ub * -(o * .01) - ua * (d * .01); return z * (1 / z.Mod()); }; codo = red - Dir(4.7, 31) * F[BIC] - Dir(2.6, 16) * F[BRA] + ub * F[TRI];   // el tríceps tira del olécranon a lo largo del húmero
		red = red + (Ac(ub * cb, al, wa) + FV{ 0, Gr }) * mb; hombro = red + ub * F[BIC] + Gira(ub, -std::asin(2.4 / 14)) * F[DEA] + Gira(ub, std::asin(3. / 14)) * F[DEP];   // el deltoides se inserta a unos 14 cm del hombro [s]
		v[0] += b[0]; v[1] += b[1] - b[0]; q[0] += dt * v[0]; q[1] += dt * v[1];
	}
};
// Llevar el brazo a una postura: igual que de pie, con 40 ms de retraso y el peso que siente en la mano
struct FMando
{
	double meta[2] = { 0, 90 * Rad }, w = 15, inercia = .03, retraso = .04, base = .01, ki = .3, memoria = .5; FMeta guia[2]; std::vector<double> cola; int ic = 0; bool nuevo = true;
	double sum[2] = {}, aM[2] = {}, act[NB] = {}, rinde[NB] = {}, sig = 0;
	void Paso(double dt, FBrazo& B)
	{
		const int n = std::max(1, int(retraso / dt + .5)); if ((int)cola.size() != 4 * n) { cola.resize(4 * n); for (int i = 0; i < 4 * n; i++) cola[i] = i % 4 < 2 ? B.q[i % 4] : B.v[i % 4 - 2]; ic = 0; }
		if (nuevo) { nuevo = false; for (int j = 0; j < 2; j++) guia[j].x = B.q[j]; }
		double* z = &cola[4 * ic]; const double q0[2] = { z[0], z[1] }; double q[2] = { z[0], z[1] }, v[2] = { z[2], z[3] }; z[0] = B.q[0]; z[1] = B.q[1]; z[2] = B.v[0]; z[3] = B.v[1]; ic = (ic + 1) % n; sig += dt; if (sig < .004) return; sig = 0;
		const double tp = retraso + inercia; double x[2], pura[2]; for (int j = 0; j < 2; j++)
		{
			q[j] += tp * v[j] + .5 * tp * tp * aM[j]; v[j] += tp * aM[j]; const FMeta& g = guia[j]; guia[j].Paso(.004, meta[j]); sum[j] = std::max(-20., std::min(20., sum[j] + .004 * ki * w * w * (g.x - q0[j])));
			pura[j] = g.a + w * w * (g.x - q[j]) + 2 * w * (g.v - v[j]); x[j] = pura[j] + sum[j]; aM[j] += .004 / tp * (pura[j] - aM[j]);
		}
		// aceleración que quiere, pasada a pares con la inercia del brazo y de lo que lleva: con las manos vacías empuja menos
		const double mc = FBrazo::ma * FBrazo::ca + B.carga * B.agarre, g1 = Gr * mc * std::sin(q[0] + q[1]), g0 = Gr * (FBrazo::mb * FBrazo::cb + (FBrazo::ma + B.carga) * FBrazo::Lb) * std::sin(q[0]) + g1, S = FBrazo::Lb * mc * std::cos(q[1]), h = FBrazo::Lb * mc * std::sin(q[1]);
		const double I2 = FBrazo::ia + FBrazo::ma * FBrazo::ca * FBrazo::ca + B.carga * B.agarre * B.agarre, I0 = FBrazo::ib + FBrazo::mb * FBrazo::cb * FBrazo::cb + (FBrazo::ma + B.carga) * FBrazo::Lb * FBrazo::Lb;
		const double T[2] = { g0 + (I0 + I2 + 2 * S) * x[0] + (I2 + S) * x[1] - h * v[1] * (2 * v[0] + v[1]), g1 + (I2 + S) * x[0] + I2 * x[1] + h * v[0] * v[0] }; double C[NB][2];
		for (int k = 0; k < NB; k++)
		{
			const Musculo::FMusculo& u = B.m[k]; const double g = u.act > .04 ? u.F / (u.act * TabB[k].F) : Musculo::FMusculo::Largo(u.lf);   // sensor de tensión, como en las piernas
			rinde[k] += (rinde[k] == 0 ? 1 : .004 / memoria) * (std::max(.15, std::min(1.2, g)) - rinde[k]); for (int j = 0; j < 2; j++) C[k][j] = B.pal[k][j] * .01 * TabB[k].F * rinde[k];
		}
		Reparte(C, T, act, base); for (int k = 0; k < NB; k++) B.pide[k] = act[k];
	}
};
}

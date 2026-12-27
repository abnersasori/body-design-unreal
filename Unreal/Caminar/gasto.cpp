// Gasto de energía al caminar, músculo por músculo, para compararlo con el de una persona. gasto sano|recuperado pesos segundos
// 1 mmol de ATP = 1/5 mmol de oxígeno = 22,4/5 ml; 1 ml de oxígeno = 20,1 J
#include "Camina.h"
#include <cstdio>
#include <cstring>
int main(int c, char** a)
{
	const bool sano = !strcmp(a[1], "sano"); double x[76]; FILE* f = fopen(a[2], "r"); for (double& v : x) if (!f || fscanf(f, "%lf", &v) != 1) return 1; const double T = atof(a[3]);
	Esqueleto::FPiernas P; Camina::FPaseo W; W.Inicia(P, x, sano ? 1 : .8, sano ? 0 : .2, 7777u); double e0[2][8], kg = 0; for (int s = 0; s < 2; s++) for (int m = 0; m < 8; m++) { e0[s][m] = P.m[s][m].atpTot; kg += P.m[s][m].kg; }
	double ac[2][8] = {}, al[2][8] = {}, x0 = P.q[0]; while (W.t < T && !P.caido) { W.Paso(P); for (int s = 0; s < 2; s++) for (int m = 0; m < 8; m++) { ac[s][m] += P.m[s][m].act; for (auto& u : P.m[s][m].u) if (u.v < 0) al[s][m] += u.a * u.F0 / P.m[s][m].F0; } }
	const double J = 22.4 / 5 * 20.1; double tot = 0; const char* N[] = { "gluteo", "psoas", "recto", "isquios", "vastos", "gemelo", "soleo", "tibial" };
	for (int s = 0; s < 2; s++) for (int m = 0; m < 8; m++) { auto& M = P.m[s][m]; const double w = (M.atpTot - e0[s][m]) / W.t * J; tot += w; double lc = 0, pe = 1; for (auto& u : M.u) { lc += u.g.lac / M.u.size(); pe = std::min(pe, u.g.pcr / u.g.pcr0); }
		printf("%s %-8s %.2f kg  %5.1f W  %4.1f W/kg  activo %.2f (estirandose %.2f)  lactato %.1f  reserva peor %.2f  fuerza %.2f\n", s ? "der" : "izq", N[m], M.kg, w, w / M.kg, ac[s][m] / W.t / 1000, al[s][m] / std::max(1e-9, ac[s][m]), lc, pe, [&] { double z = 0; for (auto& u : M.u) z += u.an * u.F0 / M.F0; return z; }()); }
	printf("total %.0f W en %.1f kg de musculo = %.2f W por kg de cuerpo, %.0f J por metro y kg x100, %.1f s, %.2f m/s\n", tot, kg, tot / 80, tot / 80 / ((P.q[0] - x0) / W.t) * 100, W.t, (P.q[0] - x0) / W.t);
}

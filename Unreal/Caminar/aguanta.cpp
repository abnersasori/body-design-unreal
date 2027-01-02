// Cuánto aguanta caminando de verdad, igual que en la app: sin límite de tiempo, con combustible y cansancio.
// aguanta sano|recuperado|derrame pesos semilla0 n segundos [llega mezcla]
#include "Camina.h"
#include "Combustible.h"
#include "Lesion.h"
#include <cstdio>
#include <cstring>
int main(int c, char** a)
{
	const bool sano = !strcmp(a[1], "sano"); double x[76]; FILE* f = fopen(a[2], "r"); for (double& v : x) if (!f || fscanf(f, "%lf", &v) != 1) return 1; const int s0 = atoi(a[3]), n = atoi(a[4]); const double T = atof(a[5]), llega = c > 6 ? atof(a[6]) : sano ? 1 : .8, mez = c > 7 ? atof(a[7]) : sano ? 0 : .2;
	for (int i = s0; i < s0 + n; i++)
	{
		Esqueleto::FPiernas P; Camina::FPaseo W; W.Inicia(P, x, llega, mez, 7777u + i * 31337u); Lesion::FCaso L; L.Aplica(P); Combustible::FLista l; for (auto& p : P.m) for (auto& m : p) l.push_back({ &m, 1. }); Combustible::FEnlace C; C.Inicia(l);
		const double x0 = P.q[0]; while (W.t < T && !P.caido) { W.Paso(P); C.Paso(.001, l, 1, 1, 0); }
		printf("%s sem %d: %.0f s%s, %.2f m/s\n", a[1], i, W.t, P.caido ? " CAE" : "", (P.q[0] - x0) / W.t);
	}
}

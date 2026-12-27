// Combustible: une los músculos que se resuelven fibra a fibra (Musculo.h) con el resto del cuerpo (Metabolismo.h).
// La regla es que cada kilo de músculo tiene un solo depósito. El de los músculos de la lista vive en sus fibras; el del
// resto, en gMus. Entre los dos solo pasa lo que de verdad cruza: lactato y calor hacia fuera, glucosa y grasa hacia dentro.
#pragma once
#include "Musculo.h"
#include "Metabolismo.h"
namespace Combustible
{
// Un músculo de la lista y cuántos hay como él: 2 si se resuelve un lado y el otro hace lo mismo, 1 si se resuelve cada uno.
// Un mismo músculo no debe estar dos veces: la pantorrilla de FPierna y la de Esqueleto::FPiernas son la misma, va una u otra.
struct FParte { Musculo::FMusculo* m = nullptr; double veces = 1; };
using FLista = std::vector<FParte>;
struct FEnlace
{
	Metabolismo::FMeta met; Metabolismo::FPide pide; double t = 0; static constexpr double Dos = 2;   // en FPierna se resuelve una pierna y la otra hace lo mismo
	static FLista Lista(Musculo::FPierna& p) { FLista l; for (auto& x : p.m) l.push_back({ &x, Dos }); return l; }
	static double Guarda(const FLista& l) { double s = 0; for (const FParte& p : l) s += p.veces * p.m->Guarda(); return s; }     // mmol de glucosa en depósito
	static double Lactato(const FLista& l) { double s = 0; for (const FParte& p : l) s += p.veces * p.m->Lactato(); return s; }   // mmol
	static double Kilos(const FLista& l) { double s = 0; for (const FParte& p : l) s += p.veces * p.m->kg; return s; }
	// Aparta del cuerpo el depósito y el gasto en reposo de los músculos de la lista. Se llama al empezar; la lista no cambia después
	void Inicia(const FLista& l) { met = Metabolismo::FMeta(); pide = Metabolismo::FPide(); t = 0; met.Aparta(Guarda(l), Kilos(l) * .008); }
	// Después de mover los músculos. rDig y rMus: riego del digestivo y de los músculos, en veces lo de reposo
	void Paso(double dt, const FLista& l, double rDig = 1, double rMus = 1, double adr = 0) { if (Toca(dt)) Cuenta(l, rDig, rMus, adr); }
	// Lo mismo para la pantorrilla de siempre
	static double Guarda(const Musculo::FPierna& p) { double s = 0; for (const auto& x : p.m) s += x.Guarda(); return Dos * s; }
	static double Lactato(const Musculo::FPierna& p) { double s = 0; for (const auto& x : p.m) s += x.Lactato(); return Dos * s; }
	void Inicia(Musculo::FPierna& p) { Inicia(Lista(p)); }
	void Paso(double dt, Musculo::FPierna& p, double rDig = 1, double rMus = 1, double adr = 0) { if (Toca(dt)) Cuenta(Lista(p), rDig, rMus, adr); }
private:
	double h = 0; bool Toca(double dt) { t += dt; if (t < .1) return false; h = t; t = 0; return true; }   // 10 veces por segundo sobra: la sangre cambia en segundos
	void Cuenta(const FLista& l, double rDig, double rMus, double adr)
	{
		double dep = 0, san = 0, ech = 0, fal = 0; for (const FParte& p : l) { Musculo::FMusculo& x = *p.m; dep += p.veces * x.dep; san += p.veces * x.san; ech += p.veces * x.ech; fal += p.veces * x.Falta(); x.dep = x.san = x.ech = 0; }
		pide.dep = dep / h; pide.san = san / h; pide.lac = ech / h; pide.falta = fal; pide.qDig = 900 * rDig; pide.qMus = 900 * rMus; pide.adr = adr;
		met.Paso(h, pide);
		if (met.aparte > 0) { if (fal > 0) { const double r = std::min(1., met.aparte / fal); for (const FParte& p : l) p.m->Rellena(r); } met.aparte = 0; }
		for (const FParte& p : l) p.m->llega = met.comb;
	}
};
}

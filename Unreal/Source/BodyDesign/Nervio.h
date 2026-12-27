// Los impulsos eléctricos que gobiernan la bomba. Receptores de presión que disparan de verdad (pared que se estira,
// canales que se abren, neuronas que integran y disparan), el núcleo del tronco que los suma y las dos salidas que
// mandan sobre el corazón y los lechos. mV, pF, nS, ms dentro de las neuronas; mmHg y s fuera. Sin dependencias de Unreal.
//
// La cadena mecánica y sus tiempos salen de Sturdy, Ottesen y Olufsen 2016 (arXiv 1609.02535), que ajusta un modelo de
// receptor de presión a medidas de disparo de Brown 1978, Feng 2007 y Seagard 1990:
//   1) el área del vaso crece en S con la presión (Valdez-Jasso 2009), y de ahí el estiramiento de la pared;
//   2) la terminación no nota todo el estiramiento de golpe: dos cuerpos de Voigt en serie con un resorte
//      (Bugenhagen 2010, Mahdi 2013) con relajaciones de ~1 y ~3 s. De aquí sale que responde al CAMBIO, no al valor;
//   3) los canales que se abren con el estiramiento lo hacen en S (Kraske 1998);
//   4) la corriente de esos canales dispara la neurona.
#pragma once
#include <vector>
#include <cmath>
#include <algorithm>
namespace Nervio
{
// Neurona que integra y dispara con fuga. El voltaje sube con lo que le entra y se escapa por la fuga; al llegar al
// umbral suelta un pulso y se queda sorda un rato. Cm 32,5 pF y los potenciales de equilibrio son de Schild 1994
// (medidos en el cuerpo de la propia neurona del receptor). Dos números no están medidos y los elijo yo: la fuga de
// 1,6 nS (20 ms de membrana, para que la corriente medida de los canales, 2,3 nS, baste para disparar) y los 15 ms de
// sordera, que son los que topan la fibra rápida en los 30-40 disparos por segundo que sí están medidos (Sturdy 2016).
struct FNeurona
{
	double V = -65, gL = 1.6, EL = -65, Vu = -40, Vr = -70, Cm = 32.5, ref = 0, tref = 15, f = 0, tf = 120, nf = 0, ruido = 0;
	bool pulso = false; unsigned sem = 1;
	double Az() { sem = sem * 1664525u + 1013904223u; return (sem >> 8) / 16777216. - .5; }
	// ge con su equilibrio Ee abre (acerca al umbral); gi con Ei cierra (lo aleja). Ambas en nS. ms: paso en milisegundos.
	double Paso(double ms, double ge, double Ee, double gi, double Ei)
	{
		pulso = false;
		if (ref > 0) { ref -= ms; V = Vr; }
		else { V += ms * -(gL * (V - EL) + ge * (V - Ee) + gi * (V - Ei)) / Cm + (ruido > 0 ? ruido * std::sqrt(ms) * 3.46 * Az() : 0.); if (V >= Vu) { V = Vr; ref = tref; pulso = true; } }
		// disparos por segundo: el tren de pulsos pasado por un filtro. Sturdy 2016 da por callada a la neurona si pasan
		// 300 ms sin pulso; aquí el propio filtro lo hace, con 120 ms de memoria para que siga el pulso latido a latido.
		f += ms * ((pulso ? 1000. / ms : 0.) - f) / tf; nf += pulso ? 1 : 0; return f;
	}
};
// Grupo de neuronas que hace de una sola vía. Hace falta que sean varias y con algo de ruido: una sola, con una entrada
// fija, o no dispara o dispara a su ritmo tope, y no hay nada en medio. El ritmo de una VÍA, que sí es gradual, sale de
// cuántas de sus neuronas están disparando, y eso exige que cada una tenga su propio umbral.
struct FGrupo
{
	std::vector<FNeurona> c; double f = 0;
	void Inicia(int n, double gL_, double tref_, double dv, double ruido_, unsigned s)
	{
		c.assign(n, FNeurona());
		for (int i = 0; i < n; i++) { FNeurona& q = c[i]; q.gL = gL_; q.tref = tref_; q.Vu = -40 + dv * ((i + .5) / n - .5) * 2; q.ruido = ruido_; q.sem = s + 7919u * i; }
	}
	double Paso(double ms, double ge, double gi)
	{
		double s = 0; for (FNeurona& q : c) s += q.Paso(ms, ge, 0., gi, -90.); f = s / c.size(); return f;
	}
};
// Una fibra del receptor: su umbral de estiramiento y cuánta corriente le entra al abrirse sus canales.
struct FFibra { FNeurona n; double e12 = .272, S12 = .0295, gm = 2.3; };
// Campo de receptores de un sitio (cuello o cayado). La curva en S del conjunto NO se impone: sale de que cada fibra
// tiene su propio umbral, así que al subir la presión se van sumando fibras hasta que todas disparan y aquello satura.
struct FCampo
{
	// Pared: A(p) = (Am-A0) p^k/(aw^k+p^k) + A0 y el estiramiento de Fung. Sturdy 2016 ajusta RA 8,32, aw 198 mmHg y
	// k 2,65 a la aorta de rata de Feng 2007. Mantengo la forma y la pendiente y bajo aw a 160 mmHg, que es lo que deja
	// el reposo (92 mmHg) a media carrera del conjunto: medido con 198 el conjunto no empezaría a disparar hasta pasados
	// los 90. Con 160 empieza hacia 57 mmHg y satura hacia 175, que es la horquilla medida en el cuello.
	double aw = 160, kw = 2.65, RA = 8.32;
	// Acoplamiento de la terminación, en 1/s: a1 = E0/n1 = 1/2, a2 = E0/n2 = 1/2,5, b1 = E1/n1 = 1/2, b2 = E2/n2 = 5/2,5.
	// Los módulos y las viscosidades son de Bugenhagen 2010; Sturdy los reajusta y le salen los mismos (5,79e-4 por ms).
	double a1 = .5, a2 = .4, b1 = .5, b2 = 2., ep1 = 0, ep2 = 0, ene = 0, ew = 0, f = 0, rez = 0;
	std::vector<FFibra> fi;
	double Pared(double p) const { const double pk = std::pow(std::max(1., p), kw), ak = std::pow(aw, kw); return 1 - std::sqrt((ak + pk) / (ak + RA * pk)); }
	// n fibras rápidas (tipo A: callan por debajo de su umbral y llegan a 30-40 disparos/s) y nc lentas (tipo C: nunca
	// callan del todo y se mueven poco, 2 a 20 disparos/s; Sturdy 2016). La pendiente de cada fibra, S12 = 0,0295, es la
	// que Sturdy ajusta a la rampa de presión. La horquilla de umbrales 0,14 a 0,215 la pongo yo, y es la que hace que
	// el conjunto responda entre 40 y 175 mmHg: una fibra dispara cuando el estiramiento llega a su umbral, y el de la
	// terminación vale 0,03 a los 40 mmHg y 0,24 a los 175. Que haya fibras que empiezan por debajo de la presión normal
	// está medido (AHA Circ Res 69:1608, fibras de umbral bajo; en conejo un grupo arranca en 47,6 mmHg y otras antes):
	// son las que le dejan al conjunto sitio para avisar cuando la presión cae, no solo cuando sube.
	void Inicia(int n, int nc)
	{
		fi.assign(n + nc, FFibra());
		for (int i = 0; i < n; i++) { FFibra& q = fi[i]; q.e12 = .03 + .21 * (i + .5) / n; q.S12 = .0295; q.gm = 2.3; }
		for (int i = 0; i < nc; i++) { FFibra& q = fi[n + i]; q.e12 = .06; q.S12 = .08; q.gm = 1.5; q.n.tref = 50; }
	}
	// dt en segundos, p en mmHg. Devuelve los disparos por segundo del conjunto (media por fibra).
	double Paso(double dt, double p)
	{
		ew = Pared(p);
		const double d1 = -(a1 + a2 + b1) * ep1 + (b1 - b2) * ep2 + (a1 + a2) * ew, d2 = -a2 * ep1 - b2 * ep2 + a2 * ew;
		ep1 += dt * d1; ep2 += dt * d2; ene = ew - ep1;
		const double ms = dt * 1000; double s = 0;
		for (FFibra& q : fi) { const double po = 1 / (1 + std::exp((q.e12 - ene) / q.S12)); s += q.n.Paso(ms, po * q.gm, 0., 0., -90.); }
		f = s / fi.size(); return f;
	}
};
// Receptores de llenado de las aurículas. No miden presión arterial: miden cuánta sangre vuelve. Por eso al retirar
// medio litro avisan antes de que la arteria se mueva, y de pie casi se callan: la presión de la aurícula derecha pasa
// de 5-6 mmHg tumbado a casi 0 de pie (PMC2269496, PMC4517828). Esa horquilla es la que fija la pendiente.
struct FLlenado
{
	std::vector<FNeurona> fi; double f = 0, p12 = 2.5, S = 2.5, gmax = 2.6;
	void Inicia(int n) { fi.assign(n, FNeurona()); for (int i = 0; i < n; i++) { fi[i].gL = 2.2; fi[i].tref = 15; } }
	double Paso(double dt, double lle)
	{
		const double po = 1 / (1 + std::exp((p12 - lle) / S)), ms = dt * 1000; double s = 0;
		for (size_t i = 0; i < fi.size(); i++) s += fi[i].Paso(ms, po * gmax * (.7 + .6 * (i + .5) / fi.size()), 0., 0., -90.);
		f = s / fi.size(); return f;
	}
};
// El núcleo del tronco: suma lo que le llega de los dos sitios y saca dos órdenes.
//  - la que frena el corazón sale deprisa, latido a latido (0,2 s de retardo en el modelo de Ursino);
//  - la que acelera y aprieta sale despacio (2 a 5 s de retardo según el efector) y va al revés: cuanta más presión
//    sienten los receptores, menos aprieta. Por eso la neurona que la manda lleva su propio empuje de fondo y lo que
//    recibe del núcleo la cierra.
// Los disparos por segundo de reposo (16,1 la que aprieta y 3,2 la que frena) son los de Ursino tal como los recoge
// Kana 2010, que es de donde salen las ganancias GTs...GV del archivo de la circulación: así el reposo no se mueve.
struct FTronco
{
	FCampo cue, cay; FLlenado lle; FGrupo nts, sim, vag;
	// pesos de entrada al núcleo (nS por disparo y segundo), empuje de fondo de cada salida y cuánto la cierra el núcleo
	// gTon y kInh están calibrados para que la vía que aprieta dé la misma pendiente de señal que la curva algebraica de
	// Ursino a la que sustituye (-0,059 por mmHg frente a -0,055), y con su mismo recorrido (14,8 > 6,4 > 2,1 disparos/s): así el reposo y las pruebas ya hechas no se mueven.
	double wCue = .055, wCay = .030, wLle = .010, gTon = 2.00, kInh = .020, gVag = .86, wVag = .004;
	// fMin: la vía que aprieta nunca se calla del todo. Ursino mide ese suelo en 2,1 disparos por segundo.
	double fab = 0, fsp = 0, fv = 0, fll = 0, rui = 1, fMin = 2.1; bool listo = false;
	void Inicia()
	{
		cue.Inicia(14, 4); cay.Inicia(10, 3); lle.Inicia(8);
		// el núcleo va deprisa (4 ms de sordera: tiene que seguir el pulso dentro del latido). Las dos vías de salida
		// trabajan a ritmos bajos y eso es lo que fija su sordera: la que aprieta va de 2 a 16 disparos por segundo
		// (55 ms) y la que frena de 3 a 9,5 (95 ms). Esas dos horquillas son las de Ursino, las mismas de las que salen
		// las ganancias GTs...GV; si la vía pudiera salirse de ellas, al caer la presión el lazo se dispararía.
		nts.Inicia(10, 2.6, 4, 6, .35 * rui, 11u); sim.Inicia(12, 1.6, 55, 9, .5 * rui, 23u); vag.Inicia(12, 1.6, 95, 5, .5 * rui, 37u); listo = true;
	}
	// pas: presión en el cuello (mmHg). pay: en el cayado. lle_: presión de llenado (mmHg).
	void Paso(double dt, double pas, double pay, double lle_)
	{
		if (!listo) Inicia();
		const double fc_ = cue.Paso(dt, pas), fy = cay.Paso(dt, pay); fll = lle.Paso(dt, lle_);
		fab = .6 * fc_ + .4 * fy;                                   // el cuello pesa más que el cayado
		const double ms = dt * 1000;
		nts.Paso(ms, wCue * fc_ + wCay * fy + wLle * fll, 0.);
		fsp = std::max(fMin, sim.Paso(ms, gTon, kInh * nts.f));                      // aprieta de fondo; el núcleo la cierra
		fv = vag.Paso(ms, gVag + wVag * nts.f, 0.);                  // frena solo cuando el núcleo la empuja
	}
};
}

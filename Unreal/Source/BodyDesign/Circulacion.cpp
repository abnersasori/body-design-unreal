#include "Circulacion.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/TextureRenderTarget2D.h"
#include "Materials/MaterialParameterCollection.h"
#include "Materials/MaterialParameterCollectionInstance.h"
#include "Kismet/KismetMaterialLibrary.h"
#include "Kismet/GameplayStatics.h"
#include "GameFramework/HUD.h"
#include "GameFramework/PlayerController.h"
#include "Camera/PlayerCameraManager.h"
#include "Engine/Font.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonSerializer.h"
#include "Dom/JsonObject.h"
#include "RenderingThread.h"
#include "TextureResource.h"
#include "RHICommandList.h"
#include "Async/Async.h"
DEFINE_LOG_CATEGORY_STATIC(LogBody, Log, All);
static const int32 NG = 4200, NC = 1400, ANCHO = 128;
static FVector AUnreal(double x, double y, double z) { return FVector(x * 100, z * 100, y * 100); }
static void Sube(UTextureRenderTarget2D* T, TArray<FLinearColor>&& D, int32 w, int32 h);
ACirculacion::ACirculacion()
{
	PrimaryActorTick.bCanEverTick = true; Globulos = CreateDefaultSubobject<UInstancedStaticMeshComponent>(TEXT("Globulos")); RootComponent = Globulos;
	Globulos->SetCollisionEnabled(ECollisionEnabled::NoCollision); Globulos->SetCastShadow(false); Globulos->SetVisibility(false);
}
// El editor recorta a 2048 el ancho guardado; aquí se da el tamaño real: una casilla por pieza y la rejilla del corazón
void ACirculacion::PostInitializeComponents()
{
	Super::PostInitializeComponents(); if (!GetWorld() || !GetWorld()->IsGameWorld() || !Lee()) return; Listo = true;
	if (RTEstado) RTEstado->ResizeTarget(Org.Num(), 1); if (RTOrgano) RTOrgano->ResizeTarget(Org.Num(), 1); if (RTImpulso) RTImpulso->ResizeTarget(El.nx * El.nz, El.ny); if (RTNodos) RTNodos->ResizeTarget(ANCHO, FMath::DivideAndRoundUp(Red.n, ANCHO));
}
bool ACirculacion::Lee()
{
	TArray<uint8> D; if (!FFileHelper::LoadFileToArray(D, *(FPaths::ProjectContentDir() / TEXT("Datos/vivo.bin")))) { UE_LOG(LogBody, Error, TEXT("BODY falta vivo.bin")); return false; }
	const int32 m = *reinterpret_cast<const int32*>(D.GetData()); FUTF8ToTCHAR S(reinterpret_cast<const ANSICHAR*>(D.GetData() + 4), m); TSharedPtr<FJsonObject> J; if (!FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(FString(S.Length(), S.Get())), J) || !J) return false;
	const uint8* B = D.GetData() + 4 + m; const TSharedPtr<FJsonObject> A = J->GetObjectField(TEXT("ar"));
	auto tr = [&](const TCHAR* k, int32& n) { const auto& v = A->GetArrayField(k); n = (int32)v[1]->AsNumber(); return B + (int32)v[0]->AsNumber(); };
	auto fs = [&](const TCHAR* k) { int32 n; const float* q = reinterpret_cast<const float*>(tr(k, n)); return Sangre::VD(q, q + n); };
	auto is = [&](const TCHAR* k) { int32 n; const int32* q = reinterpret_cast<const int32*>(tr(k, n)); return Sangre::VI(q, q + n); };
	auto ia = [&](const TCHAR* k) { int32 n; const int32* q = reinterpret_cast<const int32*>(tr(k, n)); return TArray<int32>(q, n); };
	auto v3 = [&](const TCHAR* k, double* o) { const auto& v = J->GetArrayField(k); for (int i = 0; i < 3; i++) o[i] = v[i]->AsNumber(); };
	Red.n = J->GetIntegerField(TEXT("n")); Red.x = fs(TEXT("x")); Red.r = fs(TEXT("r")); Red.l = fs(TEXT("l")); Red.g = fs(TEXT("g")); Red.p = is(TEXT("p")); Red.reg = is(TEXT("reg")); Ci.Inicia(Red);
	Ci.P = fs(TEXT("eP")); Ci.Q = fs(TEXT("eQ")); Ci.P2 = fs(TEXT("e2")); Ci.Pc = fs(TEXT("ec")); Ci.V = J->GetNumberField(TEXT("V")); Ci.Pla = J->GetNumberField(TEXT("Pla")); Ci.t = J->GetNumberField(TEXT("t"));
	double t3[3]; v3(TEXT("hn"), t3); El.nx = t3[0]; El.ny = t3[1]; El.nz = t3[2]; El.h = J->GetNumberField(TEXT("h")); v3(TEXT("lo"), El.lo); v3(TEXT("cvi"), El.cvi); v3(TEXT("cvd"), El.cvd); v3(TEXT("sa"), El.sa); El.Inicia(is(TEXT("rle"))); Vol = J->GetNumberField(TEXT("volVI"));
	v3(TEXT("clo"), CLo); v3(TEXT("cca"), CCa); v3(TEXT("cn"), t3); for (int i = 0; i < 3; i++) CN[i] = t3[i]; CH = J->GetNumberField(TEXT("ch")); CMx = J->GetNumberField(TEXT("cmx")); CI = ia(TEXT("ci")); CA = ia(TEXT("ca")); CM = ia(TEXT("cm")); IM = ia(TEXT("im")); Of = ia(TEXT("of")); Li = ia(TEXT("li"));
	Org = ia(TEXT("org")); { int32 k; const float* q = reinterpret_cast<const float*>(tr(TEXT("isqm"), k)); Isqm = TArray<float>(q, k); } SInf = J->GetNumberField(TEXT("sinf")); Clot = J->GetIntegerField(TEXT("clot")); { const TCHAR* K3[3] = { TEXT("coag"), TEXT("inf"), TEXT("san") }; for (int i = 0; i < 3; i++) { const auto& v = J->GetObjectField(TEXT("pt"))->GetArrayField(K3[i]); Pt[i] = FVector(v[0]->AsNumber(), v[1]->AsNumber(), v[2]->AsNumber()); } }
	const TCHAR* K[8] = { TEXT("ascendente"), TEXT("carotida"), TEXT("radial"), TEXT("pie"), TEXT("toracica"), TEXT("abdominal"), TEXT("femoral"), TEXT("tibial") }; for (int i = 0; i < 8; i++) Sitio[i] = J->GetObjectField(TEXT("nodos"))->GetIntegerField(K[i]);
	const int32 n = Red.n; X.SetNum(n); Tg.SetNum(n); Ar.SetNum(n); Ep.SetNum(n); Hijos.SetNum(n); for (int32 i = 0; i < n; i++) { X[i] = FVector3f(AUnreal(Red.x[i * 3], Red.x[i * 3 + 1], Red.x[i * 3 + 2])); if (i) Hijos[Red.p[i]].Add(i); const double c = Red.r[i] * 100; Ar[i] = PI * c * c; Ep[i] = .75 * 1333.22 * c / (2e7 * FMath::Exp(-22.53 * c) + 8.65e5); }
	for (int32 i = 0; i < n; i++) { const int32 a = i ? Red.p[i] : 0, b = i ? i : Hijos[0][0]; Tg[i] = (X[b] - X[a]).GetSafeNormal(); }
	CG.Init(-1, CN[0] * CN[1] * CN[2]); for (int32 i = 0; i < CI.Num() / 3; i++) CG[(CI[i * 3] * CN[1] + CI[i * 3 + 1]) * CN[2] + CI[i * 3 + 2]] = i;
	TArray<double> W; double s = 0; for (int32 i = 1; i < n; i++) { s += Red.l[i] * FMath::Pow(Red.r[i], 1.2); W.Add(s); }
	for (int32 k = 0; k < NG; k++) { Gi.Add(FMath::Min(Algo::LowerBound(W, Az.FRand() * s), n - 2) + 1); Gf.Add(Az.FRand()); Gh.Add(FMath::Sqrt(Az.FRand()) * .82f); Go.Add(FVector3f(Az.VRand())); }
	for (int32 k = 0; k < NC; k++) { const int32 i = Az.RandHelper(CI.Num() / 3); Cx.Add(FVector(CLo[0] + (CI[i * 3] + Az.FRand()) * CH, CLo[1] + (CI[i * 3 + 1] + Az.FRand()) * CH, CLo[2] + (CI[i * 3 + 2] + Az.FRand()) * CH)); Cv.Add(true); }
	for (int32 k = 0; k < NG + NC; k++) Gq.Add(FQuat(Az.VRand(), Az.FRand() * 6.28)); Tr.Init(FTransform(FQuat::Identity, FVector::ZeroVector, FVector::ZeroVector), NG + NC); return true;
}
void ACirculacion::BeginPlay()
{
	{ TArray<uint8> Fz; if (FFileHelper::LoadFileToArray(Fz, *(FPaths::ProjectContentDir() / TEXT("Datos/flujo.bin")))) { int32 o = 0; for (FCampo& c : Campo) { if (o + 28 > Fz.Num()) break; FMemory::Memcpy(c.h, &Fz[o], 16); FMemory::Memcpy(c.lo, &Fz[o + 16], 12); o += 28; const int32 n = c.h[0] * c.h[1] * c.h[2] * c.h[3] * 3; if (n <= 0 || o + n * 2 > Fz.Num()) break; c.v.SetNumUninitialized(n); FMemory::Memcpy(c.v.GetData(), &Fz[o], n * 2); o += n * 2; } } UE_LOG(LogBody, Display, TEXT("BODY flujo 3D: %d y %d valores"), Campo[0].v.Num(), Campo[1].v.Num()); }
	Super::BeginPlay(); if (!Listo) return; Ci.q = El.Activa(nullptr); SubeImpulso(); Globulos->AddInstances(Tr, false, true); Ci.Rf.on = false; Ci.aut = false; Ci.refill = false; Ci.nCar = Sitio[1]; Ci.Paso(20); Adelanta(14); Ci.LimpiaReposo(); Adelanta(10); Ci.GuardaReposo(); Ci.Rf.Ajusta(Ci.P[Sitio[1]]); Pi.Inicia(); Co.Inicia(Pi); Ci.aut = true; Ci.refill = true; Ci.Rf.on = true; Adelanta(26);
	{ double a[8] = {}, cp = 0; int n = 0; for (int i = 0; i < 2500; i++) { Adelanta(.004); for (int k = 0; k < 8; k++) a[k] += Flujo[k]; cp += Ci.venas.pc; n++; }
	  for (int k = 0; k < 8; k++) Sano[k] = a[k] / n; CapSano = cp / n; }
	UE_LOG(LogBody, Display, TEXT("BODY sangre lista: %d tramos, %d arterias, impulso %.0f ms"), Red.n, Of.Num(), (El.v1 - El.v0) * 1000);
	VideoInicia();
	if (FParse::Param(FCommandLine::Get(), TEXT("PruebaBody"))) { const double a = FPlatformTime::Seconds(); Adelanta(12); { const double T_ = Ci.T; UE_LOG(LogBody, Display, TEXT("BODY fibras: calcio pico %.2f uM, puentes pico %.2f, ATP %.3f mmol/latido = %.2f W, quema %.2f W, oxigeno %.1f ml/min (la sangre trae %.1f), util %.2f W, rinde %.0f %%, falta %.2f"), Ci.Mi.uCa, Ci.Mi.uPu, Ci.Mi.latU * Ci.Mi.mus, Ci.Mi.Vatios(T_), Ci.Mi.Quema(T_), Ci.Mi.Oxigeno(T_), Ci.Mi.qO2 * 60, Ci.ult.pot, Ci.Mi.Quema(T_) > 0 ? 100 * Ci.ult.pot / Ci.Mi.Quema(T_) : 0, Ci.oxiDeb); }
	UE_LOG(LogBody, Display, TEXT("BODY valida: aorta %.0f/%.0f, %.0f ml, FE %.0f, %.2f l/min, %.1f ms por segundo"), Ci.ult.sis, Ci.ult.dia, Ci.ult.sv, Ci.ult.fe, Ci.ult.gc, (FPlatformTime::Seconds() - a) * 1000 / 12);
		{ FString z; for (int k = 0; k < 8; k++) { Adelanta(10); z += FString::Printf(TEXT(" %.0f/%.0f"), Ci.ult.pm, 60 / Ci.T); } UE_LOG(LogBody, Display, TEXT("BODY reposo (media/pulso cada 10 s):%s"), *z); }
		for (int r = 0; r < 2; r++) { Reflejo(r > 0); Sana(); Adelanta(25); const double p0 = Ci.ult.pm, c0 = Ci.ult.gc, h0 = 60 / Ci.T;
			Retiene(-500); { FString z; for (int k = 0; k < 9; k++) { Adelanta(10); z += FString::Printf(TEXT(" %.0f/%.0f"), Ci.ult.pm, 60 / Ci.T); } UE_LOG(LogBody, Display, TEXT("BODY tras quitar 500 ml, reflejo %d (media/pulso cada 10 s):%s"), r, *z); } { FString o; const TCHAR* N[8] = { TEXT("cerebro"), TEXT("corazon"), TEXT("rinon"), TEXT("digestivo"), TEXT("piernas"), TEXT("brazos"), TEXT("cara"), TEXT("tronco") }; for (int k = 0; k < 8; k++) o += FString::Printf(TEXT(" %s %.0f%%"), N[k], Sano[k] > 0 ? 100 * Flujo[k] / Sano[k] : 0); UE_LOG(LogBody, Display, TEXT("BODY menos 500 ml, reflejo %d: media %.0f -> %.0f mmHg, pulso %.0f -> %.0f, caudal %.2f -> %.2f l/min, arterias %+.0f %%, venas %+.0f ml, tejido %+.0f ml | reparto:%s"), r, p0, Ci.ult.pm, h0, 60 / Ci.T, c0, Ci.ult.gc, Ci.Rf.dR * 100, Ci.Rf.dV, Ci.Relleno, *o); }
			Retiene(500); Adelanta(60); Falla(0); Adelanta(90); { FString o; const TCHAR* N[8] = { TEXT("cerebro"), TEXT("corazon"), TEXT("rinon"), TEXT("digestivo"), TEXT("piernas"), TEXT("brazos"), TEXT("cara"), TEXT("tronco") }; for (int k = 0; k < 8; k++) o += FString::Printf(TEXT(" %s %.0f%%"), N[k], Sano[k] > 0 ? 100 * Flujo[k] / Sano[k] : 0); UE_LOG(LogBody, Display, TEXT("BODY zona sin riego, reflejo %d: media %.0f mmHg, pulso %.0f, caudal %.2f l/min, pulmon %.1f | reparto:%s"), r, Ci.ult.pm, 60 / Ci.T, Ci.ult.gc, Ci.venas.pc, *o); } Sana(); Adelanta(40); }
		{ Reflejo(true); Sana(); Adelanta(30); const double p0 = Ci.ult.pm; Retiene(-500); FString z; for (int k = 0; k < 6; k++) { Adelanta(300); z += FString::Printf(TEXT(" %d min: %.0f mmHg %.0f lpm %.0f ml"), (k + 1) * 5, Ci.ult.pm, 60 / Ci.T, Ci.Relleno); } UE_LOG(LogBody, Display, TEXT("BODY media hora despues de quitar 500 ml (partia de %.0f mmHg):%s"), p0, *z); Sana(); Adelanta(30); }
		{ auto Rep = [&]() { const TCHAR* N[8] = { TEXT("cerebro"), TEXT("corazon"), TEXT("rinon"), TEXT("digestivo"), TEXT("piernas"), TEXT("brazos"), TEXT("cara"), TEXT("tronco") }; FString o; for (int k = 0; k < 8; k++) o += FString::Printf(TEXT(" %s %.0f%%"), N[k], Sano[k] > 0 ? 100 * Flujo[k] / Sano[k] : 0); return o; };
			auto Foto = [&](double s, double* v) { for (int k = 0; k < 6; k++) v[k] = 0; int n = 0; const int32 L0 = Ci.latidos; int32 l = L0; while (s > 0) { Adelanta(.004); s -= .004; n++; v[0] += Ci.P[Sitio[1]]; v[1] += Ci.P[Sitio[3]]; if (Ci.latidos != l) { l = Ci.latidos; v[2] += Ci.ult.pm; v[3] += 60 / Ci.T1; v[4] += Ci.ult.gc; } } v[0] /= n; v[1] /= n; for (int k = 2; k < 5; k++) v[k] /= FMath::Max(1, l - L0); };
			double a_[6], b_[6]; Reflejo(true); Sana(); Adelanta(60); Foto(9, a_);
			for (double w : { 10., -10. }) { Ci.Rf.sesgo = w; Adelanta(5); Foto(9, b_); UE_LOG(LogBody, Display, TEXT("BODY sensibilidad del sensor del cuello, sesgo %+.0f mmHg: %.1f ms de periodo por mmHg"), w, (60000 / b_[3] - 60000 / a_[3]) / w); Ci.Rf.sesgo = 0; Adelanta(60); }
			/* Antes de ponerse de pie: como llega la autorregulacion de cada zona tras las pruebas anteriores.
			   Si no llega en 1, la prueba de pie arrastra suciedad de la isquemia y el riego que se mide no es suyo. */
			{ double a8[8] = {}; int n8[8] = {}; for (int32 i = 0; i < Red.n; i++) if (Red.g[i] > 0) { const int r = Red.reg[i] >= 0 && Red.reg[i] < 8 ? Red.reg[i] : 7; a8[r] += Ci.Aut[i]; n8[r]++; }
			  FString o; const TCHAR* N[8] = { TEXT("cerebro"), TEXT("corazon"), TEXT("rinon"), TEXT("digestivo"), TEXT("piernas"), TEXT("brazos"), TEXT("cara"), TEXT("tronco") };
			  for (int k = 0; k < 8; k++) o += FString::Printf(TEXT(" %s %.2f"), N[k], n8[k] ? a8[k] / n8[k] : 0); UE_LOG(LogBody, Display, TEXT("BODY antes de ponerse de pie, autorregulacion:%s"), *o); }
			DePie(true); for (int k = 0; k < 3; k++) { Adelanta(k ? 21 : 11); Foto(9, b_); UE_LOG(LogBody, Display, TEXT("BODY de pie %d s: cuello %.0f -> %.0f, pie %.0f -> %.0f, media %.0f -> %.0f mmHg, pulso %.0f -> %.0f, caudal %.2f -> %.2f l/min, deposito %.0f ml | reparto:%s"), k * 30 + 20, a_[0], b_[0], a_[1], b_[1], a_[2], b_[2], a_[3], b_[3], a_[4], b_[4], Ci.Charca, *Rep()); }
			Puntillas(true); for (int k = 0; k < 2; k++) { double g0 = 9, g1 = -9; for (int j = 0; j < 210; j++) { Adelanta(.1); g0 = FMath::Min(g0, Pi.an); g1 = FMath::Max(g1, Pi.an); } Foto(9, b_); UE_LOG(LogBody, Display, TEXT("BODY punta-talon %d s: tobillo %.0f a %.0f grados, gemelo %.0f N, soleo %.0f N, fosfato %.0f %%, lactato %.1f, glucosa %.0f mg, pide %.1f ml/s, adrenalina %.2f | media %.0f, pulso %.0f, caudal %.2f, deposito %.0f ml | reparto:%s"), k * 30 + 30, g0 * 57.3, g1 * 57.3, Pi.m[0].F, Pi.m[1].F, Pi.m[1].pcr * 100, Pi.m[1].lac, 360 * (Pi.m[0].gluTot + Pi.m[1].gluTot + Pi.m[2].gluTot), Pi.pideQ, Ci.adr, b_[2], b_[3], b_[4], Ci.Charca, *Rep()); }
			{ double dep = 0; for (auto& m : Pi.m) dep += m.Guarda(); UE_LOG(LogBody, Display, TEXT("BODY combustible: deposito de la pantorrilla %.2f g, del resto %.1f g, higado %.1f g, glucosa %.2f, lactato en sangre %.2f, oxigeno %.0f ml/min, cociente %.2f, error del carbono %.4f %%"), 2 * dep * .162, Co.met.gMus, Co.met.gHig, Co.met.sGlu, Co.met.sLac, Co.met.O2, Co.met.RQ, Co.met.ErrorC()); }
			Puntillas(false); DePie(false); Adelanta(90); Foto(9, b_); UE_LOG(LogBody, Display, TEXT("BODY otra vez acostado: media %.0f mmHg, pulso %.0f, caudal %.2f l/min, deposito %.0f ml"), b_[2], b_[3], b_[4], Ci.Charca); Sana(); Adelanta(30); }
		for (int f = 0; f < 4; f++) { Falla(f); Adelanta(14); UE_LOG(LogBody, Display, TEXT("BODY falla %d: aorta %.0f/%.0f, VI %.0f, %.0f ml, FE %.0f, %.2f l/min, pulmon %.1f, rinon %.0f de %.0f, corazon %.0f de %.0f"), f, Ci.ult.sis, Ci.ult.dia, Ci.Plv, Ci.ult.sv, Ci.ult.fe, Ci.ult.gc, Ci.venas.pc, Flujo[2], Sano[2], Flujo[1], Sano[1]); Sana(); Adelanta(8); } UE_LOG(LogBody, Display, TEXT("BODY sana: %.2f l/min, pulmon %.1f"), Ci.ult.gc, Ci.venas.pc); }
}
// Pvs en vez de Pv+gzv: de pie la vena del cuello se cierra, y a partir de ahi manda el punto donde se cierra, no la auricula.
void ACirculacion::Adelanta(double s) { while (Listo && s > 0) { const double d = FMath::Min(s, .004); s -= d; Ci.Paso(d); Pantorrilla(d); Tiempo += d; FMuestra m; m.t = Tiempo; m.plv = Ci.Plv; for (int k = 0; k < 4; k++) m.p[k] = Ci.P[Sitio[k]]; Tz.Add(m); const double g = FMath::Min(1., d / 2); for (double& r : Reg) r *= 1 - g; for (int32 i = 0; i < Red.n; i++) if (Red.g[i] > 0) Reg[Red.reg[i]] += (Ci.P2[i] - Ci.Pvs(i)) / Ci.R2[i] * g; for (int k = 0; k < 8; k++) Flujo[k] = Reg[k] * 60; } int32 c = 0; while (c < Tz.Num() && Tiempo - Tz[c].t > 2.5) c++; if (c) Tz.RemoveAt(0, c, EAllowShrinking::No); }
// El músculo solo se calcula si se mira, si trabaja o si aún se está recuperando
// Dos piernas y un brazo, a 1 ms, con su combustible y sus lesiones. Solo se calcula en el modo que los enseña.
void ACirculacion::IniciaCuerpo()
{
	Pn = Esqueleto::FPiernas(); Po = Esqueleto::FPostura(); Br = Esqueleto::FBrazo(); Ma = Esqueleto::FMando();
	Br.Inicia(); hayPt = false;
	if (Marcha) Red_.Inicia(Pn, Camina::Aprendido[Marcha == 3 ? 1 : 0], Marcha == 1 ? 1. : .8, Marcha == 1 ? 0. : .2, 7777u + 31337u * Intento++);   // arranca ya en marcha
	else
	{
		Pn.Inicia(); Pn.Coloca(Po.rodilla, 0, Po.avance); Pn.sujeto = true;
		for (int k = 0; k < 600; k++) { Po.Paso(.001, Pn); Pn.Paso(.001); }   // los músculos cogen tono antes de soltarlo
		Pn.sujeto = false;
	}
	Le.Aplica(Pn);
	Lb = Combustible::FLista(); for (int s = 0; s < 2; s++) for (int k = 0; k < Esqueleto::NM; k++) Lb.push_back({ &Pn.m[s][k], 1. });
	for (int k = 0; k < Esqueleto::NB; k++) Lb.push_back({ &Br.m[k], 2. });   // se resuelve un brazo y el otro hace lo mismo
	Cb.Inicia(Lb); hayC = true; restoC = 0;
}
void ACirculacion::Cuerpo(double d)
{
	if (Modo != 5) return; if (!hayC) IniciaCuerpo();
	auto Riega = [this](int k) { return Sano[k] > 0 ? FMath::Clamp(Flujo[k] / Sano[k], 0., 5.) : 1.; };
	const double qp = Riega(4); Pn.aire = Br.aire = FMath::Clamp(qp, 0., 1.); Pn.adr = Br.adr = Ci.adr;
	restoC += d; while (restoC >= .001) { restoC -= .001; if (Marcha) { Red_.Paso(Pn); if (!Pn.caido) CaeT = Red_.t; } else { Po.Paso(.001, Pn); Pn.Paso(.001); } Ma.Paso(.001, Br); Br.Paso(.001); }
	if (empujaT > 0) { empujaT -= d; if (empujaT <= 0) Pn.empuje = 0; }
	Cb.Paso(d, Lb, Riega(3), qp, Ci.adr);
}
void ACirculacion::PonPostura(double R, double T) { if (!hayC) IniciaCuerpo(); Po.rodilla = FMath::Clamp(R, 0., 100.) / 57.3; Po.tronco = FMath::Clamp(T, -40., 40.) / 57.3; }
void ACirculacion::PonBrazo(double H, double C, double P) { if (!hayC) IniciaCuerpo(); Ma.meta[0] = FMath::Clamp(H, -30., 120.) / 57.3; Ma.meta[1] = FMath::Clamp(C, 0., 140.) / 57.3; Br.carga = FMath::Clamp(P, 0., 20.); }
void ACirculacion::Empuja(double N, double S) { if (!hayC || Pn.caido) Levanta(); Pn.empuje = N; empujaT = FMath::Max(.01, S); }
void ACirculacion::PonLesion(int32 C, double G, bool Cosida) { if (!hayC) IniciaCuerpo(); Le = Lesion::FCaso(); Le.Pon((Lesion::ELesion)FMath::Clamp(C, 0, (int32)Lesion::NL - 1), FMath::Clamp(G, 0., 1.), 0, Cosida); Levanta(); }
int32 ACirculacion::QueLesion() { return (int32)Le.les; }
void ACirculacion::PonTrato(int32 C) { Le.Trata((Lesion::ETrat)FMath::Clamp(C, 0, (int32)Lesion::NT - 1)); Levanta(); }
int32 ACirculacion::QueTrato() { return (int32)Le.tra; }
void ACirculacion::PasanDias(double D) { if (!hayC) IniciaCuerpo(); Le.AvanzaDias(FMath::Clamp(D, 0., 400.)); Levanta(); }
void ACirculacion::HazTanda() { Le.HazTanda(); Le.Aplica(Pn); }
// Lo ponen de pie otra vez, sujeto, y lo sueltan: si con esa lesión no puede sostenerse, se cae él solo
void ACirculacion::Levanta() { const Esqueleto::FPostura A = Po; const Esqueleto::FMando B = Ma; const double c = Br.carga; const bool ya = hayC; IniciaCuerpo(); if (ya) { Po.rodilla = A.rodilla; Po.tronco = A.tronco; Ma.meta[0] = B.meta[0]; Ma.meta[1] = B.meta[1]; Br.carga = c; } empujaT = 0; }
void ACirculacion::PonMarcha(int32 C) { Marcha = FMath::Clamp(C, 0, 3); Levanta(); }
int32 ACirculacion::QueMarcha() { return Marcha; }
// 1 si el cuerpo ya se apartó de donde está en el atlas: entonces hacen falta los materiales de cajas grandes, que cuestan el doble
int32 ACirculacion::Lejos() { return !Lejos_ ? 0 : Marcha && !Pn.caido && Pn.q[1] > .8 && FMath::Abs(Pn.q[2]) < .4 ? 2 : 1; }   // 2: caminando, cajas de 75 cm
FVector ACirculacion::Sigue() { return Modo == 5 ? Centro : FVector::ZeroVector; }
// Los ángulos de la física doblan el dibujo. Las piernas del atlas no miden lo mismo que las del modelo (42 y 40 cm contra 46 y 46), así que
// la altura no se copia: se baja el dibujo hasta que toca el suelo lo mismo que toca el modelo.
void ACirculacion::SubePose()
{
	const bool on = Modo == 5 && hayC;
	if (Puesto != (on ? 1 : 0))
	{
		Puesto = on ? 1 : 0; TArray<AActor*> L; UGameplayStatics::GetAllActorsWithTag(this, TEXT("piso"), L); for (AActor* a : L) if (USceneComponent* c = a->GetRootComponent()) c->SetVisibility(on);
		for (int32 i = 0; i < 10; i++) for (const TCHAR* p : { TEXT("s"), TEXT("g") }) { UGameplayStatics::GetAllActorsWithTag(this, FName(*(FString(p) + FString::FromInt(i))), L); for (AActor* a : L) if (UStaticMeshComponent* c = Cast<UStaticMeshComponent>(a->GetRootComponent())) c->SetBoundsScale(on ? 6 : 1); }   /* tumbado se sale de la caja en la que el motor lo busca */
	}
	auto V = [this](const TCHAR* n, double a, double b, double c, double d) { UKismetMaterialLibrary::SetVectorParameterValue(this, Colec, n, FLinearColor(a, b, c, d)); };
	if (!on) { hayAn = false; Centro = FVector::ZeroVector; V(TEXT("PoseA"), 0, 0, 0, 0); V(TEXT("AntesA"), 0, 0, 0, 0); for (const TCHAR* n : { TEXT("FuerA"), TEXT("FuerB"), TEXT("FuerC"), TEXT("FuerD") }) V(n, 0, 0, 0, 0); return; }
	using Esqueleto::FV; using Esqueleto::Gira; const FV H{ -2.1, 3.1 }, K{ -3.4, -39.2 }, A{ -2, -79.2 }; const double* q = Pn.q; double lo = 1e9, su = 1e9;
	auto Bola = [&](FV p, double r) { lo = FMath::Min(lo, p.y - r); }; double pt[4] = {};
	for (int s = 0; s < 2; s++)
	{
		const double m = q[3 + 3 * s], c = q[4 + 3 * s], f = q[5 + 3 * s]; const FV k = H + Gira(K - H, m), a = k + Gira(A - K, c); Bola(k + Gira({ 3, 0 }, m), 5.5); Bola(a + Gira(FV{ -8.5, -85.8 } - A, f), 0); Bola(a + Gira(FV{ 13.5, -85.8 } - A, f), 0);
		pt[2 * s] = (a + Gira(FV{ -8.5, -85.8 } - A, f)).x; pt[2 * s + 1] = (a + Gira(FV{ 13.5, -85.8 } - A, f)).x;
		su = FMath::Min(su, Pn.Rodilla(s).y - .05); for (int j = 0; j < 2; j++) su = FMath::Min(su, (Pn.Tobillo(s) + Gira(Esqueleto::FPiernas::Apoyo(j), f)).y);
	}
	Bola(H + Gira(FV{ -2.5, 2 } - H, q[2]), 11.5); Bola(H + Gira(FV{ -1, 48 } - H, q[2]), 12.5); Bola(H + Gira(FV{ -1, 76 } - H, q[2]), 10.5); const double y = q[1]; su = FMath::Min(su, FMath::Min3(y - .1, y + Gira({ 0, .47 }, q[2]).y - .11, y + Gira({ .03, .73 }, q[2]).y - .1));
	// Al caminar, el cuerpo se queda en el sitio y corre el suelo, como en una cinta: así la luz y la cámara no se quedan atrás.
	// El suelo corre lo que corre el pie que carga en el dibujo, que tiene las piernas algo más cortas; si no, patinaría.
	double corre = 0;
	if (Marcha)
	{
		double w = 0, r = 0; for (int s = 0; s < 2; s++) for (int j = 0; j < 2; j++) { const double n = Pn.suelo[s][j].y; w += n; r -= n * (pt[2 * s + j] - PtA[2 * s + j]); }
		if (hayPt) corre = w > 20 && !Pn.caido ? r / w : (q[0] - qAntes) * 92; Avance = FMath::Fmod(Avance + corre, 25.); for (int k = 0; k < 4; k++) PtA[k] = pt[k]; qAntes = q[0]; hayPt = true;
	}
	const double dx = Marcha ? 0 : q[0] * 92, dz = -85.8 - lo + 100 * FMath::Max(0., su);
	if (!Lejos_ && (Marcha || Pn.caido || FMath::Abs(dx) > 12 || FMath::Abs(dz) > 12 || FMath::Abs(q[2]) > .2)) Lejos_ = true; if (Lejos_ && !Marcha && !Pn.caido && FMath::Abs(dx) < 6 && FMath::Abs(dz) < 6 && FMath::Abs(q[2]) < .1) Lejos_ = false;
	const FLinearColor Po3[3] = { FLinearColor(dx, dz, q[2], 1), FLinearColor(q[3], q[4], q[5], Avance), FLinearColor(q[6], q[7], q[8], 0) }; if (!hayAn) { for (int k = 0; k < 3; k++) PoAn[k] = Po3[k]; hayAn = true; }
	PoAn[1].A = Avance - corre;   // la cuadrícula se repite cada 25 cm: el salto de vuelta no es movimiento
	const TCHAR* NA[3] = { TEXT("PoseA"), TEXT("PoseB"), TEXT("PoseC") }, * NB[3] = { TEXT("AntesA"), TEXT("AntesB"), TEXT("AntesC") }; for (int k = 0; k < 3; k++) { UKismetMaterialLibrary::SetVectorParameterValue(this, Colec, NA[k], Po3[k]); UKismetMaterialLibrary::SetVectorParameterValue(this, Colec, NB[k], PoAn[k]); PoAn[k] = Po3[k]; }
	// La fuerza de cada músculo, de 0 a 1, para encenderlo: izquierda (A, B) y derecha (C, D)
	const TCHAR* Fz[4] = { TEXT("FuerA"), TEXT("FuerB"), TEXT("FuerC"), TEXT("FuerD") }; for (int k = 0; k < 4; k++) { auto G = [&](int m) { return FMath::Clamp(Pn.F[k / 2][k % 2 * 4 + m] / Esqueleto::Tab[k % 2 * 4 + m].F, 0., 1.); }; V(Fz[k], G(0), G(1), G(2), G(3)); }
	const FV g = Gira({ 0, 14 }, q[2]); Centro = FVector(0, dx + g.x, FMath::Max(-45., dz + g.y - 14));
}
FString ACirculacion::TextoLesion(int32 C)
{
	if (C < 0) { FString t(UTF8_TO_TCHAR(Le.Consejo().c_str())); for (int k = -1; ; k--) { int32 n = t.Len(); if (n > 48) { n = 48; while (n > 0 && t[n] != ' ') n--; } if (k == C) return t.Left(n); if (n >= t.Len()) return FString(); t = t.Mid(n + 1); } }   /* -1, -2, -3: el consejo por renglones */
	const int32 l = FMath::Clamp(C, 0, (int32)Lesion::NL - 1);
	return C < 0 ? FString(UTF8_TO_TCHAR(Le.Consejo().c_str())) : FString(UTF8_TO_TCHAR(Lesion::NomLesion[l])) + TEXT(": ") + FString(UTF8_TO_TCHAR(Lesion::QueEs[l]));
}
void ACirculacion::Pantorrilla(double d)
{
	Cuerpo(d);
	if (!Pi.disp.size() || Modo == 5) return; auto Riega = [this](int k) { return Sano[k] > 0 ? FMath::Clamp(Flujo[k] / Sano[k], 0., 5.) : 1.; };
	if (Modo != 3 && !Pi.on && Pi.pideQ < .05 && Pi.m[1].pcr > .99) { Pi.Reposa(d); Co.Paso(d, Pi, Riega(3), Riega(4), Ci.adr); return; }
	Pi.pie = Ci.gpie > .5; Pi.adr = Ci.adr; Pi.aire = Pi.pideQ > .3 && Sano[4] > 0 ? FMath::Clamp((Flujo[4] - .7 * Sano[4]) / 60 / Pi.pideQ, 0., 1.) : 1; Pi.Paso(d); Co.Paso(d, Pi, Riega(3), Riega(4), Ci.adr); Ci.musc = Pi.pideQ; Ci.Bombea(Pi.bombeo); Pi.bombeo = 0;
}
void ACirculacion::Tick(float Dt)
{
	Super::Tick(Dt); if (!Listo) return; const double q = FMath::Min((double)Dt, .1) * (Modo == 5 ? 1 : Rapidez);   /* el cuerpo entero va a velocidad real */ Adelanta(q); SubeNodos(); SubeOrganos(); if (Video) VideoPaso(Dt); if (Veces > 0) { Veces--; Sube(RTImpulso, TArray<FLinearColor>(Imp), El.nx * El.nz, El.ny); }
	if (Colec) { UKismetMaterialLibrary::SetScalarParameterValue(this, Colec, TEXT("DV"), DVh()); UKismetMaterialLibrary::SetScalarParameterValue(this, Colec, TEXT("DVi"), DVi()); UKismetMaterialLibrary::SetScalarParameterValue(this, Colec, TEXT("Gra"), Ci.isq > 0 ? Ci.grado : 0); UKismetMaterialLibrary::SetScalarParameterValue(this, Colec, TEXT("Tl"), Ci.t); UKismetMaterialLibrary::SetScalarParameterValue(this, Colec, TEXT("Peri"), Ci.T); UKismetMaterialLibrary::SetScalarParameterValue(this, Colec, TEXT("Onda"), Modo == 1 ? 1 : 0); UKismetMaterialLibrary::SetScalarParameterValue(this, Colec, TEXT("Exa"), Modo == 2 ? 4 : 1); const TCHAR* K[5] = { TEXT("Tob"), TEXT("Cor"), TEXT("AcG"), TEXT("AcS"), TEXT("AcT") }; const bool cu = Modo == 5 && hayC; auto Me = [this](int k) { return .5 * (Pn.m[0][k].act + Pn.m[1][k].act); }; const double V[5] = { cu ? 0 : Pi.an, cu ? 0 : FMath::Clamp(1 / FMath::Sqrt(FMath::Max(.3, (Pi.m[0].lf + Pi.m[1].lf) / 2)) - 1, 0., .5), cu ? Me(Esqueleto::GAS) : Pi.m[0].act, cu ? Me(Esqueleto::SOL) : Pi.m[1].act, cu ? Me(Esqueleto::TA) : Pi.m[2].act }; for (int k = 0; k < 5; k++) UKismetMaterialLibrary::SetScalarParameterValue(this, Colec, K[k], V[k]); SubePose(); }
	if (EDentro && EK >= 0) EstudioPaso(q, Dt);
	if (Modo == 1) Bomba();
	const bool ver = Modo == 2; if (Globulos->IsVisible() != ver) Globulos->SetVisibility(ver);
	if (ver) if (const APlayerController* C = GetWorld()->GetFirstPlayerController(); C && C->PlayerCameraManager) { int32 a = 1, b = 1; C->GetViewportSize(a, b); MueveGlobulos(q, C->PlayerCameraManager->GetCameraLocation(), 2 * FMath::Tan(FMath::DegreesToRadians(C->PlayerCameraManager->GetFOVAngle() * .5)) / FMath::Max(a, 1)); }
}
static void SubeB(UTextureRenderTarget2D* T, TArray<FColor>&& D, int32 w)
{
	FTextureRenderTargetResource* R = T ? T->GameThread_GetRenderTargetResource() : nullptr; if (!R) return;
	ENQUEUE_RENDER_COMMAND(SubeEstado)([R, D = MoveTemp(D), w](FRHICommandListImmediate& L) { FRHITexture* t = R->GetRenderTargetTexture(); if (!t || (int32)t->GetSizeX() != w) return; L.Transition(FRHITransitionInfo(t, ERHIAccess::Unknown, ERHIAccess::CopyDest)); L.UpdateTexture2D(t, 0, FUpdateTextureRegion2D(0, 0, 0, 0, w, 1), w * 4, reinterpret_cast<const uint8*>(D.GetData())); L.Transition(FRHITransitionInfo(t, ERHIAccess::CopyDest, ERHIAccess::SRVMask)); });
}
static void Sube(UTextureRenderTarget2D* T, TArray<FLinearColor>&& D, int32 w, int32 h)
{
	FTextureRenderTargetResource* R = T ? T->GameThread_GetRenderTargetResource() : nullptr; if (!R) return;
	ENQUEUE_RENDER_COMMAND(SubeBody)([R, D = MoveTemp(D), w, h](FRHICommandListImmediate& L) { FRHITexture* t = R->GetRenderTargetTexture(); if (!t || (int32)t->GetSizeX() != w || (int32)t->GetSizeY() != h) return; L.Transition(FRHITransitionInfo(t, ERHIAccess::Unknown, ERHIAccess::CopyDest)); L.UpdateTexture2D(t, 0, FUpdateTextureRegion2D(0, 0, 0, 0, w, h), w * sizeof(FLinearColor), reinterpret_cast<const uint8*>(D.GetData())); L.Transition(FRHITransitionInfo(t, ERHIAccess::CopyDest, ERHIAccess::SRVMask)); });
}
void ACirculacion::SubeNodos()
{
	// Contraste: avanza desde la entrada de las coronarias, a 12 cm/s, y no pasa del coágulo
	const bool todo = To.IsValidIndex(Tk) && To[Tk].n == TEXT("m6s"); static TArray<float> Tinte; static bool Era = false; if (Dado > 0 && (!Tinte.Num() || Era != todo)) { Era = todo; Tinte.Init(1e9, Red.n); for (int32 i = 1; i < Red.n; i++) { if (Red.reg[i] != 1 || (i == Clot && !todo)) continue; const int32 p = Red.p[i]; Tinte[i] = (Red.reg[p] == 1 ? Tinte[p] : 0) + Red.l[i] / .12; } }
	const int32 h = FMath::DivideAndRoundUp(Red.n, ANCHO); TArray<FLinearColor> D; D.SetNumZeroed(ANCHO * h); for (int32 i = 0; i < Red.n; i++) D[i] = FLinearColor(Dado > 0 ? (Tinte[i] <= Dado ? 95 : -9) : Ci.P[i], FMath::Max(-.12 * Red.r[i] * 100, Ep[i] * (Ci.P[i] - 88)), Ci.Q[i] / Ar[i], Red.r[i] * 100); Sube(RTNodos, MoveTemp(D), ANCHO, h);
}
// Instante de activación por celda, extendido a 3 celdas: R aurículas, G ventrículos
void ACirculacion::SubeImpulso()
{
	const int32 w = El.nx * El.nz; TArray<FLinearColor> D; D.Init(FLinearColor(-1, -1, 0, 0), w * El.ny); struct V { int a, b, c, d; }; TArray<V> O; for (int a = -3; a < 4; a++) for (int b = -3; b < 4; b++) for (int c = -3; c < 4; c++) O.Add({ a, b, c, a * a + b * b + c * c }); O.Sort([](const V& a, const V& b) { return a.d < b.d; });
	for (int x = 0; x < El.nx; x++) for (int y = 0; y < El.ny; y++) for (int z = 0; z < El.nz; z++) { FLinearColor& s = D[y * w + x * El.nz + z]; s.B = Isqm[El.At(x, y, z)]; for (const V& o : O) { const int X1 = x + o.a, Y1 = y + o.b, Z1 = z + o.c; if (X1 < 0 || Y1 < 0 || Z1 < 0 || X1 >= El.nx || Y1 >= El.ny || Z1 >= El.nz) continue; const int j = El.At(X1, Y1, Z1); if (El.T[j] > 1e8f) continue; if (El.g[j] == 1) { if (s.R < 0) s.R = El.T[j] + .001f; } else if (El.g[j] > 1 && s.G < 0) s.G = El.T[j] + .001f; if (s.R >= 0 && s.G >= 0) break; } }
	Imp = MoveTemp(D); Veces = 12;
}
// Curva de la bomba: el mismo corazón y la misma presión de llenado contra tuberías cada vez más cerradas. Se calcula en otro hilo.
void ACirculacion::Bomba()
{
	if (Futuro.IsValid() && Futuro.IsReady()) { Curva = Futuro.Get(); Futuro.Reset(); FString s; for (const FVector2D& p : Curva) s += FString::Printf(TEXT(" %.2f@%.0f"), p.X, p.Y); UE_LOG(LogBody, Display, TEXT("BODY curva de la bomba (l/min@mmHg):%s | trabaja en %.2f@%.0f"), *s, Ci.ult.gc, Ci.ult.pm); }
	if (Pide) { Pide = false; Hecho = Tiempo + 6; } // espera a que el latido se asiente tras un cambio
	if (Hecho >= 0 && Tiempo >= FMath::Min(Hecho, Curva.Num() ? Hecho : 0) && !Futuro.IsValid() && Ci.hay)
	{
		Hecho = -1; TSharedPtr<Sangre::FCirc> S = MakeShared<Sangre::FCirc>(Ci);
		Futuro = Async(EAsyncExecution::Thread, [S]() { TArray<FVector2D> R; double a = S->ult.lm; S->Rf.on = false; S->aut = false; S->refill = false; for (int j = 0; j < 4; j++) { Sangre::FCirc X(*S); X.plaFija = true; X.plaF = a; X.Paso(5); a += S->Emin * (S->ult.edv - X.ult.edv); } /* llenado que reproduce el latido actual */ for (double k : { .05, .3, .6, 1., 1.8, 4., 12. }) { Sangre::FCirc X(*S); X.plaFija = true; X.plaF = a; X.Resiste(k); X.Paso(6 + 2 * FMath::Min(k, 6.)); R.Add(FVector2D(X.ult.gc, X.ult.pm)); } return R; });
	}
}
int32 ACirculacion::Celda(double x, double y, double z) const { const int a = FMath::FloorToInt((x - CLo[0]) / CH), b = FMath::FloorToInt((y - CLo[1]) / CH), c = FMath::FloorToInt((z - CLo[2]) / CH); return a < 0 || b < 0 || c < 0 || a >= CN[0] || b >= CN[1] || c >= CN[2] ? -1 : CG[(a * CN[1] + b) * CN[2] + c]; }
FVector ACirculacion::Late(FVector v) const { const FVector c(El.cvi[0], El.cvi[1], El.cvi[2]); v -= c; const double L = FMath::Max(v.Size(), 1e-4), L3 = L * L * L; return c + v * (std::cbrt(FMath::Max(L3 - (Vol - Ci.V) * .2387e-6, L3 * .12)) / L); }
bool ACirculacion::Vel3D(const FVector& p, FVector& v) const
{
	v = FVector::ZeroVector; const double g = Ci.isq > 0 ? Ci.grado : 0; bool hay = false;
	for (int e = 0; e < 2; e++) { const double we = e ? g : 1 - g; const FCampo& C = Campo[e]; if (we <= .001 || !C.v.Num()) continue; const double fa = Ci.t / Ci.T * C.h[0] - .5; const int32 f0 = FMath::FloorToInt(fa); double x[3] = { (p.X - C.lo[0]) / .3 - .5, (p.Y - C.lo[1]) / .3 - .5, (p.Z - C.lo[2]) / .3 - .5 }; int32 i[3]; bool ok = true; for (int k = 0; k < 3; k++) { i[k] = FMath::FloorToInt(x[k]); x[k] -= i[k]; ok &= i[k] >= 0 && i[k] < C.h[k + 1] - 1; } if (!ok) continue;
		FVector s(0); double sw = 0; for (int j = 0; j < 2; j++) { const double wt = j ? fa - f0 : 1 - (fa - f0); const int32 f = (f0 + j + C.h[0]) % C.h[0]; for (int k = 0; k < 8; k++) { const int a = k & 1, b = k >> 1 & 1, c = k >> 2; const int16* z = &C.v[(((f * C.h[1] + i[0] + a) * C.h[2] + i[1] + b) * C.h[3] + i[2] + c) * 3]; if (*z == 32767) continue; const double w = wt * (a ? x[0] : 1 - x[0]) * (b ? x[1] : 1 - x[1]) * (c ? x[2] : 1 - x[2]); s += FVector(z[0], z[1], z[2]) * (w * .01); sw += w; } }
		if (sw > .15) { v += s / sw * we; hay = true; } }
	return hay;
}
void ACirculacion::MueveGlobulos(double q, const FVector& Ojo, double Mpp)
{
	for (int32 k = 0; k < NG; k++)
	{
		int32 i = Gi[k]; double left = q, r; int n = 0;
		while (left > 0 && n++ < 40) { r = Red.r[i]; const double g = r > .002 ? 9 : 2, v = Ci.Q[i] / Ar[i] / 100 * (g + 2) / g * (1 - FMath::Pow((double)Gh[k], g)), L = FMath::Max(Red.l[i], 1e-4); if (FMath::Abs(v) < 1e-6) break; const double need = v > 0 ? (1 - Gf[k]) * L / v : Gf[k] * L / -v; if (need > left) { Gf[k] += v * left / L; break; } left -= need;
			if (v > 0) { const TArray<int32>& c = Hijos[i]; if (!c.Num()) { i = Hijos[0][0]; Gf[k] = 0; continue; } double s = 0; for (int32 j : c) s += FMath::Max(0., Ci.Q[j]); double y = Az.FRand() * s; int32 w = c[0]; for (int32 j : c) { y -= FMath::Max(0., Ci.Q[j]); if (y <= 0) { w = j; break; } } i = w; Gf[k] = 0; }
			else { if (!Red.p[i]) { Gf[k] = 0; break; } i = Red.p[i]; Gf[k] = 1; } }
		Gi[k] = i; r = Red.r[i] * 100; const FVector3f a = X[Red.p[i]]; FVector3f s = Go[k] - Tg[i] * (Go[k] | Tg[i]); s = s.GetSafeNormal(); const FVector p(a + (X[i] - a) * Gf[k] + s * (Gh[k] * r * .92f)); const double d = FVector::Dist(p, Ojo);
		Tr[k] = FTransform(Gq[k], p, FVector(FMath::Min(r * .55, FMath::Max(r * .16, Mpp * d * 1.5))));
	}
	const double K = CMx / 32767 * 1e-6 * q; Entra = FMath::Min(Entra + Ci.Qm * q / Vol * NC, 40.);
	if (Campo[0].v.Num())   // glóbulos del ventrículo: los arrastra el flujo 3D calculado aparte (Lattice-Boltzmann), en posiciones reales
	{
		const double es = .857 / Ci.T; const FVector fin = Late(FVector(CCa[0], CCa[1], CCa[2])) * 100, cen(El.cvi[0] * 100, El.cvi[1] * 100, El.cvi[2] * 100);
		for (int32 k = 0; k < NC; k++)
		{
			FTransform& T = Tr[NG + k]; FVector& c = Cx[k];
			if (!Real) { const FVector v = Late(c) * 100; c = v; }
			if (!Cv[k]) { if (Entra < 1) { T.SetScale3D(FVector::ZeroVector); continue; } Entra--; const int32 i = IM[Az.RandHelper(IM.Num())]; c = Late(FVector(CLo[0] + (CI[i * 3] + Az.FRand()) * CH, CLo[1] + (CI[i * 3 + 1] + Az.FRand()) * CH, CLo[2] + (CI[i * 3 + 2] + Az.FRand()) * CH)) * 100; Cv[k] = true; }
			FVector v; const int pasos = 1 + int(q / .004); for (int j = 0; j < pasos; j++) { if (Vel3D(c, v)) c += v * (q / pasos * es); else if (Ci.Qa > 0 && FVector::Dist(c, fin) < 1.4) { Cv[k] = false; break; } else c += (cen - c) * .02; }
			T = FTransform(Gq[NG + k], FVector(c.X, c.Z, c.Y), FVector(Cv[k] ? .055 : 0));
		}
		Real = true; Globulos->BatchUpdateInstancesTransforms(0, Tr, true, true, true); return;
	}
	for (int32 k = 0; k < NC; k++)
	{
		FTransform& T = Tr[NG + k]; if (!Cv[k]) { if (Entra >= 1) { Entra--; const int32 i = IM[Az.RandHelper(IM.Num())]; Cx[k] = FVector(CLo[0] + (CI[i * 3] + Az.FRand()) * CH, CLo[1] + (CI[i * 3 + 1] + Az.FRand()) * CH, CLo[2] + (CI[i * 3 + 2] + Az.FRand()) * CH); Cv[k] = true; } else { T.SetScale3D(FVector::ZeroVector); continue; } }
		FVector& c = Cx[k]; const int32 i = Celda(c.X, c.Y, c.Z); if (i >= 0) { const FVector m = c + K * (Ci.Qa * FVector(CA[i * 3], CA[i * 3 + 1], CA[i * 3 + 2]) + Ci.Qm * FVector(CM[i * 3], CM[i * 3 + 1], CM[i * 3 + 2])); if (Celda(m.X, m.Y, m.Z) >= 0) c = m; else if (Ci.Qa > 0 && FVector::Dist(m, FVector(CCa[0], CCa[1], CCa[2])) < .013) Cv[k] = false; }
		const FVector v = Late(c); T = FTransform(Gq[NG + k], AUnreal(v.X, v.Y, v.Z), FVector(.055));
	}
	Globulos->BatchUpdateInstancesTransforms(0, Tr, true, true, true);
}
void ACirculacion::PonPulso(double l) { Ci.fc = FMath::Clamp(l, 45., 150.); Pide = true; }
double ACirculacion::Pulso() { return Ci.fc; }
bool ACirculacion::EsArteria(int32 P) { return Listo && P >= 0 && P + 1 < Of.Num() && Of[P + 1] > Of[P]; }
int32 ACirculacion::MedioDe(int32 P) const { return Li[(Of[P] + Of[P + 1]) / 2]; }
void ACirculacion::Tapa(int32 P) { if (EsArteria(P)) Ci.Tapa(FMath::Max(1, Li[FMath::Min(Of[P] + 1, Of[P + 1] - 1)])); Pide = true; }
bool ACirculacion::HayTapada() { return Ci.tapado >= 0; }
void ACirculacion::Destapa() { if (Listo) { Ci.isq = 0; Ci.Tapa(-1); } Pide = true; }
bool ACirculacion::PonElectrodo(FVector P) { if (!Listo) return false; const double e[3] = { P.X / 100, P.Z / 100, P.Y / 100 }; const int32 i = El.Cerca(e[0], e[1], e[2], [](int c) { return c > 1; }); const double a = El.lo[0] + (i / (El.ny * El.nz) + .5) * El.h - e[0], b = El.lo[1] + (i / El.nz % El.ny + .5) * El.h - e[1], c = El.lo[2] + (i % El.nz + .5) * El.h - e[2]; if (a * a + b * b + c * c > .008 * .008) return false; Ci.q = El.Activa(e); Electrodo = true; Pide = true; SubeImpulso(); return true; }
void ACirculacion::NodoSinusal() { if (Listo) { Ci.q = El.Activa(nullptr); Electrodo = false; Pide = true; SubeImpulso(); } }
// Volumen que cada zona del músculo "cree" encerrar: la sana sigue su contracción; la que no recibe sangre solo se estira con la presión
double ACirculacion::DVh() const { return Vol - (Ci.isq * Ci.grado > 0 ? Ci.V0 + Ci.Plv / Ci.E : Ci.V); }
double ACirculacion::DVi() const { return Vol - Ci.Vk(Ci.Plv); }
void ACirculacion::Infarto(double a) { if (!Listo) return; if (a > 0 && Ci.tapado != Clot) { Ci.isq = SInf; Ci.Tapa(Clot); } if (a <= 0 && Ci.isq > 0) { Ci.isq = 0; Ci.Tapa(-1); } Ci.grado = FMath::Clamp(a, 0., 1.); Pide = true; }
// Fallas: cada una cambia una condición de frontera de la bomba; el resto del cuerpo responde solo
void ACirculacion::Falla(int32 c) { if (!Listo) return; const bool on = EnFalla(c); if (c == 0) Infarto(on ? 0 : 1); if (c == 1) Ci.estA = on ? 1 : 50; if (c == 2) Ci.fugaM = on ? 0 : .012; if (c == 3) Retiene(200); Pide = true; }
bool ACirculacion::EnFalla(int32 c) { return c == 0 ? Ci.isq > 0 : c == 1 ? Ci.estA > 1.01 : c == 2 ? Ci.fugaM > 0 : Agua > 1; }
void ACirculacion::DePie(bool S) { if (!Listo) return; Ci.gmeta = S ? 1. : 0.; Pide = true; }
bool ACirculacion::EnPie() { return Ci.gmeta > .5; }
void ACirculacion::Puntillas(bool S) { if (Listo) Pi.on = S; }
bool ACirculacion::EnPuntillas() { return Pi.on; }
void ACirculacion::PonRitmo(double V) { Pi.ritmo = FMath::Clamp(V, 10., 60.) / 60; }
double ACirculacion::Ritmo() { return Pi.ritmo * 60; }
void ACirculacion::Reflejo(bool S) { if (!Listo || Ci.Rf.on == S) return; Ci.Rf.on = S; Ci.aut = S; Ci.refill = S; if (!S) { Ci.Rf.Apaga(); Ci.Emax = Ci.EmaxB; Ci.Pv -= (Ci.VuA + Ci.Relleno) / Ci.Cven; Ci.VuA = 0; Ci.Relleno = 0; Ci.kAp = 0; Ci.adr = 0; for (double& a : Ci.Aut) a = 1; Ci.Lechos(0); } Pide = true; }
bool ACirculacion::EnReflejo() { return Ci.Rf.on; }
void ACirculacion::Sana() { if (!Listo) return; Destapa(); Ci.estA = 1; Ci.fugaM = 0; Retiene(-Agua); Ci.gmeta = 0; Ci.musc = 0; const double r = Pi.ritmo; Pi = Musculo::FPierna(); Pi.Inicia(); Co.Inicia(Pi); Pi.ritmo = r; }
void ACirculacion::Retiene(double Ml) { Agua += Ml; Ci.Pv += Ml / Ci.Cven; Pide = true; }
// Color de cada órgano según lo que le pasa: pulmones por la presión en sus capilares, el resto por el flujo que pierde
void ACirculacion::SubeOrganos()
{
	const double pul = FMath::Clamp((Ci.venas.pc - CapSano) / 8, 0., 1.); auto baja = [&](int k) { return Sano[k] > 0 ? FMath::Clamp((1 - Flujo[k] / Sano[k]) / .3, 0., 1.) : 0.; }; const double rin = baja(2), cer = baja(0), dig = baja(3); TArray<FLinearColor> D; D.SetNumZeroed(Org.Num());
	for (int32 i = 0; i < Org.Num(); i++) switch (Org[i]) { case 4: D[i] = FLinearColor(.25f, .55f, 1.f, pul); break; case 5: D[i] = FLinearColor(.30f, .06f, .42f, rin); break; case 6: D[i] = FLinearColor(.30f, .10f, .45f, cer); break; case 7: D[i] = FLinearColor(.30f, .08f, .40f, dig); break; default: break; }
	const int32 n = Org.Num(); Sube(RTOrgano, MoveTemp(D), n, 1);
}
static FString Num(double v, int d = 0) { return FString::Printf(TEXT("%.*f"), d, v).Replace(TEXT("."), TEXT(",")); }
FString ACirculacion::Dato(int32 c)
{
	if (!Listo) return TEXT("No encontré los datos de la sangre."); const auto& m = Ci.ult;
	switch (c) {
	case 0: return Num(m.sis) + TEXT("/") + Num(m.dia) + TEXT(" mmHg");
	case 1: return Num(m.gc, 1) + TEXT(" litros por minuto");
	case 2: return TEXT("Expulsa ") + Num(m.sv) + TEXT(" ml por latido,");
	case 3: return TEXT("el ") + Num(m.fe) + TEXT(" % de lo que tenía.");
	case 4: return TEXT("El impulso cruza en ") + Num((El.v1 - El.v0) * 1000) + TEXT(" ms.");
	case 5: return Electrodo ? TEXT("Manda el electrodo.") : TEXT("Manda el nodo sinusal.");
	case 6: return Num(Ci.fc) + TEXT(" latidos por minuto");
	case 48: return Num(60 / Ci.T) + TEXT(" latidos por minuto");
	case 49: return FString::Printf(TEXT("Del tejido vuelven %.0f ml"), Ci.Relleno);
	case 50: return Ci.gpie > .01 ? FString::Printf(TEXT("De pie: %.0f ml bajan a las piernas"), Ci.Charca) : FString(TEXT("Tumbado"));
	case 51: return FString::Printf(TEXT("Calcio: sube a %.2f y baja a %.2f"), Ci.Mi.uCa, Ci.Mi.caR);
	case 52: return FString::Printf(TEXT("Puentes tirando: %.0f %% de los que hay"), 100 * Ci.Mi.uPu);
	case 53: return FString::Printf(TEXT("Quema %.1f W y entrega %.2f W: rinde %.0f %%"), Ci.Mi.Quema(Ci.T), Ci.ult.pot, Ci.Mi.Quema(Ci.T) > 0 ? 100 * Ci.ult.pot / Ci.Mi.Quema(Ci.T) : 0);
	case 54: return FString::Printf(TEXT("Oxigeno: pide %.0f ml/min, le llegan %.0f"), Ci.Mi.Oxigeno(Ci.T), Ci.Mi.qO2 * 60);
	case 55: return FString::Printf(TEXT("ATP: %.3f mmol por latido"), Ci.Mi.latU * Ci.Mi.mus);
	case 46: return Ci.Rf.on ? FString::Printf(TEXT("Arterias %+.0f %%, fuerza %+.0f %%, venas %+.0f ml"), Ci.Rf.dR * 100, Ci.Rf.dE * 100, Ci.Rf.dV) : FString(TEXT("Reflejos apagados"));
	case 47: return FString::Printf(TEXT("%.0f → %.0f latidos por minuto"), Ci.fc, 60 / Ci.T);
	case 7: return Rapidez > .99 ? FString(TEXT("Velocidad real")) : Num(1 / Rapidez) + TEXT(" veces más lento"); }
	if (c >= 60 && c < 72) { const auto& a = Pi.m[0]; const auto& b = Pi.m[1]; const auto& t = Pi.m[2]; int k = 0; for (const auto& x : Pi.m) for (const auto& u : x.u) k += u.a > .05; switch (c) {
	case 60: return TEXT("Talón a ") + Num(FMath::Abs(Pi.an) * 57.3 < .5 ? 0. : Pi.an * 57.3) + TEXT(" grados");
	case 61: return TEXT("El cerebro ordena: ") + Num(FMath::Clamp(FMath::Abs(Pi.orden), 0., 1.) * 100) + TEXT(" %");
	case 62: return TEXT("Neuronas trabajando: ") + Num(k) + TEXT(" de 150");
	case 63: return TEXT("Gemelo ") + Num(a.F) + TEXT(" N, sóleo ") + Num(b.F) + TEXT(" N");
	case 64: return TEXT("Tibial, el que frena: ") + Num(t.F) + TEXT(" N");
	case 65: return TEXT("Las fibras miden el ") + Num((a.lf + b.lf) * 50) + TEXT(" %");
	case 66: return TEXT("ATP ") + Num((a.atp + b.atp) * 50) + TEXT(" %, fosfato ") + Num((a.pcr + b.pcr) * 50) + TEXT(" %");
	case 67: return TEXT("Glucosa de su depósito: ") + Num(360 * (a.gluTot + b.gluTot + t.gluTot)) + TEXT(" mg");
	case 68: return TEXT("Lactato: ") + Num((a.lac + b.lac) / 2, 1) + TEXT(" mmol por kilo");
	case 69: return TEXT("Adrenalina: ") + Num(Ci.adr * 100) + TEXT(" % del tope");
	case 70: return TEXT("Sangre a las piernas: ") + Num(Flujo[4]) + TEXT(" ml/min");
	default: return Num(Pi.ritmo * 60) + TEXT(" subidas por minuto"); } }
	if (c >= 89 && c <= 93)
	{
		if (!hayC) IniciaCuerpo(); const bool ca = Pn.caido;
		if (c == 89) return Marcha == 0 ? TEXT("Elige un paso para verlo caminar.") : ca ? FString::Printf(TEXT("Se cayó a los %.0f segundos. Toca el botón otra vez."), CaeT) : FString::Printf(TEXT("Lleva %.0f segundos caminando"), Red_.t);
		if (c == 90) return Marcha == 0 ? FString() : Marcha == 1 ? TEXT("Llega toda la señal a las dos piernas.") : Marcha == 2 ? TEXT("Izquierda: 80 % de señal, sin control fino.") : TEXT("Mismo daño, pero la red volvió a aprender.");
		if (Marcha == 0 || ca || c == 93) return FString();
		const int s = c - 91, f = Camina::FPaseo::Fase(Pn, s); const TCHAR* Q[5] = { TEXT("pisa y frena la caída"), TEXT("aguanta el cuerpo sola"), TEXT("empuja hacia delante"), TEXT("se despega y dobla la rodilla"), TEXT("va delante, a buscar el suelo") };
		return FString(s ? TEXT("Derecha: ") : TEXT("Izquierda: ")) + Q[f];
	}
	if (c >= 72 && c <= 88) { using namespace Esqueleto; if (!hayC) IniciaCuerpo(); const double g = 57.3; switch (c) {
	case 72: return TEXT("Cadera ") + Num(Pn.Ang(0, CADERA) * g) + TEXT("\u00b0, rodilla ") + Num(Pn.Ang(0, RODILLA) * g) + TEXT("\u00b0, tobillo ") + Num(Pn.Ang(0, TOBILLO) * g) + TEXT("\u00b0");
	case 73: return TEXT("Glúteo ") + Num(Pn.F[0][GLU]) + TEXT(" N, isquios ") + Num(Pn.F[0][HAM]) + TEXT(" N");
	case 74: return TEXT("Vastos ") + Num(Pn.F[0][VAS]) + TEXT(" N, recto ") + Num(Pn.F[0][RF]) + TEXT(" N");
	case 75: return TEXT("Gemelo ") + Num(Pn.F[0][GAS]) + TEXT(" N, sóleo ") + Num(Pn.F[0][SOL]) + TEXT(" N");
	case 76: return TEXT("Carga en la rodilla: ") + Num(Pn.hueso[0][RODILLA]) + TEXT(" N");
	case 77: return TEXT("Carga en la cadera: ") + Num(Pn.hueso[0][CADERA]) + TEXT(" N");
	case 78: return TEXT("Ligamentos: ") + Num(Pn.lig[0][RODILLA], 1) + TEXT(" Nm en la rodilla");
	case 79: return TEXT("Apoya con ") + Num(Pn.suelo[0][0].y + Pn.suelo[0][1].y) + TEXT(" N el pie izquierdo");
	case 80: return TEXT("Hombro ") + Num(Br.q[0] * g) + TEXT("\u00b0, codo ") + Num(Br.q[1] * g) + TEXT("\u00b0, con ") + Num(Br.carga, 1) + TEXT(" kg");
	case 81: return TEXT("Bíceps ") + Num(Br.F[BIC]) + TEXT(" N, braquial ") + Num(Br.F[BRA]) + TEXT(" N");
	case 82: return TEXT("Tríceps ") + Num(Br.F[TRI]) + TEXT(" N, deltoides ") + Num(Br.F[DEA]) + TEXT(" N");
	case 83: return TEXT("Contacto: codo ") + Num(Br.codo.Mod()) + TEXT(" N, hombro ") + Num(Br.hombro.Mod()) + TEXT(" N");
	case 88: return Marcha && !Pn.caido ? TEXT("Camina: la red manda los músculos") : Pn.caido ? TEXT("Se cayó: la pierna no lo sostuvo") : TEXT("De pie por sus propias fuerzas");
	case 84: return FString(UTF8_TO_TCHAR(Lesion::NomLesion[Le.les]));
	case 85: return Le.les == Lesion::NINGUNA ? TEXT("Sin tratamiento") : FString(UTF8_TO_TCHAR(Lesion::NomTrat[Le.tra])) + TEXT(", día ") + Num(Le.dia);
	case 86: return TEXT("Tejido: resiste ") + Num(Le.I * 100) + TEXT(" %, rigidez ") + Num(Le.K * 100) + TEXT(" %, grosor ") + Num(Le.M * 100) + TEXT(" %");
	default: return TEXT("Dolor: ") + Num(Le.D * 100) + TEXT(" de 100"); } }
	switch (c) {
	case 30: return TEXT("Potencia útil: ") + Num(m.pot, 2) + TEXT(" vatios");
	case 31: return TEXT("Carga H: levanta la sangre ") + Num(m.H, 2) + TEXT(" m");
	case 32: return TEXT("Eficiencia: ") + Num(m.ef) + TEXT(" % del trabajo del músculo");
	case 33: return TEXT("Trabaja a ") + Num(m.gc, 1) + TEXT(" l/min y ") + Num(m.pm) + TEXT(" mmHg");
	case 34: return Curva.Num() && Hecho < 0 && !Futuro.IsValid() ? FString() : FString(TEXT("Calculando la curva...")); }
	if (c == 40) return TEXT("Pulmón: ") + Num(CapSano, 1) + TEXT(" → ") + Num(Ci.venas.pc, 1) + TEXT(" mmHg");
	if (c > 40 && c < 45) { const int k[4] = { 0, 1, 2, 3 }; const TCHAR* N[4] = { TEXT("Cerebro: "), TEXT("Músculo del corazón: "), TEXT("Riñones: "), TEXT("Intestino e hígado: ") }; const int i = k[c - 41]; return N[i] + Num(Sano[i]) + TEXT(" → ") + Num(Flujo[i]) + TEXT(" ml/min"); }
	if (c == 45) return Agua > 1 ? TEXT("Agua retenida: ") + Num(Agua) + TEXT(" ml") : FString();
	if (c >= 10 && c < 14) { float a = 0, b = 1e9; for (const FMuestra& z : Tz) if (Tiempo - z.t < Ci.T) { a = FMath::Max(a, z.p[c - 10]); b = FMath::Min(b, z.p[c - 10]); } return Num(a) + TEXT("/") + Num(b); }
	if (c >= 20 && c < 28) { double s = 0; for (double r : Reg) s += r; int o[8] = { 0, 1, 2, 3, 4, 5, 6, 7 }; const TCHAR* N[8] = { TEXT("Cerebro"), TEXT("Corazón"), TEXT("Riñones"), TEXT("Digestivo"), TEXT("Piernas"), TEXT("Brazos"), TEXT("Cara"), TEXT("Tronco") }; Algo::Sort(o, [&](int a, int b) { return Reg[a] > Reg[b]; }); const int i = o[c - 20]; return FString(N[i]) + TEXT("  ") + Num(s > 0 ? 100 * Reg[i] / s : 0) + TEXT(" %"); }
	return FString();
}
FString ACirculacion::Medida(int32 P) { if (!EsArteria(P)) return TEXT("Elige una arteria para medirla o taparla."); const int32 i = MedioDe(P); return Num(Ci.P[i]) + TEXT(" mmHg, sangre a ") + Num(Ci.Q[i] / Ar[i], 1) + TEXT(" cm/s"); }
void ACirculacion::Curvas(AHUD* H, UFont* F, double e, double x, double y, double w, double h, int32 Tipo)
{
	if (!H) return; if (Tipo > 2) { CurvasMusculo(H, F, e, x, y, w, h, Tipo); return; }
	if (Tipo == 2)
	{
		const double iz = 34 * e, ba = 20 * e; double qm = 8, pm = 120; for (const FVector2D& p : Curva) { qm = FMath::Max(qm, p.X * 1.05); pm = FMath::Max(pm, p.Y * 1.08); } const FLinearColor g(.5f, .38f, .41f), ro = FLinearColor::FromSRGBColor(FColor(232, 72, 84)), az = FLinearColor::FromSRGBColor(FColor(80, 140, 240));
		auto PX = [&](double q) { return x + iz + q / qm * (w - iz); }; auto PY = [&](double p) { return y + (h - ba) * (1 - p / pm); };
		for (double p = 0; p <= pm; p += 50) { H->DrawLine(PX(0), PY(p), x + w, PY(p), g * FLinearColor(1, 1, 1, .35f), 1); H->DrawText(Num(p), g, x, PY(p) - 8 * e, F, .78 * e); } const double pq = qm > 16 ? 5 : 2; for (double q = pq; q < qm; q += pq) H->DrawText(Num(q), g, PX(q) - 5 * e, y + h - ba + 3 * e, F, .78 * e);
		for (int i = 1; i < Curva.Num(); i++) H->DrawLine(PX(Curva[i - 1].X), PY(Curva[i - 1].Y), PX(Curva[i].X), PY(Curva[i].Y), ro, 2 * e);
		const auto& m = Ci.ult; if (m.gc > 0) { const double k = (m.pm - Ci.Pv) / m.gc, q1 = FMath::Min(qm, (pm - Ci.Pv) / k); H->DrawLine(PX(0), PY(Ci.Pv), PX(q1), PY(Ci.Pv + k * q1), az, 2 * e); H->DrawRect(FLinearColor::White, PX(m.gc) - 5 * e, PY(m.pm) - 5 * e, 10 * e, 10 * e); }
		return;
	}
	const double p0 = Tipo ? 40 : 0, p1 = Tipo ? 160 : 150, iz = 34 * e; auto Y = [&](double p) { return y + h - (p - p0) / (p1 - p0) * h; }; const FLinearColor gris(.5f, .38f, .41f);
	for (double p = p0; p <= p1; p += 50) { const double v = Tipo && p < 50 ? 50 : p; if (v > p1) break; H->DrawLine(x + iz, Y(v), x + w, Y(v), gris * FLinearColor(1, 1, 1, .35f), 1); H->DrawText(Num(v), gris, x, Y(v) - 8 * e, F, .78 * e); if (Tipo && p < 50) p = 50; }
	const FLinearColor c[5] = { FLinearColor::FromSRGBColor(FColor(232, 72, 84)), FLinearColor::FromSRGBColor(FColor(240, 160, 40)), FLinearColor::FromSRGBColor(FColor(80, 160, 240)), FLinearColor::FromSRGBColor(FColor(70, 200, 130)), FLinearColor::FromSRGBColor(FColor(80, 140, 240)) };
	auto Linea = [&](TFunctionRef<float(const FMuestra&)> v, FLinearColor k) { double u = 0, s = 0; bool ya = false; const double paso = FMath::Max(1., w / 150); for (const FMuestra& z : Tz) { const double X1 = x + w - (Tiempo - z.t) / 2.5 * (w - iz); if (X1 < x + iz || (ya && X1 - u < paso)) continue; const double Y1 = Y(FMath::Clamp((double)v(z), p0, p1)); if (ya) H->DrawLine(u, s, X1, Y1, k, 2 * FMath::Max(1., e)); u = X1; s = Y1; ya = true; } };
	if (Tipo) for (int k = 0; k < 4; k++) Linea([k](const FMuestra& z) { return z.p[k]; }, c[k]); else { Linea([](const FMuestra& z) { return z.p[0]; }, c[4]); Linea([](const FMuestra& z) { return z.plv; }, c[0]); }
}
// 3: disparos de las neuronas en los últimos 2 s, una fila por neurona. 4: las fibras como resortes, del hueso al tendón.
void ACirculacion::CurvasMusculo(AHUD* H, UFont* F, double e, double x, double y, double w, double h, int32 Tipo)
{
	const FLinearColor col[3] = { FLinearColor::FromSRGBColor(FColor(232, 72, 84)), FLinearColor::FromSRGBColor(FColor(240, 160, 40)), FLinearColor::FromSRGBColor(FColor(80, 160, 240)) }, gris(.5f, .38f, .41f);
	if (Tipo == 5)   // fuerza de los 8 músculos de cada pierna, en % de su tope: izquierda a la izquierda, derecha a la derecha
	{
		if (!hayC) return; const TCHAR* N[8] = { TEXT("Glúteo"), TEXT("Psoas"), TEXT("Recto"), TEXT("Isquios"), TEXT("Vastos"), TEXT("Gemelo"), TEXT("Sóleo"), TEXT("Tibial") }; const double c0 = 62 * e, bw = (w - c0 - 10 * e) / 2, fh = h / 9;
		for (int s = 0; s < 2; s++) H->DrawText(s ? TEXT("Derecha") : TEXT("Izquierda"), gris * 1.4f, x + c0 + s * (bw + 10 * e), y, F, .8 * e);
		for (int k = 0; k < 8; k++) { const double yy = y + (k + 1) * fh; H->DrawText(N[k], FLinearColor(.75f, .66f, .68f), x, yy + 1 * e, F, .85 * e); for (int s = 0; s < 2; s++) { const double v = FMath::Clamp(Pn.F[s][k] / Esqueleto::Tab[k].F, 0., 1.), xx = x + c0 + s * (bw + 10 * e); H->DrawRect(FLinearColor(.05f, .035f, .04f), xx, yy + 4 * e, bw, fh - 9 * e); H->DrawRect(FMath::Lerp(FLinearColor(.30f, .05f, .03f), FLinearColor(1.f, .30f, .04f), (float)v), xx, yy + 4 * e, bw * v, fh - 9 * e); } }
		return;
	}
	const int NB = Musculo::FPierna::NB; auto De = [](int k) { return k < 60 ? 0 : k < 120 ? 1 : 2; }; if (Pi.disp.size() == 0) return;
	if (Tipo == 3) { const double cw = w / NB, ch = h / 75; for (int k = 0; k < 75; k++) for (int b = 0; b < NB; b++) if (Pi.disp[((Pi.id + 1 + b) % NB) * 150 + k * 2]) H->DrawRect(col[De(k * 2)], x + b * cw, y + h - (k + 1) * ch, FMath::Max(1., cw * .8), FMath::Max(1., ch * .8)); return; }
	const int nf = 24; for (int k = 0; k < nf; k++)
	{
		const int m = k < 10 ? 0 : k < 20 ? 1 : 2, i = m == 0 ? k * 6 + 3 : m == 1 ? (k - 10) * 6 + 3 : (k - 20) * 7 + 4; const auto& u = Pi.m[m].u[i]; const double yy = y + (k + .5) * h / nf, l = w * .62 * u.lc / Pi.m[m].L0, am = h / nf * .42 / FMath::Sqrt(FMath::Max(.3, u.lc / Pi.m[m].L0)) * .8; const FLinearColor c = FMath::Lerp(gris, col[m] * 1.3f, (float)FMath::Clamp(u.a, 0., 1.)); const int z = 18; double px = x, py = yy;
		for (int j = 1; j <= z; j++) { const double nx = x + l * j / z, ny = j == z ? yy : yy + (j & 1 ? am : -am); H->DrawLine(px, py, nx, ny, c, 1.6 * e); px = nx; py = ny; }
		H->DrawLine(px, py, x + w, yy, FLinearColor(.55f, .52f, .48f, .6f), e);
	}
}

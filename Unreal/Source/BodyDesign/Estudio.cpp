// Modo Estudiar: sigue la sangre paso a paso sobre las mismas piezas y baja hasta el filamento. Todo lo que se mueve sale del mismo latido calculado.
#include "Circulacion.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/Font.h"
#include "Engine/StaticMesh.h"
#include "GameFramework/HUD.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Kismet/KismetMaterialLibrary.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonSerializer.h"
#include "Dom/JsonObject.h"
static FLinearColor Hx(uint32 c, float a = 1) { FLinearColor k = FLinearColor::FromSRGBColor(FColor(c >> 16, c >> 8 & 255, c & 255)); k.A = a; return k; }
static const FLinearColor FON = Hx(0x1c1216, .94f), TIN = Hx(0xf7ecec), SUA = Hx(0xbda9ad), LIN = Hx(0x3b2a30), ROJ = Hx(0xff8088), HIT = Hx(0x3a1c23), AMA = Hx(0xf0b050), VER = Hx(0x70d0a0), AZU = Hx(0x7fa8f0);
static const FLinearColor RIO[3] = { Hx(0xe0454f), Hx(0x5a6fd0), Hx(0xd9a35c) };
static FString Nm(double v, int d = 0) { return FString::Printf(TEXT("%.*f"), d, FMath::Abs(v) < .5 * FMath::Pow(10., -d) ? 0. : v).Replace(TEXT("."), TEXT(",")); }
static const TCHAR* CAPA[10] = { TEXT("Músculo"), TEXT("Hueso"), TEXT("Arteria"), TEXT("Vena"), TEXT("Nervio o cerebro"), TEXT("Órgano"), TEXT("Cartílago o ligamento"), TEXT("Fascia"), TEXT("Reconstruido, posición estimada"), TEXT("Piel") };
static const TCHAR* PES[4] = { TEXT("Dónde está"), TEXT("Cómo funciona"), TEXT("Si cambia algo"), TEXT("Cómo se sabe") };
static const TCHAR* FALN[8] = { TEXT("Tapar la coronaria"), TEXT("Estrechar la aórtica"), TEXT("Fuga en la mitral"), TEXT("Añadir 200 ml de agua"), TEXT(""), TEXT("Ponerse de pie"), TEXT("Orden desde la punta"), TEXT("Menos tiempo de calcio") };
static const double SL0 = 2.15, UM = 5;   // sarcómero en reposo (µm) y cm por µm en el paso de los filamentos
static FString Llano(const FString& S) { FString r = S.ToLower(); const TCHAR* a = TEXT("áéíóúüñ"); const TCHAR* b = TEXT("aeiouun"); for (int i = 0; i < 7; i++) r.ReplaceCharInline(a[i], b[i], ESearchCase::CaseSensitive); return r; }
bool ACirculacion::EstudioPide() { return FParse::Param(FCommandLine::Get(), TEXT("Estudio")) || FCString::Strifind(FCommandLine::Get(), TEXT("EstudioFotos=")); }
void ACirculacion::EstudioLee()
{
	FString S; TSharedPtr<FJsonObject> J; if (!FFileHelper::LoadFileToString(S, *(FPaths::ProjectContentDir() / TEXT("Datos/estudio.json"))) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(S), J)) { UE_LOG(LogTemp, Error, TEXT("BODY falta estudio.json")); return; }
	auto Num = [](const TSharedPtr<FJsonObject>& o, const TCHAR* k) { TArray<double> r; for (const auto& v : o->GetArrayField(k)) r.Add(v->AsNumber()); return r; };
	for (const auto& v : J->GetArrayField(TEXT("pasos")))
	{
		const auto o = v->AsObject(); FEPaso p; p.t = o->GetStringField(TEXT("t")); p.q = o->GetStringField(TEXT("q")); p.r = o->GetStringField(TEXT("r")); p.col = o->GetIntegerField(TEXT("col")); p.cam = Num(o, TEXT("cam")); p.corte = Num(o, TEXT("corte")); p.vuela = Num(o, TEXT("vuela")); p.modo = o->GetIntegerField(TEXT("modo")); p.valv = o->GetIntegerField(TEXT("valv")) > 0; p.mundo = o->GetIntegerField(TEXT("mundo"));
		const TCHAR* K[4] = { TEXT("sol"), TEXT("ent"), TEXT("gho"), TEXT("san") }; const uint8 E[4] = { 1, 4, 2, 3 }; for (int k = 0; k < 4; k++) for (double i : Num(o, K[k])) if (!p.es.Contains((int32)i)) p.es.Add((int32)i, E[k]);
		for (const auto& e : o->GetArrayField(TEXT("et"))) { const auto& a = e->AsArray(); p.et.Add({ a[0]->AsString(), FVector(a[1]->AsNumber(), a[2]->AsNumber(), a[3]->AsNumber()), a[4]->AsNumber() > 0 }); }
		for (const auto& e : o->GetArrayField(TEXT("rutas"))) { const auto& a = e->AsArray(); FERuta r; r.col = (int32)a[0]->AsNumber(); for (const auto& q : a[1]->AsArray()) { const auto& z = q->AsArray(); r.p.Add(FVector(z[0]->AsNumber(), z[1]->AsNumber(), z[2]->AsNumber())); r.a.Add(z[3]->AsNumber()); r.f.Add(z[4]->AsString()[0]); } p.ru.Add(r); }
		for (const auto& e : o->GetArrayField(TEXT("pes"))) { const auto a = e->AsObject(); FEPes q; for (const auto& z : a->GetArrayField(TEXT("txt"))) q.txt.Add(z->AsString()); for (const auto& z : a->GetArrayField(TEXT("dat"))) { q.dat.Add((int32)z->AsArray()[0]->AsNumber()); q.ref.Add(z->AsArray()[1]->AsString()); } q.cur = a->GetIntegerField(TEXT("cur")); q.fal = a->GetIntegerField(TEXT("fal")); p.pes.Add(q); }
		EP.Add(p);
	}
	for (const auto& v : J->GetArrayField(TEXT("nom"))) { ENom.Add(v->AsString()); ELla.Add(Llano(ENom.Last())); } for (double x : Num(J, TEXT("sis"))) ESis.Add((int32)x); for (double x : Num(J, TEXT("cen"))) ECen.Add(x); for (double x : Num(J, TEXT("tam"))) ETam.Add(x);
	for (const auto& v : J->GetArrayField(TEXT("pal"))) { const auto& a = v->AsArray(); EPal.Add(a[0]->AsString()); EPalP.Add((int32)a[1]->AsNumber()); }
	EPieza.Init(-1, Red.n); for (int32 p = 0; p + 1 < Of.Num(); p++) for (int32 k = Of[p]; k < Of[p + 1]; k++) if (EPieza[Li[k]] < 0) EPieza[Li[k]] = p;
	const TCHAR* T[3] = { TEXT("est_valvas"), TEXT("est_celula"), TEXT("est_dentro") }; for (int k = 0; k < 3; k++) { TArray<AActor*> A; UGameplayStatics::GetAllActorsWithTag(this, T[k], A); EMun.Add(A.Num() ? Cast<UStaticMeshComponent>(A[0]->GetRootComponent()) : nullptr); }
	auto Nuevo = [this](int malla, int mat) { UInstancedStaticMeshComponent* C = NewObject<UInstancedStaticMeshComponent>(this); C->SetMobility(EComponentMobility::Movable); C->SetupAttachment(RootComponent); C->SetStaticMesh(Cast<UStaticMesh>(EstudioActivos[malla])); C->SetMaterial(0, Cast<UMaterialInterface>(EstudioActivos[mat])); C->NumCustomDataFloats = 3; C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetVisibility(false); C->RegisterComponent(); return C; };
	if (EstudioActivos.Num() >= 5) { EGui = Nuevo(0, 3); ECil = Nuevo(1, 4); EBol = Nuevo(2, 4); }
	UE_LOG(LogTemp, Display, TEXT("BODY estudio: %d pasos, %d nombres, mallas %d %d %d, activos %d"), EP.Num(), ENom.Num(), EMun[0] != nullptr, EMun[1] != nullptr, EMun[2] != nullptr, EstudioActivos.Num());
	FString F; if (FParse::Value(FCommandLine::Get(), TEXT("EstudioFotos="), F, false)) { TArray<FString> L; F.ParseIntoArray(L, TEXT("+")); for (const FString& x : L) { FString a, b; if (x.Split(TEXT("."), &a, &b)) EFot.Add(FIntVector(FCString::Atoi(*a), FCString::Atoi(*b.Left(1)), b.Len() > 1 ? FCString::Atoi(*b.Mid(1)) : 0)); } EFk = -1; EFt = 0; }
}
double ACirculacion::EVal(int32 c) const
{
	const auto& m = Ci.ult; switch (c) { case 1: return m.gc; case 2: return m.sv; case 3: return m.fe; case 4: return Ci.Plv; case 5: return Ci.P[0]; case 6: return Ci.Eau(Ci.t, 1 / Ci.Cla, .12) * Ci.Vla; case 7: return Ci.V; case 8: return Ci.Qm; case 9: return Ci.Qa; case 10: return EZ[0] * 100; case 11: return EZ[1] * 100; case 12: return Ci.Eau(Ci.t, .16, .1) * Ci.Vra; case 13: return Ci.Pvd; case 14: return Ci.Ppa; case 15: return Ci.venas.pc;
	case 16: case 17: case 18: { const auto& v = c == 16 ? Ci.Mi.ca : c == 17 ? Ci.Mi.tn : Ci.Mi.pu; double s = 0; for (double x : v) s += x; return v.size() ? s / v.size() * (c == 16 ? 1 : 100) : 0; }
	case 19: return SL0 * std::cbrt(FMath::Max(20., Ci.V) / Ci.Vref); case 20: return Ci.Mi.latU * Ci.Mi.mus; case 21: return Flujo[1]; case 22: return 60 / Ci.T; case 23: return (El.v1 - El.v0) * 1000; case 24: return EZ[2] * 100; case 25: return EZ[3] * 100; case 26: return Ci.Mi.Quema(Ci.T); } return 0;
}
FString ACirculacion::EDato(int32 c, FString& N) const
{
	const TCHAR* K[27] = { TEXT("Presión en la aorta"), TEXT("Sangre por minuto"), TEXT("Sale en cada latido"), TEXT("Parte que expulsa"), TEXT("Ventrículo izquierdo"), TEXT("Aorta, ahora"), TEXT("Aurícula izquierda"), TEXT("Volumen, ahora"), TEXT("Pasa por la mitral"), TEXT("Pasa por la aórtica"), TEXT("Mitral abierta"), TEXT("Aórtica abierta"), TEXT("Aurícula derecha"), TEXT("Ventrículo derecho"), TEXT("Arteria pulmonar"), TEXT("Capilares del pulmón"), TEXT("Calcio libre"), TEXT("Troponina con calcio"), TEXT("Cabezas tirando"), TEXT("Largo del sarcómero"), TEXT("ATP en cada latido"), TEXT("Riego del corazón"), TEXT("Pulso"), TEXT("La onda tarda"), TEXT("Tricúspide abierta"), TEXT("Pulmonar abierta"), TEXT("Energía que quema") };
	const TCHAR* U[27] = { TEXT("mmHg"), TEXT("l/min"), TEXT("ml"), TEXT("%"), TEXT("mmHg"), TEXT("mmHg"), TEXT("mmHg"), TEXT("ml"), TEXT("ml/s"), TEXT("ml/s"), TEXT("%"), TEXT("%"), TEXT("mmHg"), TEXT("mmHg"), TEXT("mmHg"), TEXT("mmHg"), TEXT("µM"), TEXT("%"), TEXT("%"), TEXT("µm"), TEXT("mmol"), TEXT("ml/min"), TEXT("por min"), TEXT("ms"), TEXT("%"), TEXT("%"), TEXT("W") };
	c = FMath::Clamp(c, 0, 26); N = K[c]; const int d = c == 1 || c == 26 ? 1 : c == 16 || c == 19 ? 2 : c == 20 ? 3 : (c == 6 || c == 12 || c == 13 || c == 15) ? 1 : 0; return (c == 0 ? Nm(Ci.ult.sis) + TEXT("/") + Nm(Ci.ult.dia) : Nm(EVal(c), d)) + TEXT(" ") + U[c];
}
bool ACirculacion::EFalla(int32 c) { if (c < 0) return false; if (c < 4) return EnFalla(c); if (c == 5) return EnPie(); if (c == 6) return Electrodo; if (c == 7) return EPla > 0; return false; }
void ACirculacion::EPon(int32 c, bool on)
{
	if (c < 0 || EFalla(c) == on) return;
	if (on) { EAnt.Empty(); for (int k = 0; k < 27; k++) { FString n; EAnt.Add(EDato(k, n)); } EAntF = c; }
	if (c == 3) { if (on) Falla(3); else Retiene(-Agua); } else if (c < 4) Falla(c); else if (c == 5) DePie(on); else if (c == 6) { if (on) PonElectrodo(FVector(4.9, 5.2, 40.4)); else NodoSinusal(); } else if (c == 7) { if (on) { EPla = Ci.Mi.dPla; Ci.Mi.dPla = EPla * .45; } else { Ci.Mi.dPla = EPla; EPla = 0; } }
	if (!on && EAntF == c) EAntF = -1;
}
void ACirculacion::EVa(int32 p, bool guarda)
{
	if (!EP.IsValidIndex(p)) return; if (guarda) EHis.Add({ EK, ETab, EAis }); const int m0 = EK >= 0 && EAis < 0 ? EP[EK].mundo : 0; EAis = -1; EVer = false; const bool baja = EP[p].vuela.Num() == 3 && EP[p].mundo == m0 + 1 && EK >= 0;
	if (baja) { ESig = p; EVue = 1.15; ECam = FVector(EP[p].vuela[0], EP[p].vuela[1], EP[p].vuela[2]); EDis = m0 ? 2.2 : 1.6; ECambio = 1; return; }
	EK = p; ESig = -1; EVue = 0; EAplica(m0 != EP[p].mundo ? 2 : 1);
}
void ACirculacion::EAplica(int32 cambio)
{
	const FEPaso& p = EP[EK]; ECam = FVector(p.cam[0], p.cam[1], p.cam[2]); EDis = p.cam[3]; EYaw = p.cam[4]; EPit = p.cam[5]; ECambio = cambio; Modo = p.modo; EAbre = ETab > 0; EAuT = 0;
	if (Rapidez > .3) Rapidez = .25; if (!ERap) ERap = Rapidez; EGp.Empty();
	if (EGui) { EGui->ClearInstances(); FRandomStream R(3); for (int r = 0; r < p.ru.Num(); r++) { const int n = p.ru[r].p.Num(); for (int k = 0; k < 110; k++) { EGp.Add({ r, R.FRand() * (n - 1.001), R.FRand() * 6.283, FMath::Sqrt(R.FRand()) }); const int32 i = EGui->AddInstance(FTransform(FQuat::Identity, FVector::ZeroVector, FVector(.001))); const FLinearColor c = p.ru[r].col ? FLinearColor(.07f, .05f, .42f) : FLinearColor(.72f, .02f, .02f); EGui->SetCustomDataValue(i, 0, c.R); EGui->SetCustomDataValue(i, 1, c.G); EGui->SetCustomDataValue(i, 2, c.B); } } }
}
void ACirculacion::EAisla(int32 p) { if (!ENom.IsValidIndex(p)) return; EHis.Add({ EK, ETab, EAis }); if (EP[EK].mundo) { for (int k = 0; k < EP.Num(); k++) if (!EP[k].mundo) { EK = k; break; } } EAis = p; EVue = 0; ESig = -1; const FVector t(ETam[p * 3], ETam[p * 3 + 1], ETam[p * 3 + 2]); ECam = FVector(ECen[p * 3], ECen[p * 3 + 1], ECen[p * 3 + 2]); EDis = FMath::Clamp(t.Size() * 2.6, 6., 320.); ECambio = 1; EPit = 8; EBus = TEXT(""); }
int32 ACirculacion::EstudioPieza(int32 i)
{
	if (EK < 0) return 2; if (EAis >= 0) { if (i == EAis) return 4; if (ESis[i] == 9) return 0; const double d = FVector::Dist(FVector(ECen[i * 3], ECen[i * 3 + 1], ECen[i * 3 + 2]), ECam), r = FVector(ETam[EAis * 3], ETam[EAis * 3 + 1], ETam[EAis * 3 + 2]).Size(); return ETie.Contains(i) ? 3 : d < r * .75 + 4 ? 2 : 0; }
	const FEPaso& p = EP[EK]; if (p.mundo) return 0; const uint8* e = p.es.Find(i); if (p.valv && ((i >= 374 && i <= 378) || i == 1936 || i == 1937 || i == 1938 || i == 1943 || i == 1944 || (i >= 1946 && i <= 1951))) return 0; return e ? *e : 0;
}
bool ACirculacion::EstudioCortado(FVector P) { return EC.X * EC.X + EC.Y * EC.Y + EC.Z * EC.Z > .5 && FVector(EC.X, EC.Y, EC.Z).Dot(P) > EC.W; }
bool ACirculacion::EstudioSobre(double X_, double Y_) { return X_ > EW.X - 424 * EU || (Y_ > EW.Y - 172 * EU); }
int32 ACirculacion::EstudioToca(double Giro) { const int32 c = ECambio; ECambio = 0; if (c) { while (EYaw - Giro > 180) EYaw -= 360; while (EYaw - Giro < -180) EYaw += 360; } return c; }
FVector ACirculacion::EstudioCam(int32 c) { return c == 0 ? ECam : FVector(EDis, EYaw, EPit); }
void ACirculacion::EstudioEntra() { if (!EP.Num()) EstudioLee(); if (!EP.Num()) return; ERap = 0; EDentro = true; if (EK < 0) EK = 0; ESig = -1; EVue = 0; EAis = -1; EAplica(1); }
void ACirculacion::EstudioSale() { EDentro = false; for (auto& C : EMun) if (C) C->SetVisibility(false); for (UInstancedStaticMeshComponent* C : { EGui.Get(), ECil.Get(), EBol.Get() }) if (C) C->SetVisibility(false); if (Colec) UKismetMaterialLibrary::SetVectorParameterValue(this, Colec, TEXT("Corte"), FLinearColor(0, 0, 0, 1)); EC = FVector4(0, 0, 0, 1); if (EPla > 0) EPon(7, false); if (Rapidez <= 0) Rapidez = .25; }
bool ACirculacion::EstudioFuera() { const bool f = EFuera; EFuera = false; return f; }
// Las válvulas: la apertura crece con la diferencia de presión a favor y se cierra con la que va en contra (Mynard y otros, 2012)
void ACirculacion::EstudioPaso(double q, float Dt)
{
	const double la = EVal(6), ra = EVal(12), dp[4] = { la - Ci.Plv, Ci.Plv - Ci.P[0], ra - Ci.Pvd, Ci.Pvd - Ci.Ppa }; for (int k = 0; k < 4; k++) { const double K = 40 * FMath::Abs(dp[k]) * q; EZ[k] = dp[k] > 0 ? 1 - (1 - EZ[k]) * FMath::Exp(-K) : EZ[k] * FMath::Exp(-K); }
	const double z[4] = { Ci.fugaM > 0 ? FMath::Max(EZ[0], .16) : EZ[0], Ci.estA > 1.01 ? EZ[1] * .3 : EZ[1], EZ[2], EZ[3] };
	const int b1 = FMath::Clamp(int(Ci.t / Ci.T * EB), 0, EB - 1); const int32 ch[EC_N] = { 4, 5, 6, 7, 12, 13, 14, 16, 17, 18 }; double v[EC_N]; for (int k = 0; k < EC_N; k++) v[k] = EVal(ch[k]);
	if (q > 0) for (int b = EBin < 0 ? b1 : EBin, n = 0; n < EB; n++, b = (b + 1) % EB) { for (int k = 0; k < EC_N; k++) EFas[k][b] = v[k]; EHay[b] = true; if (b == b1) break; } EBin = b1;
	const FEPaso& p = EP[EK]; const int mu = EAis >= 0 ? 0 : p.mundo;
	if (EVue > 0) { EVue -= Dt; if (EVue <= 0 && ESig >= 0) { EK = ESig; ESig = -1; EAplica(2); return; } }
	const bool abre = EAis < 0 && EAbre && p.corte.Num() == 4; EAb = FMath::Clamp(EAb + (abre ? Dt / 1.3 : -Dt / .7), 0., 1.); if (p.corte.Num() == 4 && EAis < 0) EPl = FVector4(p.corte[0], p.corte[1], p.corte[2], p.corte[3]); const double s = 1 - EAb * EAb * (3 - 2 * EAb); EC = EAb > 0 ? FVector4(EPl.X, EPl.Y, EPl.Z, EPl.W + s * 7) : FVector4(0, 0, 0, 1);
	if (Colec) { UKismetMaterialLibrary::SetVectorParameterValue(this, Colec, TEXT("Corte"), FLinearColor(EC.X, EC.Y, EC.Z, EC.W)); UKismetMaterialLibrary::SetVectorParameterValue(this, Colec, TEXT("Valv"), FLinearColor(z[0], z[1], z[2], z[3])); UKismetMaterialLibrary::SetVectorParameterValue(this, Colec, TEXT("Celu"), FLinearColor(FMath::Clamp((EVal(16) - .12) / .9, 0., 1.), EVal(17) / 100, EVal(18) / 100, 1)); }
	const bool vi[3] = { mu == 0 && p.valv && EAis < 0, mu == 1, mu == 2 }; for (int k = 0; k < 3; k++) if (EMun[k] && EMun[k]->IsVisible() != vi[k]) EMun[k]->SetVisibility(vi[k]);
	const double sl = EVal(19), e = sl / SL0, g = 1 / FMath::Sqrt(e); for (int k = 1; k < 3; k++) if (EMun[k] && vi[k]) EMun[k]->SetWorldScale3D(FVector(e, g, g));
	EGuias(q, mu == 0 && EAis < 0); EFilam(sl, mu == 3);
	if (EAuto && (EAuT += Dt) > 16) { if (ETab < 2) { ETab++; EAbre = true; EAuT = 0; } else { ETab = 0; EVa((EK + 1) % EP.Num(), true); } }
	if (EFot.Num()) { EFt += Dt; if (EFk < 0) { if (EFt > 3) { EFk = 0; EFt = 0; const auto f = EFot[0]; ETab = f.Y; EK = f.X; EAplica(2); } } else if (EFk < EFot.Num()) { const auto f = EFot[EFk]; if (f.Z == 1 && EFt > .6 && EP[EK].pes[ETab].fal >= 0 && !EFalla(EP[EK].pes[ETab].fal)) { EPon(EP[EK].pes[ETab].fal, true); Adelanta(20); } if (f.Z >= 2 && EFt > .6) { Rapidez = 0; const double meta = f.Z == 2 ? .16 : f.Z == 3 ? .62 : .02; for (int n = 0; n < 800 && FMath::Abs(Ci.t / Ci.T - meta) > .006; n++) { Adelanta(.002); EstudioPaso(.002, 0); } }
		if (EFt > 4.2 && !EFx) { EFx = true; UKismetSystemLibrary::ExecuteConsoleCommand(this, FString::Printf(TEXT("Shot showui filename=est_%02d_%d%d.png"), f.X, f.Y, f.Z)); FString o; for (int k = 0; k < 27; k++) { FString n; o += FString::Printf(TEXT(" %d=%s"), k, *EDato(k, n)); } UE_LOG(LogTemp, Display, TEXT("BODY estudio %d.%d%d t/T %.2f, %.1f ms:%s"), f.X, f.Y, f.Z, Ci.t / Ci.T, EFn ? EFs / EFn * 1000 : 0., *o); } if (EFt > 2) { EFs += Dt; EFn++; }
		if (EFt > 5) { EFx = false; EFt = 0; EFs = 0; EFn = 0; for (int c = 0; c < 8; c++) if (EFalla(c)) EPon(c, false); if (f.Z == 1) { Sana(); Adelanta(30); } Rapidez = .25; if (++EFk < EFot.Num()) { ETab = EFot[EFk].Y; EK = EFot[EFk].X; EAplica(2); } } } else if (EFt > 1) UKismetSystemLibrary::QuitGame(this, nullptr, EQuitPreference::Quit, true); }
}
void ACirculacion::EGuias(double q, bool ver)
{
	if (!EGui) return; ver &= EGp.Num() > 0; if (EGui->IsVisible() != ver) EGui->SetVisibility(ver); if (!ver) return; const FEPaso& p = EP[EK]; TArray<FTransform> T; T.SetNum(EGp.Num());
	const double pr = EVal(12), f0 = Ci.ult.gc * 1000 / 60, qt = FMath::Max(0., (pr - Ci.Pvd) / .008), qp = FMath::Max(0., (Ci.Pvd - Ci.Ppa) / .012);
	auto Cat = [](const TArray<FVector>& P, double u) { const int n = P.Num(), i = FMath::Clamp((int)u, 0, n - 2); const double t = u - i; const FVector &b = P[i], &c = P[i + 1], &a = P[FMath::Max(i - 1, 0)], &d = P[FMath::Min(i + 2, n - 1)]; return .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t); };
	for (int32 k = 0; k < EGp.Num(); k++)
	{
		FEGuia& g = EGp[k]; const FERuta& r = p.ru[g.r]; const int n = r.p.Num(); double left = q; for (int it = 0; it < 6 && left > 1e-6; it++) { const int i = FMath::Clamp((int)g.u, 0, n - 2); const TCHAR c = r.f[i + 1]; const double Q = c == 'm' ? FMath::Max(0., Ci.Qm) : c == 'a' ? FMath::Max(0., Ci.Qa) : c == 't' ? qt : c == 'p' ? qp : f0, A = FMath::Lerp(r.a[i], r.a[i + 1], g.u - i), vL = Q / A / FMath::Max(.05, FVector::Dist(r.p[i], r.p[i + 1])) * (1.6 - 1.2 * g.h * g.h); if (vL <= 1e-6) break; const double falta = (i + 1 - g.u) / vL; if (falta > left) { g.u += vL * left; break; } g.u = i + 1 + 1e-4; left -= falta; if (g.u >= n - 1) { g.u = 0; } }
		const FVector a = Cat(r.p, g.u), t = (Cat(r.p, FMath::Min(g.u + .05, n - 1.001)) - Cat(r.p, FMath::Max(g.u - .05, 0.))).GetSafeNormal(); FVector x = FVector::CrossProduct(t, FVector(.3, .2, .93)).GetSafeNormal(), y = FVector::CrossProduct(t, x); const int i = FMath::Clamp((int)g.u, 0, n - 2); const double R = FMath::Sqrt(FMath::Lerp(r.a[i], r.a[i + 1], g.u - i) / PI) * .62 * g.h; T[k] = FTransform(FQuat(t, g.f), a + (x * FMath::Cos(g.f) + y * FMath::Sin(g.f)) * R, FVector(.085));
	}
	EGui->BatchUpdateInstancesTransforms(0, T, true, true, true);
}
// Un trozo de miofibrilla: 19 filamentos gruesos en su red de 43 nm. Largos y grosores a la misma escala. Las cabezas enganchadas y las troponinas ocupadas son las que calcula el modelo.
void ACirculacion::EFilam(double sl, bool ver)
{
	if (!ECil || !EBol) return; if (ECil->IsVisible() != ver) { ECil->SetVisibility(ver); EBol->SetVisibility(ver); } if (!ver) return; const FVector O(0, 0, 20); const double a = .043 * UM; static const FQuat QX = FQuat(FVector(0, 1, 0), PI / 2);
	auto Cil = [&](const FVector& c, double L, double d) { return FTransform(QX, O + c, FVector(d / 100, d / 100, L / 100)); }; auto Pinta = [](UInstancedStaticMeshComponent* C, int32 i, float r, float g, float b) { C->SetCustomDataValue(i, 0, r); C->SetCustomDataValue(i, 1, g); C->SetCustomDataValue(i, 2, b, true); };
	if (!EGr.Num())
	{
		for (int i = -2; i <= 2; i++) for (int j = -2; j <= 2; j++) if (FMath::Abs(i + j) <= 2) EGr.Add(FVector2D(a * (i + j * .5), a * j * .8660254)); const double w = a / FMath::Sqrt(3.); for (const FVector2D& g : EGr) for (int k = 0; k < 6; k++) { const double f = PI / 6 + k * PI / 3; const FVector2D t = g + FVector2D(FMath::Cos(f), FMath::Sin(f)) * w; bool ya = false; for (const FVector2D& x : EFi) ya |= (x - t).Size() < .02; if (!ya) EFi.Add(t); }
		TArray<FTransform> C, B; C.Init(FTransform(FQuat::Identity, O, FVector(.0001)), EGr.Num() * 3 + EFi.Num() * 2 + 2); B.Init(C[0], EGr.Num() * 300 + EFi.Num() * 52); ECil->AddInstances(C, false, true); EBol->AddInstances(B, false, true); ECab.Init(255, EGr.Num() * 300); ETro.Init(255, EFi.Num() * 52);
		int n = 0; for (int i = 0; i < EGr.Num(); i++) Pinta(ECil, n++, .30f, .035f, .04f); for (int i = 0; i < EGr.Num() * 2; i++) Pinta(ECil, n++, .62f, .38f, .08f); for (int i = 0; i < EFi.Num() * 2; i++) Pinta(ECil, n++, .50f, .52f, .56f); for (int i = 0; i < 2; i++) Pinta(ECil, n++, .10f, .13f, .22f); EPhi = -1;
	}
	const double h = sl / 2 * UM, G = .8 * UM, F = 1.0 * UM; TArray<FTransform> C; for (const auto& g : EGr) C.Add(Cil(FVector(0, g.X, g.Y), 2 * G, .015 * UM)); for (const auto& g : EGr) for (int s = -1; s < 2; s += 2) C.Add(Cil(FVector(s * (G + h) / 2, g.X, g.Y), FMath::Max(.01, h - G), .004 * UM)); for (const auto& t : EFi) for (int s = -1; s < 2; s += 2) C.Add(Cil(FVector(s * (h - F / 2), t.X, t.Y), F, .008 * UM)); for (int s = -1; s < 2; s += 2) C.Add(Cil(FVector(s * (h + .02 * UM), 0, 0), .04 * UM, a * 6.2));
	ECil->BatchUpdateInstancesTransforms(0, C, true, true, true);
	const double pu = EVal(18) / 100, tn = EVal(17) / 100; const int nc = EGr.Num() * 300, lat = Ci.latidos; auto Az1 = [](uint32 i) { i = (i ^ 61) ^ (i >> 16); i *= 9; i ^= i >> 4; i *= 0x27d4eb2d; i ^= i >> 15; return (i % 10007) / 10007.; };
	TArray<FTransform> B; B.SetNum(nc + ETro.Num()); int n = 0; for (int i = 0; i < EGr.Num(); i++) for (int s = -1; s < 2; s += 2) for (int j = 0; j < 50; j++) for (int k = 0; k < 3; k++, n++)
	{
		const double x = (.085 + j * .0143) * UM; const bool cerca = x > h - F; const uint8 on = cerca && Az1(n * 31 + lat * 7919) < pu; const double f = k * 2 * PI / 3 + j * 2 * PI / 9, fc = FMath::RoundToDouble((f - PI / 6) / (PI / 3)) * PI / 3 + PI / 6, u = on ? fc : f, r = (on ? .0165 : .0108) * UM; const FVector rad(0, FMath::Cos(u), FMath::Sin(u)), dir = on ? (rad + FVector(-s * .45, 0, 0)).GetSafeNormal() : FVector(s, 0, 0) + rad * .25;
		B[n] = FTransform(FRotationMatrix::MakeFromX(dir).ToQuat(), O + FVector(s * x, EGr[i].X, EGr[i].Y) + rad * r, FVector(.0175, .0075, .0075) * UM / 100); if (ECab[n] != on) { ECab[n] = on; if (on) Pinta(EBol, n, 1.f, .26f, .02f); else Pinta(EBol, n, .42f, .07f, .07f); }
	}
	for (int i = 0; i < EFi.Num(); i++) for (int s = -1; s < 2; s += 2) for (int j = 0; j < 26; j++, n++) { const int z = n - nc; const uint8 on = Az1(z * 17 + 5) < tn; const double x = h - (.02 + j * .0385) * UM, f = j * 1.1 + i; B[n] = FTransform(FQuat::Identity, O + FVector(s * x, EFi[i].X + FMath::Cos(f) * .005 * UM, EFi[i].Y + FMath::Sin(f) * .005 * UM), FVector(.0095 * UM / 100)); if (ETro[z] != on) { ETro[z] = on; if (on) Pinta(EBol, n, 1.f, .80f, .10f); else Pinta(EBol, n, .10f, .20f, .42f); } }
	EBol->BatchUpdateInstancesTransforms(0, B, true, true, true);
}
void ACirculacion::ETeclas(APlayerController* PC)
{
	static const FKey L[27] = { EKeys::A, EKeys::B, EKeys::C, EKeys::D, EKeys::E, EKeys::F, EKeys::G, EKeys::H, EKeys::I, EKeys::J, EKeys::K, EKeys::L, EKeys::M, EKeys::N, EKeys::O, EKeys::P, EKeys::Q, EKeys::R, EKeys::S, EKeys::T, EKeys::U, EKeys::V, EKeys::W, EKeys::X, EKeys::Y, EKeys::Z, EKeys::SpaceBar };
	const FString v = EBus; for (int k = 0; k < 26; k++) if (PC->WasInputKeyJustPressed(L[k])) EBus.AppendChar('a' + k); if (EBus.Len() && PC->WasInputKeyJustPressed(EKeys::SpaceBar)) EBus.AppendChar(' '); if (PC->WasInputKeyJustPressed(EKeys::Semicolon)) EBus.AppendChar('n'); if (PC->WasInputKeyJustPressed(EKeys::BackSpace)) EBus.LeftChopInline(1); if (PC->WasInputKeyJustPressed(EKeys::Escape)) EBus = TEXT("");
	if (PC->WasInputKeyJustPressed(EKeys::Right)) EVa(EK + 1, true); if (PC->WasInputKeyJustPressed(EKeys::Left)) EVa(EK - 1, true); if (EBus == v) return; ERes.Empty(); TArray<FString> W; EBus.ParseIntoArrayWS(W); if (EBus.Len() < 3 || !W.Num()) return;
	for (int i = 0; i < EPal.Num(); i++) { TArray<FString> Q; EPal[i].ParseIntoArrayWS(Q); bool ok = false; for (const FString& x : Q) ok |= x.StartsWith(W[0]); if (ok) ERes.Add(-1 - EPalP[i]); } TSet<FString> Ya; for (int pasada = 0; pasada < 2; pasada++) for (int i = 0; i < ELla.Num() && ERes.Num() < 9; i++) { if (Ya.Contains(ELla[i]) || ELla[i].StartsWith(W[0]) == (pasada > 0)) continue; bool ok = true; for (const FString& x : W) ok &= ELla[i].Contains(x); if (ok) { ERes.Add(i); Ya.Add(ELla[i]); } }
}
void ACirculacion::EstudioDibuja(AHUD* H, UFont* FT, UFont* FG, double U, double MX, double MY, bool Clic, int32 Sel)
{
	if (!H || EK < 0 || !EP.Num()) return; APlayerController* PC = H->GetOwningPlayerController(); int32 w0 = 1, h0 = 1; if (PC) { PC->GetViewportSize(w0, h0); if (!Clic) ETeclas(PC); } EU = U; EW = FVector2D(w0, h0); const double W = w0, A = h0; bool cl = Clic;
	auto Caja = [&](double x, double y, double w, double h, const FLinearColor& c) { H->DrawRect(c, x, y, w, h); };
	auto Tx = [&](const FString& s, double x, double y, double t, const FLinearColor& c, bool g = false) { H->DrawText(s, c, x, y, g ? FG : FT, t * U / (g ? 28.6 : 15.6)); }; auto An = [&](const FString& s, double t, bool g = false) { float a = 0, b = 0; H->GetTextSize(s, a, b, g ? FG : FT, t * U / (g ? 28.6 : 15.6)); return (double)a; };
	auto Parr = [&](const FString& s, double x, double y, double w, double t, const FLinearColor& c) { TArray<FString> P; s.ParseIntoArrayWS(P); FString l; for (const FString& p : P) { const FString n = l.IsEmpty() ? p : l + TEXT(" ") + p; if (An(n, t) > w && !l.IsEmpty()) { Tx(l, x, y, t, c); y += t * 1.36 * U; l = p; } else l = n; } if (!l.IsEmpty()) { Tx(l, x, y, t, c); y += t * 1.36 * U; } return y; };
	auto Bot = [&](const FString& s, double x, double y, double w, bool on, double h = 38) { const bool so = MX >= x && MX < x + w && MY >= y && MY < y + h * U; Caja(x, y, w, h * U, LIN); Caja(x + U, y + U, w - 2 * U, (h - 2) * U, on ? ROJ : so ? HIT : FON); Tx(s, x + FMath::Max(8 * U, (w - An(s, 15)) / 2), y + (h - 21) / 2 * U, 15, on ? Hx(0x1c1216) : TIN); if (so && cl) { cl = false; return true; } return false; };
	const FEPaso& P = EP[EK]; const double PW = 290 * U, RX = W - 414 * U, RW = 400 * U; const bool fija = EVue <= 0;
	// Rótulos con su línea, a los dos lados de la pieza
	if (fija && ERot && EAis < 0) { struct R { FString t; double x, y, ly; bool iz; }; TArray<R> L; const double cx = (PW + RX) / 2; for (const auto& e : P.et) { FVector q = e.p; if (e.late) { const FVector z = Late(FVector(q.X, q.Z, q.Y) / 100) * 100; q = FVector(z.X, z.Z, z.Y); } else if (P.mundo == 3 && FMath::Abs(q.X) > 3) q.X *= EVal(19) / SL0; const FVector s = H->Project(q); if (s.Z <= 0 || s.X < PW || s.X > RX || s.Y < 60 * U || s.Y > A - 180 * U) continue; L.Add({ e.t, s.X, s.Y, s.Y, s.X < cx }); }
		for (int lado = 0; lado < 2; lado++) { TArray<R*> Q; for (R& r : L) if (r.iz == (lado == 0)) Q.Add(&r); Q.Sort([](const R& a, const R& b) { return a.y < b.y; }); double y = 96 * U; for (R* r : Q) { r->ly = FMath::Max(y, r->y - 14 * U); y = r->ly + 40 * U; const double w = An(r->t, 15) + 16 * U, x = lado ? RX - 18 * U - w : PW + 18 * U; H->DrawLine(lado ? x : x + w, r->ly + 14 * U, r->x, r->y, FLinearColor(1, .9f, .88f, .75f), 1.4 * U); Caja(r->x - 3 * U, r->y - 3 * U, 6 * U, 6 * U, TIN); Caja(x, r->ly, w, 29 * U, FON); Caja(lado ? x + w - 3 * U : x, r->ly, 3 * U, 29 * U, RIO[P.col]); Tx(r->t, x + 8 * U, r->ly + 5 * U, 15, TIN); } } }
	// Título
	const FString Ti = EAis >= 0 ? ENom[EAis] : FString::Printf(TEXT("%d. %s"), EK + 1, *P.t); { const double w = An(Ti, 26, true); Caja(PW + 12 * U, 12 * U, w + 20 * U, 42 * U, FON); Tx(Ti, PW + 22 * U, 16 * U, 26, TIN, true); }
	if (Sel >= 0 && EAis != Sel && ENom.IsValidIndex(Sel)) { const double w = An(ENom[Sel], 15) + 20 * U; Caja(PW + 12 * U, 60 * U, w, 30 * U, FON); Tx(ENom[Sel], PW + 22 * U, 65 * U, 15, AMA); if (Bot(TEXT("Ver esta pieza"), PW + 18 * U + w, 58 * U, 130 * U, false, 34)) EAisla(Sel); }
	// Izquierda: el camino de la sangre es el índice
	Caja(0, 0, PW, A, FON); Caja(PW, 0, U, A, LIN); Tx(TEXT("Estudiar"), 18 * U, 14 * U, 26, TIN, true); if (Bot(TEXT("Salir"), 204 * U, 12 * U, 70 * U, false)) EFuera = true;
	Caja(16 * U, 62 * U, 258 * U, 36 * U, LIN); Caja(17 * U, 63 * U, 256 * U, 34 * U, Hx(0x120b0e)); Tx(EBus.IsEmpty() ? FString(TEXT("Escribe: infarto, aorta, fémur…")) : EBus + (FMath::Fmod(FPlatformTime::Seconds(), 1.) < .5 ? TEXT("|") : TEXT("")), 26 * U, 71 * U, 15, EBus.IsEmpty() ? SUA : TIN);
	if (EBus.Len() >= 3) { double y = 108 * U; if (!ERes.Num()) Tx(TEXT("No hay nada con ese nombre."), 18 * U, y, 15, SUA); for (int k = 0; k < ERes.Num() && k < 14; k++, y += 44 * U) { const int r = ERes[k]; const bool so = MX < PW && MY >= y && MY < y + 42 * U; if (so) Caja(8 * U, y, PW - 16 * U, 42 * U, HIT); FString n = r < 0 ? EP[-1 - r].t : ENom[r]; while (An(n, 15) > 250 * U) n = n.LeftChop(4) + TEXT("…"); Tx(n, 18 * U, y + 3 * U, 15, r < 0 ? AMA : TIN); Tx(r < 0 ? FString(TEXT("Paso del recorrido")) : FString(CAPA[FMath::Clamp(ESis[r], 0, 9)]), 18 * U, y + 22 * U, 12, SUA); if (so && cl) { cl = false; EBus = TEXT(""); if (r < 0) EVa(-1 - r, true); else EAisla(r); break; } } }
	else { const double y0 = 116 * U, dy = 43 * U; for (int k = 0; k + 1 < EP.Num(); k++) Caja(30 * U, y0 + k * dy + 19 * U, 4 * U, dy, RIO[EP[k + 1].col]); for (int k = 0; k < EP.Num(); k++) { const double y = y0 + k * dy; const bool so = MX < PW && MY >= y && MY < y + dy, on = k == EK && EAis < 0; if (so || on) Caja(50 * U, y + 3 * U, PW - 60 * U, dy - 6 * U, on ? Hx(0x4a1f28) : HIT); const double r = (on ? 9 : 6) * U; Caja(32 * U - r, y + dy / 2 - r, 2 * r, 2 * r, on ? TIN : RIO[EP[k].col]); if (!on) Caja(32 * U - r + 2 * U, y + dy / 2 - r + 2 * U, 2 * r - 4 * U, 2 * r - 4 * U, FON); Tx(EP[k].t, 60 * U, y + 11 * U, 16, on ? TIN : SUA); if (so && cl) { cl = false; EVa(k, true); } }
		const double y = y0 + EP.Num() * dy + 10 * U; Caja(20 * U, y + 5 * U, 12 * U, 4 * U, RIO[0]); Tx(TEXT("Con oxígeno"), 38 * U, y - 2 * U, 13, SUA); Caja(130 * U, y + 5 * U, 12 * U, 4 * U, RIO[1]); Tx(TEXT("De vuelta"), 148 * U, y - 2 * U, 13, SUA); Caja(212 * U, y + 5 * U, 12 * U, 4 * U, RIO[2]); Tx(TEXT("Célula"), 230 * U, y - 2 * U, 13, SUA); }
	Tx(TEXT("BodyParts3D, © DBCLS, CC BY 4.0"), 16 * U, A - 48 * U, 12, SUA); Tx(TEXT("y Human Reference Atlas, CC BY 4.0"), 16 * U, A - 30 * U, 12, SUA);
	// Derecha: cuatro miradas sobre el mismo sitio
	Caja(RX, 0, 414 * U, A, FON); Caja(RX, 0, U, A, LIN); const double x = RX + 16 * U, an = 382 * U; double y = 14 * U;
	if (EAis >= 0)
	{
		Tx(TEXT("Una pieza y sus conexiones"), x, y, 20, TIN, true); y += 40 * U; Tx(CAPA[FMath::Clamp(ESis[EAis], 0, 9)], x, y, 15, SUA); y += 24 * U; Tx(FString::Printf(TEXT("%s × %s × %s cm (ancho, alto, fondo)"), *Nm(ETam[EAis * 3], 1), *Nm(ETam[EAis * 3 + 2], 1), *Nm(ETam[EAis * 3 + 1], 1)), x, y, 15, TIN); y += 34 * U; int ir = -1; auto Lista = [&](const FString& T, const TArray<int32>& L) { Tx(T, x, y, 16, AMA); y += 26 * U; if (!L.Num()) { Tx(TEXT("—"), x, y, 15, SUA); y += 24 * U; } for (int k = 0; k < L.Num() && k < 6; k++) { FString n = ENom[L[k]]; while (An(n, 15) > an - 20 * U) n = n.LeftChop(4) + TEXT("…"); const bool so = MX >= x && MX < x + an && MY >= y && MY < y + 26 * U; if (so) Caja(x - 4 * U, y, an, 26 * U, HIT); Tx(n, x + 4 * U, y + 3 * U, 15, TIN); if (so && cl) { cl = false; ir = L[k]; } y += 27 * U; } y += 10 * U; };
		if (EsArteria(EAis)) { TArray<int32> De, Va; for (int32 k = Of[EAis]; k < Of[EAis + 1]; k++) { const int32 i = Li[k]; int32 a = Red.p[i]; for (int n = 0; n < 6 && a > 0 && EPieza[a] < 0; n++) a = Red.p[a]; if (EPieza[a] >= 0 && EPieza[a] != EAis) De.AddUnique(EPieza[a]); TArray<int32> C = Hijos[i]; for (int n = 0; n < C.Num() && n < 40; n++) { if (EPieza[C[n]] < 0) C.Append(Hijos[C[n]]); else if (EPieza[C[n]] != EAis) Va.AddUnique(EPieza[C[n]]); } } for (int32 d : De) Va.Remove(d); if (ETie.Num() != De.Num() + Va.Num()) { ETie = De; ETie.Append(Va); ECambio = FMath::Max(ECambio, 1); } Lista(TEXT("Le llega la sangre de"), De); Lista(TEXT("Se la da a"), Va); Tx(TEXT("Ahora mismo"), x, y, 16, AMA); y += 26 * U; Tx(Medida(EAis), x, y, 15, TIN); y += 36 * U; }
		else { if (ETie.Num()) { ETie.Empty(); } if (EVecP != EAis) { EVecP = EAis; EVec.Empty(); TArray<TPair<double, int32>> D; for (int i = 0; i < ENom.Num(); i++) if (i != EAis && ESis[i] != 9 && ENom[i] != ENom[EAis]) { double d = 0; for (int k = 0; k < 3; k++) { const double g = FMath::Max(0., FMath::Abs(ECen[i * 3 + k] - ECen[EAis * 3 + k]) - (ETam[i * 3 + k] + ETam[EAis * 3 + k]) / 2); d += g * g; } D.Add({ d * 100 + FVector::Dist(FVector(ECen[i * 3], ECen[i * 3 + 1], ECen[i * 3 + 2]), ECam) * .1, i }); } D.Sort([](const TPair<double, int32>& a, const TPair<double, int32>& b) { return a.Key < b.Key; }); for (int k = 0; k < 6 && k < D.Num(); k++) EVec.Add(D[k].Value); } Lista(TEXT("Tiene al lado"), EVec); }
		Parr(TEXT("Toca un nombre para saltar a esa pieza. Volver te deja donde estabas."), x, y, an, 14, SUA); if (ir >= 0) EAisla(ir);
	}
	else
	{
		for (int k = 0; k < 4; k++) if (Bot(PES[k], x + (k % 2) * 194 * U, y + (k / 2) * 42 * U, 188 * U, k == ETab)) { ETab = k; EAbre = k > 0; EAuT = 0; } y += 98 * U; const FEPes& Q = P.pes[ETab]; for (const FString& s : Q.txt) y = Parr(s, x, y, an, 16, TIN) + 9 * U;
		if (Q.fal >= 0) { const bool on = EFalla(Q.fal); if (Bot(on ? FString(TEXT("Quitar: ")) + FALN[Q.fal] : FString(FALN[Q.fal]), x, y + 2 * U, an, on, 42)) EPon(Q.fal, !on); y += 56 * U; }
		if (Q.dat.Num()) { const bool cmp = ETab == 2 && EAntF == Q.fal && EAnt.Num() == 27, me = ETab != 2; Tx(cmp ? TEXT("Antes") : me ? TEXT("Medido en personas") : TEXT(""), x + 236 * U, y, 12, SUA); Tx(TEXT("Ahora, calculado"), x, y, 12, SUA); y += 20 * U; for (int k = 0; k < Q.dat.Num(); k++) { FString n; const FString v = EDato(Q.dat[k], n); Caja(x, y, an, 44 * U, Hx(0x261a1f)); Tx(n, x + 10 * U, y + 3 * U, 13, SUA); Tx(v, x + 10 * U, y + 19 * U, 18, cmp ? AMA : TIN); Tx(cmp ? EAnt[Q.dat[k]] : me ? Q.ref[k] : FString(), x + 236 * U, y + 21 * U, 15, cmp ? TIN : SUA); y += 48 * U; } y += 8 * U; }
		if (Q.cur >= 0 && y < A - 200 * U) ECurva(H, FT, x, y, an, FMath::Min(200 * U, A - y - 58 * U), Q.cur);
	}
	// Abajo: la pregunta y los mandos
	const double bx = PW + 12 * U, bw = RX - PW - 24 * U, by = A - 166 * U; Caja(bx, by, bw, 154 * U, FON); Caja(bx, by, 4 * U, 154 * U, RIO[P.col]);
	if (EAis < 0) { const double yy = Parr(P.q, bx + 18 * U, by + 10 * U, bw - 210 * U, 19, TIN); if (EVer) Parr(P.r, bx + 18 * U, yy + 4 * U, bw - 210 * U, 16, AMA); if (Bot(EVer ? TEXT("Ocultar") : TEXT("Ver respuesta"), bx + bw - 170 * U, by + 12 * U, 156 * U, EVer)) EVer = !EVer; }
	else Parr(TEXT("Lo transparente es lo que la rodea. Arrastra para girar y usa la rueda para acercarte."), bx + 18 * U, by + 14 * U, bw - 40 * U, 16, SUA);
	const double by2 = by + 106 * U; double z = bx + 14 * U; auto Sig = [&](const FString& s, bool on) { const double w = An(s, 15) + 22 * U; const bool r = Bot(s, z, by2, w, on); z += w + 6 * U; return r; };
	if (Sig(TEXT("Anterior"), false)) { if (EAis >= 0) EVa(EK, false); else EVa(EK - 1, true); } if (Sig(TEXT("Siguiente"), false)) EVa(EAis >= 0 ? EK : EK + 1, true);
	if (EHis.Num() && Sig(TEXT("Volver"), false)) { const FIntVector h = EHis.Pop(); ETab = h.Y; EVa(h.X, false); if (h.Z >= 0) { EAisla(h.Z); EHis.Pop(); } }
	if (Sig(Rapidez > 0 ? TEXT("Pausa") : TEXT("Seguir"), Rapidez <= 0)) { if (Rapidez > 0) { ERap = Rapidez; Rapidez = 0; } else Rapidez = ERap > 0 ? ERap : .25; } if (Rapidez <= 0 && Sig(TEXT("+20 ms"), false)) { Adelanta(.02); EstudioPaso(.02, 0); }
	if (Sig(TEXT("Más lento"), false)) Rapidez = FMath::Max(.03, (Rapidez > 0 ? Rapidez : ERap) / 2); if (Sig(TEXT("Más rápido"), false)) Rapidez = FMath::Min(1., (Rapidez > 0 ? Rapidez : ERap) * 2); if (P.corte.Num() == 4 && EAis < 0 && Sig(EAbre ? TEXT("Cerrar corte") : TEXT("Abrir corte"), EAbre)) EAbre = !EAbre; if (Sig(TEXT("Rótulos"), ERot)) ERot = !ERot; if (z < bx + bw - 60 * U && Sig(TEXT("Solo"), EAuto)) { EAuto = !EAuto; EAuT = 0; }
	const FString ve = Rapidez <= 0 ? FString(TEXT("Detenido")) : Rapidez > .99 ? FString(TEXT("Velocidad real")) : Nm(1 / Rapidez) + TEXT(" veces más lento"); Tx(ve, bx + bw - 170 * U, by + 62 * U, 13, SUA);
	double fy = 60 * U; for (int c = 0; c < 8; c++) if (EFalla(c) && !(ETab == 2 && P.pes[2].fal == c)) { const FString s = FString(TEXT("Activo: ")) + FALN[c] + TEXT(". Quitar"); const double w = An(s, 14) + 24 * U; if (Bot(s, RX - w - 14 * U, fy - 46 * U, w, false, 34)) EPon(c, false); fy += 38 * U; }
}
// Un latido completo, con el cursor en el mismo instante que se ve en la pieza
void ACirculacion::ECurva(AHUD* H, UFont* F, double x, double y, double w, double h, int32 g)
{
	const double U = EU; struct S { int c; const TCHAR* n; FLinearColor k; double e; }; static const TArray<TArray<S>> G = { { { 0, TEXT("Ventrículo"), ROJ, 1 }, { 1, TEXT("Aorta"), AZU, 1 }, { 2, TEXT("Aurícula"), AMA, 1 } }, { { 3, TEXT("Volumen del ventrículo (ml)"), ROJ, 1 } }, { { 5, TEXT("Ventrículo der."), ROJ, 1 }, { 6, TEXT("Pulmonar"), AZU, 1 }, { 4, TEXT("Aurícula der."), AMA, 1 } }, { { 0, TEXT("Ventrículo"), ROJ, 1 }, { 2, TEXT("Aurícula"), AMA, 1 } }, { { 7, TEXT("Calcio"), AMA, 1 }, { 8, TEXT("Troponina"), AZU, 1 }, { 9, TEXT("Cabezas"), ROJ, 1 } }, { { 1, TEXT("Aorta"), AZU, 1 } } };
	if (!G.IsValidIndex(g) || h < 60 * U) return; double lo = 0, hi = 1; const bool rel = g == 4; if (!rel) { lo = 1e9; hi = -1e9; for (const S& s : G[g]) for (int b = 0; b < EB; b++) if (EHay[b]) { lo = FMath::Min(lo, EFas[s.c][b]); hi = FMath::Max(hi, EFas[s.c][b]); } if (hi < lo) return; if (g == 0 || g == 2 || g == 3) lo = 0; if (g == 3) hi = 25; const double pa = hi - lo > 80 ? 40 : hi - lo > 30 ? 20 : 5; lo = FMath::FloorToDouble(lo / pa) * pa; hi = FMath::CeilToDouble(hi / pa) * pa;
		for (double v = lo; v <= hi + .1; v += pa) { const double yy = y + 24 * U + (h - 24 * U) * (1 - (v - lo) / (hi - lo)); H->DrawLine(x + 32 * U, yy, x + w, yy, FLinearColor(1, .8f, .8f, .13f), 1); H->DrawText(Nm(v), SUA, x, yy - 8 * U, F, 12 * U / 15.6); } }
	double lx = x + 32 * U; for (const S& s : G[g]) { H->DrawRect(s.k, lx, y + 6 * U, 12 * U, 4 * U); H->DrawText(s.n, SUA, lx + 16 * U, y - 1 * U, F, 13 * U / 15.6); float a = 0, b = 0; H->GetTextSize(s.n, a, b, F, 13 * U / 15.6); lx += a + 32 * U; }
	const double gx = x + 32 * U, gw = w - 32 * U, gy = y + 24 * U, gh = h - 24 * U; for (const S& s : G[g]) { double a = lo, d = hi; if (rel) { a = 0; d = 1e-6; for (int b = 0; b < EB; b++) if (EHay[b]) d = FMath::Max(d, EFas[s.c][b]); if (s.c != 7) d = 100; else d *= 1.05; } double px = 0, py = 0; bool ya = false; for (int b = 0; b < EB; b += 2) { if (!EHay[b]) { ya = false; continue; } const double X1 = gx + gw * b / (EB - 1), Y1 = gy + gh * (1 - FMath::Clamp((EFas[s.c][b] - a) / (d - a), 0., 1.)); if (ya) H->DrawLine(px, py, X1, Y1, s.k, 2.2 * U); px = X1; py = Y1; ya = true; } }
	const double cx = gx + gw * Ci.t / Ci.T; H->DrawLine(cx, gy, cx, gy + gh, FLinearColor(1, 1, 1, .8f), 1.6 * U); if (y + h + 20 * U < EW.Y) H->DrawText(TEXT("Un latido. La raya blanca es este instante."), SUA, gx, y + h + 6 * U, F, 12 * U / 15.6);
}

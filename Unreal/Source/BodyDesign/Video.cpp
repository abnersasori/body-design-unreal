// Grabadora: lee tomas de un JSON (-VideoBody=archivo), mueve la cámara y manda cada cuadro a ffmpeg sin ventana
#include "Circulacion.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Engine/GameViewportClient.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/TextureRenderTarget2D.h"
#include "GameFramework/HUD.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "HAL/PlatformProcess.h"
#include "Serialization/JsonSerializer.h"
#include "Dom/JsonObject.h"
#include "UnrealClient.h"
#include "RenderingThread.h"
#include "TextureResource.h"
#include "RHICommandList.h"
static const TCHAR* SIS[10] = { TEXT("musculo"), TEXT("hueso"), TEXT("arteria"), TEXT("vena"), TEXT("nervio"), TEXT("viscera"), TEXT("union"), TEXT("fascia"), TEXT("reconstruido"), TEXT("piel") };
static FString Salida, Ffmpeg;
void ACirculacion::VideoInicia()
{
	FString F; if (!FParse::Value(FCommandLine::Get(), TEXT("VideoBody="), F)) return; FString S; TSharedPtr<FJsonObject> J; if (!FFileHelper::LoadFileToString(S, *F) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(S), J)) { UE_LOG(LogTemp, Error, TEXT("BODY no leo %s"), *F); return; }
	Salida = J->GetStringField(TEXT("salida")); Ffmpeg = J->GetStringField(TEXT("ffmpeg"));
	for (const auto& v : J->GetArrayField(TEXT("tomas"))) { const auto o = v->AsObject(); FToma t; t.n = o->GetStringField(TEXT("n")); t.d = o->GetNumberField(TEXT("d")); t.r = o->GetNumberField(TEXT("r")); t.a0 = o->GetNumberField(TEXT("a0")); t.a1 = o->GetNumberField(TEXT("a1")); t.ret = o->GetNumberField(TEXT("ret")); o->TryGetNumberField(TEXT("at"), t.at); o->TryGetNumberField(TEXT("pla"), t.pla); t.sang = o->GetBoolField(TEXT("sang")); t.ang = o->GetBoolField(TEXT("ang")); t.glob = o->GetBoolField(TEXT("glob")); for (int k = 0; k < 2; k++) for (int i = 0; i < 6; i++) t.c[k][i] = o->GetArrayField(k ? TEXT("c1") : TEXT("c0"))[i]->AsNumber(); for (int i = 0; i < 15; i++) t.e[i] = o->GetArrayField(TEXT("e"))[i]->AsNumber(); const TArray<TSharedPtr<FJsonValue>>* Pq; if (o->TryGetArrayField(TEXT("pts"), Pq)) for (const auto& z : *Pq) { const auto& h = z->AsArray(); t.pts.Add(FVector(h[0]->AsNumber(), h[1]->AsNumber(), h[2]->AsNumber())); } To.Add(t); }
	TArray<AActor*> A; for (int i = 0; i < 10; i++) for (int g = 0; g < 2; g++) { UGameplayStatics::GetAllActorsWithTag(this, *FString::Printf(TEXT("%s%d"), g ? TEXT("g") : TEXT("s"), i), A); UStaticMeshComponent* C = A.Num() ? Cast<UStaticMeshComponent>(A[0]->GetRootComponent()) : nullptr; (g ? Fan : Sol).Add(C); if (g) MFan.Add(C ? C->GetMaterial(0) : nullptr); }
	MSang = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Visor/M_sangre.M_sangre")); UGameplayStatics::GetAllActorsWithTag(this, TEXT("coagulo"), A); if (A.Num()) { Coag = A[0]; } 
	FApp::SetUseFixedTimeStep(true); FApp::SetFixedDeltaTime(1. / 30); Video = true; Rapidez = .3; Tk = -1; Cal = 90;
}
static FString NumC(double v) { return FString::Printf(TEXT(",%.3f"), v); }
void ACirculacion::VideoPaso(float Dt)
{
	APlayerController* PC = GetWorld()->GetFirstPlayerController(); if (!PC) return;
	if (!Cam) { if (PC->MyHUD) { PC->MyHUD->Destroy(); PC->MyHUD = nullptr; } ACameraActor* C = GetWorld()->SpawnActor<ACameraActor>(); TArray<AActor*> A; UGameplayStatics::GetAllActorsWithTag(this, TEXT("camara"), A); if (A.Num()) C->GetCameraComponent()->PostProcessSettings = CastChecked<ACameraActor>(A[0])->GetCameraComponent()->PostProcessSettings; C->GetCameraComponent()->SetFieldOfView(42); C->GetCameraComponent()->SetConstraintAspectRatio(false); Cam = C; PC->SetViewTarget(C); PC->bShowMouseCursor = false;
		for (int i = 0; i < 10; i++) { if (Sol[i]) { Sol[i]->SetMaterial(0, LoadObject<UMaterialInterface>(nullptr, *FString::Printf(TEXT("/Game/Visor/M_%s_m.M_%s_m"), SIS[i], SIS[i]))); Sol[i]->SetVisibility(true); } if (Fan[i]) Fan[i]->SetVisibility(true); }
		GetWorld()->GetGameViewport()->OnScreenshotCaptured().AddUObject(this, &ACirculacion::Cuadros); }
	if (Cal > 0) { if (--Cal == 0) { Tk = 0; Tt = 0; Graba = true; } }
	const int32 k = FMath::Max(Tk, 0); if (k >= To.Num()) return; const FToma& t = To[k];
	// La falla se graba cambiando el modelo, no pintando un letrero: se acorta la meseta y el corazon responde solo.
	if (Graba) { if (Tt == 0) { if (t.ret > 0) Retiene(t.ret); if (PlaB <= 0) PlaB = Ci.Mi.dPla; Ci.Mi.dPla = t.pla > 0 ? t.pla : PlaB; } Tt += Dt; }
	const double u = FMath::Clamp(Tt / t.d, 0., 1.), s = u * u * (3 - 2 * u); Rapidez = t.r; const double a = FMath::Lerp(t.a0, t.a1, FMath::Clamp((Tt - t.at) / FMath::Max(t.d - t.at, .01), 0., 1.)); if (a != Ci.grado || (a > 0) != (Ci.isq > 0)) Infarto(a); Dado = t.ang ? FMath::Max(Tt, .001) : 0; Modo = t.glob ? 2 : 1;
	double c[6]; for (int i = 0; i < 6; i++) c[i] = FMath::Lerp(t.c[0][i], t.c[1][i], s); static double Tm = 0; Tm += Dt; // pulso de la mano
	const double m = t.ang ? 0 : 1; const FRotator R(-c[5] + m * (.35 * FMath::Sin(Tm * 1.1) + .18 * FMath::Sin(Tm * 2.7 + 1)), c[4] + m * (.4 * FMath::Sin(Tm * .83 + 2) + .15 * FMath::Sin(Tm * 2.3)), m * .3 * FMath::Sin(Tm * .7)); Cam->SetActorLocationAndRotation(FVector(c[0], c[1], c[2]) - R.Vector() * c[3] + FVector(0, 0, m * c[3] * .002 * FMath::Sin(Tm * 3.1)), R);
	const double w = FMath::Clamp(Tt / .7, 0., 1.); const FToma& b = To[FMath::Max(k - 1, 0)]; TArray<FColor> E; E.SetNum(Org.Num());
	for (int32 i = 0; i < Org.Num(); i++) { const double e1 = t.e[Org[i]], e0 = b.e[Org[i]]; auto so = [](double e) { return e >= 1 && e < 2; }; auto gh = [](double e) { return e >= 2 ? e - 2 : 0.; }; const bool sol = w < .5 ? so(e0) : so(e1); E[i] = FColor(sol ? 255 : 0, FMath::RoundToInt(255 * FMath::Clamp(sol ? 0. : FMath::Lerp(gh(e0), gh(e1), w), 0., 1.)), 0, 255); }
	const int32 N = Org.Num(); FTextureRenderTargetResource* Rs = RTEstado ? RTEstado->GameThread_GetRenderTargetResource() : nullptr;
	static int Av = 0; if (Av++ < 2) UE_LOG(LogTemp, Display, TEXT("BODY estado %d recurso %d tam %d piezas %d primero %d"), RTEstado != nullptr, Rs != nullptr, RTEstado ? RTEstado->SizeX : 0, N, E.Num());
	if (Rs) { ENQUEUE_RENDER_COMMAND(EstadoVideo)([Rs, E = MoveTemp(E), N](FRHICommandListImmediate& L) { FRHITexture* x = Rs->GetRenderTargetTexture(); static int Z = 0; if (Z++ < 2) UE_LOG(LogTemp, Display, TEXT("BODY textura %d %d formato %d"), x ? (int)x->GetSizeX() : -1, N, x ? (int)x->GetFormat() : -1); if (!x || (int32)x->GetSizeX() != N) return; L.Transition(FRHITransitionInfo(x, ERHIAccess::Unknown, ERHIAccess::CopyDest)); L.UpdateTexture2D(x, 0, FUpdateTextureRegion2D(0, 0, 0, 0, N, 1), N * 4, reinterpret_cast<const uint8*>(E.GetData())); L.Transition(FRHITransitionInfo(x, ERHIAccess::CopyDest, ERHIAccess::SRVMask)); }); }
	for (int i : { 2, 8 }) if (Fan[i]) { UMaterialInterface* M = t.sang ? MSang.Get() : MFan[i].Get(); if (Fan[i]->GetMaterial(0) != M) Fan[i]->SetMaterial(0, M); }
	{ static TArray<AActor*> Pa; if (!Pa.Num()) { UGameplayStatics::GetAllActorsWithTag(this, TEXT("suelo"), Pa); TArray<AActor*> B; UGameplayStatics::GetAllActorsWithTag(this, TEXT("patio"), B); Pa.Append(B); } for (AActor* x : Pa) if (x->IsHidden() != t.ang) x->SetActorHiddenInGame(t.ang); }
	if (Coag) { const bool ve = a > 0 && !t.ang; Coag->SetActorHiddenInGame(!ve); const FVector v = Late(Pt[0]); Coag->SetActorLocation(FVector(v.X * 100, v.Z * 100, v.Y * 100)); }
	if (Graba) FScreenshotRequest::RequestScreenshot(false);
}
void ACirculacion::Cuadros(int32 W, int32 H, const TArray<FColor>& C)
{
	if (!Graba || Tk >= To.Num()) return; const FToma& t = To[Tk]; if (!PipeW) { FPlatformProcess::CreatePipe(PipeR, PipeW, true); const FString P = FString::Printf(TEXT("-y -v error -f rawvideo -pix_fmt bgra -s %dx%d -r 30 -i - -c:v libx264 -preset veryfast -crf 12 -pix_fmt yuv420p \"%s/%s.mp4\""), W, H, *Salida, *t.n); Ff = FPlatformProcess::CreateProc(*Ffmpeg, *P, false, true, true, nullptr, 0, nullptr, nullptr, PipeR); Csv = TEXT("t,latido,plv,pao,vi,sis,dia,sv,fe,gc,cap,ai,ap,ad,cerebro,corazon,rinon,digestivo,grado,dvh,dvi,ca,pu,wu,wq,atp,cx,cy,ix,iy,sx,sy,hx,hy,px,py,qx,qy,kx,ky,jx,jy,bx,by,W,H"); for (int i = 0; i < t.pts.Num(); i++) Csv += FString::Printf(TEXT(",z%dx,z%dy"), i, i); Csv += TEXT("\n"); Cuadro = 0; }
	const uint8* D = reinterpret_cast<const uint8*>(C.GetData()); int32 q = 0, n = C.Num() * 4; while (q < n) { int32 z = 0; if (!FPlatformProcess::WritePipe(PipeW, D + q, FMath::Min(n - q, 1 << 20), &z) || z <= 0) { UE_LOG(LogTemp, Error, TEXT("BODY se cortó ffmpeg")); break; } q += z; }
	const auto& m = Ci.ult; const auto& v = Ci.venas; Csv += FString::Printf(TEXT("%.3f"), Tt) + NumC(Ci.t) + NumC(Ci.Plv) + NumC(Ci.P[0]) + NumC(Ci.V) + NumC(m.sis) + NumC(m.dia) + NumC(m.sv) + NumC(m.fe) + NumC(m.gc) + NumC(v.pc) + NumC(v.pla) + NumC(v.pam) + NumC(v.pra) + NumC(Flujo[0]) + NumC(Flujo[1]) + NumC(Flujo[2]) + NumC(Flujo[3]) + NumC(Ci.grado) + NumC(DVh()) + NumC(DVi())
		+ NumC(Ci.Mi.mCa) + NumC(Ci.Mi.mPu) + NumC(m.pot) + NumC(Ci.Mi.Quema(Ci.T)) + NumC(Ci.Mi.latU * Ci.Mi.mus);   // calcio, puentes, vatios utiles, vatios quemados, ATP por latido
	auto U = [](const FVector& x) { return FVector(x.X * 100, x.Z * 100, x.Y * 100); }; const FVector Q[9] = { U(Late(Pt[0])), U(Late(Pt[1])), U(Late(Pt[2])), FVector(1.8, 4, 44.5), FVector(-7.5, 1, 46), FVector(8, 0, 48), FVector(-6, -1, 24), FVector(6, -2, 26), FVector(0, 0, 78) }; const APlayerController* PC = GetWorld()->GetFirstPlayerController(); for (const FVector& x : Q) { FVector2D p(-1, -1); PC->ProjectWorldLocationToScreen(x, p, true); Csv += NumC(p.X) + NumC(p.Y); } Csv += FString::Printf(TEXT(",%d,%d"), W, H); for (const FVector& x : t.pts) { FVector2D p(-1, -1); PC->ProjectWorldLocationToScreen(x, p, true); Csv += NumC(p.X) + NumC(p.Y); } Csv += TEXT("\n");
	Cuadro++; if (Tt >= t.d - 1e-4) { VideoCierra(); Tk++; Tt = 0; if (Tk >= To.Num()) { Graba = false; UE_LOG(LogTemp, Display, TEXT("BODY video listo")); UKismetSystemLibrary::QuitGame(this, nullptr, EQuitPreference::Quit, true); } }
}
void ACirculacion::VideoCierra()
{
	if (!PipeW) return; FPlatformProcess::ClosePipe(nullptr, PipeW); FPlatformProcess::WaitForProc(Ff); FPlatformProcess::ClosePipe(PipeR, nullptr); FPlatformProcess::CloseProc(Ff); PipeW = PipeR = nullptr; FFileHelper::SaveStringToFile(Csv, *(Salida / To[Tk].n + TEXT(".csv"))); UE_LOG(LogTemp, Display, TEXT("BODY toma %s %d cuadros"), *To[Tk].n, Cuadro);
}

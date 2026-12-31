#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Async/Future.h"
#include "Sangre.h"
#include "Musculo.h"
#include "Combustible.h"
#include "Esqueleto.h"
#include "Lesion.h"
#include "Camina.h"
#include "CaminaPesos.h"
#include "Circulacion.generated.h"
class UTextureRenderTarget2D; class UMaterialParameterCollection; class UInstancedStaticMeshComponent; class AHUD; class UFont;
// Corazón y sangre: resuelve la circulación y mueve paredes, color y glóbulos. Modo 0 nada visible, 1 corazón, 2 sangre.
UCLASS(Blueprintable)
class ACirculacion : public AActor
{
	GENERATED_BODY()
public:
	ACirculacion();
	virtual void PostInitializeComponents() override;
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = Body) TObjectPtr<UTextureRenderTarget2D> RTNodos;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = Body) TObjectPtr<UTextureRenderTarget2D> RTImpulso;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = Body) TObjectPtr<UMaterialParameterCollection> Colec;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = Body) TObjectPtr<UInstancedStaticMeshComponent> Globulos;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = Body) int32 Modo = 0;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = Body) double Rapidez = .25;
	UFUNCTION(BlueprintCallable, Category = Body) void PonPulso(double Latidos);
	UFUNCTION(BlueprintCallable, Category = Body) double Pulso();
	UFUNCTION(BlueprintCallable, Category = Body) bool EsArteria(int32 Pieza);
	UFUNCTION(BlueprintCallable, Category = Body) void Tapa(int32 Pieza);
	UFUNCTION(BlueprintCallable, Category = Body) bool HayTapada();
	UFUNCTION(BlueprintCallable, Category = Body) void Destapa();
	UFUNCTION(BlueprintCallable, Category = Body) bool PonElectrodo(FVector Punto);
	UFUNCTION(BlueprintCallable, Category = Body) void NodoSinusal();
	UFUNCTION(BlueprintCallable, Category = Body) FString Dato(int32 Cual);
	UFUNCTION(BlueprintCallable, Category = Body) FString Medida(int32 Pieza);
	UFUNCTION(BlueprintCallable, Category = Body) void Curvas(AHUD* Hud, UFont* Letra, double EscLetra, double X, double Y, double W, double H, int32 Tipo);
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = Body) TObjectPtr<UTextureRenderTarget2D> RTEstado;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = Body) TObjectPtr<UTextureRenderTarget2D> RTOrgano;
	UFUNCTION(BlueprintCallable, Category = Body) void Infarto(double Avance);
	UFUNCTION(BlueprintCallable, Category = Body) void Retiene(double Ml);
	UFUNCTION(BlueprintCallable, Category = Body) void Falla(int32 Cual);
	UFUNCTION(BlueprintCallable, Category = Body) bool EnFalla(int32 Cual);
	UFUNCTION(BlueprintCallable, Category = Body) void Sana();
	UFUNCTION(BlueprintCallable, Category = Body) void Reflejo(bool Encendido);
	UFUNCTION(BlueprintCallable, Category = Body) bool EnReflejo();
	UFUNCTION(BlueprintCallable, Category = Body) void DePie(bool Encendido);
	UFUNCTION(BlueprintCallable, Category = Body) bool EnPie();
	UFUNCTION(BlueprintCallable, Category = Body) void Puntillas(bool Encendido);
	UFUNCTION(BlueprintCallable, Category = Body) bool EnPuntillas();
	UFUNCTION(BlueprintCallable, Category = Body) void PonRitmo(double Veces);
	UFUNCTION(BlueprintCallable, Category = Body) double Ritmo();
	UFUNCTION(BlueprintCallable, Category = Body) void Adelanta(double Segundos);
	// Cuerpo entero: dos piernas y un brazo resueltos por fuerzas, con sus lesiones. Modo 5.
	UFUNCTION(BlueprintCallable, Category = Body) void PonPostura(double Rodilla, double Tronco);
	UFUNCTION(BlueprintCallable, Category = Body) void PonBrazo(double Hombro, double Codo, double Peso);
	UFUNCTION(BlueprintCallable, Category = Body) void Empuja(double Newton, double Segundos);
	UFUNCTION(BlueprintCallable, Category = Body) void PonLesion(int32 Cual, double Gravedad, bool Cosida);
	UFUNCTION(BlueprintCallable, Category = Body) int32 QueLesion();
	UFUNCTION(BlueprintCallable, Category = Body) void PonTrato(int32 Cual);
	UFUNCTION(BlueprintCallable, Category = Body) int32 QueTrato();
	UFUNCTION(BlueprintCallable, Category = Body) void PasanDias(double Dias);
	UFUNCTION(BlueprintCallable, Category = Body) void HazTanda();
	UFUNCTION(BlueprintCallable, Category = Body) FString TextoLesion(int32 Cual);
	UFUNCTION(BlueprintCallable, Category = Body) FVector Sigue();
	UFUNCTION(BlueprintCallable, Category = Body) int32 Lejos();
	// Caminar: la red manda los 16 músculos de las piernas. 0 quieto, 1 sano, 2 derrame sin practicar, 3 derrame después de practicar
	UFUNCTION(BlueprintCallable, Category = Body) void PonMarcha(int32 Cual);
	UFUNCTION(BlueprintCallable, Category = Body) int32 QueMarcha();
	// Modo Estudiar (Estudio.cpp): el recorrido guiado
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = Body) TArray<TObjectPtr<UObject>> EstudioActivos;   // esfera de guía, cilindro, esfera, material de guía, material de filamento
	UFUNCTION(BlueprintCallable, Category = Body) bool EstudioPide();
	UFUNCTION(BlueprintCallable, Category = Body) void EstudioEntra();
	UFUNCTION(BlueprintCallable, Category = Body) void EstudioSale();
	UFUNCTION(BlueprintCallable, Category = Body) bool EstudioFuera();
	UFUNCTION(BlueprintCallable, Category = Body) int32 EstudioPieza(int32 Pieza);
	UFUNCTION(BlueprintCallable, Category = Body) bool EstudioCortado(FVector Punto);
	UFUNCTION(BlueprintCallable, Category = Body) bool EstudioSobre(double X, double Y);
	UFUNCTION(BlueprintCallable, Category = Body) int32 EstudioToca(double Giro);
	UFUNCTION(BlueprintCallable, Category = Body) FVector EstudioCam(int32 Cual);
	UFUNCTION(BlueprintCallable, Category = Body) void EstudioDibuja(AHUD* Hud, UFont* Letra, UFont* Grande, double Esc, double RatonX, double RatonY, bool Clic, int32 Elegida);
private:
	struct FEEt { FString t; FVector p; bool late; }; struct FERuta { int32 col = 0; TArray<FVector> p; TArray<double> a; TArray<TCHAR> f; }; struct FEPes { TArray<FString> txt, ref; TArray<int32> dat; int32 cur = -1, fal = -1; }; struct FEGuia { int32 r; double u, f, h; };
	struct FEPaso { FString t, q, r; int32 col = 0, modo = 0, mundo = 0; bool valv = false; TArray<double> cam, corte, vuela; TMap<int32, uint8> es; TArray<FEEt> et; TArray<FERuta> ru; TArray<FEPes> pes; };
	static constexpr int EB = 240, EC_N = 10; double EFas[EC_N][EB] = {}; bool EHay[EB] = {}; int32 EBin = -1; double EZ[4] = {};
	TArray<FEPaso> EP; TArray<FString> ENom, ELla, EPal, EAnt; TArray<int32> ESis, EPalP, EPieza, ERes, ETie, EVec; TArray<double> ECen, ETam; TArray<FEGuia> EGp; TArray<FIntVector> EHis, EFot; TArray<FVector2D> EGr, EFi; TArray<uint8> ECab, ETro;
	int32 EK = -1, ETab = 0, EAis = -1, ESig = -1, ECambio = 0, EAntF = -1, EVecP = -1, EFk = 0, EFn = 0; bool EDentro = false, EVer = false, EAbre = false, ERot = true, EAuto = false, EFuera = false, EFx = false; double EVue = 0, EDis = 40, EYaw = 0, EPit = 0, EAb = 0, ERap = 0, EAuT = 0, EPla = 0, EU = 1, EPhi = 0, EFt = 0, EFs = 0; FVector ECam = FVector::ZeroVector; FVector2D EW = FVector2D(1600, 900); FVector4 EC = FVector4(0, 0, 0, 1), EPl = FVector4(0, 0, 0, 1); FString EBus;
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> EMun; UPROPERTY() TObjectPtr<UInstancedStaticMeshComponent> EGui; UPROPERTY() TObjectPtr<UInstancedStaticMeshComponent> ECil; UPROPERTY() TObjectPtr<UInstancedStaticMeshComponent> EBol;
	void EstudioLee(); void EstudioPaso(double q, float Dt); double EVal(int32 c) const; FString EDato(int32 c, FString& Nombre) const; bool EFalla(int32 c); void EPon(int32 c, bool on); void EVa(int32 p, bool guarda); void EAplica(int32 cambio); void EAisla(int32 p); void EGuias(double q, bool ver); void EFilam(double sl, bool ver); void ETeclas(class APlayerController* PC); void ECurva(AHUD* H, UFont* F, double x, double y, double w, double h, int32 g);
	bool Lee(); void SubeImpulso(); void SubeNodos(); void MueveGlobulos(double q, const FVector& Ojo, double MetrosPorPixel); int32 Celda(double x, double y, double z) const; FVector Late(FVector v) const; int32 MedioDe(int32 Pieza) const;
	Sangre::FRed Red; Sangre::FCirc Ci; Musculo::FPierna Pi; Combustible::FEnlace Co;
	// El cuerpo entero tiene su propio reparto de combustible: la pantorrilla de Pi y la de Pn son el mismo músculo,
	// así que nunca están los dos en la misma lista. Modo 4 usa Pi; modo 5 usa Pn y el brazo.
	Esqueleto::FPiernas Pn; Esqueleto::FPostura Po; Esqueleto::FBrazo Br; Esqueleto::FMando Ma; Lesion::FCaso Le;
	Combustible::FEnlace Cb; Combustible::FLista Lb; Camina::FPaseo Red_; int32 Marcha = 0; uint32 Intento = 0; double CaeT = 0; FLinearColor PoAn[3] = {}; bool hayAn = false; double Avance = 0, qAntes = 0, PtA[4] = {}; bool hayPt = false; double restoC = 0, empujaT = 0; bool hayC = false; void Cuerpo(double d); void IniciaCuerpo(); void Levanta(); void SubePose(); FVector Centro = FVector::ZeroVector; int32 Puesto = -1; bool Lejos_ = false;
	void Pantorrilla(double d); void CurvasMusculo(AHUD* H, UFont* F, double e, double x, double y, double w, double h, int32 Tipo); Sangre::FElec El; bool Listo = false, Electrodo = false;
	TArray<int32> Of, Li, CI, CA, CM, IM, CG; TArray<FVector3f> X, Tg; TArray<float> Ar, Ep; TArray<TArray<int32>> Hijos; int32 Sitio[8] = {}; double Vol = 97.6, CH = .002, CMx = 1, CLo[3] = {}, CCa[3] = {}; int32 CN[3] = {};
	TArray<int32> Gi; TArray<float> Gf, Gh; TArray<FVector3f> Go; TArray<FQuat> Gq; TArray<FVector> Cx; TArray<bool> Cv; double Entra = 0, Tiempo = 0; FRandomStream Az{ 7 }; TArray<FTransform> Tr; TArray<FLinearColor> Imp; int32 Veces = 0;
	TArray<FVector2D> Curva; TFuture<TArray<FVector2D>> Futuro; bool Pide = true; double Hecho = -1; void Bomba();
	TArray<int32> Org; TArray<float> Isqm; double SInf = 0; int32 Clot = 8; FVector Pt[3]; double Agua = 0; bool Real = false; struct FCampo { int32 h[4] = {}; float lo[3] = {}; TArray<int16> v; }; FCampo Campo[2]; bool Vel3D(const FVector& Cm, FVector& Sale) const; double Flujo[8] = {}, Sano[8] = {}, CapSano = 0; double DVi() const; double DVh() const; void SubeOrganos();
	// Video: tomas en JSON, cámara a mano, cuadros a ffmpeg y estado por cuadro en CSV
	struct FToma { FString n; double d, r, a0, a1, ret; double c[2][6]; double e[15]; bool sang, ang, glob; TArray<FVector> pts; double at = 0; double pla = 0; /* pla: acorta la meseta de la celula, para grabar la falla desde el propio modelo */ }; TArray<FToma> To; double PlaB = 0; int32 Tk = -1; double Tt = 0; int32 Cal = 0, Cuadro = 0; void* PipeW = nullptr; void* PipeR = nullptr; FProcHandle Ff; FString Csv; bool Video = false, Graba = false; double Dado = 0;
	UPROPERTY() TObjectPtr<AActor> Cam; UPROPERTY() TObjectPtr<AActor> Coag; UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Sol; UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Fan; UPROPERTY() TObjectPtr<UMaterialInterface> MSang; UPROPERTY() TArray<TObjectPtr<UMaterialInterface>> MFan;
	void VideoInicia(); void VideoPaso(float Dt); void VideoCierra(); void Cuadros(int32 W, int32 H, const TArray<FColor>& C); double Est0[15] = {};
	struct FMuestra { float t, plv, p[4]; }; TArray<FMuestra> Tz; double Reg[8] = {};
};

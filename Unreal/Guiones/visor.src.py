@'entry self.ReceiveBeginPlay'
def inicio():
    PC = ue('HUD.GetOwningPlayerController', 'pc')
    ue('set PlayerController.bShowMouseCursor', self_=PC, bShowMouseCursor=True)
    PRU = contiene(ue('KismetSystemLibrary.GetCommandLine', 'str'), 'PruebaBody')
    TRZ = contiene(ue('KismetSystemLibrary.GetCommandLine', 'str'), 'TrazaBody')
    ue('KismetSystemLibrary.ExecuteConsoleCommand', Command='DisableAllScreenMessages')
    AAS = ue('GameplayStatics.GetAllActorsWithTag', '[actor]', 'OutActors', Tag=crudo('camara'))
    ue('PlayerController.SetViewTargetWithBlend', self_=PC, NewViewTarget=AAS[0])
    CAMA = AAS[0]
    AAS = ue('GameplayStatics.GetAllActorsWithTag', '[actor]', 'OutActors', Tag=crudo('sangre'))
    with ue('cast Circulacion', Object=AAS[0]) as (AsCirculacion, SA): pass
    for i in range(0, 10):
        AAS = ue('GameplayStatics.GetAllActorsWithTag', '[actor]', 'OutActors', Tag=ue('KismetStringLibrary.Conv_StringToName', 'name', InString='s' + str(i)))
        toma(0)
        AAS = ue('GameplayStatics.GetAllActorsWithTag', '[actor]', 'OutActors', Tag=ue('KismetStringLibrary.Conv_StringToName', 'name', InString='g' + str(i)))
        toma(1)
    CAP[9] = 0
    RODI = 0.0
    TRON = 0.0
    HOMB = 60.0
    CODO = 90.0
    PESO = 5.0
    if ue('Circulacion.EstudioPide', 'bool', self_=SA):
        estudia()
    recalcula()
    LISTO = True

def estudia():
    MODO = 6
    SOLO = -1
    SEL = -1
    GHO = 0.1
    ELE = 0
    HAYE = 0
    VEL = 0.25
    ue('Circulacion.EstudioEntra', self_=SA)
    SUCIO = True

def toma(m_q):
    with ue('cast StaticMeshComponent', Object=ue('Actor.K2_GetRootComponent', 'comp', self_=AAS[0])) as (AsStaticMeshComponent, SMC): pass
    if m_q == 0:
        ue('KismetArrayLibrary.Array_Add', TargetArray=SOL, NewItem=SMC)
    else:
        ue('KismetArrayLibrary.Array_Add', TargetArray=FAN, NewItem=SMC)

def recalcula():
    for i in range(0, NP):
        if HID[i] == 1 and MODO != 5:
            ES[i] = 0
        elif MODO == 6:
            ES[i] = ue('Circulacion.EstudioPieza', 'int', self_=SA, Pieza=i)
        elif MODO == 0 or MODO == 5:
            ES[i] = CAP[TEJ[i]]
        elif MODO == 2:
            ES[i] = 1 if HZ[i] == 1 else 2
        elif MODO == 3:
            ES[i] = 3 if AR[i] == 1 else 2
        elif MODO == 4:
            ES[i] = 1 if MZ[i] == 1 else 2
        elif SOLO == i:
            ES[i] = 1
        else:
            ES[i] = 2
    if MODO == 1 and SOLO < 0:
        for k in range(0, 11):
            if FXS[k] == 1:
                for j in range(FR[k], FR[k + 1]):
                    for i in range(FA[j], FA[j] + FB[j]):
                        if HID[i] == 0:
                            ES[i] = 1
    pinta()

def pinta():
    with ue('KismetRenderingLibrary.BeginDrawCanvasToRenderTarget', TextureRenderTarget=RT) as (Canvas, CV, Context, CX): pass
    a = 0
    for i in range(1, NP + 1):
        q = -1
        if i < NP:
            q = ES[i]
        if q != ES[a]:
            ue('Canvas.K2_DrawTexture', self_=CV, RenderTexture=BLA, ScreenPosition=vec2(a, 0), ScreenSize=vec2(i - a, 1), RenderColor=color(1.0 if ES[a] == 1 else (0.6 if ES[a] == 4 else 0.0), 1.0 if ES[a] == 3 else (GHO if ES[a] == 2 else 0.0), 0.0, 1.0), BlendMode=crudo('BLEND_Opaque'))
            a = i
    if SEL >= 0:
        ue('Canvas.K2_DrawTexture', self_=CV, RenderTexture=BLA, ScreenPosition=vec2(SEL, 0), ScreenSize=vec2(1, 1), RenderColor=color(1.0 if ES[SEL] == 1 else (0.6 if ES[SEL] == 4 else 0.0), 1.0 if ES[SEL] == 3 else (GHO if ES[SEL] == 2 else 0.0), 1.0, 1.0), BlendMode=crudo('BLEND_Opaque'))
    ue('KismetRenderingLibrary.EndDrawCanvasToRenderTarget', Context=CX)
    for i in range(0, 10):
        n1 = 0
        n2 = 0
        for j in range(S0[i], S0[i] + SN[i]):
            if ES[j] == 1 or ES[j] == 4:
                n1 += 1
            elif ES[j] > 1:
                n2 += 1
        ue('SceneComponent.SetVisibility', self_=SOL[i], bNewVisibility=n1 > 0)
        ue('SceneComponent.SetVisibility', self_=FAN[i], bNewVisibility=n2 > 0)
        if SG[i] == 1:
            if MODO == 3:
                ue('PrimitiveComponent.SetMaterial', self_=FAN[i], ElementIndex=0, Material=MSA)
            else:
                ue('PrimitiveComponent.SetMaterial', self_=FAN[i], ElementIndex=0, Material=MGH[i])
        if MODO == 5 and TIR == 1:
            ue('PrimitiveComponent.SetMaterial', self_=SOL[i], ElementIndex=0, Material=MCU[i])
        elif MODO == 5 and TIR == 2:
            ue('PrimitiveComponent.SetMaterial', self_=SOL[i], ElementIndex=0, Material=MCA[i])
        elif n1 == SN[i] and MODO != 6:
            ue('PrimitiveComponent.SetMaterial', self_=SOL[i], ElementIndex=0, Material=MO[i])
        else:
            ue('PrimitiveComponent.SetMaterial', self_=SOL[i], ElementIndex=0, Material=MM[i])

def busca():
    HAL = -1
    with ue('PlayerController.DeprojectScreenPositionToWorld', self_=PC, ScreenX=MX, ScreenY=MY) as (WorldLocation, P0, WorldDirection, P1): pass
    P2 = P0 + P1 * 3000.0
    n1 = 0
    if MODO == 5:
        n1 = 1000
    while n1 < 250:
        n1 += 1
        with ue('KismetSystemLibrary.LineTraceSingle', Start=P0, End=P2, bTraceComplex=True, bIgnoreSelf=True) as (OutHit, HIT, ReturnValue, OK): pass
        if OK:
            with ue('GameplayStatics.FindCollisionUV', Hit=HIT, UVChannel=0) as (UV, UV0): pass
            q = redondea(UV0.x)
            if q >= 0 and q < NP:
                if ES[q] == 1 or ES[q] == 3 or ES[q] == 4:
                    HP = ue('GameplayStatics.BreakHitResult', 'vec', 'Location', Hit=HIT)
                    if MODO != 6 or ES[q] != 1 or not ue('Circulacion.EstudioCortado', 'bool', self_=SA, Punto=HP):
                        HAL = q
                        n1 = 1000
            P0 = ue('GameplayStatics.BreakHitResult', 'vec', 'Location', Hit=HIT) + P1 * 0.01
        else:
            n1 = 1000

def enfoca(f_i):
    OBJ = CEN[f_i]
    DG = max(norma(TAM[f_i]) * 2.1, 5.0)

def suelta():
    if TRZ:
        ue('KismetSystemLibrary.PrintString', InString='BODY suelta boton ' + str(BOT) + ' en ' + str(MX) + ',' + str(MY) + ' movido ' + str(MOV) + ' de ' + str(AN) + 'x' + str(AL) + ' giro ' + str(YG), bPrintToScreen=False)
    if BOT == 1 and MOV < 5.0 * U:
        busca()
        if ELE == 1 and HAL >= 0:
            if ue('Circulacion.PonElectrodo', 'bool', self_=SA, Punto=HP):
                ELE = 0
                HAYE = 1
                PEL = HP
                MSG = ''
            else:
                MSG = 'Ahí no hay ventrículo.'
        if HAL >= 0 and HAL == SEL and AHORA - TCL < 0.45:
            enfoca(HAL)
        TCL = AHORA
        if TRZ:
            ue('KismetSystemLibrary.PrintString', InString='BODY pieza ' + str(HAL), bPrintToScreen=False)
        if HAL != SEL:
            SEL = HAL
            pinta()

def raton():
    with ue('PlayerController.GetMousePosition', self_=PC) as (LocationX, MX2, LocationY, MY2, ReturnValue, OK): pass
    AB1 = ue('PlayerController.IsInputKeyDown', 'bool', self_=PC, Key=crudo('LeftMouseButton'))
    AB2 = ue('PlayerController.IsInputKeyDown', 'bool', self_=PC, Key=crudo('RightMouseButton')) or ue('PlayerController.IsInputKeyDown', 'bool', self_=PC, Key=crudo('MiddleMouseButton'))
    RU = 0
    if ue('PlayerController.WasInputKeyJustPressed', 'bool', self_=PC, Key=crudo('MouseScrollUp')):
        RU = 1
    if ue('PlayerController.WasInputKeyJustPressed', 'bool', self_=PC, Key=crudo('MouseScrollDown')):
        RU = -1
    if ue('PlayerController.WasInputKeyJustPressed', 'bool', self_=PC, Key=crudo('Escape')):
        SEL = -1
        pinta()

def guion():
    RU = 0
    if PASO < len(GT):
        MX2 = GX[PASO] * AN
        MY2 = GY[PASO] * AL
        AB1 = GB[PASO] == 1
        AB2 = GB[PASO] == 2
        TP = TP + DT
        NC = NC + 1
        if NC == 1:
            RU = GR[PASO]
            TP = 0.0
        if TP >= GT[PASO]:
            ue('KismetSystemLibrary.PrintString', InString='BODY paso ' + str(PASO) + ' ' + GN[PASO] + ' | pieza ' + str(SEL) + ' | modo ' + str(MODO) + ' solo ' + str(SOLO) + ' | ms ' + str(TP * 1000.0 / (NC - 1)) + ' | dist ' + str(DI) + ' giro ' + str(YA), bPrintToScreen=False)
            if GF[PASO] == 1:
                ue('KismetSystemLibrary.ExecuteConsoleCommand', Command='Shot showui filename=' + GN[PASO] + '.png')
            PASO += 1
            NC = 0
            TP = 0.0
    else:
        TP = TP + DT
        if TP > 1.5:
            ue('KismetSystemLibrary.QuitGame', SpecificPlayer=PC)

@'entry self.ReceiveTick'
def tic(d_DeltaSeconds):
    DT = d_DeltaSeconds
    AHORA = AHORA + DT
    if LISTO and AN > 10.0:
        if PRU:
            guion()
        else:
            raton()
        DX = MX2 - MX
        DY = MY2 - MY
        MX = MX2
        MY = MY2
        SOBRE = MX < PW or (MODO == 6 and ue('Circulacion.EstudioSobre', 'bool', self_=SA, X=MX, Y=MY)) or (SEL >= 0 and MODO != 6 and MX < PW + 410.0 * U and MY > 88.0 * U and MY < 134.0 * U) or (MODO == 5 and MX > AN - 380.0 * U and MX < AN - 14.0 * U and MY > 14.0 * U and MY < 704.0 * U)
        if (AB1 or AB2) and BOT == 0:
            DX = 0.0
            DY = 0.0
            MOV = 0.0
            if SOBRE:
                BOT = 3
                CLIC = AB1
            else:
                BOT = 1 if AB1 else 2
        if BOT > 0:
            MOV = MOV + fabs(DX) + fabs(DY)
            if BOT == 1 and MOV >= 5.0 * U:
                YG = YG + DX * 0.3 / U
                PG = ue('KismetMathLibrary.FClamp', 'float', Value=PG + DY * 0.25 / U, Min=-85.0, Max=85.0)
            if BOT == 2:
                OBJ = OBJ + DER * (DX * DI * (-0.536) / AL) + ARR * (DY * DI * 0.536 / AL)
            if not (AB1 or AB2):
                suelta()
                BOT = 0
        if TRZ and RU != 0:
            ue('KismetSystemLibrary.PrintString', InString='BODY rueda ' + str(RU), bPrintToScreen=False)
        if MODO == 6:
            estudio()
        if RU != 0 and not SOBRE:
            DG = ue('KismetMathLibrary.FClamp', 'float', Value=DG * (0.86 if RU > 0 else 1.163), Min=2.0, Max=700.0)
        camara()

def estudio():
    n1 = ue('Circulacion.EstudioToca', 'int', self_=SA, Giro=YG)
    if n1 > 0:
        OBJ = ue('Circulacion.EstudioCam', 'vec', self_=SA, Cual=0)
        P3 = ue('Circulacion.EstudioCam', 'vec', self_=SA, Cual=1)
        DG = P3.x
        YG = P3.y
        PG = P3.z
        if n1 == 2:
            CE = OBJ
            DI = DG * 2.4
            YA = YG - 25.0
            PI = PG
            SEL = -1
        recalcula()

def camara():
    KS = min(1.0, DT * 9.0)
    if MODO == 5 and TIR != ue('Circulacion.Lejos', 'int', self_=SA):
        TIR = ue('Circulacion.Lejos', 'int', self_=SA)
        pinta()
    YA = YA + (YG - YA) * KS
    PI = PI + (PG - PI) * KS
    DI = DI + (DG - DI) * KS
    CE = CE + (OBJ + ue('Circulacion.Sigue', 'vec', self_=SA) - CE) * KS
    ROT = ue('KismetMathLibrary.MakeRotator', 'rot', Pitch=0.0 - PI, Yaw=YA, Roll=0.0)
    ADE = ue('KismetMathLibrary.GetForwardVector', 'vec', InRot=ROT)
    DER = ue('KismetMathLibrary.GetRightVector', 'vec', InRot=ROT)
    ARR = ue('KismetMathLibrary.GetUpVector', 'vec', InRot=ROT)
    ue('Actor.K2_SetActorLocationAndRotation', self_=CAMA, NewLocation=CE - ADE * DI - DER * (DI * 0.268 * (PW - (414.0 * U if MODO == 6 else 0.0)) / AL) - ARR * (DI * (0.045 if MODO == 6 else 0.0)), NewRotation=ROT, bTeleport=True)

def caja(b_x, b_y, b_w, b_h, b_c):
    ue('HUD.DrawRect', RectColor=b_c, ScreenX=b_x, ScreenY=b_y, ScreenW=b_w, ScreenH=b_h)

def texto(t_t, t_x, t_y, t_s, t_c):
    ue('HUD.DrawText', Text=t_t, TextColor=t_c, ScreenX=t_x, ScreenY=t_y, Font=FUE, Scale=t_s * U / FB1)

def rotulo(t_t, t_x, t_y, t_s, t_c):
    with ue('HUD.GetTextSize', Text=t_t, Font=FUE, Scale=t_s * U / FB1) as (OutWidth, TW, OutHeight, TH): pass
    caja(t_x - 6.0 * U, t_y - 2.0 * U, TW + 12.0 * U, TH + 4.0 * U, C_FON)
    texto(t_t, t_x, t_y, t_s, t_c)

def titulo(t_t, t_x, t_y, t_s, t_c):
    with ue('HUD.GetTextSize', Text=t_t, Font=FUT, Scale=t_s * U / FB2) as (OutWidth, TW, OutHeight, TH): pass
    caja(t_x - 6.0 * U, t_y - 2.0 * U, TW + 12.0 * U, TH + 4.0 * U, C_FON)
    ue('HUD.DrawText', Text=t_t, TextColor=t_c, ScreenX=t_x, ScreenY=t_y, Font=FUT, Scale=t_s * U / FB2)

def boton(c_t, c_x, c_y, c_w, c_on):
    OK = MX >= c_x and MX < c_x + c_w and MY >= c_y and MY < c_y + 40.0 * U
    PUL = OK and CLIC
    if PUL and TRZ:
        ue('KismetSystemLibrary.PrintString', InString='BODY boton ' + c_t, bPrintToScreen=False)
    caja(c_x, c_y, c_w, 40.0 * U, C_LIN)
    if c_on == 1:
        caja(c_x + U, c_y + U, c_w - 2.0 * U, 38.0 * U, C_ROJ)
        texto(c_t, c_x + 12.0 * U, c_y + 10.0 * U, 15.0, C_FON)
    else:
        if OK:
            caja(c_x + U, c_y + U, c_w - 2.0 * U, 38.0 * U, C_HIT)
        else:
            caja(c_x + U, c_y + U, c_w - 2.0 * U, 38.0 * U, C_FON)
        texto(c_t, c_x + 12.0 * U, c_y + 10.0 * U, 15.0, C_TIN)

def fila(r_t, r_y, r_on, r_c):
    OK = MX >= 8.0 * U and MX < PW - 8.0 * U and MY >= r_y and MY < r_y + 38.0 * U
    PUL = OK and CLIC
    if OK:
        caja(8.0 * U, r_y, PW - 16.0 * U, 38.0 * U, C_HIT)
    caja(20.0 * U, r_y + 10.0 * U, 18.0 * U, 18.0 * U, C_SUA)
    if r_on == 1:
        caja(20.0 * U, r_y + 10.0 * U, 18.0 * U, 18.0 * U, r_c)
        texto(r_t, 52.0 * U, r_y + 9.0 * U, 16.0, C_TIN)
    else:
        caja(21.5 * U, r_y + 11.5 * U, 15.0 * U, 15.0 * U, C_FON)
        texto(r_t, 52.0 * U, r_y + 9.0 * U, 16.0, C_SUA)

@'entry self.ReceiveDrawHUD'
def dibuja(h_SizeX, h_SizeY):
    AN = ue('KismetMathLibrary.Conv_IntToDouble', 'float', InInt=h_SizeX)
    AL = ue('KismetMathLibrary.Conv_IntToDouble', 'float', InInt=h_SizeY)
    U = max(0.72, AL / 1000.0)
    PW = 290.0 * U
    if LISTO:
        SUCIO = False
        if MODO == 6:
            ue('Circulacion.EstudioDibuja', self_=SA, Hud=ue('|Self', 'yo', 'self'), Letra=FUE, Grande=FUT, Esc=U, RatonX=MX, RatonY=MY, Clic=CLIC, Elegida=SEL)
            if ue('Circulacion.EstudioFuera', 'bool', self_=SA):
                ue('Circulacion.EstudioSale', self_=SA)
                reinicia()
        else:
            panel()
            ficha()
        CLIC = False
        if SUCIO:
            recalcula()

def panel():
    caja(0.0, 0.0, PW, AL, C_FON)
    caja(PW, 0.0, U, AL, C_LIN)
    titulo('Body Design', 18.0 * U, 14.0 * U, 26.0, C_TIN)
    boton('Estudiar', 176.0 * U, 12.0 * U, 98.0 * U, 1)
    if PUL:
        estudia()
    boton('Todo junto', 16.0 * U, 58.0 * U, 98.0 * U, 1 if MODO == 0 else 0)
    if PUL:
        MODO = 0
        SUCIO = True
    boton('Rayos X', 118.0 * U, 58.0 * U, 80.0 * U, 1 if MODO == 1 else 0)
    if PUL:
        MODO = 1
        SOLO = -1
        SUCIO = True
    boton('Corazón', 16.0 * U, 104.0 * U, 86.0 * U, 1 if MODO == 2 else 0)
    if PUL:
        MODO = 2
        SOLO = -1
        SEL = -1
        OBJ = vec(1.8, 1.0, 44.5)
        DG = 40.0
        GHO = 0.1
        SUCIO = True
    boton('Sangre', 106.0 * U, 104.0 * U, 78.0 * U, 1 if MODO == 3 else 0)
    if PUL:
        MODO = 3
        SOLO = -1
        GHO = 0.2
        SUCIO = True
    boton('Cuerpo', 202.0 * U, 58.0 * U, 72.0 * U, 1 if MODO == 5 else 0)
    if PUL:
        MODO = 5
        SOLO = -1
        SEL = -1
        OBJ = vec(0.0, 0.0, 5.0)
        DG = 405.0
        YG = 25.0
        PG = 6.0
        GHO = 0.12
        SUCIO = True
    boton('Músculo', 188.0 * U, 104.0 * U, 86.0 * U, 1 if MODO == 4 else 0)
    if PUL:
        MODO = 4
        SOLO = -1
        SEL = -1
        OBJ = vec(0.0, 0.0, -62.0)
        DG = 95.0
        YG = 40.0
        PG = 4.0
        GHO = 0.12
        VEL = 1.0
        ue('set Circulacion.Rapidez', self_=SA, Rapidez=VEL)
        SUCIO = True
    if SUCIO and MODO != 6:
        ue('set Circulacion.Modo', self_=SA, Modo=5 if MODO == 5 else max(0, MODO - 1))
    if MODO == 6:
        pass
    elif MODO == 2:
        latido()
    elif MODO == 3:
        sangre()
    elif MODO == 4:
        musculo()
    elif MODO == 5:
        cuerpo()
    elif MODO == 0:
        for z in range(0, 10):
            fila(CAN[z], (156.0 + z * 40.0) * U, CAP[z], CCO[z])
            if PUL:
                CAP[z] = 1 - CAP[z]
                SUCIO = True
    else:
        for z in range(0, 11):
            fila(FXN[z], (156.0 + z * 40.0) * U, FXS[z] if SOLO < 0 else 0, C_ROJ)
            if PUL:
                if SOLO >= 0:
                    SOLO = -1
                    for i in range(0, 11):
                        FXS[i] = 0
                FXS[z] = 1 - FXS[z]
                SUCIO = True
        transp(610.0)
    boton('Frente', 16.0 * U, AL - 200.0 * U, 122.0 * U, 0)
    if PUL:
        vista(-90.0)
    boton('Espalda', 146.0 * U, AL - 200.0 * U, 128.0 * U, 0)
    if PUL:
        vista(90.0)
    boton('Lado derecho', 16.0 * U, AL - 152.0 * U, 122.0 * U, 0)
    if PUL:
        vista(0.0)
    boton('Lado izquierdo', 146.0 * U, AL - 152.0 * U, 128.0 * U, 0)
    if PUL:
        vista(180.0)
    boton('Volver a empezar', 16.0 * U, AL - 104.0 * U, 258.0 * U, 0)
    if PUL:
        reinicia()
    texto('BodyParts3D, © DBCLS, CC BY 4.0', 16.0 * U, AL - 48.0 * U, 12.0, C_SUA)
    texto('y Human Reference Atlas, CC BY 4.0', 16.0 * U, AL - 30.0 * U, 12.0, C_SUA)

def reinicia():
    for i in range(0, NP):
        HID[i] = 0
    for i in range(0, 10):
        CAP[i] = 1
    CAP[9] = 0
    SOLO = -1
    SEL = -1
    GHO = 0.35
    OBJ = vec(0.0, 0.0, 0.0)
    DG = 390.0
    MODO = 0
    ELE = 0
    HAYE = 0
    MSG = ''
    ue('set Circulacion.Modo', self_=SA, Modo=0)
    ue('Circulacion.Sana', self_=SA)
    ue('Circulacion.NodoSinusal', self_=SA)
    ue('Circulacion.PonPulso', self_=SA, Latidos=70.0)
    vista(-90.0)
    SUCIO = True

def transp(l_y):
    texto('Lo transparente', 18.0 * U, l_y * U, 15.0, C_SUA)
    boton('Menos', 16.0 * U, (l_y + 22.0) * U, 122.0 * U, 0)
    if PUL:
        GHO = max(0.0, GHO - 0.1)
        pinta()
    boton('Más', 146.0 * U, (l_y + 22.0) * U, 128.0 * U, 0)
    if PUL:
        GHO = min(1.0, GHO + 0.1)
        pinta()

def dato(l_k, l_y):
    texto(ue('Circulacion.Dato', 'str', self_=SA, Cual=l_k), 18.0 * U, l_y * U, 15.0, C_TIN)

def ritmo(l_y):
    texto(ue('Circulacion.Dato', 'str', self_=SA, Cual=6), 18.0 * U, (l_y + 10.0) * U, 15.0, C_TIN)
    boton('-', 194.0 * U, l_y * U, 36.0 * U, 0)
    if PUL:
        ue('Circulacion.PonPulso', self_=SA, Latidos=ue('Circulacion.Pulso', 'float', self_=SA) - 5.0)
    boton('+', 238.0 * U, l_y * U, 36.0 * U, 0)
    if PUL:
        ue('Circulacion.PonPulso', self_=SA, Latidos=ue('Circulacion.Pulso', 'float', self_=SA) + 5.0)
    texto(ue('Circulacion.Dato', 'str', self_=SA, Cual=7), 18.0 * U, (l_y + 54.0) * U, 15.0, C_TIN)
    boton('- ', 194.0 * U, (l_y + 44.0) * U, 36.0 * U, 0)
    if PUL:
        VEL = max(0.05, VEL * 0.5)
        ue('set Circulacion.Rapidez', self_=SA, Rapidez=VEL)
    boton('+ ', 238.0 * U, (l_y + 44.0) * U, 36.0 * U, 0)
    if PUL:
        VEL = min(1.0, VEL * 2.0)
        ue('set Circulacion.Rapidez', self_=SA, Rapidez=VEL)

def latido():
    texto('Presión en la aorta', 18.0 * U, 156.0 * U, 15.0, C_SUA)
    titulo(ue('Circulacion.Dato', 'str', self_=SA, Cual=0), 18.0 * U, 176.0 * U, 24.0, C_TIN)
    ue('Circulacion.Curvas', self_=SA, Hud=ue('|Self', 'yo', 'self'), Letra=FUE, EscLetra=U, X=16.0 * U, Y=218.0 * U, W=258.0 * U, H=120.0 * U, Tipo=0)
    texto('Rojo: ventrículo. Azul: aorta.', 18.0 * U, 350.0 * U, 14.0, C_SUA)
    dato(2, 378.0)
    dato(3, 398.0)
    dato(1, 418.0)
    dato(4, 446.0)
    dato(5, 466.0)
    ritmo(482.0)
    boton('Poner electrodo', 16.0 * U, 570.0 * U, 140.0 * U, ELE)
    if PUL:
        ELE = 1 - ELE
        MSG = 'Toca el ventrículo.' if ELE == 1 else ''
    boton('Quitarlo', 164.0 * U, 570.0 * U, 110.0 * U, 0)
    if PUL:
        ELE = 0
        HAYE = 0
        MSG = ''
        ue('Circulacion.NodoSinusal', self_=SA)
    texto(MSG, 18.0 * U, 612.0 * U, 15.0, C_ROJ)
    texto('Provocar una falla', 18.0 * U, 632.0 * U, 15.0, C_SUA)
    boton('Reacciona solo', 16.0 * U, 740.0 * U, 122.0 * U, 1 if ue('Circulacion.EnReflejo', 'bool', self_=SA) else 0)
    if PUL:
        ue('Circulacion.Reflejo', self_=SA, Encendido=not ue('Circulacion.EnReflejo', 'bool', self_=SA))
    boton('Ponerse de pie', 146.0 * U, 740.0 * U, 128.0 * U, 1 if ue('Circulacion.EnPie', 'bool', self_=SA) else 0)
    if PUL:
        ue('Circulacion.DePie', self_=SA, Encendido=not ue('Circulacion.EnPie', 'bool', self_=SA))
    for z in range(0, 4):
        boton(FAL[z], (16.0 + (z % 2) * 130.0) * U, (652.0 + (z // 2) * 44.0) * U, 122.0 * U + (z % 2) * 6.0 * U, 1 if ue('Circulacion.EnFalla', 'bool', self_=SA, Cual=z) else 0)
        if PUL:
            ue('Circulacion.Falla', self_=SA, Cual=z)
    bomba(AN - 380.0 * U)
    cambios(AN - 380.0 * U)
    if HAYE == 1:
        PRJ = ue('HUD.Project', 'vec', Location=PEL)
        caja(PRJ.x - 7.0 * U, PRJ.y - 7.0 * U, 14.0 * U, 14.0 * U, C_FON)
        caja(PRJ.x - 5.0 * U, PRJ.y - 5.0 * U, 10.0 * U, 10.0 * U, CSI[2])

def musculo():
    texto('Pantorrilla: se mueve por sus fibras', 18.0 * U, 156.0 * U, 14.0, C_SUA)
    titulo(ue('Circulacion.Dato', 'str', self_=SA, Cual=60), 18.0 * U, 178.0 * U, 24.0, C_TIN)
    for z in range(0, 10):
        dato(z + 61, 218.0 + z * 22.0)
    boton('De puntillas', 16.0 * U, 452.0 * U, 122.0 * U, 1 if ue('Circulacion.EnPuntillas', 'bool', self_=SA) else 0)
    if PUL:
        ue('Circulacion.Puntillas', self_=SA, Encendido=not ue('Circulacion.EnPuntillas', 'bool', self_=SA))
    boton('Ponerse de pie', 146.0 * U, 452.0 * U, 128.0 * U, 1 if ue('Circulacion.EnPie', 'bool', self_=SA) else 0)
    if PUL:
        ue('Circulacion.DePie', self_=SA, Encendido=not ue('Circulacion.EnPie', 'bool', self_=SA))
    texto(ue('Circulacion.Dato', 'str', self_=SA, Cual=71), 18.0 * U, 512.0 * U, 14.0, C_TIN)
    boton('-', 194.0 * U, 502.0 * U, 36.0 * U, 0)
    if PUL:
        ue('Circulacion.PonRitmo', self_=SA, Veces=ue('Circulacion.Ritmo', 'float', self_=SA) - 5.0)
    boton('+', 238.0 * U, 502.0 * U, 36.0 * U, 0)
    if PUL:
        ue('Circulacion.PonRitmo', self_=SA, Veces=ue('Circulacion.Ritmo', 'float', self_=SA) + 5.0)
    texto('En el corazón y la aorta', 18.0 * U, 560.0 * U, 15.0, C_SUA)
    dato(0, 582.0)
    dato(48, 604.0)
    dato(1, 626.0)
    dato(50, 648.0)
    transp(690.0)
    P2 = vec(AN - 380.0 * U, 0.0, 0.0)
    caja(P2.x, 14.0 * U, 366.0 * U, 640.0 * U, C_FON)
    titulo('Las neuronas mandan', P2.x + 16.0 * U, 24.0 * U, 20.0, C_TIN)
    ue('Circulacion.Curvas', self_=SA, Hud=ue('|Self', 'yo', 'self'), Letra=FUE, EscLetra=U, X=P2.x + 16.0 * U, Y=60.0 * U, W=334.0 * U, H=210.0 * U, Tipo=3)
    texto('Cada raya es un pulso eléctrico. Últimos 2 segundos.', P2.x + 16.0 * U, 278.0 * U, 13.0, C_SUA)
    titulo('Las fibras se comprimen', P2.x + 16.0 * U, 310.0 * U, 20.0, C_TIN)
    ue('Circulacion.Curvas', self_=SA, Hud=ue('|Self', 'yo', 'self'), Letra=FUE, EscLetra=U, X=P2.x + 16.0 * U, Y=346.0 * U, W=334.0 * U, H=210.0 * U, Tipo=4)
    texto('Rojo: gemelo. Se cansa antes.', P2.x + 16.0 * U, 566.0 * U, 14.0, CSI[0])
    texto('Naranja: sóleo. Aguanta más.', P2.x + 16.0 * U, 588.0 * U, 14.0, CSI[1])
    texto('Azul: tibial. Levanta la punta y frena.', P2.x + 16.0 * U, 610.0 * U, 14.0, CSI[2])

def cuerpo():
    texto(ue('Circulacion.Dato', 'str', self_=SA, Cual=88), 18.0 * U, 150.0 * U, 14.0, C_SUA)
    titulo(ue('Circulacion.Dato', 'str', self_=SA, Cual=72), 18.0 * U, 172.0 * U, 17.0, C_TIN)
    for z in range(0, 7):
        dato(z + 73, 206.0 + z * 22.0)
    texto('Doblar la rodilla', 18.0 * U, 366.0 * U, 14.0, C_SUA)
    boton('-', 194.0 * U, 358.0 * U, 36.0 * U, 0)
    if PUL:
        RODI = RODI - 10.0
        if RODI < 0.0:
            RODI = 0.0
        ue('Circulacion.PonPostura', self_=SA, Rodilla=RODI, Tronco=TRON)
    boton('+', 238.0 * U, 358.0 * U, 36.0 * U, 0)
    if PUL:
        RODI = RODI + 10.0
        if RODI > 100.0:
            RODI = 100.0
        ue('Circulacion.PonPostura', self_=SA, Rodilla=RODI, Tronco=TRON)
    boton('Empujón de 60 N', 16.0 * U, 404.0 * U, 150.0 * U, 0)
    if PUL:
        ue('Circulacion.Empuja', self_=SA, Newton=60.0, Segundos=0.4)
    titulo(ue('Circulacion.Dato', 'str', self_=SA, Cual=80), 18.0 * U, 454.0 * U, 17.0, C_TIN)
    dato(81, 486.0)
    dato(82, 508.0)
    dato(83, 530.0)
    texto('Peso en la mano', 18.0 * U, 562.0 * U, 14.0, C_SUA)
    boton('-', 194.0 * U, 554.0 * U, 36.0 * U, 0)
    if PUL:
        PESO = PESO - 2.5
        if PESO < 0.0:
            PESO = 0.0
        ue('Circulacion.PonBrazo', self_=SA, Hombro=HOMB, Codo=CODO, Peso=PESO)
    boton('+', 238.0 * U, 554.0 * U, 36.0 * U, 0)
    if PUL:
        PESO = PESO + 2.5
        if PESO > 20.0:
            PESO = 20.0
        ue('Circulacion.PonBrazo', self_=SA, Hombro=HOMB, Codo=CODO, Peso=PESO)
    transp(610.0)
    P3 = vec(AN - 380.0 * U, 0.0, 0.0)
    caja(P3.x, 14.0 * U, 366.0 * U, 690.0 * U, C_FON)
    titulo('Lesión y recuperación', P3.x + 16.0 * U, 24.0 * U, 20.0, C_TIN)
    texto(ue('Circulacion.Dato', 'str', self_=SA, Cual=84), P3.x + 16.0 * U, 60.0 * U, 15.0, C_TIN)
    texto(ue('Circulacion.Dato', 'str', self_=SA, Cual=85), P3.x + 16.0 * U, 82.0 * U, 14.0, C_SUA)
    texto(ue('Circulacion.Dato', 'str', self_=SA, Cual=86), P3.x + 16.0 * U, 110.0 * U, 14.0, C_SUA)
    texto(ue('Circulacion.Dato', 'str', self_=SA, Cual=87), P3.x + 16.0 * U, 132.0 * U, 14.0, C_SUA)
    for z in range(0, 3):
        texto(ue('Circulacion.TextoLesion', 'str', self_=SA, Cual=-1 - z), P3.x + 16.0 * U, (166.0 + z * 20.0) * U, 14.0, C_SUA)
    boton('Otra lesión', 16.0 * U, 706.0 * U, 118.0 * U, 0)
    if PUL:
        LES = ue('Circulacion.QueLesion', 'int', self_=SA) + 1
        if LES > 6:
            LES = 0
        ue('Circulacion.PonLesion', self_=SA, Cual=LES, Gravedad=0.6, Cosida=False)
    boton('Otro trato', 142.0 * U, 706.0 * U, 118.0 * U, 0)
    if PUL:
        TRA = ue('Circulacion.QueTrato', 'int', self_=SA) + 1
        if TRA > 6:
            TRA = 0
        ue('Circulacion.PonTrato', self_=SA, Cual=TRA)
    boton('Pasa una semana', 16.0 * U, 752.0 * U, 150.0 * U, 0)
    if PUL:
        ue('Circulacion.PasanDias', self_=SA, Dias=7.0)
    boton('Tanda', 174.0 * U, 752.0 * U, 86.0 * U, 0)
    if PUL:
        ue('Circulacion.HazTanda', self_=SA)
    texto('Un tratamiento equivocado empeora los números.', P3.x + 16.0 * U, 236.0 * U, 13.0, C_SUA)
    titulo('Caminar', P3.x + 16.0 * U, 272.0 * U, 20.0, C_TIN)
    MAR = ue('Circulacion.QueMarcha', 'int', self_=SA)
    for z in range(0, 4):
        boton(PAS[z], P3.x + (16.0 + (z % 2) * 170.0) * U, (308.0 + (z // 2) * 46.0) * U, 162.0 * U, 1 if MAR == z else 0)
        if PUL:
            ue('Circulacion.PonMarcha', self_=SA, Cual=z)
    for z in range(0, 4):
        texto(ue('Circulacion.Dato', 'str', self_=SA, Cual=89 + z), P3.x + 16.0 * U, (408.0 + z * 21.0) * U, 14.0, C_TIN)
    ue('Circulacion.Curvas', self_=SA, Hud=ue('|Self', 'yo', 'self'), Letra=FUE, EscLetra=U, X=P3.x + 16.0 * U, Y=502.0 * U, W=334.0 * U, H=170.0 * U, Tipo=5)
    texto('Fuerza de cada músculo. Naranja: más fuerza.', P3.x + 16.0 * U, 678.0 * U, 13.0, C_SUA)

def bomba(b_x):
    P2 = vec(b_x, 0.0, 0.0)
    caja(P2.x, 14.0 * U, 366.0 * U, 392.0 * U, C_FON)
    titulo('El corazón como bomba', P2.x + 16.0 * U, 24.0 * U, 20.0, C_TIN)
    ue('Circulacion.Curvas', self_=SA, Hud=ue('|Self', 'yo', 'self'), Letra=FUE, EscLetra=U, X=P2.x + 14.0 * U, Y=64.0 * U, W=336.0 * U, H=170.0 * U, Tipo=2)
    texto('Presión (mmHg) según el flujo (litros por minuto)', P2.x + 16.0 * U, 238.0 * U, 13.0, C_SUA)
    texto('Rojo: lo que puede la bomba.', P2.x + 16.0 * U, 260.0 * U, 14.0, CSI[0])
    texto('Azul: lo que piden las arterias.', P2.x + 16.0 * U, 280.0 * U, 14.0, CSI[2])
    for z in range(0, 4):
        texto(ue('Circulacion.Dato', 'str', self_=SA, Cual=33 - z), P2.x + 16.0 * U, (306.0 + z * 20.0) * U, 15.0, C_TIN)
    texto(ue('Circulacion.Dato', 'str', self_=SA, Cual=34), P2.x + 16.0 * U, 384.0 * U, 14.0, C_ROJ)

def cambios(b_x):
    P3 = vec(b_x, 0.0, 0.0)
    caja(P3.x, 416.0 * U, 366.0 * U, 278.0 * U, C_FON)
    titulo('Qué cambió en el cuerpo', P3.x + 16.0 * U, 426.0 * U, 20.0, C_TIN)
    for z in range(0, 6):
        texto(ue('Circulacion.Dato', 'str', self_=SA, Cual=40 + z), P3.x + 16.0 * U, (462.0 + z * 22.0) * U, 15.0, C_TIN)
    texto(ue('Circulacion.Dato', 'str', self_=SA, Cual=47), P3.x + 16.0 * U, 594.0 * U, 15.0, CSI[1])
    texto(ue('Circulacion.Dato', 'str', self_=SA, Cual=46), P3.x + 16.0 * U, 616.0 * U, 15.0, CSI[1])
    texto(ue('Circulacion.Dato', 'str', self_=SA, Cual=49), P3.x + 16.0 * U, 638.0 * U, 15.0, CSI[1])
    texto(ue('Circulacion.Dato', 'str', self_=SA, Cual=50), P3.x + 16.0 * U, 660.0 * U, 15.0, CSI[3])

def sangre():
    texto('El corazón mueve', 18.0 * U, 156.0 * U, 15.0, C_SUA)
    titulo(ue('Circulacion.Dato', 'str', self_=SA, Cual=1), 18.0 * U, 176.0 * U, 20.0, C_TIN)
    ue('Circulacion.Curvas', self_=SA, Hud=ue('|Self', 'yo', 'self'), Letra=FUE, EscLetra=U, X=16.0 * U, Y=212.0 * U, W=258.0 * U, H=100.0 * U, Tipo=1)
    for z in range(0, 4):
        caja(20.0 * U, (328.0 + z * 20.0) * U, 12.0 * U, 12.0 * U, CSI[z])
        texto(SIT[z], 40.0 * U, (324.0 + z * 20.0) * U, 15.0, C_TIN)
        texto(ue('Circulacion.Dato', 'str', self_=SA, Cual=z + 10), 206.0 * U, (324.0 + z * 20.0) * U, 15.0, C_TIN)
    ritmo(410.0)
    texto('Adónde va la sangre', 18.0 * U, 506.0 * U, 15.0, C_SUA)
    for z in range(0, 4):
        dato(z + 20, 528.0 + z * 20.0)
        texto(ue('Circulacion.Dato', 'str', self_=SA, Cual=z + 24), 150.0 * U, (528.0 + z * 20.0) * U, 15.0, C_TIN)
    if ue('Circulacion.HayTapada', 'bool', self_=SA):
        boton('Destapar la arteria', 16.0 * U, 620.0 * U, 258.0 * U, 1)
        if PUL:
            ue('Circulacion.Destapa', self_=SA)
    else:
        boton('Tapar la arteria elegida', 16.0 * U, 620.0 * U, 258.0 * U, 0)
        if PUL and SEL >= 0:
            ue('Circulacion.Tapa', self_=SA, Pieza=SEL)
    transp(672.0)

def vista(v_a):
    YG = v_a
    PG = 0.0
    if SEL < 0:
        OBJ = vec(0.0, 0.0, 0.0)
        DG = 390.0

def ficha():
    if SEL >= 0:
        titulo(NOM[SEL], PW + 18.0 * U, 14.0 * U, 28.0, C_TIN)
        rotulo(CAN1[TEJ[SEL]] + '. ' + dec(TAM[SEL].x) + ' × ' + dec(TAM[SEL].z) + ' × ' + dec(TAM[SEL].y) + ' cm (ancho, alto, fondo)', PW + 18.0 * U, 54.0 * U, 16.0, C_SUA)
        if MODO == 3:
            rotulo(ue('Circulacion.Medida', 'str', self_=SA, Pieza=SEL), PW + 18.0 * U, 144.0 * U, 18.0, C_TIN)
        boton('Acercar', PW + 18.0 * U, 92.0 * U, 90.0 * U, 0)
        if PUL:
            enfoca(SEL)
        boton('Rayos X de esta pieza', PW + 116.0 * U, 92.0 * U, 190.0 * U, 1 if MODO == 1 and SOLO == SEL else 0)
        if PUL:
            if MODO == 1 and SOLO == SEL:
                MODO = 0
                SOLO = -1
            else:
                MODO = 1
                SOLO = SEL
            SUCIO = True
        boton('Ocultar', PW + 314.0 * U, 92.0 * U, 90.0 * U, 0)
        if PUL:
            HID[SEL] = 1
            SEL = -1
            SUCIO = True
    else:
        titulo(TIT[MODO], PW + 18.0 * U, 14.0 * U, 28.0, C_TIN)
        rotulo(EXP[MODO], PW + 18.0 * U, 54.0 * U, 16.0, C_SUA)
    rotulo('Arrastra para girar. Botón derecho para mover. Rueda para acercar. Doble clic para ir a la pieza.', PW + 18.0 * U, AL - 32.0 * U, 14.0, C_SUA)

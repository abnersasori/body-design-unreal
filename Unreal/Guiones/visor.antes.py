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
    for i in range(0, 10):
        AAS = ue('GameplayStatics.GetAllActorsWithTag', '[actor]', 'OutActors', Tag=ue('KismetStringLibrary.Conv_StringToName', 'name', InString='s' + str(i)))
        toma(0)
        AAS = ue('GameplayStatics.GetAllActorsWithTag', '[actor]', 'OutActors', Tag=ue('KismetStringLibrary.Conv_StringToName', 'name', InString='g' + str(i)))
        toma(1)
    CAP[9] = 0
    recalcula()
    LISTO = True

def toma(m_q):
    with ue('cast StaticMeshComponent', Object=ue('Actor.K2_GetRootComponent', 'comp', self_=AAS[0])) as (AsStaticMeshComponent, SMC): pass
    if m_q == 0:
        ue('KismetArrayLibrary.Array_Add', TargetArray=SOL, NewItem=SMC)
    else:
        ue('KismetArrayLibrary.Array_Add', TargetArray=FAN, NewItem=SMC)

def recalcula():
    for i in range(0, NP):
        if HID[i] == 1:
            ES[i] = 0
        elif MODO == 0:
            ES[i] = CAP[TEJ[i]]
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
            ue('Canvas.K2_DrawTexture', self_=CV, RenderTexture=BLA, ScreenPosition=vec2(a, 0), ScreenSize=vec2(i - a, 1), RenderColor=color(1.0 if ES[a] == 1 else 0.0, GHO if ES[a] == 2 else 0.0, 0.0, 1.0), BlendMode=crudo('BLEND_Opaque'))
            a = i
    if SEL >= 0:
        ue('Canvas.K2_DrawTexture', self_=CV, RenderTexture=BLA, ScreenPosition=vec2(SEL, 0), ScreenSize=vec2(1, 1), RenderColor=color(1.0 if ES[SEL] == 1 else 0.0, GHO if ES[SEL] == 2 else 0.0, 1.0, 1.0), BlendMode=crudo('BLEND_Opaque'))
    ue('KismetRenderingLibrary.EndDrawCanvasToRenderTarget', Context=CX)
    for i in range(0, 10):
        n1 = 0
        n2 = 0
        for j in range(S0[i], S0[i] + SN[i]):
            if ES[j] == 1:
                n1 += 1
            elif ES[j] == 2:
                n2 += 1
        ue('SceneComponent.SetVisibility', self_=SOL[i], bNewVisibility=n1 > 0)
        ue('SceneComponent.SetVisibility', self_=FAN[i], bNewVisibility=n2 > 0)
        if n1 == SN[i]:
            ue('PrimitiveComponent.SetMaterial', self_=SOL[i], ElementIndex=0, Material=MO[i])
        else:
            ue('PrimitiveComponent.SetMaterial', self_=SOL[i], ElementIndex=0, Material=MM[i])

def busca():
    HAL = -1
    with ue('PlayerController.DeprojectScreenPositionToWorld', self_=PC, ScreenX=MX, ScreenY=MY) as (WorldLocation, P0, WorldDirection, P1): pass
    P2 = P0 + P1 * 3000.0
    n1 = 0
    while n1 < 250:
        n1 += 1
        with ue('KismetSystemLibrary.LineTraceSingle', Start=P0, End=P2, bTraceComplex=True, bIgnoreSelf=True) as (OutHit, HIT, ReturnValue, OK): pass
        if OK:
            with ue('GameplayStatics.FindCollisionUV', Hit=HIT, UVChannel=0) as (UV, UV0): pass
            q = redondea(UV0.x)
            if q >= 0 and q < NP:
                if ES[q] == 1:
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
        SOBRE = MX < PW or (SEL >= 0 and MX < PW + 410.0 * U and MY > 88.0 * U and MY < 134.0 * U)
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
        if RU != 0 and not SOBRE:
            DG = ue('KismetMathLibrary.FClamp', 'float', Value=DG * (0.86 if RU > 0 else 1.163), Min=2.0, Max=700.0)
        camara()

def camara():
    KS = min(1.0, DT * 9.0)
    YA = YA + (YG - YA) * KS
    PI = PI + (PG - PI) * KS
    DI = DI + (DG - DI) * KS
    CE = CE + (OBJ - CE) * KS
    ROT = ue('KismetMathLibrary.MakeRotator', 'rot', Pitch=0.0 - PI, Yaw=YA, Roll=0.0)
    ADE = ue('KismetMathLibrary.GetForwardVector', 'vec', InRot=ROT)
    DER = ue('KismetMathLibrary.GetRightVector', 'vec', InRot=ROT)
    ARR = ue('KismetMathLibrary.GetUpVector', 'vec', InRot=ROT)
    ue('Actor.K2_SetActorLocationAndRotation', self_=CAMA, NewLocation=CE - ADE * DI - DER * (DI * 0.268 * PW / AL), NewRotation=ROT, bTeleport=True)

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
        panel()
        ficha()
        CLIC = False
        if SUCIO:
            recalcula()

def panel():
    caja(0.0, 0.0, PW, AL, C_FON)
    caja(PW, 0.0, U, AL, C_LIN)
    titulo('Body Design', 18.0 * U, 14.0 * U, 26.0, C_TIN)
    boton('Todo junto', 16.0 * U, 58.0 * U, 122.0 * U, 1 - MODO)
    if PUL:
        MODO = 0
        SUCIO = True
    boton('Rayos X', 146.0 * U, 58.0 * U, 128.0 * U, MODO)
    if PUL:
        MODO = 1
        SOLO = -1
        SUCIO = True
    if MODO == 0:
        for z in range(0, 10):
            fila(CAN[z], (112.0 + z * 40.0) * U, CAP[z], CCO[z])
            if PUL:
                CAP[z] = 1 - CAP[z]
                SUCIO = True
    else:
        for z in range(0, 11):
            fila(FXN[z], (112.0 + z * 40.0) * U, FXS[z] if SOLO < 0 else 0, C_ROJ)
            if PUL:
                if SOLO >= 0:
                    SOLO = -1
                    for i in range(0, 11):
                        FXS[i] = 0
                FXS[z] = 1 - FXS[z]
                SUCIO = True
        texto('Lo transparente', 18.0 * U, 566.0 * U, 15.0, C_SUA)
        boton('Menos', 16.0 * U, 590.0 * U, 122.0 * U, 0)
        if PUL:
            GHO = max(0.0, GHO - 0.1)
            pinta()
        boton('Más', 146.0 * U, 590.0 * U, 128.0 * U, 0)
        if PUL:
            GHO = min(1.0, GHO + 0.1)
            pinta()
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
        vista(-90.0)
        SUCIO = True
    texto('BodyParts3D, © DBCLS, CC BY 4.0', 16.0 * U, AL - 48.0 * U, 12.0, C_SUA)
    texto('y Human Reference Atlas, CC BY 4.0', 16.0 * U, AL - 30.0 * U, 12.0, C_SUA)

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
        titulo('Todo en su sitio' if MODO == 0 else 'Rayos X', PW + 18.0 * U, 14.0 * U, 28.0, C_TIN)
        rotulo('Toca una pieza para saber qué es.' if MODO == 0 else 'Elige los sistemas que quieres ver enteros. Lo demás queda transparente.', PW + 18.0 * U, 54.0 * U, 16.0, C_SUA)
    rotulo('Arrastra para girar. Botón derecho para mover. Rueda para acercar. Doble clic para ir a la pieza.', PW + 18.0 * U, AL - 32.0 * U, 14.0, C_SUA)

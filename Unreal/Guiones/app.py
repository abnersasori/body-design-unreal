# Crea el Blueprint del visor (a partir de visor.src.py), el modo de juego y el nivel
import unreal, json, sys, os, importlib, traceback
sys.path.insert(0, D); import bp; importlib.reload(bp)
B, EL, EA = bp.B, unreal.EditorAssetLibrary, unreal.get_editor_subsystem(unreal.EditorActorSubsystem); LS = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
J = json.load(open(D + 'datos.json', encoding='utf8')); NP = len(J['nom']); O = ' Object Reference'
F = 'float'; I = 'int'; V = {}
def dec(t, s): V.update({k: t for k in s.split()})
dec('PlayerController' + O, 'PC'); dec('[Actor' + O + ']', 'AAS'); dec('Actor' + O, 'CAMA'); dec('StaticMeshComponent' + O, 'SMC'); dec('[StaticMeshComponent' + O + ']', 'SOL FAN'); dec('[MaterialInterface' + O + ']', 'MO MM MCU MCA')
dec('TextureRenderTarget2D' + O, 'RT'); dec('Texture2D' + O, 'BLA'); dec('Font' + O, 'FUE FUT'); dec('Canvas' + O, 'CV'); dec('DrawToRenderTargetContext Structure', 'CX'); dec('hit', 'HIT'); dec('Rotator Structure', 'ROT')
dec('bool', 'PRU TRZ LISTO OK SOBRE CLIC PUL SUCIO AB1 AB2'); dec('[int]', 'ES HID TEJ CAP FXS FR FA FB S0 SN GB GR GF'); dec('[float]', 'GX GY GT'); dec('[str]', 'NOM CAN CAN1 FXN GN'); dec('[vec]', 'CEN TAM'); dec('[color]', 'CCO')
dec(I, 'NP i j k z a q n1 n2 m_q f_i MODO SOLO SEL HAL BOT RU PASO NC c_on r_on h_SizeX h_SizeY'); dec(F, 'd_DeltaSeconds DT AHORA MX MY MX2 MY2 DX DY MOV TCL TP AN AL U PW YA YG PI PG DI DG KS GHO FB1 FB2 TW TH b_x b_y b_w b_h t_x t_y t_s c_x c_y c_w r_y v_a')
dec('vec', 'P0 P1 P2 OBJ CE ADE DER ARR'); dec('vec2', 'UV0'); dec('color', 'b_c t_c r_c C_FON C_TIN C_SUA C_LIN C_ROJ C_HIT'); dec('str', 't_t c_t r_t')
dec('Circulacion' + O, 'SA'); dec('[int]', 'HZ AR SG MZ'); dec(I, 'ELE HAYE l_k MAR'); dec('MaterialInterface' + O, 'MSA'); dec('[MaterialInterface' + O + ']', 'MGH'); dec('vec', 'HP PEL PRJ P3'); dec('str', 'MSG'); dec('[str]', 'SIT TIT EXP FAL PAS'); dec(F, 'VEL'); dec(F, 'l_y'); dec('[color]', 'CSI')
dec(F, 'RODI TRON HOMB CODO PESO'); dec(I, 'LES TRA TIR')   # el cuerpo entero: postura, brazo y lesion
PZ = json.load(open(D + '../Fuente/piezas.json', encoding='utf8'))
def nodos():
    import struct; d = open(D + '../Content/Datos/vivo.bin', 'rb').read(); m = struct.unpack('<I', d[:4])[0]; S = json.loads(d[4:4 + m]); o, n = S['ar']['of']; f = struct.unpack('<%di' % n, d[4 + m + o:4 + m + o + 4 * n]); return [int(f[i + 1] > f[i]) for i in range(n - 1)]
def nivel():
    r = '/Game/Visor/Nivel'
    if EL.does_asset_exist(r): LS.load_level(r); EA.destroy_actors([a for a in EA.get_all_level_actors() if not isinstance(a, unreal.WorldSettings)])
    else: LS.new_level(r); EA.destroy_actors(EA.get_all_level_actors())
    MA = json.load(open(D + 'mallas.json'))
    for i, s in enumerate(J['sis']):
        for t in 'sg':
            a = EA.spawn_actor_from_object(unreal.load_asset(MA[s]), unreal.Vector(0, 0, 0)); a.set_actor_label(t + '_' + s); a.set_editor_property('tags', [t + str(i)]); c = a.static_mesh_component; c.set_mobility(unreal.ComponentMobility.MOVABLE)
            c.set_material(0, unreal.load_asset('/Game/Visor/M_%s%s' % (s, '' if t == 's' else '_x')))
            if t == 'g': c.set_editor_property('disallow_nanite', True); c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); c.set_cast_shadow(False); c.set_visibility(False)
            else: c.set_collision_profile_name('BlockAll')
    A = unreal.load_asset; a = EA.spawn_actor_from_class(unreal.Circulacion, unreal.Vector(0, 0, 0)); a.set_actor_label('sangre'); a.set_editor_property('tags', ['sangre']); a.set_editor_property('rt_nodos', A('/Game/Visor/RT_nodos')); a.set_editor_property('rt_impulso', A('/Game/Visor/RT_impulso')); a.set_editor_property('colec', A('/Game/Visor/MPC_vivo'))
    a.set_editor_property('rt_estado', A('/Game/Visor/RT_estado')); a.set_editor_property('rt_organo', A('/Game/Visor/RT_organo')); c = a.get_editor_property('globulos'); c.set_static_mesh(A(json.load(open(D + 'globulo.json')))); c.set_material(0, A('/Game/Visor/M_globulo')); c.set_mobility(unreal.ComponentMobility.MOVABLE)
    a = [x for x in EA.get_all_level_actors() if x.get_actor_label() == 'sangre'][0]; a.set_editor_property('estudio_activos', [A(json.load(open(D + 'globulo.json'))), A('/Engine/BasicShapes/Cylinder'), A('/Engine/BasicShapes/Sphere'), A('/Game/Visor/M_guia'), A('/Game/Visor/M_fibra')])
    ME = json.load(open(D + '../Estudio/mallas.json'))
    for n, m in (('valvas', 'M_valva'), ('celula', 'M_celula'), ('dentro', 'M_celula')):   # modo Estudiar
        a = EA.spawn_actor_from_object(A(ME[n]), unreal.Vector(0, 0, 0 if n == 'valvas' else 20)); a.set_actor_label('est_' + n); a.set_editor_property('tags', ['est_' + n]); c = a.static_mesh_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_material(0, A('/Game/Visor/' + m)); c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); c.set_visibility(False)
    G = lambda p: (-p[1], p[0], p[2])
    def luz(pos, mira, inten, col, w, h, som=True):
        pos, mira = G(pos), G(mira); a = EA.spawn_actor_from_class(unreal.RectLight, unreal.Vector(*pos)); a.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(unreal.Vector(*pos), unreal.Vector(*mira)), False); c = a.rect_light_component; c.set_mobility(unreal.ComponentMobility.MOVABLE)
        for k, x in (('intensity_units', unreal.LightUnits.CANDELAS), ('intensity', inten), ('light_color', unreal.Color(col[2], col[1], col[0], 255)), ('source_width', w), ('source_height', h), ('attenuation_radius', 1500), ('cast_shadows', som),
            ('specular_scale', .45), ('contact_shadow_length', .03 if som else 0.), ('contact_shadow_length_in_ws', False)): c.set_editor_property(k, x)
    # Lámpara de quirófano: una fuente ancha y cercana da sombras blandas y el reflejo se reparte en vez de quemar un punto.
    luz((230, 160, 190), (0, 0, 20), 68, (255, 240, 228), 110, 150); luz((250, 150, 210), (0, 0, 20), 30, (255, 240, 228), 240, 300, False); luz((190, -220, 60), (0, 0, 10), 22, (228, 236, 252), 260, 300, False); luz((-220, -120, 170), (0, 0, 30), 90, (212, 226, 250), 70, 170); luz((-200, 190, 40), (0, 0, 0), 40, (255, 232, 216), 150, 260, False)
    a = EA.spawn_actor_from_object(unreal.load_asset('/Engine/BasicShapes/Sphere'), unreal.Vector(0, 0, 0)); a.set_actor_label('fondo'); a.set_actor_scale3d(unreal.Vector(30, 30, 30)); c = a.static_mesh_component; c.set_material(0, unreal.load_asset('/Game/Visor/M_fondo')); c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); c.set_cast_shadow(False)
    a = EA.spawn_actor_from_object(unreal.load_asset('/Engine/BasicShapes/Plane'), unreal.Vector(0, 0, -85.9)); a.set_actor_label('piso'); a.set_editor_property('tags', ['piso']); a.set_actor_scale3d(unreal.Vector(40, 40, 1)); c = a.static_mesh_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_material(0, unreal.load_asset('/Game/Visor/M_piso')); c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); c.set_visibility(False)   # lo enseña Circulacion solo en el modo Cuerpo
    ca = EA.spawn_actor_from_class(unreal.CameraActor, unreal.Vector(0, 390, 0)); ca.set_editor_property('tags', ['camara']); cc = ca.camera_component; cc.set_editor_property('field_of_view', 50.8); cc.set_editor_property('constrain_aspect_ratio', False)
    pp = cc.get_editor_property('post_process_settings')
    for k, x in (('auto_exposure_method', unreal.AutoExposureMethod.AEM_MANUAL), ('auto_exposure_apply_physical_camera_exposure', False), ('auto_exposure_bias', -2.9), ('bloom_intensity', .06), ('ambient_occlusion_intensity', .8), ('ambient_occlusion_radius', 12.0), ('motion_blur_amount', 0.0)): pp.set_editor_property('override_' + k, True); pp.set_editor_property(k, x)
    cc.set_editor_property('post_process_settings', pp)
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); w.get_world_settings().set_editor_property('default_game_mode', unreal.load_asset('/Game/Visor/BP_Modo').generated_class())
    print('nivel', len(EA.get_all_level_actors()), 'guardado', unreal.EditorLoadingAndSavingUtils.save_map(w, r), [round(x.rect_light_component.intensity) for x in EA.get_all_level_actors() if isinstance(x, unreal.RectLight)])   # save_current_level no lo guardaba
def fue(n, k):
    r = '/Game/Visor/' + n; o = unreal.load_asset('/Engine/EngineFonts/Roboto'); f = unreal.load_asset(r) if EL.does_asset_exist(r) else EL.duplicate_asset('/Engine/EngineFonts/Roboto', r)
    f.set_editor_property('legacy_font_size', round(o.get_editor_property('legacy_font_size') * k)); EL.save_loaded_asset(f); print(n, o.get_editor_property('legacy_font_size'), f.get_editor_property('legacy_font_size')); return f
def logica():
    r = '/Game/Visor/BP_Visor'
    if EL.does_asset_exist(r): LS.new_level('/Game/Visor/Vacio') if not EL.does_asset_exist('/Game/Visor/Vacio') else LS.load_level('/Game/Visor/Vacio'); [EL.delete_asset(x) for x in ('/Game/Visor/BP_Modo', r)]
    b = B.create_blueprint_asset_with_parent(r, unreal.HUD); c = bp.Comp(b, V); n = c.todo(open(D + 'visor.src.py', encoding='utf8').read()); ok = B.compile_blueprint(b); print('nodos', c.n, 'compila', ok)
    o = unreal.get_default_object(b.generated_class()); S = lambda k, x: o.set_editor_property(k, x); L = unreal.LinearColor; A = unreal.load_asset
    hx = lambda h, a=1.: L(*[(lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)(int(h[i:i + 2], 16) / 255.) for i in (0, 2, 4)], a)
    g = [json.loads(l) for l in open(D + 'recorrido.jsonl', encoding='utf8') if l.strip()]   # [nombre, x, y, botón, rueda, segundos, foto]
    for k, x in dict(NP=NP, NOM=J['nom'], TEJ=J['tej'], CEN=[unreal.Vector(*p) for p in J['cen']], TAM=[unreal.Vector(*p) for p in J['tam']], ES=[1] * NP, HID=[0] * NP, S0=J['s0'], SN=J['sn'], FXN=J['fx'], FXS=[0, 0, 1] + [0] * 8, FA=J['fa'], FB=J['fb'], FR=J['fr'], CAP=[1] * 9 + [0],
        CAN=['Músculos', 'Huesos', 'Arterias', 'Venas', 'Nervios y cerebro', 'Órganos', 'Cartílagos y ligamentos', 'Fascias', 'Piezas reconstruidas', 'Piel'], CAN1=['Músculo', 'Hueso', 'Arteria', 'Vena', 'Nervio o cerebro', 'Órgano', 'Cartílago o ligamento', 'Fascia', 'Reconstruido, posición estimada', 'Piel'],
        CCO=[hx(h) for h in ('b3303a', 'e6d3ac', 'e04040', '5a62c8', 'e8c46a', 'd98a72', 'b8c4c8', 'cfc0b0', 'c0504a', 'd9a58c')], C_FON=hx('1c1216', .96), C_TIN=hx('f7ecec'), C_SUA=hx('bda9ad'), C_LIN=hx('3b2a30'), C_ROJ=hx('ff8088'), C_HIT=hx('3a1c23'),
        MO=[A('/Game/Visor/M_' + s) for s in J['sis']], MM=[A('/Game/Visor/M_%s_m' % s) for s in J['sis']], MCU=[A('/Game/Visor/M_%s_c' % s) for s in J['sis']], MCA=[A('/Game/Visor/M_%s_a' % s) for s in J['sis']], RT=A('/Game/Visor/RT_estado'), BLA=A('/Engine/EngineResources/WhiteSquareTexture'), FUE=fue('F_texto', 1.2), FB1=13.0 * 1.2, FUT=fue('F_titulo', 2.2), FB2=13.0 * 2.2, GHO=.35, VEL=.25, FAL=['Infarto', 'Aorta estrecha', 'Fuga mitral', '+200 ml de agua'], PAS=['Quieto', 'Sano', 'Derrame', 'Recuperado'], SIT=['Aorta', 'Carótida derecha', 'Muñeca derecha', 'Pie derecho'], TIT=['Todo en su sitio', 'Rayos X', 'El corazón en marcha', 'La sangre en marcha', 'El músculo en marcha', 'El cuerpo que se sostiene', 'Estudiar'], EXP=['Toca una pieza para saber qué es.', 'Elige los sistemas que quieres ver enteros. Lo demás queda transparente.', 'En amarillo, el impulso eléctrico. En naranja, el músculo contraído.', 'Cada glóbulo va a la velocidad calculada en su arteria. La pared se mueve 4 veces más de lo real. Toca una arteria para medirla.', 'Las neuronas disparan, las fibras se acortan y el pie se mueve. Pulsa De puntillas.', 'Dos piernas y un brazo resueltos por fuerzas. Pon una lesión, elige tratamiento y pasa semanas: los números salen de la física, no de una tabla.'], HZ=[int(p[5] == 7) for p in PZ], AR=nodos(), MZ=[int((J['tej'][i] == 0 and J['cen'][i][2] < -44) or (J['tej'][i] == 1 and J['cen'][i][2] < -50) or i in (2191, 2192)) for i in range(NP)], SG=[int(s in ('arteria', 'reconstruido')) for s in J['sis']], MGH=[A('/Game/Visor/M_%s_x' % s) for s in J['sis']], MSA=A('/Game/Visor/M_sangre'), CSI=[hx(h) for h in ('e84854', 'f0a028', '50a0f0', '46c882')], SOLO=-1, SEL=-1, HAL=-1, TCL=-9., YA=-90., YG=-90., DI=390., DG=390.,
        GN=[x[0] for x in g], GX=[x[1] for x in g], GY=[x[2] for x in g], GB=[x[3] for x in g], GR=[x[4] for x in g], GT=[x[5] for x in g], GF=[x[6] for x in g]).items(): S(k, x)
    B.compile_blueprint(b); EL.save_loaded_asset(b)
    m = B.create_blueprint_asset_with_parent('/Game/Visor/BP_Modo', unreal.GameModeBase); d = unreal.get_default_object(m.generated_class()); d.set_editor_property('hud_class', b.generated_class()); d.set_editor_property('default_pawn_class', None); B.compile_blueprint(m); EL.save_loaded_asset(m)
def video():
    LS.load_level('/Game/Visor/Nivel'); w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); print('copia', unreal.EditorLoadingAndSavingUtils.save_map(w, '/Game/Visor/NivelAR'), LS.load_level('/Game/Visor/NivelAR'), unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name()); A = unreal.load_asset
    for a in EA.get_all_level_actors():
        if a.get_actor_label() == 'fondo': a.set_editor_property('tags', ['patio']); a.set_actor_scale3d(unreal.Vector(120, 120, 120)); a.static_mesh_component.set_material(0, A('/Game/Visor/M_patio'))
    def pon(m, e, mat, z, tag):
        a = EA.spawn_actor_from_object(A(m), unreal.Vector(0, 0, z)); a.set_actor_scale3d(unreal.Vector(*e)); a.set_actor_label(tag); a.set_editor_property('tags', [tag]); c = a.static_mesh_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_material(0, A(mat)); c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); c.set_cast_shadow(False)
    pon('/Engine/BasicShapes/Plane', (110, 110, 1), '/Game/Visor/M_suelo', -86.2, 'suelo'); pon('/Engine/BasicShapes/Sphere', (.0052, .0052, .0075), '/Game/Visor/M_coagulo', 0, 'coagulo'); LS.save_current_level(); print('nivel AR')
try: logica(); nivel(); video(); print('listo')
except Exception: print(traceback.format_exc()[-700:])

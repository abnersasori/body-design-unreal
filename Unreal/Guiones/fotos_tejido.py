# Fotos de tejidos aislados con la luz y la cámara del visor, siempre en los mismos encuadres, sin ventana.
# En el motor en espera (vivo.py): SERIE = subcarpeta de Fotos/realismo; SOLO_ = nombres o vacío para todos
import unreal, json, os, time
SERIE = globals().get('SERIE', 'antes'); SOLO_ = globals().get('SOLO_', [])
J = json.load(open(D + 'datos.json', encoding='utf8')); PZ = json.load(open(D + '../Fuente/piezas.json', encoding='utf8')); NP = len(J['nom']); SIS = J['sis']
out = D + '../Fotos/realismo/' + SERIE; os.makedirs(out, exist_ok=True); EA = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); LS = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); LS.load_level('/Game/Visor/Nivel')
HIG = [1357, 1494] + list(range(1542, 1549)); cor = [i for i, p in enumerate(PZ) if p[5] == 7]; R = lambda a, b: list(range(a, b + 1))
paredes = [i for i in cor if J['tej'][i] in (2, 3, 5)]
pierna = [i for i in range(NP) if J['cen'][i][2] < -44 and (J['tej'][i] in (0, 1) or i in (2191, 2192))]
# nombre, piezas, centro (None = el de las piezas), distancia cm, giro, inclinación
FO = [('corazon', paredes, (1.8, 1., 44.5), 26, -90, 5), ('corazon_cerca', paredes, (2.6, 5., 43.), 15, -90, 5),
      ('visceras', HIG + [1930, 2122, 2055, 2138, 2139, 2172, 2174, 2179, 2181] + R(2056, 2121), None, 62, -90, 5), ('intestino_cerca', R(2056, 2121), None, 26, -90, 0),
      ('rinon', [2172, 2174, 2055, 1930, 2122, 878, 879, 1675, 1758], None, 38, 90, 5), ('higado_vesicula', HIG + [2138, 2139], None, 38, -90, 0), ('pulmon', R(2242, 2246) + R(2052, 2054), None, 60, -90, 0),
      ('pantorrilla', pierna, (0, 0, -60), 72, 90, 2), ('tendon_cerca', pierna, (6.9, -4, -68), 26, 90, 0), ('musculo_cerca', pierna, (6.9, -4, -52), 24, 90, 0),
      ('vasos', [i for i in range(NP) if J['tej'][i] in (2, 3) and abs(J['cen'][i][0]) < 9 and -5 < J['cen'][i][2] < 60], (0, 0, 25), 45, -90, 0), ('hueso', [i for i in range(NP) if J['tej'][i] == 1 and J['cen'][i][2] > 15 and J['cen'][i][2] < 60], (0, 0, 40), 55, -60, 5), ('hueso_cerca', [586, 602, 691, 707], (8.5, 2, -38), 22, -70, 5)]
FO = [f for f in FO if not SOLO_ or f[0] in SOLO_]
W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); KR = unreal.RenderingLibrary; A = unreal.load_asset; BL = A('/Engine/EngineResources/WhiteSquareTexture'); EST_ = A('/Game/Visor/RT_estado')
# Presión de reposo en todos los vasos (95 mmHg): sin ella el material los pinta como vaso vacío. El editor puede soltar y volver a
# crear estas texturas a cero, así que se guardan sus referencias, se rellenan en cada encuadre y se lee la presión antes de cada foto.
FIJAS = [(A('/Game/Visor/' + n), unreal.LinearColor(*c)) for n, c in (('RT_nodos', (95, 0, 0, 0)), ('RT_impulso', (-1, -1, 0, 0)), ('RT_organo', (0, 0, 0, 0)))]
def fija_():
    for t, c in FIJAS: KR.clear_render_target2d(W, t, c)
def lee_(): return round(KR.read_render_target_raw_pixel(W, FIJAS[0][0], 64, 20).r, 1)
fija_(); PRES = []
ac = EA.get_all_level_actors(); AC = {str(a.get_actor_label()): a for a in ac}; cam = next(a for a in ac if isinstance(a, unreal.CameraActor))
for k, a in AC.items():
    if k[:2] == 'g_': a.set_is_temporarily_hidden_in_editor(True); a.static_mesh_component.set_visibility(False)
rt_ = KR.create_render_target2d(W, 1600, 900, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB); ca_ = EA.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(300, 0, 0)); cc_ = ca_.capture_component2d; cc_.texture_target = rt_; cc_.capture_source = unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
for k, x in (('capture_every_frame', False), ('capture_on_movement', False), ('always_persist_rendering_state', True)): cc_.set_editor_property(k, x)
cc_.set_editor_property('post_process_settings', cam.camera_component.get_editor_property('post_process_settings')); cc_.set_editor_property('post_process_blend_weight', 1.); cc_.set_editor_property('fov_angle', cam.camera_component.get_editor_property('field_of_view'))
V2 = unreal.Vector2D; KR.resize_render_target2d(EST_, NP, 1); KR.resize_render_target2d(A('/Game/Visor/RT_organo'), NP, 1)   # el editor las recorta a 2048; el visor hace lo mismo al arrancar
def pon_(i):
    fija_()
    n, ps, c, d, yaw, pit = FO[i]; ps = sorted(set(ps))
    if c is None: c = [(min(J['cen'][p][k] for p in ps) + max(J['cen'][p][k] for p in ps)) / 2 for k in range(3)]
    cv, sz, cx = KR.begin_draw_canvas_to_render_target(W, EST_)
    cv.draw_texture(BL, V2(0, 0), V2(NP, 1), V2(0, 0), V2(1, 1), unreal.LinearColor(0, 0, 0, 1), unreal.BlendMode.BLEND_OPAQUE)
    for p in ps: cv.draw_texture(BL, V2(p, 0), V2(1, 1), V2(0, 0), V2(1, 1), unreal.LinearColor(1, 0, 0, 1), unreal.BlendMode.BLEND_OPAQUE)
    KR.end_draw_canvas_to_render_target(W, cx)
    for k, q in enumerate(SIS):
        v = any(J['s0'][k] <= p < J['s0'][k] + J['sn'][k] for p in ps); a = AC['s_' + q]; a.static_mesh_component.set_visibility(v); a.set_is_temporarily_hidden_in_editor(not v); a.static_mesh_component.set_material(0, A('/Game/Visor/M_%s_m' % q))
    r = unreal.Rotator(0, -pit, yaw); f = unreal.MathLibrary.get_forward_vector(r); ca_.set_actor_location_and_rotation(unreal.Vector(c[0] - f.x * d, c[1] - f.y * d, c[2] - f.z * d), r, False, True)
sf = dict(i=0, n=0, t=time.time(), t0=time.time()); pon_(0); FIN = out + '/hecho.txt'
def acaba(t):
    unreal.unregister_slate_post_tick_callback(HF); EA.destroy_actor(ca_); LS.load_level('/Game/Visor/Vacio'); open(FIN, 'w').write(t)
def tif(dt):
    try:
        fija_() if sf['n'] % 10 == 0 else None; cc_.capture_scene(); sf['n'] += 1
        if time.time() - sf['t'] > (25 if sf['i'] == 0 else 3.5) and sf['n'] > 45:
            PRES.append(lee_()); KR.export_render_target(W, rt_, out, FO[sf['i']][0] + '.png'); sf.update(i=sf['i'] + 1, n=0, t=time.time())
            if sf['i'] >= len(FO): acaba('%s %.0f s presion %s' % (time.strftime('%H:%M:%S'), time.time() - sf['t0'], PRES)); return
            pon_(sf['i'])
    except Exception as e: acaba('ERROR ' + repr(e))
HF = unreal.register_slate_post_tick_callback(tif); print('fotos en marcha', len(FO))

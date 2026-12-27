# Materiales de tejido, luces y fotos de prueba
import unreal, os, time
base = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); out = os.path.join(base, 'Fotos'); os.makedirs(out, exist_ok=True)
ML = unreal.MaterialEditingLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools(); EA = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); EL = unreal.EditorAssetLibrary
def log(*a): unreal.log('BODY ' + ' '.join(map(str, a)))
RUIDO = '''struct R{float h(float3 p){p=frac(p*.3183099+.1);p*=17.;return frac(p.x*p.y*p.z*(p.x+p.y+p.z));}
float n(float3 x){float3 i=floor(x),f=frac(x);f=f*f*(3.-2.*f);return lerp(lerp(lerp(h(i),h(i+float3(1,0,0)),f.x),lerp(h(i+float3(0,1,0)),h(i+float3(1,1,0)),f.x),f.y),lerp(lerp(h(i+float3(0,0,1)),h(i+float3(1,0,1)),f.x),lerp(h(i+float3(0,1,1)),h(i+float3(1,1,1)),f.x),f.y),f.z);}
float f(float3 p){return n(p)*.55+n(p*2.3)*.3+n(p*5.1)*.15;}};R k;float3 P=WP*.01;float3 a=float3(AX.x,sqrt(saturate(1.-dot(AX,AX))),AX.y);float3 q=P-a*dot(P,a)*.94*FIB;
'''
# sistema: (escala, fibra, rugosidad, brillo, color de fondo, subsuperficie, relieve)
T = dict(musculo=(920, 1, .42, .55, (.3, .02, .015), .25, .5), hueso=(260, 0, .6, .4, (.7, .45, .28), .25, .3), arteria=(150, 0, .32, .55, (.6, .03, .03), .35, .25), vena=(150, 0, .34, .55, (.12, .08, .3), .35, .25), nervio=(240, 0, .42, .5, (.75, .4, .22), .35, .3), viscera=(190, 0, .3, .6, (.6, .1, .07), .4, .3), union=(230, 0, .4, .5, (.7, .5, .4), .35, .25), fascia=(260, 0, .4, .5, (.7, .5, .4), .35, .25), reconstruido=(150, 0, .34, .55, (.55, .08, .06), .35, .25))
def material(s, v):
    esc, fib, rug, esp, sub, op, rel = v; ruta = '/Game/Materiales/M_' + s
    if EL.does_asset_exist(ruta): EL.delete_asset(ruta)
    m = AT.create_asset('M_' + s, '/Game/Materiales', unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property('two_sided', True); m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_SUBSURFACE); m.set_editor_property('tangent_space_normal', False)
    E = lambda c, y: ML.create_material_expression(m, c, -700, y)
    vc = E(unreal.MaterialExpressionVertexColor, 0); wp = E(unreal.MaterialExpressionWorldPosition, 200); uv = E(unreal.MaterialExpressionTextureCoordinate, 350); uv.set_editor_property('coordinate_index', 1); vn = E(unreal.MaterialExpressionVertexNormalWS, 500)
    def custom(cod, tipo, y, extra=()):
        c = ML.create_material_expression(m, unreal.MaterialExpressionCustom, -300, y); ins = []
        for n in ('WP', 'AX') + tuple(e[0] for e in extra):
            i = unreal.CustomInput(); i.set_editor_property('input_name', n); ins.append(i)
        c.set_editor_property('inputs', ins); c.set_editor_property('output_type', tipo); c.set_editor_property('code', RUIDO.replace('FIB', str(float(fib))) + cod)
        ML.connect_material_expressions(wp, '', c, 'WP'); ML.connect_material_expressions(uv, '', c, 'AX')
        for n, e in extra: ML.connect_material_expressions(e, '', c, n)
        return c
    F3, F1 = unreal.CustomMaterialOutputType.CMOT_FLOAT3, unreal.CustomMaterialOutputType.CMOT_FLOAT1
    var = 'C*=.5+.95*fn;C=lerp(C,float3(.56,.33,.28),smoothstep(.6,.86,k.f(q*260.))*.2);C*=.74+.34*k.n(P*30.);' if s == 'musculo' else 'C*=lerp(float3(.86,.78,.66),float3(1.04,1.03,1.),k.f(P*55.))*(.86+.2*k.n(P*900.));' if s == 'hueso' else 'C*=(.76+.44*fn)*lerp(float3(1.06,.93,.91),float3(.95,1.02,1.03),k.f(P*60.));'
    ML.connect_material_property(custom('float3 C=pow(VC.rgb,2.2);float fn=k.f(q*%g);%sreturn saturate(C);' % (esc, var), F3, 0, [('VC', vc)]), '', unreal.MaterialProperty.MP_BASE_COLOR)
    ML.connect_material_property(custom('return clamp(%g*(.6+.8*k.f(q*%g)),.12,1.);' % (rug, esc), F1, 250), '', unreal.MaterialProperty.MP_ROUGHNESS)
    ML.connect_material_property(custom('float3 u=q*%g;float e=.12,b=k.n(u);float3 g=float3(k.n(u+float3(e,0,0))-b,k.n(u+float3(0,e,0))-b,k.n(u+float3(0,0,e))-b)/e;float far=saturate(1.-length(fwidth(u))*1.6);return normalize(N-g*%g*far);' % (esc * 1.5, rel * .4), F3, 500, [('N', vn)]), '', unreal.MaterialProperty.MP_NORMAL)
    c = ML.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -300, 800); c.set_editor_property('constant', unreal.LinearColor(*sub, 1)); ML.connect_material_property(c, '', unreal.MaterialProperty.MP_SUBSURFACE_COLOR)
    for val, prop, y in ((esp, unreal.MaterialProperty.MP_SPECULAR, 950), (1 - op, unreal.MaterialProperty.MP_OPACITY, 1050)):
        k = ML.create_material_expression(m, unreal.MaterialExpressionConstant, -300, y); k.set_editor_property('r', val); ML.connect_material_property(k, '', prop)
    ML.recompile_material(m); EL.save_loaded_asset(m); return m
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).new_level('/Game/Cuerpo3D')
viejos = EA.get_all_level_actors(); log('actores de plantilla', [a.get_actor_label() for a in viejos]); EA.destroy_actors(viejos)
lo, hi = [1e9] * 3, [-1e9] * 3
for s, v in T.items():
    mt = material(s, v); st = next((a for a in (unreal.load_asset(p) for p in EL.list_assets('/Game/Cuerpo/' + s, True)) if isinstance(a, unreal.StaticMesh)), None)
    if not st: log('FALTA', s); continue
    a = EA.spawn_actor_from_object(st, unreal.Vector(0, 0, 0)); a.set_actor_label(s); a.static_mesh_component.set_material(0, mt); b = st.get_bounding_box()
    for i, (x, y) in enumerate(((b.min.x, b.max.x), (b.min.y, b.max.y), (b.min.z, b.max.z))): lo[i] = min(lo[i], x); hi[i] = max(hi[i], y)
log('caja cm', [round(x, 1) for x in lo], [round(x, 1) for x in hi])
G = lambda p: (-p[1], p[0], p[2])
def luz(pos, mira, inten, col, w, h):
    pos, mira = G(pos), G(mira)
    a = EA.spawn_actor_from_class(unreal.RectLight, unreal.Vector(*pos)); a.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(unreal.Vector(*pos), unreal.Vector(*mira)), False); c = a.rect_light_component
    c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_editor_property('intensity_units', unreal.LightUnits.CANDELAS); c.set_editor_property('intensity', inten); c.set_editor_property('light_color', unreal.Color(col[2], col[1], col[0], 255)); c.set_editor_property('source_width', w); c.set_editor_property('source_height', h); c.set_editor_property('attenuation_radius', 1500); return a
luz((230, 160, 190), (0, 0, 20), 95, (255, 238, 222), 90, 130); luz((190, -220, 60), (0, 0, 10), 22, (225, 235, 255), 120, 160); luz((-220, -120, 170), (0, 0, 30), 90, (205, 222, 255), 60, 160); luz((-200, 190, 40), (0, 0, 0), 40, (255, 225, 205), 50, 160)
fm = AT.create_asset('M_fondo', '/Game/Materiales', unreal.Material, unreal.MaterialFactoryNew()) if not EL.does_asset_exist('/Game/Materiales/M_fondo') else unreal.load_asset('/Game/Materiales/M_fondo'); ML.delete_all_material_expressions(fm)
for val, prop in ((unreal.LinearColor(.045, .035, .04, 1), unreal.MaterialProperty.MP_BASE_COLOR),):
    k = ML.create_material_expression(fm, unreal.MaterialExpressionConstant3Vector, -300, 0); k.set_editor_property('constant', val); ML.connect_material_property(k, '', prop)
ML.recompile_material(fm); EL.save_loaded_asset(fm)
def sup(pos, rot, esc):
    a = EA.spawn_actor_from_object(unreal.load_asset('/Engine/BasicShapes/Plane'), unreal.Vector(*pos), unreal.Rotator(*rot)); a.set_actor_scale3d(unreal.Vector(*esc)); a.static_mesh_component.set_material(0, fm); return a
sup((0, 0, -86), (0, 0, 0), (40, 40, 1)); sup((0, -260, 0), (90, 0, 0), (40, 40, 1))
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); rt = unreal.RenderingLibrary.create_render_target2d(W, 1600, 1000, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
ca = EA.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(300, 0, 0)); cc = ca.capture_component2d; cc.texture_target = rt; cc.capture_source = unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
for k, x in (('capture_every_frame', False), ('capture_on_movement', False), ('always_persist_rendering_state', True)): cc.set_editor_property(k, x)
pp = cc.get_editor_property('post_process_settings')
for k, x in (('auto_exposure_method', unreal.AutoExposureMethod.AEM_MANUAL), ('auto_exposure_apply_physical_camera_exposure', False), ('auto_exposure_bias', 0.0), ('dynamic_global_illumination_method', unreal.DynamicGlobalIlluminationMethod.LUMEN), ('reflection_method', unreal.ReflectionMethod.LUMEN), ('bloom_intensity', .06), ('ambient_occlusion_intensity', .8), ('ambient_occlusion_radius', 12.0)):
    try: pp.set_editor_property('override_' + k, True); pp.set_editor_property(k, x)
    except Exception as e: log('pp', k, e)
cc.set_editor_property('post_process_settings', pp); cc.set_editor_property('post_process_blend_weight', 1.0)
# (nombre, cámara, mira, campo) en cm; frente = +Y, izquierda del cuerpo = +X
FOTO = [('torso', (100, 34, 60), (0, 0, 50), 34, -3.6), ('entero', (620, 90, 20), (0, 0, 0), 28, -3.6), ('cara', (78, 42, 78), (0, 0, 72), 28, -3.9), ('mano', (48, 40, 0), (4, 27, -3), 30, -3.6)]
st = dict(i=0, n=0, t=time.time(), t0=time.time())
def pon(i):
    n, p, m, f, ev = FOTO[i]; p, m = G(p), G(m); ca.set_actor_location_and_rotation(unreal.Vector(*p), unreal.MathLibrary.find_look_at_rotation(unreal.Vector(*p), unreal.Vector(*m)), False, True); cc.set_editor_property('fov_angle', f); q = cc.get_editor_property('post_process_settings'); q.set_editor_property('auto_exposure_bias', ev); cc.set_editor_property('post_process_settings', q)
pon(0)
def tic(dt):
    try:
        esp = 40 if st['i'] == 0 else 6; cc.capture_scene(); st['n'] += 1
        if time.time() - st['t'] > esp and st['n'] > 40:
            unreal.RenderingLibrary.export_render_target(W, rt, out, FOTO[st['i']][0] + '.png'); log('foto', FOTO[st['i']][0], st['n'], 'cuadros', round(time.time() - st['t0']), 's'); st.update(i=st['i'] + 1, n=0, t=time.time())
            if st['i'] >= len(FOTO): unreal.unregister_slate_post_tick_callback(H); EA.destroy_actor(ca); unreal.SystemLibrary.quit_editor(); return
            pon(st['i'])
        if time.time() - st['t0'] > 240: log('tiempo agotado'); unreal.unregister_slate_post_tick_callback(H); unreal.SystemLibrary.quit_editor()
    except Exception as e: log('ERROR', e); unreal.unregister_slate_post_tick_callback(H); unreal.SystemLibrary.quit_editor()
H = unreal.register_slate_post_tick_callback(tic); log('escena lista')

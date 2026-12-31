# Mallas al detalle completo, textura de estado y materiales (sólido, sólido con piezas ocultas y rayos X) + nivel del visor
import unreal, json, re
ML = unreal.MaterialEditingLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools(); EL = unreal.EditorAssetLibrary; MP = unreal.MaterialProperty
src = open(D + 'escena.py', encoding='utf8').read(); RUIDO = re.search(r"RUIDO = '''(.*?)'''", src, re.S).group(1); T = eval(re.search(r'^T = (dict\(.*\))$', src, re.M).group(1))
T['piel'] = (140, 0, .5, .4, (.75, .3, .2), .3, .25);
for s_ in ('union', 'fascia'): T[s_] = (900, 1, .46, .5, (.2, .15, .12), .3, 1.)
# ---- Óptica del tejido: el color y el alcance de la luz no se eligen a ojo, se calculan.
# De cada tejido se toma su dispersión reducida mu_s' = a (lambda/500)^-b (Jacques 2013, tablas 1 y 2 en omlc.org/news/dec14/
# Jacques_PMB2013) y su absorción: sangre que contiene (tabla 3, en micromoles de pigmento) por los espectros de pigmento con y
# sin oxígeno de OMLC (Prahl, omlc.org/spectra/hemoglobin), más un fondo que sube hacia el azul. Con eso, la luz que vuelve es
# R = alb/2 (1 + exp(-4A r/3)) exp(-r), r = sqrt(3(1-alb)), alb = mu_s'/(mu_s'+mu_a), y A sale del índice de refracción 1,38
# (Groenhuis/Egan). El alcance medio es 1/sqrt(3 mu_a (mu_a+mu_s')). Promediado en tres bandas (R 600-650, G 520-570, B 440-480).
# El cálculo está en el banco (optica.py). Resultado: (color de vuelta RGB, alcance en mm RGB).
OPT = dict(musculo=((.312, .067, .071), (1.77, .31, .28)), corazon=((.302, .066, .074), (1.70, .28, .25)),
    higado=((.086, .007, .008), (.60, .05, .05)), rinon=((.236, .038, .044), (.53, .07, .06)), bazo=((.057, .005, .005), (.45, .03, .03)),
    intestino=((.331, .060, .063), (1.63, .22, .19)), estomago=((.389, .090, .092), (1.66, .28, .24)), pulmon=((.328, .053, .052), (.89, .12, .11)),
    pancreas=((.272, .049, .054), (1.11, .16, .15)), grasa=((.608, .286, .237), (3.58, .94, .69)), hueso=((.607, .255, .231), (2.91, .66, .54)),
    tendon=((.766, .483, .453), (6.05, 1.48, 1.06)), pared=((.745, .368, .358), (5.51, .97, .73)), arteria=((.181, .009, .009), (.53, .03, .02)),
    vena=((.092, .009, .009), (.27, .03, .03)), cerebro=((.464, .168, .180), (1.99, .43, .36)))
# Qué piezas son cada órgano (números de datos.json). El hígado viene troceado como segmentos, que están en el sistema de venas.
HIG = (1357, 1494, 1542, 1543, 1544, 1545, 1546, 1547, 1548, 2138)
ORGA = [('higado', HIG), ('rinon', (2172, 2174)), ('bazo', (2055,)), ('pancreas', (1930, 2122)), ('estomago', (2057,)),
    ('intestino', (2056,) + tuple(range(2058, 2122))), ('pulmon', tuple(range(2242, 2247))), ('corazon', (1945, 1952, 1953)),
    ('vena', (2232, 2235, 2238, 2241)), ('tendon', (2233, 2234, 2239, 2240))]   # las dos últimas: venas y nervios del cuello, que viven con las piezas reconstruidas
OG_ = {n: j + 1 for j, (n, _) in enumerate(ORGA)}
# La vena de verdad se ve azulada porque la pared devuelve más azul que rojo; aquí el tono está ELEGIDO (azul rojizo oscuro) para
# que se distinga de la arteria a simple vista. El cálculo solo da la oscuridad.
VENA = (.075, .021, .047)
# Hacia dónde corren las fibras de cada tendón, ligamento y fascia: la malla no lo trae, se toma el eje más largo de la pieza
# (supuesto: vale para un tendón, no para una membrana cruzada). El cartílago va sin fibras (cuarto número 0).
def ejes(s):
    import struct
    k = J['sis'].index(s); b = open(D + '../Fuente/%s.glb' % s, 'rb').read(); o = 12
    while o < len(b):
        n, t = struct.unpack_from('<II', b, o); o += 8
        if t == 0x4E4F534A: g = json.loads(b[o:o + n])
        else: B_ = b[o:o + n]
        o += n
    at = g['meshes'][0]['primitives'][0]['attributes']
    def lee(i, c): a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; x = struct.unpack_from('<%df' % (a['count'] * c), B_, v.get('byteOffset', 0) + a.get('byteOffset', 0)); return [x[i:i + c] for i in range(0, len(x), c)]
    p = {}; l = []
    for x, u in zip(lee(at['POSITION'], 3), lee(at['TEXCOORD_0'], 2)): p.setdefault(round(u[0]), []).append(x)
    for i in range(J['s0'][k], J['s0'][k] + J['sn'][k]):
        q = p[i]; m = [sum(x[h] for x in q) / len(q) for h in range(3)]; C = [[sum((x[h] - m[h]) * (x[w] - m[w]) for x in q) for w in range(3)] for h in range(3)]; a = [.31, .87, .38]
        for _ in range(60): a = [sum(C[h][w] * a[w] for w in range(3)) for h in range(3)]; g_ = sum(x * x for x in a) ** .5; a = [x / g_ for x in a]
        l.append('float4(%.3f,%.3f,%.3f,%d)' % (a[0], a[2], a[1], 0 if re.search('art[ií]lag|cartilage|tr[oó]clea', J['nom'][i].lower()) else 1))
    return 'static const float4 TA[%d]={%s};float4 ta=TA[clamp((int)round(U.x)-%d,0,%d)];' % (len(l), ','.join(l), J['s0'][k], len(l) - 1)
def cond(ids):   # condición HLSL sobre el número de pieza, por tramos seguidos
    t = []; a = b = None
    for i in sorted(ids) + [-9]:
        if b is not None and i == b + 1: b = i; continue
        if a is not None: t.append('id==%d' % a if a == b else '(id>=%d&&id<=%d)' % (a, b))
        a = b = i
    return '||'.join(t)
def tejido(s):   # deja CT (color) y OG (qué órgano es, según OG_; 0 = ninguno) de la pieza que toca
    d = dict(musculo='musculo', hueso='hueso', arteria='pared', vena='vena', nervio='tendon', viscera='intestino',
        union='tendon', fascia='tendon', reconstruido='pared', piel='grasa')[s]
    if s in ('arteria', 'reconstruido'): c = 'int id=(int)round(U.x);float3 CT=lerp(float3(%g,%g,%g),float3(%g,%g,%g),.76);float OG=0.;' % (*OPT['pared'][0], *OPT['arteria'][0])
    elif s == 'vena': c = 'int id=(int)round(U.x);float3 CT=float3(%g,%g,%g);float OG=0.;' % VENA
    else: c = 'int id=(int)round(U.x);float3 CT=float3(%g,%g,%g);float OG=0.;' % OPT[d][0]
    if s in ('viscera', 'vena', 'reconstruido'):
        k = J['sis'].index(s)
        for j, (n, ids) in enumerate(ORGA):
            q = cond([i for i in ids if J['s0'][k] <= i < J['s0'][k] + J['sn'][k]])
            if q: c += 'if(%s){CT=float3(%g,%g,%g);OG=%d.;}' % (q, *(VENA if n == 'vena' else OPT[n][0]), j + 1)
    return c
# Perfil de dispersión: le pasa al motor el alcance medido (en cm) y el color. Los dos brillos (Roughness0/1 y LobeMix) son la
# capa húmeda: un reflejo estrecho encima de uno ancho, como el agua sobre el tejido.
def perfil(n, col, mm, r0, r1, mix):
    r = '/Game/Visor/SP_' + n; p = unreal.load_asset(r) if EL.does_asset_exist(r) else AT.create_asset('SP_' + n, '/Game/Visor', unreal.SubsurfaceProfile, unreal.SubsurfaceProfileFactory())
    d = p.get_editor_property('settings'); m = max(mm)
    for k, v in (('surface_albedo', unreal.LinearColor(*col, 1)), ('mean_free_path_color', unreal.LinearColor(*[x / m for x in mm], 1)),
        ('mean_free_path_distance', max(.1, m / 10.)), ('world_unit_scale', 1.), ('ior', 1.38), ('roughness0', r0), ('roughness1', r1), ('lobe_mix', mix),
        ('extinction_scale', 1.), ('scattering_distribution', .93), ('tint', unreal.LinearColor(1, 1, 1, 1))): d.set_editor_property(k, v)
    p.set_editor_property('settings', d); EL.save_loaded_asset(p); return p
PERF = {}
J = json.load(open(D + 'datos.json', encoding='utf8')); NP = len(J['nom']); TODO_ = True
F3, F1 = unreal.CustomMaterialOutputType.CMOT_FLOAT3, unreal.CustomMaterialOutputType.CMOT_FLOAT1
rt = unreal.load_asset('/Game/Visor/RT_estado') if EL.does_asset_exist('/Game/Visor/RT_estado') else AT.create_asset('RT_estado', '/Game/Visor', unreal.TextureRenderTarget2D, unreal.TextureRenderTargetFactoryNew())
for k, x in (('size_x', NP), ('size_y', 1), ('render_target_format', unreal.TextureRenderTargetFormat.RTF_RGBA8), ('clear_color', unreal.LinearColor(1, 0, 0, 1)), ('address_x', unreal.TextureAddress.TA_CLAMP)): rt.set_editor_property(k, x)
EL.save_loaded_asset(rt)
VIVO = ('arteria', 'vena', 'viscera', 'reconstruido')   # sistemas con piezas que laten
def textura(n, x, y):
    r = '/Game/Visor/' + n; t = unreal.load_asset(r) if EL.does_asset_exist(r) else AT.create_asset(n, '/Game/Visor', unreal.TextureRenderTarget2D, unreal.TextureRenderTargetFactoryNew())
    for k, v in (('size_x', x), ('size_y', y), ('render_target_format', unreal.TextureRenderTargetFormat.RTF_RGBA32F), ('clear_color', unreal.LinearColor(0, 0, 0, 0)), ('address_x', unreal.TextureAddress.TA_CLAMP), ('address_y', unreal.TextureAddress.TA_CLAMP)): t.set_editor_property(k, v)
    EL.save_loaded_asset(t); return t
rn, ri, ro = textura('RT_nodos', 128, 44), textura('RT_impulso', 3840, 59), textura('RT_organo', NP, 1)
mpc = unreal.load_asset('/Game/Visor/MPC_vivo') if EL.does_asset_exist('/Game/Visor/MPC_vivo') else AT.create_asset('MPC_vivo', '/Game/Visor', unreal.MaterialParameterCollection, unreal.MaterialParameterCollectionFactoryNew())
if len(mpc.get_editor_property('vector_parameters')) != 13:
    l = list(mpc.get_editor_property('vector_parameters')); ya = [str(q.get_editor_property('parameter_name')) for q in l]   # se añaden al final: cambiar los que ya hay obligaría a rehacer todo
    for k in [k for k in ('PoseA', 'PoseB', 'PoseC', 'FuerA', 'FuerB', 'FuerC', 'FuerD', 'AntesA', 'AntesB', 'AntesC', 'Corte', 'Valv', 'Celu') if k not in ya]: q = unreal.CollectionVectorParameter(); q.set_editor_property('parameter_name', k); q.set_editor_property('default_value', unreal.LinearColor(0, 0, 0, 0)); l.append(q)
    mpc.set_editor_property('vector_parameters', l); EL.save_loaded_asset(mpc)
if len(mpc.get_editor_property('scalar_parameters')) != 12:
    l = []
    for k, v in (('DV', 0.), ('Tl', 0.), ('Peri', .857), ('Onda', 0.), ('Exa', 1.), ('DVi', 0.), ('Gra', 0.), ('Tob', 0.), ('Cor', 0.), ('AcG', 0.), ('AcS', 0.), ('AcT', 0.)): q = unreal.CollectionScalarParameter(); q.set_editor_property('parameter_name', k); q.set_editor_property('default_value', v); l.append(q)
    mpc.set_editor_property('scalar_parameters', l); EL.save_loaded_asset(mpc)
# Zona sin riego (0 a 1) en el punto que se mueve
ISQ = 'float iw=0;if(GR>0.){float3 v=(WP.xzy/100.-float3(-.04226,.3882,-.03577))/.002-.5;int3 b=(int3)floor(v);float3 f=v-b;for(int k=0;k<8;k++){int3 o=int3(k&1,(k>>1)&1,k>>2),c=clamp(b+o,0,int3(63,58,59));float3 q=lerp(1.-f,f,(float3)o);iw+=q.x*q.y*q.z*TI.Load(int3(c.x*60+c.z,c.y,0)).b;}iw=saturate(iw)*GR;}float DW=lerp(DV,DVI,iw);'
CORAZ = 'float3 cv=float3(4.28,2.03,43.51);'
# La pared del corazón encierra lo que pide el volumen calculado; la de la arteria cede con la presión
MUEVE = CORAZ + ISQ + 'float3 d=0;if(U.y>6.5){float3 r=WP-cv;float L=max(length(r),.01),L3=L*L*L;d=r*(pow(max(L3-DW*.2387,L3*.12),1./3.)/L-1.);}if(N2.x>=0.){int i=(int)round(N2.x);d+=normalize(N)*TN.Load(int3(i%128,i/128,0)).g*EX;}'
# Pantorrilla: el pie gira en el tobillo lo que mandan las fibras; el gemelo y el sóleo suben, se acortan y engordan
def pierna(s):
    c = 'if(WP.z<-30.){int id=(int)round(U.x);float py=WP.y+2.,pz=WP.z+79.2,ca=cos(TO),sa=sin(TO);float3 gi=float3(0,py*ca+pz*sa-py,-py*sa+pz*ca-pz);'
    if s == 'hueso': return c + 'if(WP.z<-70.&&id!=587&&id!=609&&id!=692&&id!=713)d+=gi;}'
    return c + 'float w=smoothstep(75.,81.,-WP.z);if(id==34||id==35||id==40||id==41||id==114||id==115||id==2191||id==2192)d+=lerp(float3(0,0,4.5*sa*smoothstep(40.,62.,-WP.z)),gi,w);else d+=gi*w;float b=CO*exp(-pow((WP.z+52.)/9.,2.))*smoothstep(-1.,-4.,WP.y);d.xy+=(WP.xy-float2(sign(WP.x)*6.9,-2.5))*b;}'
# El cuerpo entero (modo Cuerpo): tronco, muslo, caña y pie giran con los ángulos que resuelve la física. PA = cuánto se movió la
# cadera (cm), giro del tronco y si está puesto; PB y PC = muslo, caña y pie de la izquierda y la derecha. Los ejes salen de las
# mallas: centro de la cabeza del fémur, de los cóndilos y del astrágalo. El hueso gira entero; la carne reparte el giro en la articulación [s].
GIRA = 'struct GG{float2 r(float2 p,float a){float s,c;sincos(a,s,c);return float2(p.x*c-p.y*s,p.x*s+p.y*c);}}gg;const float2 cHi=float2(-2.1,3.1),cKn=float2(-3.4,-39.2),cAn=float2(-2.,-79.2);'
def pesos(s):   # wh, wk, wa: cuánto de muslo, de caña y de pie es cada punto; an: su giro
    c = 'float3 an3=WP.x>0.?PB.xyz:PC.xyz;float ax=abs(WP.x),wh=%s,wk=smoothstep(35.,43.5,-WP.z),wa=smoothstep(75.,81.,-WP.z);' % ('0.' if s == 'viscera' else 'ax>19.?0.:1.-smoothstep(-5.,5.,WP.z+8.-(ax-2.)*1.45)')
    if s == 'viscera': c += 'wk=wa=0.;'
    if s == 'hueso': c += 'int ih=(int)round(U.x);bool fe=ih==586||ih==691,ti=ih==587||ih==609||ih==692||ih==713,ro=ih==602||ih==707,pi=WP.z<-70.&&!ti;wh=fe||ti||ro||pi?1.:0.;wk=ti||pi?1.:ro?.6:0.;wa=pi?1.:0.;'
    return c + 'float an=wa>0.?lerp(an3.y,an3.z,wa):wk>0.?lerp(an3.x,an3.y,wk):lerp(PA.z,an3.x,wh);'
def pose(s): return 'if(PA.w>.5){' + GIRA + pesos(s) + 'float3 pp=WP+d;float2 kn=cHi+gg.r(cKn-cHi,an3.x),to=kn+gg.r(cAn-cKn,an3.y);pp.yz=(wa>0.?to+gg.r(pp.yz-cAn,an):wk>0.?kn+gg.r(pp.yz-cKn,an):cHi+gg.r(pp.yz-cHi,an))+PA.xy;d=pp-WP;}'
# Fibras del músculo: giran en hélice alrededor del eje del ventrículo; el dibujo viaja pegado al tejido
FIBRA = 'float3 u0=WP-cv;{float L=max(length(u0),.01);u0*=pow(max(L*L*L+DW*.2387,1e-3),1./3.)/L;}float3 ea=normalize(float3(.62,.5,-.6)),et=normalize(cross(ea,u0)+1e-4),eh=normalize(et*.5+ea*.87),ec=normalize(cross(eh,normalize(u0)));float fi;{float3 e1=normalize(cross(ea,float3(0,0,1))),e2=cross(ea,e1);float fa=atan2(dot(u0,e2),dot(u0,e1)),ho=dot(u0,ea),R0=3.6;float al=fa*R0*.5+ho*.87,ac=fa*R0*.87-ho*.5;fi=.65*k.n(float3(al*1.6,ac*17.,1.))+.35*k.n(float3(al*4.,ac*46.,5.));}'
# Impulso: se deshace el movimiento para saber qué punto del músculo es, y se lee cuándo se activa
ONDA = CORAZ + ISQ + 'if(ON<.5||N2.y<.5)return float3(0,0,0);float3 r=WP-cv;float L=max(length(r),.01);r*=pow(max(L*L*L+DW*.2387,1e-3),1./3.)/L;float3 v=((r+cv).xzy/100.-float3(-.04226,.3882,-.03577))/.002-.5;int3 b=(int3)floor(v);float3 f=v-b;float s=0,w=0;for(int k=0;k<8;k++){int3 o=int3(k&1,(k>>1)&1,k>>2),c=clamp(b+o,0,int3(63,58,59));float4 t=TI.Load(int3(c.x*60+c.z,c.y,0));float a=N2.y>1.5?t.g:t.r;float3 q=lerp(1.-f,f,(float3)o);float p=q.x*q.y*q.z;if(a>=0.){s+=a*p;w+=p;}}if(w<.02)return float3(0,0,0);float t0=s/w,dt=TL-t0;if(dt<-.05)dt+=PE;float o=exp(-dt*dt/2.2e-4),c=smoothstep(0.,.04,dt)*(1.-smoothstep(.26,.36,dt));return (float3(1.,.62,.08)*o*1.1+float3(.5,.10,.015)*c*.05)*(1.-iw);'
GH = dict(musculo=(.62, .15, .11), hueso=(.8, .74, .6), arteria=(1., .1, .08), vena=(.16, .28, 1.), nervio=(1., .78, .2), viscera=(.85, .4, .28), union=(.5, .6, .68), fascia=(.4, .5, .58), reconstruido=(.9, .3, .25), piel=(.34, .52, .72))
def nuevo(n):
    r = '/Game/Visor/' + n
    if EL.does_asset_exist(r): m = unreal.load_asset(r); ML.delete_all_material_expressions(m)
    else: m = AT.create_asset(n, '/Game/Visor', unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property('two_sided', True); return m
def custom(m, cod, tipo, y, ent, extra='', sale=()):
    c = ML.create_material_expression(m, unreal.MaterialExpressionCustom, -300, y); ins = []
    for n, _ in ent: i = unreal.CustomInput(); i.set_editor_property('input_name', n); ins.append(i)
    c.set_editor_property('inputs', ins); c.set_editor_property('output_type', tipo); c.set_editor_property('code', extra + cod)
    if sale:
        o = []
        for n in sale: q = unreal.CustomOutput(); q.set_editor_property('output_name', n); q.set_editor_property('output_type', F1); o.append(q)
        c.set_editor_property('additional_outputs', o)
    for n, e in ent:
        if not ML.connect_material_expressions(e, '', c, n): print('no conecta', n)
    return c
def fuentes(m, s):
    E = lambda c, y: ML.create_material_expression(m, c, -700, y)
    st = E(unreal.MaterialExpressionTextureObject, -200); st.set_editor_property('texture', rt); st.set_editor_property('sampler_type', unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR); u0 = E(unreal.MaterialExpressionTextureCoordinate, -100); u1 = E(unreal.MaterialExpressionTextureCoordinate, 350); u1.set_editor_property('coordinate_index', 1)
    f = dict(ST=st, U=u0, WV=E(unreal.MaterialExpressionWorldPosition, 220), NV=E(unreal.MaterialExpressionVertexNormalWS, 520))
    for i, k in enumerate(('PA', 'PB', 'PC')): f[k] = E(unreal.MaterialExpressionCollectionParameter, 1900 + i * 100); f[k].set_editor_property('collection', mpc); f[k].set_editor_property('parameter_name', 'Pose' + 'ABC'[i]); f[k + 'v'] = antes(m, f[k], 'ABC'[i], 1900 + i * 100)
    # El dibujo de la superficie va pegado al tejido: se lee en el sitio que tenía antes de moverse, y la normal gira con el hueso
    w0 = E(unreal.MaterialExpressionWorldPosition, 200); po = de(f, 'PA PB PC')
    if s != 'viscera': w0.set_editor_property('world_position_shader_offset', unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS); wp = w0
    else: wp = custom(m, 'if(PA.w<.5)return WP;' + GIRA + 'return float3(WP.x,cHi+gg.r(WP.yz-PA.xy-cHi,-PA.z));', F3, 2200, [('WP', w0), ('PA', f['PA'])])
    nn = custom(m, 'if(PA.w<.5)return N;' + GIRA + pesos(s) + 'return float3(N.x,gg.r(N.yz,an));', F3, 2300, [('WP', wp), ('N', f['NV']), ('U', u0)] + po)
    return dict(f, AX=u1, VC=E(unreal.MaterialExpressionVertexColor, 0), WP=wp, N=nn, CV=E(unreal.MaterialExpressionCameraVectorWS, 650))
def vivos(m, f):
    E = lambda c, y: ML.create_material_expression(m, c, -1000, y)
    for k, t, y in (('TN', rn, 0), ('TI', ri, 150), ('OR', ro, 1000)): f[k] = E(unreal.MaterialExpressionTextureObject, y); f[k].set_editor_property('texture', t); f[k].set_editor_property('sampler_type', unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    f['N2'] = E(unreal.MaterialExpressionTextureCoordinate, 300); f['N2'].set_editor_property('coordinate_index', 2)
    for i, (k, n) in enumerate((('DV', 'DV'), ('TL', 'Tl'), ('PE', 'Peri'), ('ON', 'Onda'), ('EX', 'Exa'), ('DVI', 'DVi'), ('GR', 'Gra'), ('TO', 'Tob'), ('CO', 'Cor'), ('AG', 'AcG'), ('AS', 'AcS'), ('AT', 'AcT'))): f[k] = E(unreal.MaterialExpressionCollectionParameter, 400 + i * 100); f[k].set_editor_property('collection', mpc); f[k].set_editor_property('parameter_name', n)
    return f
def antes(m, p, l, y):   # postura de este cuadro y del anterior: sin la anterior, el motor cree que nada se movió y deja motas detrás de la pierna
    a = ML.create_material_expression(m, unreal.MaterialExpressionCollectionParameter, -1000, y); a.set_editor_property('collection', mpc); a.set_editor_property('parameter_name', 'Antes' + l)
    s = ML.create_material_expression(m, unreal.MaterialExpressionPreviousFrameSwitch, -500, y)
    if not (ML.connect_material_expressions(p, '', s, 'Current Frame') and ML.connect_material_expressions(a, '', s, 'Previous Frame')): print('no conecta el cuadro anterior', ML.get_material_expression_input_names(s))
    return s
def fuerzas(m):   # fuerza de los 8 músculos de cada pierna: 1 y 2 la izquierda, 3 y 4 la derecha
    o = []
    for i in range(4): e = ML.create_material_expression(m, unreal.MaterialExpressionCollectionParameter, -700, 2600 + i * 100); e.set_editor_property('collection', mpc); e.set_editor_property('parameter_name', 'Fuer' + 'ABCD'[i]); o.append(('F%d' % (i + 1), e))
    return o
de = lambda f, l: [(k, f[k]) for k in l.split()]
mv = lambda f, l: de(dict(f, WP=f['WV'], N=f['NV'], PA=f['PAv'], PB=f['PBv'], PC=f['PCv']), l + ' PA PB PC')   # para mover vértices: el sitio y la normal sin tocar
def fija(m, n): 
    m.set_editor_property('used_with_nanite', n); ML.recompile_material(m); EL.save_loaded_asset(m)
def corte(m, y): c = ML.create_material_expression(m, unreal.MaterialExpressionCollectionParameter, -1000, y); c.set_editor_property('collection', mpc); c.set_editor_property('parameter_name', 'Corte'); return c
HAYC = 'bool ce=SG<0.&&dot(CT0.xyz,CT0.xyz)>.5;'
EST = 'float4 e4=ST.Load(int3((int)round(U.x),0,0));'
def solido(s, mask):
    esc, fib, rug, esp, sub, op, rel = T[s]
    d = dict(musculo='musculo', hueso='hueso', arteria='pared', vena='vena', nervio='tendon', viscera='intestino', union='tendon', fascia='tendon', reconstruido='pared', piel='grasa')[s]
    hondo = s in ('musculo', 'viscera', 'vena', 'arteria', 'reconstruido')
    if hondo and d not in PERF: PERF[d] = perfil(d, *OPT[d], .85, 1.95, .1 if d in ('hueso', 'tendon') else .14)
    m = nuevo('M_%s%s' % (s, '_m' if mask else '')); f = fuentes(m, s); W = [('WP', f['WP']), ('AX', f['AX'])]; Q = [('ST', f['ST']), ('U', f['U'])]
    m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_SUBSURFACE_PROFILE if hondo else unreal.MaterialShadingModel.MSM_SUBSURFACE)
    if hondo: m.set_editor_property('subsurface_profile', PERF[d])
    m.set_editor_property('tangent_space_normal', False); m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_MASKED if mask else unreal.BlendMode.BLEND_OPAQUE)
    fino = s in ('union', 'fascia'); R = (ejes(s) + RUIDO.replace('float3(AX.x,sqrt(saturate(1.-dot(AX,AX))),AX.y)', 'ta.xyz').replace('FIB', 'ta.w') if fino else RUIDO.replace('FIB', str(float(fib))));
    if fino: W.append(('U', f['U'])); assert 'ta.xyz' in R
    P = ML.connect_material_property
    # Relieve y color por tejido. Lo que no está medido es la forma del dibujo, no su color: el color sale de OPT.
    var = ('float g2=k.n(P*46.)*.75+k.n(P*170.)*.25;C*=.5+.62*fn;C=lerp(C,float3(.5,.4,.33),smoothstep(.62,.9,g2)*.16);C*=.84+.3*g2;' if s == 'musculo'
        else 'float g2=k.f(P*55.);C*=lerp(float3(.88,.84,.78),float3(1.05,1.02,.99),g2)*(.88+.18*g2);' if s == 'hueso'
        # tendón: nácar, haces de fibras de 1 a 4 mm con surcos entre ellos. El rojo baja más que el cálculo para que quede nácar y no crema
        else 'float g2=k.n(P*46.),ft=k.n(q*300.);C*=float3(.72,.94,.94)*(.55+.55*fn)*(.72+.45*ft)*(.92+.16*g2);' if fino
        else 'float g2=k.f(P*46.);C*=(.84+.3*fn)*lerp(float3(1.05,.95,.93),float3(.96,1.01,1.03),g2);')
    # Vasitos de la superficie: hilos finos de sangre, del mismo campo de ruido que el resto del relieve
    var += 'C=lerp(C,float3(.17,.012,.012),smoothstep(.05,0.,abs(g2-.46))*%g);' % (.34 if s in ('viscera', 'vena', 'musculo') else .05 if fino else .14)
    if s in ('arteria', 'vena'): var += 'if(OG==0.)C=lerp(C,float3(.608,.286,.237),smoothstep(.56,.82,fn)*%g);' % (.3 if s == 'arteria' else .1)   # el vaso va envuelto en grasa; los órganos que viven en este sistema, no
    # Lobulillos del hígado, esponja del pulmón y pliegues del intestino: el dibujo es supuesto, el color no
    if s in ('viscera', 'vena', 'reconstruido'): var += 'float gb=k.f(P*7.5);if(OG==%d.)C*=(.86+.26*gb)*(1.-.12*smoothstep(.45,.75,g2));if(OG==%d.)C*=.74+.58*gb;if(OG==%d.)C*=lerp(float3(1.14,.82,.78),float3(.86,1.06,1.02),gb)*(.84+.34*gb);' % (OG_['higado'], OG_['pulmon'], OG_['intestino'])
    vivos(m, f)
    if s in ('arteria', 'reconstruido'):   # vaso sin presión = sin sangre: se apaga
        p = custom(m, 'if(N2.x<0.)return 90.;int i=(int)round(N2.x);return TN.Load(int3(i%128,i/128,0)).r;', F1, 1750, de(f, 'N2 TN')); vi = ML.create_material_expression(m, unreal.MaterialExpressionVertexInterpolator, -100, 1750); ML.connect_material_expressions(p, '', vi, ''); f['PR'] = vi
    if s == 'viscera': var += CORAZ + ISQ + FIBRA + 'if(N2.y>.5){C=lerp(C,float3(.36,.045,.03),.55)*(.42+.95*fi);C=lerp(C,float3(.608,.286,.237),smoothstep(.66,.86,k.f(u0*1.3+7.))*.2*(1.-iw));}if(N2.y>1.5)C=lerp(C,float3(.05,.016,.075)*(.5+1.*fi),iw*.95);'
    if s in ('viscera', 'nervio', 'reconstruido'): var += 'float4 og=OR.Load(int3((int)round(U.x),0,0));C=lerp(C,og.rgb,og.a*.7);'
    ruga = rug * (1.25 if s in ('viscera', 'vena', 'arteria', 'reconstruido') else 1.35 if s == 'musculo' else 1.2)   # el tejido vivo está mojado: más liso que en seco
    col = custom(m, tejido(s) + 'float3 C=CT*(.88+.24*dot(pow(VC.rgb,2.2),float3(.34,.34,.34)));float fn=k.f(q*%g);%sRG=clamp(%g*(.6+.8*fn),.08,1.);return saturate(C);' % (esc, var + ('C=lerp(float3(.045,.012,.03),C,smoothstep(12.,42.,PR));' if 'PR' in f else ''), ruga), F3, 0, W + [('VC', f['VC'])] + ([] if fino or s in ('viscera', 'nervio', 'reconstruido') else [('U', f['U'])]) + (de(f, 'U OR') if s in ('viscera', 'nervio', 'reconstruido') else []) + (de(f, 'N2 TI DV DVI GR') if s == 'viscera' else []) + (de(f, 'PR') if 'PR' in f else []), R, ('RG',)); P(col, 'RG', MP.MP_ROUGHNESS)
    abre = mask and s in VIVO
    if abre:
        ct = corte(m, 3000); sg = ML.create_material_expression(m, unreal.MaterialExpressionTwoSidedSign, -1000, 3100); AB = [('CT0', ct), ('SG', sg)]
        cc = custom(m, HAYC + 'return ce?lerp(C,float3(.40,.06,.045),.55)*1.15:C;', F3, 100, AB + [('C', col)]); P(cc, '', MP.MP_BASE_COLOR)
    else: P(col, '', MP.MP_BASE_COLOR)
    P(custom(m, 'float3 u=q*%g;float e=.12,b=k.n(u);float3 g=float3(k.n(u+float3(e,0,0))-b,k.n(u+float3(0,e,0))-b,k.n(u+float3(0,0,e))-b)/e;float far=saturate(1.-length(fwidth(u))*1.6);%sreturn normalize(N-g*%g*far);' % (esc * 1.5, (HAYC + 'if(ce)N=CT0.xyz;') if abre else '', rel * .4), F3, 500, W + [('N', f['N'])] + (AB if abre else []), R), '', MP.MP_NORMAL)
    P(custom(m, EST + 'float f=pow(1.-saturate(abs(dot(N,CV))),2.);return e4.b*float3(1.,.62,.16)*(1.1+6.*f);', F3, 700, Q + [('N', f['N']), ('CV', f['CV'])]), '', MP.MP_EMISSIVE_COLOR)
    if s in VIVO:
        P(custom(m, MUEVE + pierna(s) + pose(s) + 'return d;', F3, 1400, mv(f, 'WP U N N2 TN DV EX TI DVI GR TO CO')), '', MP.MP_WORLD_POSITION_OFFSET)
        if s == 'viscera': o = custom(m, ONDA, F3, 1600, de(f, 'WP N2 TI DV TL PE ON DVI GR')); P(custom(m, EST + 'float f=pow(1.-saturate(abs(dot(N,CV))),2.);return OL+e4.b*float3(1.,.62,.16)*(1.1+6.*f);', F3, 700, Q + de(f, 'N CV') + [('OL', o)]), '', MP.MP_EMISSIVE_COLOR)
    else: P(custom(m, 'float3 d=0;' + pierna(s) + pose(s) + 'return d;', F3, 1400, mv(f, 'WP U TO CO')), '', MP.MP_WORLD_POSITION_OFFSET)
    if s == 'musculo': P(custom(m, EST + 'float f=pow(1.-saturate(abs(dot(N,CV))),2.);int id=(int)round(U.x);float q=(id==34||id==35||id==40||id==41)?AG:(id==114||id==115)?AS:(id==116||id==117)?AT:0.;if(PA.w>.5){bool iz=WV.x>0.;float4 a=iz?F1:F3,b=iz?F2:F4;q=(id==80||id==81)?a.x:(id==88||id==89||id==102||id==103)?a.y:(id==106||id==107)?a.z:(id==36||id==37||(id>=110&&id<=113)||id==126||id==127)?a.w:(id>=120&&id<=125)?b.x:(id==34||id==35||id==40||id==41)?b.y:(id==114||id==115)?b.z:(id==116||id==117)?b.w:0.;return pow(max(q,0.),1.2)*float3(14.,4.6,.1)+e4.b*float3(1.,.62,.16)*(1.1+6.*f);}return q*float3(.55,.13,.02)*.6+e4.b*float3(1.,.62,.16)*(1.1+6.*f);', F3, 700, Q + de(f, 'N CV AG AS AT PA WV') + fuerzas(m)), '', MP.MP_EMISSIVE_COLOR)
    if abre: P(custom(m, EST + 'return e4.r>.8&&dot(CT0.xyz,CT0.xyz)>.5&&dot(CT0.xyz,WP)>CT0.w?0.:e4.r;', F1, 1200, Q + [('CT0', ct), ('WP', f['WP'])]), '', MP.MP_OPACITY_MASK)
    elif mask: P(custom(m, EST + 'return e4.r;', F1, 1200, Q), '', MP.MP_OPACITY_MASK)
    c = ML.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -300, 800); c.set_editor_property('constant', unreal.LinearColor(*sub, 1)); P(custom(m, CORAZ + ISQ + 'float4 og=OR.Load(int3((int)round(U.x),0,0));return lerp(S*(N2.y>.5?.55:1.),float3(.02,.006,.04),iw*step(1.5,N2.y))*(1.-.85*og.a);', F3, 800, [('S', c), ('WP', f['WP'])] + de(f, 'U OR N2 TI DV DVI GR')) if s == 'viscera' else custom(m, 'return S*smoothstep(12.,42.,PR);', F3, 800, [('S', c)] + de(f, 'PR')) if 'PR' in f else c, '', MP.MP_SUBSURFACE_COLOR)
    for val, prop, y in ((esp * .4, MP.MP_SPECULAR, 950), ((1 - op) * (.45 if hondo else 1.), MP.MP_OPACITY, 1050)): k = ML.create_material_expression(m, unreal.MaterialExpressionConstant, -300, y); k.set_editor_property('r', val); P(k, '', prop)
    fija(m, True)
def fantasma(s):
    m = nuevo('M_%s_x' % s); f = vivos(m, fuentes(m, s)); Q = [('ST', f['ST']), ('U', f['U'])]; pf, a, b = (3., .0, 1.5) if s == 'piel' else (2.2, .035, .5)
    m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT); m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_ADDITIVE)
    ML.connect_material_property(custom(m, EST + 'float f=pow(1.-saturate(abs(dot(normalize(N),CV))),%g);float4 og=OR.Load(int3((int)round(U.x),0,0));return e4.g*lerp(float3(%g,%g,%g),og.rgb*1.6,og.a)*(1.+1.5*og.a)*(%g+%g*f)*12.*(SD<1200.?.28:1.);' % (pf, *GH[s], a, b), F3, 0, Q + [('OR', f['OR']), ('N', f['N']), ('CV', f['CV']), ('SD', ML.create_material_expression(m, unreal.MaterialExpressionSceneDepth, -700, 800))]), '', MP.MP_EMISSIVE_COLOR)
    v = s in VIVO
    ML.connect_material_property(custom(m, EST + (MUEVE if v else 'float3 d=0;') + pierna(s) + pose(s) + 'return e4.g>.002?d:-WP;', F3, 400, Q + (mv(f, 'WP N N2 TN DV EX TI DVI GR TO CO') if v else mv(f, 'WP TO CO'))), '', MP.MP_WORLD_POSITION_OFFSET); fija(m, False)
def sangre():
    m = nuevo('M_sangre'); f = vivos(m, fuentes(m, 'arteria')); Q = de(f, 'ST U'); m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT); m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_ADDITIVE)
    p = custom(m, 'if(N2.x<0.)return -1.;int i=(int)round(N2.x);return TN.Load(int3(i%128,i/128,0)).r;', F1, 100, de(f, 'N2 TN')); vi = ML.create_material_expression(m, unreal.MaterialExpressionVertexInterpolator, -100, 100)
    print('interpola', ML.connect_material_expressions(p, '', vi, ''))
    ML.connect_material_property(custom(m, EST + 'float f=1.-saturate(abs(dot(normalize(N),CV))),t=saturate((PR-60.)/85.);if(PR<-5.)return float3(0,0,0);float3 c=PR<0.?float3(.06,.14,.36):lerp(float3(.1,.0,.1),lerp(float3(.75,.02,.03),float3(1.,.42,.06),smoothstep(.55,1.,t)),smoothstep(0.,.55,t));return (c*(PR<0.?.35:1.)*(.16+.75*f*f)+e4.b*float3(1.,.62,.16)*(.12+f*f))*e4.g*5.;', F3, 0, Q + de(f, 'N CV') + [('PR', vi)]), '', MP.MP_EMISSIVE_COLOR)
    ML.connect_material_property(custom(m, EST + MUEVE + pierna('arteria') + pose('arteria') + 'return e4.g>.002?d:-WP;', F3, 400, Q + mv(f, 'WP N N2 TN DV EX TI DVI GR TO CO')), '', MP.MP_WORLD_POSITION_OFFSET); fija(m, False)
    m = nuevo('M_globulo'); m.set_editor_property('two_sided', False); m.set_editor_property('used_with_instanced_static_meshes', True)
    def k3(v, y): c = ML.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -300, y); c.set_editor_property('constant', unreal.LinearColor(*v, 1)); return c
    ML.connect_material_property(k3((.58, .008, .012), 0), '', MP.MP_BASE_COLOR); ML.connect_material_property(k3((1.5, .03, .035), 200), '', MP.MP_EMISSIVE_COLOR); c = ML.create_material_expression(m, unreal.MaterialExpressionConstant, -300, 400); c.set_editor_property('r', .38); ML.connect_material_property(c, '', MP.MP_ROUGHNESS); fija(m, False)
SM = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem); ma = json.load(open(D + 'importado.json')); MA = {}
for r in ma:
    s = r.split('/')[3]; a = unreal.load_asset(r); MA[s] = r
    b = SM.get_lod_build_settings(a, 0)
    if not b.get_editor_property('use_full_precision_u_vs'):
        b.set_editor_property('use_full_precision_u_vs', True); b.set_editor_property('generate_lightmap_u_vs', False); SM.set_lod_build_settings(a, 0, b)
        n = SM.get_nanite_settings(a); n.set_editor_property('enabled', True); n.set_editor_property('fallback_target', unreal.NaniteFallbackTarget.PERCENT_TRIANGLES); n.set_editor_property('fallback_percent_triangles', 1.0); SM.set_nanite_settings(a, n, True)
        a.get_editor_property('body_setup').set_editor_property('collision_trace_flag', unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE); EL.save_loaded_asset(a)
    print(s, a.get_num_triangles(0), 'original', ma[r]['tri'])
for s in J['sis']:
    if TODO_ or s in VIVO or s == 'nervio': solido(s, False); solido(s, True)
    fantasma(s)
m = nuevo('M_fondo'); m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT); ML.connect_material_property(custom(m, 'float2 u=GetViewportUV(Parameters)-float2(.58,.45);u.x*=1.5;float d=saturate(length(u)*1.25);return lerp(float3(.039,.039,.042),float3(.0035,.0035,.0038),smoothstep(0.,1.,d))*12.;', F3, 0, []), '', MP.MP_EMISSIVE_COLOR); fija(m, False)
# Piso del modo Cuerpo: gris oscuro con rayas cada 25 cm, para ver dónde apoya
m = nuevo('M_piso'); b_ = ML.create_material_expression(m, unreal.MaterialExpressionCollectionParameter, -700, 200); b_.set_editor_property('collection', mpc); b_.set_editor_property('parameter_name', 'PoseB'); w_ = ML.create_material_expression(m, unreal.MaterialExpressionWorldPosition, -700, 0)
ML.connect_material_property(custom(m, 'float2 u=WP.xy/25.,a=abs(frac(u-.5)-.5)/max(fwidth(u),1e-4);float l=1.-saturate(min(a.x,a.y)-.4);return lerp(float3(.02,.02,.022),float3(.06,.06,.065),l);', F3, 0, [('WP', w_)]), '', MP.MP_BASE_COLOR); w_.set_editor_property('world_position_shader_offset', unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS); ML.connect_material_property(custom(m, 'return float3(0.,-PB.w,0.);', F3, 700, [('PB', antes(m, b_, 'B', 200))]), '', MP.MP_WORLD_POSITION_OFFSET); c = ML.create_material_expression(m, unreal.MaterialExpressionConstant, -300, 400); c.set_editor_property('r', .7); ML.connect_material_property(c, '', MP.MP_ROUGHNESS); fija(m, False)
sangre()
m = nuevo('M_coagulo'); c = ML.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -300, 0); c.set_editor_property('constant', unreal.LinearColor(.05, .002, .006, 1)); ML.connect_material_property(c, '', MP.MP_BASE_COLOR); fija(m, False)
# Patio real (foto panorámica) proyectado en el suelo y alrededor, para la vista de realidad aumentada
pa = unreal.load_asset('/Engine/EditorMaterials/AssetViewer/EpicQuadPanorama_CC+EV1'); print('panorama', type(pa), pa.blueprint_get_size_x() if hasattr(pa, 'blueprint_get_size_x') else '')
for n, suelo in (('M_patio', 0), ('M_suelo', 1)):
    m = nuevo(n); m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT); t = ML.create_material_expression(m, unreal.MaterialExpressionTextureObject, -700, 0); t.set_editor_property('texture', pa); wp = ML.create_material_expression(m, unreal.MaterialExpressionWorldPosition, -700, 200)
    ML.connect_material_property(custom(m, 'float3 d=normalize(WP-float3(0,0,74.));float3 C=TextureCubeSampleLevel(T,TSampler,d,0).rgb;' + ('float R=length(WP.xy);float2 q=WP.xy/75.,e=abs(frac(q)-.5);float jl=smoothstep(.485,.495,max(e.x,e.y))*saturate(1.6-R/900.);float id=frac(sin(dot(floor(q),float2(12.99,78.23)))*43758.5),gr=frac(sin(dot(floor(WP.xy*2.2),float2(12.99,78.23)))*43758.5);float3 S=float3(.26,.245,.225)*(.85+.25*id+.16*gr*saturate(1.3-R/500.))*(1.-.6*jl);C=lerp(S,C,smoothstep(3500.,5400.,R));float s=exp(-dot(WP.xy*float2(1.,1.25),WP.xy*float2(1.,1.25))/900.);C*=1.-.72*s;' if suelo else '') + 'return C*2.6;', F3, 0, [('T', t), ('WP', wp)]), '', MP.MP_EMISSIVE_COLOR)
    if suelo: c = ML.create_material_expression(m, unreal.MaterialExpressionConstant, -300, 400); c.set_editor_property('r', 3000.); ML.connect_material_property(c, '', MP.MP_PIXEL_DEPTH_OFFSET)
    fija(m, False)
exec(open(D + 'estudio_mat.py', encoding='utf8').read())
exec(open(D + 'cuerpo_mat.py', encoding='utf8').read())
json.dump(MA, open(D + 'mallas.json', 'w')); print('listo')

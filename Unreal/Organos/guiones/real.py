# El corazon con acabado realista, guiandonos de la imagen de referencia del usuario.
# La FORMA no se toca: sale tal cual de las mallas de Organos/malla/*.obj.
# Lo unico que se cambia es como se ve: materiales, grasa de los surcos, luz y camara.
#
# Lo que da el realismo en la referencia, y que aqui se reproduce:
#   1. brillo humedo en todo el tejido (una capa fina encima, como mojado)
#   2. grasa amarilla palida metida en los surcos, siguiendo las coronarias
#   3. arterias en relieve, no rayas pintadas encima
#   4. el musculo con vetas finas, no liso
#   5. luz grande y suave de un lado, y un contraluz que recorta el borde
#   6. fondo azul verdoso oscuro, mas claro en el centro
#
#   blender -b --factory-startup -noaudio -P real.py -- <salida.png> [ancho] [giro]
import bpy, bmesh, sys, os, json, math, random
from mathutils import Vector, Matrix

A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
SAL = A[0] if A else 'real.png'
RES = int(A[1]) if len(A) > 1 else 1200
GIRO = float(A[2]) if len(A) > 2 else 0.
AQ = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
M = AQ + '/../malla'
EJ = json.load(open(AQ + '/ejes.json'))

S = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
S.render.engine = 'BLENDER_EEVEE_NEXT'
S.render.resolution_x = S.render.resolution_y = RES
S.view_settings.view_transform = 'AgX'
S.view_settings.look = 'AgX - Medium High Contrast'
try:
    S.eevee.use_raytracing = True
    S.eevee.ray_tracing_options.screen_trace_quality = .5
    S.eevee.use_shadow_jitter_viewport = True
except Exception: pass

# ---------------------------------------------------------------- el fondo
# Azul verdoso oscuro, mas claro justo detras del corazon, como en la referencia.
W = bpy.data.worlds.new('w'); S.world = W; W.use_nodes = True
nt = W.node_tree
for n in list(nt.nodes):
    if n.type != 'OUTPUT_WORLD': nt.nodes.remove(n)
sal = nt.nodes['World Output']
tc = nt.nodes.new('ShaderNodeTexCoord')
gr = nt.nodes.new('ShaderNodeTexGradient'); gr.gradient_type = 'SPHERICAL'
mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.6, 1.6, 1.6)
ra = nt.nodes.new('ShaderNodeValToRGB')
ra.color_ramp.elements[0].position = .25; ra.color_ramp.elements[0].color = (.006, .016, .022, 1)
ra.color_ramp.elements[1].position = .92; ra.color_ramp.elements[1].color = (.055, .105, .125, 1)
bg = nt.nodes.new('ShaderNodeBackground')
nt.links.new(tc.outputs['Window'], mp.inputs['Vector'])
nt.links.new(mp.outputs['Vector'], gr.inputs['Vector'])
nt.links.new(gr.outputs['Fac'], ra.inputs['Fac'])
nt.links.new(ra.outputs['Color'], bg.inputs['Color'])
nt.links.new(bg.outputs['Background'], sal.inputs['Surface'])

# ---------------------------------------------------------------- materiales
def pon(b, k, v):
    if k in b.inputs: b.inputs[k].default_value = v

def tejido(nom, col, rug=.40, sss=.22, radio=(1., .32, .22), escala=.5,
           capa=.30, veta=0., vescala=140., vfuerza=.12):
    """Un material de carne: color, algo de luz que entra y sale, y encima
    una capa fina brillante, que es lo que hace que parezca mojado."""
    m = bpy.data.materials.new(nom); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    pon(b, 'Base Color', (*col, 1)); pon(b, 'Roughness', rug); pon(b, 'Metallic', 0.)
    pon(b, 'Subsurface Weight', sss)
    if 'Subsurface Radius' in b.inputs: b.inputs['Subsurface Radius'].default_value = radio
    pon(b, 'Subsurface Scale', escala)
    pon(b, 'Coat Weight', capa); pon(b, 'Coat Roughness', .10)
    if veta:
        # vetas finas: ruido estirado, metido como relieve y como variacion de color
        tx = nt.nodes.new('ShaderNodeTexCoord')
        mpp = nt.nodes.new('ShaderNodeMapping')
        mpp.inputs['Scale'].default_value = (1., 1., 7.)
        nz = nt.nodes.new('ShaderNodeTexNoise')
        nz.inputs['Scale'].default_value = vescala
        nz.inputs['Detail'].default_value = 6.
        nz.inputs['Roughness'].default_value = .62
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = vfuerza
        bp.inputs['Distance'].default_value = .012
        nt.links.new(tx.outputs['Object'], mpp.inputs['Vector'])
        nt.links.new(mpp.outputs['Vector'], nz.inputs['Vector'])
        nt.links.new(nz.outputs['Fac'], bp.inputs['Height'])
        nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
        mx = nt.nodes.new('ShaderNodeMixRGB'); mx.blend_type = 'MULTIPLY'
        mx.inputs['Fac'].default_value = veta
        mx.inputs['Color1'].default_value = (*col, 1)
        nt.links.new(nz.outputs['Fac'], mx.inputs['Color2'])
        nt.links.new(mx.outputs['Color'], b.inputs['Base Color'])
    return m

MAT = {
  # el musculo del ventriculo: rojo ladrillo, con vetas
  'pared_ventriculo':    tejido('miocardio', (.345, .092, .080), .38, .26, (1., .30, .20), .55, .34, .55, 150., .16),
  'pared_auricula_izq':  tejido('auricula_i', (.300, .120, .135), .44, .24, (1., .35, .30), .55, .30, .35, 120., .10),
  'pared_auricula_der':  tejido('auricula_d', (.280, .115, .145), .44, .24, (1., .35, .30), .55, .30, .35, 120., .10),
  'papilares':           tejido('papilar',   (.380, .120, .100), .40, .26, (1., .30, .20), .5,  .30),
  # los grandes vasos: pared gruesa y palida, mas lisa
  'aorta':               tejido('aorta',     (.400, .215, .190), .46, .20, (1., .45, .40), .6,  .22),
  'tronco_pulmonar':     tejido('pulmonar',  (.360, .200, .195), .46, .20, (1., .45, .40), .6,  .22),
  'cavas':               tejido('cava',      (.255, .180, .205), .48, .18, (1., .45, .50), .6,  .20),
  'venas_pulmonares':    tejido('venapulm',  (.330, .170, .170), .46, .20, (1., .42, .38), .6,  .20),
  # las coronarias, en relieve y mas vivas
  'coronarias':          tejido('coronaria', (.480, .085, .070), .30, .18, (1., .28, .20), .35, .45),
  'venas_cardiacas':     tejido('venacard',  (.105, .095, .190), .34, .14, (.6, .55, 1.0), .35, .40),
  'seno_coronario':      tejido('seno',      (.120, .105, .195), .36, .14, (.6, .55, 1.0), .35, .38),
}
GRASA = tejido('grasa', (.600, .440, .175), .44, .40, (1., .72, .35), .8, .22, .30, 42., .30)

# ---------------------------------------------------------------- las piezas
FUERA = ['pared_ventriculo', 'pared_auricula_izq', 'pared_auricula_der',
         'aorta', 'tronco_pulmonar', 'cavas', 'venas_pulmonares',
         'coronarias', 'venas_cardiacas', 'seno_coronario']
TUBOS = {'aorta', 'tronco_pulmonar', 'cavas', 'venas_pulmonares',
         'coronarias', 'venas_cardiacas', 'seno_coronario'}

def carga(nom):
    f = '%s/%s.obj' % (M, nom)
    if not os.path.exists(f): return None
    antes = set(bpy.data.objects)
    bpy.ops.wm.obj_import(filepath=f, forward_axis='Y', up_axis='Z')
    nuevos = [o for o in bpy.data.objects if o not in antes]
    if not nuevos: return None
    for o in nuevos[1:]:
        o.select_set(True)
    if len(nuevos) > 1:
        bpy.context.view_layer.objects.active = nuevos[0]
        nuevos[0].select_set(True)
        bpy.ops.object.join()
    o = nuevos[0]; o.name = nom
    o.data.materials.clear(); o.data.materials.append(MAT[nom])
    for p in o.data.polygons: p.use_smooth = True
    if nom in TUBOS:
        # los tubos venian con caras planas, se les ven los lados: se redondean
        sub = o.modifiers.new('sub', 'SUBSURF'); sub.levels = sub.render_levels = 2
    return o

PIEZAS = [p for p in (carga(n) for n in FUERA) if p]

# ---------------------------------------------------------------- la grasa
# En la referencia la grasa amarilla va metida en los surcos, acompañando a las
# coronarias. Aqui se siembra a lo largo de las propias coronarias, con bolas que
# se funden entre si, para que salga en lobulos y no en pelotas sueltas.
cor = bpy.data.objects.get('coronarias')
if cor:
    V = [cor.matrix_world @ v.co for v in cor.data.vertices]
    rnd = random.Random(11)
    cen = Vector(EJ['cen']); L = Vector(EJ['L']).normalized()
    # mas grasa cerca de la base (arriba), que es donde estan los surcos
    alt = [(v - cen).dot(L) for v in V]
    amin, amax = min(alt), max(alt)
    cand = [v for v, a in zip(V, alt) if rnd.random() < .5 + .5 * (a - amin) / max(1e-6, amax - amin)]
    rnd.shuffle(cand)
    cand = cand[:220]
    mb = bpy.data.metaballs.new('grasa')
    mb.resolution = .09; mb.render_resolution = .055
    ob = bpy.data.objects.new('grasa', mb); S.collection.objects.link(ob)
    ob.data.materials.append(GRASA)
    for v in cand:
        e = mb.elements.new()
        e.co = ob.matrix_world.inverted() @ v
        e.radius = rnd.uniform(.26, .52)
        e.stiffness = 2.

# ---------------------------------------------------------------- camara y luz
cen = Vector(EJ['cen']); L = Vector(EJ['L']).normalized(); n4 = Vector(EJ['n4']).normalized()
r = Vector(EJ['r']).normalized()
if GIRO:
    q = Matrix.Rotation(math.radians(GIRO), 4, L)
    n4 = (q @ n4).normalized(); r = (q @ r).normalized()

dist = EJ['tam'] * 2.3
ojo = cen - n4 * dist + L * EJ['tam'] * .06
c = bpy.data.cameras.new('cam'); c.lens = 85.
cam = bpy.data.objects.new('cam', c); cam.location = ojo
S.collection.objects.link(cam)
d = cen - ojo
cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
# que el eje largo del corazon salga vertical
cam.rotation_mode = 'QUATERNION'
cam.rotation_quaternion = d.to_track_quat('-Z', 'Y')
arr = cam.matrix_world.to_quaternion() @ Vector((0, 1, 0))
ang = math.atan2(arr.cross(L).dot(d.normalized()), arr.dot(L))
cam.rotation_quaternion = (Matrix.Rotation(-ang, 4, d.normalized()).to_quaternion()
                           @ cam.rotation_quaternion)
S.camera = cam

def area(nom, pot, pos, mira, tam, col=(1, 1, 1)):
    d = bpy.data.lights.new(nom, 'AREA'); d.energy = pot; d.size = tam; d.color = col
    o = bpy.data.objects.new(nom, d); o.location = pos; S.collection.objects.link(o)
    o.rotation_euler = (Vector(mira) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
    S.collection.objects.link
    return o

T = EJ['tam']
# luz grande y suave desde arriba a la izquierda: la que hace el brillo ancho
area('clave', 110 * T * T, cen + (-n4 * 1.5 - r * 1.3 + L * 1.5) * T, cen, T * 3.2)
# relleno frio por la derecha, flojo, para que la sombra no quede negra
area('relleno', 26 * T * T, cen + (-n4 * 1.2 + r * 1.9 - L * .5) * T, cen, T * 3.6, (.62, .76, 1.))
# contraluz por detras: recorta el borde y separa del fondo
area('contra', 70 * T * T, cen + (n4 * 1.7 + r * .8 + L * 1.0) * T, cen, T * 2.4, (.78, .88, 1.))

S.render.image_settings.file_format = 'PNG'
S.render.filepath = SAL
bpy.ops.render.render(write_still=True)
print('LISTO', SAL)

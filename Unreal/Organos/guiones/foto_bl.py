# Dentro de Blender, oculto: una foto por llamada.  -- vista salida
import bpy,sys,json,os
from mathutils import Vector as V
D=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','malla',*os.environ.get('CARPETA','valvas').split('/')))+'/'     # CARPETA=lleno/valvas para el corazon lleno
vista,sal=sys.argv[sys.argv.index('--')+1:][:2]
C=json.load(open(D+'camara.json'));L,r,e2=(V(C[k]) for k in ('L','r','e2'))
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
def mat(n,c,ru=.45,ss=.0,al=1):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=ru;b.inputs['Coat Weight'].default_value=.35;b.inputs['Coat Roughness'].default_value=.25
    if ss: b.inputs['Subsurface Weight'].default_value=ss;b.inputs['Subsurface Radius'].default_value=(.3,.1,.06)
    if al<1: b.inputs['Alpha'].default_value=al;m.surface_render_method='BLENDED'
    return m
valva=mat('valva',(.80,.56,.42),.4,.15);cue=mat('cuerda',(.92,.84,.70),.35);pap=mat('papilar',(.42,.075,.055),.5,.1);mus=mat('musculo',(.36,.06,.045),.55,.1);tajo=mat('tajo',(.50,.12,.09),.6,.1);viejo=mat('viejo',(.80,.56,.42),.45)
def obj(n,m,corte=None,suave=0,plano=False):
    vs=[];fs=[]
    for l in open(D+n+'.obj'):
        s=l.split()
        if s[0]=='v': vs.append([float(x) for x in s[1:4]])
        else: fs.append([int(x)-1 for x in s[1:4]])
    d=bpy.data.meshes.new(n);d.from_pydata(vs,[],fs);o=bpy.data.objects.new(n,d);S.collection.objects.link(o);d.materials.append(m)
    if corte:
        import bmesh
        b=bmesh.new();b.from_mesh(d);bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-4);bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],plane_co=corte[0],plane_no=corte[1],clear_outer=True)
        e=[x for x in b.edges if x.is_boundary];bmesh.ops.triangle_fill(b,edges=e,use_beauty=True);b.to_mesh(d);b.free()
    if suave: x=o.modifiers.new('s','SUBSURF');x.levels=x.render_levels=suave
    if not plano:
        for p in d.polygons: p.use_smooth=True
        if corte:      # la cara del corte es plana
            pl=[p for p in d.polygons if abs(p.normal.dot(corte[1]))>.999 and abs((p.center-corte[0]).dot(corte[1]))<1e-3]
            for p in pl: p.use_smooth=False
            d.materials.append(tajo)
            for p in pl: p.material_index=1
    return o
v,modo=vista.split('_')[:2]
if v=='4c':          # corazon entero, abierto por el plano de cuatro camaras (o cerrado: 4c_fuera)
    n=L.cross(r).normalized();c0=V(C['c']);d=-n if n.dot(V((0,0,1)))<0 else n;q=(c0,d)
    vena=mat('vena',(.16,.20,.42),.45);art=mat('arteria',(.62,.10,.07),.42);aur=mat('auricula',(.46,.12,.11),.5,.1);cor=mat('coronaria',(.75,.16,.06),.4)
    ab=None if modo=='fuera' else q
    for k,m_ in (('pared_ventriculo',mus),('pared_auricula_izq',aur),('pared_auricula_der',aur),('aorta',art),('tronco_pulmonar',vena),('cavas',vena),('venas_pulmonares',art),('seno_coronario',vena),('coronarias',cor),('venas_cardiacas',vena)): obj('../'+k,m_,corte=ab)
    for k in ('valvula_aortica','valvula_pulmonar'): obj('../'+k,valva,corte=ab)
    if ab:
        for k in (1937,1947,1938,1948,1951): obj(str(k),valva)
        for k in ('cuerdas_mitral','cuerdas_tricuspide'): obj(k,cue)
        for k in ('atlas_376','papilar_pm','atlas_375','atlas_377','atlas_378'): obj(k,pap)
    m=c0+L*1.6+r*1.2;ancho=16.5
else:
    H=dict(mit=(1937,1947),tri=(1938,1948,1951))[v]
    if modo=='antes':
        for i in H: obj('atlas_%d'%i,viejo)
        for i in ((374,376) if v=='mit' else (375,377,378)): obj('atlas_%d'%i,pap)
    else:
        for i in H: obj(str(i),valva)
        obj('cuerdas_'+('mitral' if v=='mit' else 'tricuspide')+('' if modo=='dentro' and v=='tri' else '_papilar'),cue)
        for n in (('atlas_376','papilar_pm') if v=='mit' else ('atlas_375','atlas_377','atlas_378')): obj(n,pap)
    m=V(C[v]);a={'mit':(-r*.8-e2*.75,e2*.9-r*.35),'tri':(r*.9-e2*.35,e2*.9+r*.3)}[v];d=a[1 if 'b' in vista.split('_')[2:] else 0].normalized();ancho=9.2
    if modo=='dentro': # la pared abierta por un plano que pasa por delante de los papilares
        obj('pared_ventriculo',mus,corte=(m+d*(.9 if v=='mit' else 1.2),d));ancho=9.5
    m=m-L*(1.5 if v=='mit' else 2.0);ancho=ancho if modo=='dentro' else (7.6 if v=='mit' else 8.8)
    if 'cerca' in vista: m=m+L*1.4;ancho=4.6
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);S.collection.objects.link(co);S.camera=co;cam.type='ORTHO';cam.ortho_scale=ancho
pos=m+d*40+(L*7 if v!='4c' else L*0);co.location=pos;z=(pos-m).normalized();x=L.cross(z).normalized();y=z.cross(x)
from mathutils import Matrix
R=Matrix((x,y,z)).transposed();co.matrix_world=Matrix.Translation(pos)@R.to_4x4()
def sol(dx,dy,dz,e,ang,cl):
    l=bpy.data.lights.new('s','SUN');l.energy=e;l.angle=ang;l.color=cl;o=bpy.data.objects.new('s',l);S.collection.objects.link(o);q=(x*dx+y*dy+z*dz).normalized();o.rotation_euler=q.to_track_quat('Z','Y').to_euler()
sol(-.7,.8,.9,3.6,.12,(1,.95,.9));sol(.9,.1,.5,1.1,.5,(.75,.85,1));sol(.2,.7,-.9,2.2,.2,(1,.9,.85))
if modo in('dentro','corte'): sol(.1,.15,1,2.2,.3,(1,.93,.88))
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.012,.012,.016,1);w.node_tree.nodes['Background'].inputs[1].default_value=1
MOT=os.environ.get('MOTOR','eevee');PX=int(os.environ.get('PX','1300'))
print('ESCENA LISTA',flush=True)
if MOT=='ciclos':
    S.render.engine='CYCLES';S.cycles.samples=int(os.environ.get('MU','64'));S.cycles.use_denoising=True;pr=bpy.context.preferences.addons['cycles'].preferences;pr.compute_device_type='OPTIX';pr.get_devices()
    for q_ in pr.devices: q_.use=q_.type=='OPTIX';print('APARATO',q_.name,q_.type,q_.use,flush=True)
    S.cycles.device='GPU'
else: S.render.engine='BLENDER_EEVEE_NEXT';S.eevee.taa_render_samples=48;S.eevee.use_raytracing=True
S.render.resolution_x=S.render.resolution_y=PX;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.render.filepath=os.path.abspath(sal);bpy.ops.render.render(write_still=True)

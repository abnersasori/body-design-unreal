# Dentro de Blender, oculto.  -- carpeta nombre salida_prefijo   (corte de cuatro camaras y mapa de grosor, misma escala y mismo encuadre)
import bpy,bmesh,sys,os,numpy as np
from mathutils import Vector as V,Matrix
d,nom,sal=sys.argv[sys.argv.index('--')+1:][:3];d=os.path.abspath(d);Z=np.load(os.path.join(os.environ['TEMP'],'par_%s.npz'%nom));c,L,r=(V(Z[k]) for k in('c','L','r'));n=L.cross(r).normalized();n=-n if n.z<0 else n
import time;T0=time.time();que=sys.argv[-1]          # corte | lat | tab
def di(*a): print('PASO %.0f'%(time.time()-T0),*a,flush=True)
def lee(k):
    v=[];f=[]
    for l in open(d+'/'+k+'.obj'):
        s=l.split()
        (v.append([float(x) for x in s[1:4]]) if s[0]=='v' else f.append([int(x)-1 for x in s[1:4]]))
    return v,f
def esc():
    bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.samples=32;S.cycles.use_denoising=True;p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices()
    for q in p.devices: q.use=q.type=='OPTIX'
    S.cycles.device='GPU';S.render.resolution_x=S.render.resolution_y=800;S.view_settings.view_transform='Standard';w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.012,.012,.016,1);return S
def mat(col=None,ru=.5):
    m=bpy.data.materials.new('m');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=ru
    if col: b.inputs['Base Color'].default_value=(*col,1)
    else: a=m.node_tree.nodes.new('ShaderNodeVertexColor');a.layer_name='c';m.node_tree.links.new(a.outputs[0],b.inputs['Base Color'])
    return m
def pon(S,v,f,m,corte=False,tajo=None):
    me=bpy.data.meshes.new('o');me.from_pydata(v,[],f);o=bpy.data.objects.new('o',me);S.collection.objects.link(o);me.materials.append(m)
    di('malla',len(f))
    if corte:
        b=bmesh.new();b.from_mesh(me);bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-4);bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],plane_co=c,plane_no=n,clear_outer=True);bmesh.ops.triangle_fill(b,edges=[e for e in b.edges if e.is_boundary],use_beauty=True);b.to_mesh(me);b.free()
    for p in me.polygons: p.use_smooth=True
    if corte:
        me.materials.append(tajo)
        for p in me.polygons:
            if abs(p.normal.dot(n))>.999 and abs((p.center-c).dot(n))<1e-3: p.use_smooth=False;p.material_index=1
    return me
def foto(S,dir,cen,ancho,p):
    z=dir.normalized();x=L.cross(z).normalized();y=z.cross(x);R=Matrix((x,y,z)).transposed();k=bpy.data.cameras.new('c');k.type='ORTHO';k.ortho_scale=ancho;o=bpy.data.objects.new('c',k);S.collection.objects.link(o);S.camera=o;o.matrix_world=Matrix.Translation(cen+z*40)@R.to_4x4()
    for q,e,g in(((-.6,.7,.9),2.6,.2),((.8,.1,.7),1.2,.5),((0,.1,1),1.2,.4)):
        l=bpy.data.lights.new('s','SUN');l.energy=e;l.angle=g;o=bpy.data.objects.new('s',l);S.collection.objects.link(o);o.rotation_euler=(x*q[0]+y*q[1]+z*q[2]).to_track_quat('Z','Y').to_euler()
    di('pinta');S.render.filepath=os.path.abspath(p);bpy.ops.render.render(write_still=True)
if que=='corte':
    S=esc();ta=[mat((.78,.38,.32)),mat((.62,.30,.36))];pa=[mat((.36,.06,.045)),mat((.40,.10,.11))]
    for k,i in(('pared_ventriculo',0),('pared_auricula_izq',1),('pared_auricula_der',1)): pon(S,*lee(k),pa[i],True,ta[i])
    foto(S,n,c+L*1.6+r*1.2,15.5,sal+'_corte.png')
    sys.exit()
v,f=lee('cavidad_vi');vv=np.array(v);ok=np.isfinite(Z['G']);p,G=Z['p'][ok],Z['G'][ok]
t=np.empty(len(vv))
for i in range(0,len(vv),500): D=((vv[i:i+500,None]-p[None])**2).sum(2);w=np.exp(-D/(2*.35**2));w[D>1]=0;s=w.sum(1);t[i:i+500]=np.where(s>1e-3,(w@G)/np.maximum(s,1e-9),np.nan)
esca=np.array([[.03,.06,.35],[.02,.35,.65],[.10,.60,.35],[.95,.75,.08],[.70,.05,.03]]);u=np.clip((t-4)/8,0,1)*4;i=np.minimum(np.nan_to_num(u).astype(int),3);C=esca[i]+(np.nan_to_num(u)-i)[:,None]*(esca[i+1]-esca[i]);C[~np.isfinite(t)]=(.25,.25,.25)
for nm,dr in(('lat',-r+n*.25),('tab',r+n*.25)):
    if nm!=que: continue
    S=esc();me=pon(S,v,f,mat(None,.6));a=me.color_attributes.new('c','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.c_[C,np.ones(len(C))].astype('f').ravel());foto(S,dr,c,11.5,sal+'_%s.png'%nm)

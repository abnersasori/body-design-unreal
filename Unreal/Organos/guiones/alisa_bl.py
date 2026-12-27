# Dentro de Blender (oculto): rehace la malla de cada valva pareja y sin dientes.
import bpy,sys,os
d=sys.argv[sys.argv.index('--')+1]
for n in sorted(os.listdir(d)):
    if not n.endswith('.crudo.obj'): continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    V=[];F=[]
    for l in open(os.path.join(d,n)):
        s=l.split()
        if s[0]=='v': V.append([float(x) for x in s[1:4]])
        else: F.append([int(x)-1 for x in s[1:4]])
    m=bpy.data.meshes.new('m');m.from_pydata(V,[],F);m.validate();o=bpy.data.objects.new('m',m);bpy.context.collection.objects.link(o);bpy.context.view_layer.objects.active=o;o.select_set(True)
    a=o.modifiers.new('r','REMESH');a.mode='VOXEL';a.voxel_size=.035
    b=o.modifiers.new('s','LAPLACIANSMOOTH');b.iterations=6;b.lambda_factor=.6;b.use_volume_preserve=True
    c=o.modifiers.new('t','TRIANGULATE')
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    with open(os.path.join(d,n.replace('.crudo','')),'w') as g:
        for v in e.vertices: g.write('v %.5f %.5f %.5f\n'%tuple(v.co))
        for p in e.polygons: g.write('f %d %d %d\n'%tuple(i+1 for i in p.vertices))
    print('VALVA',n,len(e.vertices),len(e.polygons))

# Dentro de Blender, oculto: aligera las valvas para la app web.  -- entrada salida triangulos
import bpy,sys
a=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
for k in range(0,len(a),3):
    V=[];F=[]
    for l in open(a[k]):
        s=l.split();(V if s[0]=='v' else F).append([float(x) for x in s[1:4]] if s[0]=='v' else [int(x)-1 for x in s[1:4]])
    d=bpy.data.meshes.new('m');d.from_pydata(V,[],F);o=bpy.data.objects.new('m',d);bpy.context.scene.collection.objects.link(o)
    m=o.modifiers.new('d','DECIMATE');m.ratio=int(a[k+2])/len(F);m.use_collapse_triangulate=True
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    with open(a[k+1],'w') as f:
        f.write(''.join('v %.5f %.5f %.5f\n'%tuple(v.co) for v in e.vertices));f.write(''.join('f %d %d %d\n'%tuple(i+1 for i in p.vertices) for p in e.polygons))
    print('LISTA',a[k],len(F),'->',len(e.polygons));o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh_clear();bpy.data.objects.remove(o)

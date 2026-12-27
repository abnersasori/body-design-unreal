# Importa las 10 mallas del cuerpo (una por sistema). UV0.x = número de pieza, UV0.y = tipo, UV1 = dirección de la fibra, color = tejido.
import unreal, os, json
base = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); src = os.path.join(base, 'Fuente'); r = {}
ts = []
for f in sorted(os.listdir(src)):
    if f.endswith('.glb'):
        t = unreal.AssetImportTask(); t.filename = os.path.join(src, f); t.destination_path = '/Game/Cuerpo/' + f[:-4]; t.automated = True; t.replace_existing = True; t.save = True; ts.append(t)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(ts)
for t in ts:
    for p in t.imported_object_paths:
        a = unreal.load_asset(p)
        if isinstance(a, unreal.StaticMesh):
            b = a.get_bounding_box(); r[str(p)] = dict(tri=a.get_num_triangles(0), min=[b.min.x, b.min.y, b.min.z], max=[b.max.x, b.max.y, b.max.z])
json.dump(r, open(os.path.join(base, 'Guiones', 'importado.json'), 'w'), indent=1)

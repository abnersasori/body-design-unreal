# Reimporta solo las mallas que laten (con UV2 = nodo de la red, pared) y el glóbulo rojo
import unreal, os, json
base = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); j = os.path.join(base, 'Guiones', 'importado.json'); r = json.load(open(j)); ts = []
for s in ('arteria', 'reconstruido', 'viscera', 'globulo'):
    t = unreal.AssetImportTask(); t.filename = os.path.join(base, 'Fuente', s + '.glb'); t.destination_path = '/Game/Cuerpo/' + s if s != 'globulo' else '/Game/Visor/Globulo'; t.automated = True; t.replace_existing = True; t.save = True; ts.append(t)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(ts); SM = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
for t in ts:
    for p in t.imported_object_paths:
        a = unreal.load_asset(p)
        if isinstance(a, unreal.StaticMesh):
            b = a.get_bounding_box(); print(p, a.get_num_triangles(0), 'canales UV', SM.get_num_uv_channels(a, 0), 'caja', b.min, b.max)
            if 'globulo' in str(p).lower(): n = SM.get_nanite_settings(a); n.set_editor_property('enabled', False); SM.set_nanite_settings(a, n, True); unreal.EditorAssetLibrary.save_loaded_asset(a); json.dump(str(p), open(os.path.join(base, 'Guiones', 'globulo.json'), 'w'))
            else: r[str(p)] = dict(tri=a.get_num_triangles(0), min=[b.min.x, b.min.y, b.min.z], max=[b.max.x, b.max.y, b.max.z])
json.dump(r, open(j, 'w'), indent=1); print(len(r), 'mallas; importado')

# Importa las mallas del modo Estudiar y crea sus materiales
import unreal, os, json
base = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); AT = unreal.AssetToolsHelpers.get_asset_tools(); EL = unreal.EditorAssetLibrary; SM = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem); ML = unreal.MaterialEditingLibrary; MP = unreal.MaterialProperty
ts = []
for s in ('valvas', 'celula', 'dentro'):
    t = unreal.AssetImportTask(); t.filename = os.path.join(base, 'Estudio', s + '.glb'); t.destination_path = '/Game/Estudio/' + s; t.automated = True; t.replace_existing = True; t.save = True; ts.append(t)
AT.import_asset_tasks(ts); R = {}
for t, s in zip(ts, ('valvas', 'celula', 'dentro')):
    for p in t.imported_object_paths:
        a = unreal.load_asset(p)
        if isinstance(a, unreal.StaticMesh):
            b = SM.get_lod_build_settings(a, 0); b.set_editor_property('use_full_precision_u_vs', True); b.set_editor_property('generate_lightmap_u_vs', False); b.set_editor_property('recompute_normals', False); SM.set_lod_build_settings(a, 0, b)
            n = SM.get_nanite_settings(a); n.set_editor_property('enabled', s == 'dentro'); SM.set_nanite_settings(a, n, True)
            if s == 'valvas': a.set_editor_property('positive_bounds_extension', unreal.Vector(4, 4, 4)); a.set_editor_property('negative_bounds_extension', unreal.Vector(4, 4, 4))
            EL.save_loaded_asset(a); R[s] = str(p).split('.')[0]; x = a.get_bounding_box(); print(s, p, a.get_num_triangles(0), 'canales', SM.get_num_uv_channels(a, 0), x.min, x.max)
json.dump(R, open(base + 'Estudio/mallas.json', 'w'))

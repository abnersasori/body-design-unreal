# Copia de cada material para el modo Cuerpo: avisa al motor de que la pieza se puede mover hasta 2,6 m de donde está en el atlas.
# Sin eso, tumbado, el motor busca la cabeza donde estaba de pie y no la dibuja. Aparte, porque agranda las cajas y cuesta en los demás modos.
import unreal, json
EL_ = unreal.EditorAssetLibrary; AT_ = unreal.AssetToolsHelpers.get_asset_tools()
for s, y, cm in [(s, y, cm) for s in json.load(open(D + 'datos.json', encoding='utf8'))['sis'] for y, cm in (('c', 260.), ('a', 75.))]:   # c: tumbado; a: caminando, que se aparta menos y cuesta menos
    r = '/Game/Visor/M_%s_%s' % (s, y); i = unreal.load_asset(r) if EL_.does_asset_exist(r) else AT_.create_asset('M_%s_%s' % (s, y), '/Game/Visor', unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    unreal.MaterialEditingLibrary.set_material_instance_parent(i, unreal.load_asset('/Game/Visor/M_' + s))
    o = i.get_editor_property('base_property_overrides'); o.set_editor_property('override_max_world_position_offset_displacement', True); o.set_editor_property('max_world_position_offset_displacement', cm); i.set_editor_property('base_property_overrides', o)
    unreal.MaterialEditingLibrary.update_material_instance(i); print(r, EL_.save_loaded_asset(i), i.get_editor_property('base_property_overrides').get_editor_property('max_world_position_offset_displacement'))

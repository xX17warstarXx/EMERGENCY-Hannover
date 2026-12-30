"""Generate global UV atlas with unique packed islands and original material IDs."""
import bpy, json, math, sys
from pathlib import Path
R=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(Path(__import__('os').environ.get('HANNOVER_SOURCE_BLEND',str(R.parent/'frw5-models'/'FRW5-Fahrzeugmodelle.blend')))))
# Select only HLF 5A and preserve hierarchy, wheels and existing individual parts.
for c in list(bpy.data.collections):
    if c.name.startswith('05-') and not c.name.startswith('05-48-01'):
        for obj in list(c.objects):bpy.data.objects.remove(obj,do_unlink=True)
        bpy.data.collections.remove(c)
c=next(c for c in bpy.data.collections if c.name.startswith('05-48-01'))
root=next(o for o in c.objects if o.type=='EMPTY' and o.name.endswith('_ROOT'))
root.location=(0,0,0)
exec(compile((R/'geometry_detail.py').read_text(encoding='utf-8'),str(R/'geometry_detail.py'),'exec'),globals())
detail_geometry(c,root)
meshes=[o for o in c.objects if o.type=='MESH']
bpy.ops.object.select_all(action='DESELECT')
for o in meshes:
    o.select_set(True)
    # Consistent normals on solid geometry; thin decals retain their explicit normals.
    if not o.data.uv_layers: o.data.uv_layers.new(name='AtlasUV')
    else:o.data.uv_layers.active.name='AtlasUV'
bpy.context.view_layer.objects.active=meshes[0]
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=.0007,area_weight=.25,correct_aspect=False,scale_to_bounds=False)
bpy.ops.uv.average_islands_scale()
bpy.ops.uv.pack_islands(rotate=True,margin=.0007,margin_method='FRACTION',shape_method='CONVEX')
bpy.ops.object.mode_set(mode='OBJECT')
# Original linear material properties
materials={};objects=[]
for o in meshes:
    me=o.data;me.calc_loop_triangles();uv=me.uv_layers.active.data
    for m in me.materials:
        if m.name in materials:continue
        p=m.node_tree.nodes.get('Principled BSDF')
        materials[m.name]={'color':list(p.inputs['Base Color'].default_value[:3]),'metallic':p.inputs['Metallic'].default_value,'roughness':p.inputs['Roughness'].default_value}
    tris=[]
    for tri in me.loop_triangles:
        mat=me.materials[me.polygons[tri.polygon_index].material_index].name
        coords=[list(uv[li].uv) for li in tri.loops]
        tris.append([mat,coords])
    objects.append({'name':o.name,'triangles':tris})
(R/'uv-data.json').write_text(json.dumps({'materials':materials,'objects':objects},ensure_ascii=False))
bpy.ops.wm.save_as_mainfile(filepath=str(R/'HLF-5A-UV.blend'),compress=True)
print('UV_OK',len(meshes),sum(len(o['triangles']) for o in objects),flush=True)

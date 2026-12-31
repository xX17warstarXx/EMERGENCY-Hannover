"""Install baked UV textures on the original mesh, export GLB and portable Blender file."""
import bpy, json
from pathlib import Path
R=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(R/'RTW-05-83-01-UV.blend'))
scene=bpy.context.scene
images={}
for kind in ('BaseColor','ORM','Normal'):
    p=R/'textures'/('RTW058301_'+kind+'_4K.png');im=bpy.data.images.load(str(p),check_existing=True)
    im.colorspace_settings.name='sRGB' if kind=='BaseColor' else 'Non-Color';im.pack()
    assert tuple(im.size)==(4096,4096);images[kind]=im
c=next(c for c in bpy.data.collections if c.name.startswith('05-83-01'))
mats={m for o in c.objects if o.type=='MESH' for m in o.data.materials}
for m in mats:
    nodes=m.node_tree.nodes;links=m.node_tree.links;nodes.clear()
    out=nodes.new('ShaderNodeOutputMaterial');out.location=(740,0)
    p=nodes.new('ShaderNodeBsdfPrincipled');p.location=(420,0);links.new(p.outputs['BSDF'],out.inputs['Surface'])
    uv=nodes.new('ShaderNodeUVMap');uv.uv_map='AtlasUV';uv.location=(-730,0)
    tex={}
    for i,kind in enumerate(('BaseColor','ORM','Normal')):
        t=nodes.new('ShaderNodeTexImage');t.image=images[kind];t.label=kind+' 4K';t.location=(-490,320-i*330);t.interpolation='Linear';t.extension='EXTEND';links.new(uv.outputs['UV'],t.inputs['Vector']);tex[kind]=t
    links.new(tex['BaseColor'].outputs['Color'],p.inputs['Base Color'])
    sep=nodes.new('ShaderNodeSeparateColor');sep.mode='RGB';sep.location=(-120,0);links.new(tex['ORM'].outputs['Color'],sep.inputs['Color'])
    links.new(sep.outputs['Green'],p.inputs['Roughness']);links.new(sep.outputs['Blue'],p.inputs['Metallic'])
    n=nodes.new('ShaderNodeNormalMap');n.uv_map='AtlasUV';n.space='TANGENT';n.location=(70,-380)
    links.new(tex['Normal'].outputs['Color'],n.inputs['Color']);links.new(n.outputs['Normal'],p.inputs['Normal'])
    # Clear coat only on painted, mirror and lamp surfaces, not on fabric/rubber/metal.
    if 'Leuchtorange' in m.name or 'RAL' in m.name:
        p.inputs['Coat Weight'].default_value=.32;p.inputs['Coat Roughness'].default_value=.19
    if 'Glas' in m.name or m.name in ('Blaulicht','Ruecklicht','Blinker'):
        p.inputs['Coat Weight'].default_value=.44;p.inputs['Coat Roughness'].default_value=.09
    p.inputs['IOR'].default_value=1.48
    m['PBR']='4K unique atlas; no illumination baked'
# Triangulate before export so tangent-space normals have explicit tangents.
import bmesh
for o in c.objects:
    if o.type!='MESH':continue
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free();o.data.update()
    o.data.calc_tangents(uvmap='AtlasUV')
# Preserve separate model objects, materials, lights and wheel pivot hierarchy.
bpy.ops.object.select_all(action='DESELECT')
for o in c.objects:o.select_set(True)
bpy.context.view_layer.objects.active=next(o for o in c.objects if o.type=='EMPTY' and o.name.endswith('_ROOT'))
bpy.ops.export_scene.gltf(filepath=str(R/'models'/'05-83-01-Q4K.glb'),export_format='GLB',use_selection=True,export_extras=True,export_yup=True,export_materials='EXPORT',export_animations=False,export_tangents=True)
# Atlas image assets packed in Blend for editing.
bpy.ops.wm.save_as_mainfile(filepath=str(R/'RTW-05-83-01-Q4K.blend'),compress=True)
tris=0
for o in c.objects:
    if o.type=='MESH':
        o.data.calc_loop_triangles();tris+=len(o.data.loop_triangles)
report={'id':'05-83-01','triangles':tris,'parts':len(c.objects),'materials':len(mats),'textures':[4096,4096],'glb_bytes':(R/'models'/'05-83-01-Q4K.glb').stat().st_size}
(R/'model-report.json').write_text(json.dumps(report,indent=2)); print(json.dumps(report),flush=True)

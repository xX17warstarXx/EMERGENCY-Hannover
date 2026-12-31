import bpy,math,json
from mathutils import Vector
from pathlib import Path
R=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(R/'FRW5-Fuhrpark-Q4K.blend'))
scene=bpy.context.scene
cs=[c for c in scene.collection.children if c.name.startswith(('05-','06-'))]
# Low-cost Cycles CPU preview of actual geometry and actual packed textures.
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=10;scene.cycles.use_denoising=False
scene.render.resolution_x=560;scene.render.resolution_y=368;scene.render.resolution_percentage=100
scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.24,.27,.31,1);scene.world.node_tree.nodes['Background'].inputs[1].default_value=.65
scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast'
def area(n,loc,power,size):
    data=bpy.data.lights.new(n,'AREA');data.energy=power;data.shape='DISK';data.size=size
    o=bpy.data.objects.new(n,data);scene.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector((0,0,1.3))-o.location).to_track_quat('-Z','Y').to_euler()
area('Key',(6,-7,10),2500,8);area('Fill',(-5,-1,7),1800,7);area('Rim',(2,8,9),2200,7)
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.015))
floor=bpy.data.materials.new('Studio');floor.use_nodes=True;floor.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.055,.065,.08,1);floor.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.8;bpy.context.object.data.materials.append(floor)
data=bpy.data.cameras.new('Vorschau');cam=bpy.data.objects.new('Vorschau',data);scene.collection.objects.link(cam);scene.camera=cam;data.type='ORTHO'
rows={d['id']:d for d in json.loads((R/'fleet_models.json').read_text())}
import os
only=os.getenv('PREVIEW_ONLY','')
for c in cs:
    if only and c.name.split()[0] not in only.split(','):continue
    ident=c.name.split()[0];d=rows[ident];L,W,H=d['size']
    for cl in cs:cl.hide_render=(cl!=c)
    root=next(o for o in c.objects if o.type=='EMPTY' and o.name.endswith('_ROOT'))
    root.location=(0,0,0);bpy.context.view_layer.update()
    cam.location=(L*.80,-L*.95,H*.86+L*.30);target=Vector((0,0,H*.47));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();data.ortho_scale=max(L*1.22,W*2.9,H*1.85)+.55
    scene.render.filepath=str(R/'previews'/f'{ident}.png');bpy.ops.render.render(write_still=True)
    print('PREVIEW',ident,flush=True)

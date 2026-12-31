import bpy,math,json
from mathutils import Vector
from pathlib import Path
R=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(R/'FRW5-Fuhrpark-Q4K.blend'))
scene=bpy.context.scene
cs=[c for c in scene.collection.children if c.name.startswith(('05-','06-'))]
# Original model geometry, neutral studio material view.
scene.render.engine='BLENDER_WORKBENCH'
s=scene.display.shading;s.light='STUDIO';s.studio_light='paint.sl';s.color_type='MATERIAL';s.show_shadows=True;s.show_cavity=True;s.cavity_type='BOTH';s.curvature_ridge_factor=1.25;s.curvature_valley_factor=1.05;s.show_specular_highlight=True;s.background_type='WORLD';scene.world.color=(.10,.115,.14)
scene.render.resolution_x=660;scene.render.resolution_y=440;scene.render.resolution_percentage=100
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
    scene.render.filepath=str(R/'previews'/f'{ident}-Studio.png');bpy.ops.render.render(write_still=True)
    print('PREVIEW',ident,flush=True)

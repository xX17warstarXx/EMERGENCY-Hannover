"""CPU-only preview of each original, exported vehicle; no imported reference images."""
import bpy, math, sys
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parent
def area(name,loc,power,size,target):
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=size
 o=bpy.data.objects.new(name,d);bpy.context.scene.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def render(id,angle):
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 bpy.ops.import_scene.gltf(filepath=str(R/'models'/f'{id}.glb'))
 scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=16;scene.cycles.use_denoising=False
 scene.render.resolution_x=850;scene.render.resolution_y=550;scene.render.resolution_percentage=100
 scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.23,.25,.29,1);scene.world.node_tree.nodes['Background'].inputs[1].default_value=.55
 scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast'
 bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.015))
 mat=bpy.data.materials.new('Studio Boden');mat.diffuse_color=(.11,.12,.14,1);bpy.context.object.data.materials.append(mat)
 target=(0,0,1.7)
 area('Key',(5,-6,9),2200,7,target);area('Fill',(-5,-1,6),1300,6,target);area('Rim',(2,7,8),2200,5,target)
 bpy.ops.object.camera_add(location=(11,-14 if angle=='front' else 14,7.2))
 cam=bpy.context.object;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=11.6;scene.camera=cam
 scene.render.image_settings.file_format='PNG';scene.render.filepath=str(R/'previews'/f'{id}-{angle}.png')
 bpy.ops.render.render(write_still=True)
render('05-48-01','front')
render('05-48-01','rear')
render('05-48-02','front')

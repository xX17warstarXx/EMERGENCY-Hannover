"""Model preview; optional night lighting is a Blender demonstration, not EM20 behavior."""
import bpy, math
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parent
def area(name,loc,power,size,target,color=(1,1,1)):
    d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=size;d.color=color
    o=bpy.data.objects.new(name,d);bpy.context.scene.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def point(name,loc,power,color):
    d=bpy.data.lights.new(name,'POINT');d.energy=power;d.color=color;d.shadow_soft_size=.22
    o=bpy.data.objects.new(name,d);bpy.context.scene.collection.objects.link(o);o.location=loc
def render(night):
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    bpy.ops.import_scene.gltf(filepath=str(R/'models'/'05-83-01-Q4K.glb'))
    scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=20;scene.cycles.use_denoising=False
    scene.render.resolution_x=1100;scene.render.resolution_y=720;scene.render.resolution_percentage=100
    scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.23,.25,.29,1);scene.world.node_tree.nodes['Background'].inputs[1].default_value=.075 if night else .62
    scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast'
    bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.015))
    mat=bpy.data.materials.new('Studio Boden');mat.use_nodes=True;mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.07,.08,.09,1);mat.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.72;bpy.context.object.data.materials.append(mat)
    target=(0,0,1.45)
    if night:
        area('Straßenlaterne',(-4,3,7),1300,4,target,(1,.68,.38))
        area('Mondlicht',(6,-5,9),600,5,target,(.43,.57,1))
        for m in bpy.data.materials:
            if m.name.startswith(('Blaulicht','LED blau','LED weiss','Ruecklicht')):
                p=m.node_tree.nodes.get('Principled BSDF')
                if p:
                    color=(.025,.18,1,1) if m.name.startswith(('Blaulicht','LED blau')) else (1,.02,.005,1) if m.name.startswith('Ruecklicht') else (1,.94,.75,1)
                    p.inputs['Emission Color'].default_value=color;p.inputs['Emission Strength'].default_value=2.8
        for s in (-1,1):
            point('Blaulicht Demonstration',(s*1.10,3.28,2.83),45,(.035,.16,1))
            point('Arbeitslicht Demonstration',(s*1.15,2.1,2.78),36,(.84,.91,1))
        scene.use_nodes=True;nodes=scene.node_tree.nodes;nodes.clear();a=nodes.new('CompositorNodeRLayers');g=nodes.new('CompositorNodeGlare');g.glare_type='FOG_GLOW';g.quality='HIGH';g.threshold=1.2;o=nodes.new('CompositorNodeComposite');scene.node_tree.links.new(a.outputs['Image'],g.inputs['Image']);scene.node_tree.links.new(g.outputs['Image'],o.inputs['Image'])
    else:
        area('Key',(5,-6,9),2200,7,target);area('Fill',(-5,-1,6),1300,6,target);area('Rim',(2,7,8),2200,5,target)
        scene.use_nodes=False
    bpy.ops.object.camera_add(location=(8 if night else -8,10 if night else -10,4.0 if night else 3.5))
    cam=bpy.context.object;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=8.5;scene.camera=cam
    scene.render.image_settings.file_format='PNG';scene.render.filepath=str(R/'previews'/('05-83-01-Q4K-Nacht.png' if night else '05-83-01-Q4K-Tag.png'))
    bpy.ops.render.render(write_still=True)
render(False)
render(True)

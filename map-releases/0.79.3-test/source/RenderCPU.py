import bpy, math, sys, pathlib
from mathutils import Vector
R=pathlib.Path(__file__).parent
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
bpy.ops.wm.obj_import(filepath=str(R/'Modell/FRW5.obj'),forward_axis='NEGATIVE_Z',up_axis='Y')
objs=[o for o in bpy.context.scene.objects if o.type=='MESH']
# imported game model is y-up -> Blender z-up. Material load verified.
for o in objs:
 o.rotation_euler.x=math.pi/2
 print(o.name,o.dimensions[:],len(o.data.polygons))
bpy.ops.mesh.primitive_plane_add(size=200,location=(18,15,-.04));p=bpy.context.object
m=bpy.data.materials.new('Vorplatz – Vorschau');m.diffuse_color=(.21,.23,.22,1);p.data.materials.append(m)
scene=bpy.context.scene
scene.render.engine='CYCLES'; scene.cycles.device='CPU'; scene.cycles.samples=16; scene.cycles.use_denoising=False
scene.render.resolution_x=1050;scene.render.resolution_y=650;scene.render.resolution_percentage=100

scene.world.color=(.34,.34,.34)
scene.world.use_nodes=True;scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.51,.60,.69,1);scene.world.node_tree.nodes.get('Background').inputs[1].default_value=.65
bpy.ops.object.light_add(type='SUN',location=(0,0,40));sun=bpy.context.object;sun.rotation_euler=(math.radians(26),math.radians(-38),math.radians(-28));sun.data.energy=2.3;sun.data.angle=math.radians(10)
bpy.ops.object.camera_add();cam=bpy.context.object;scene.camera=cam;cam.data.type='ORTHO'
def camera(pos,target,scale,path):
 cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale
 scene.render.filepath=str(path);bpy.ops.render.render(write_still=True)
# y in Blender = -game z, so front court along map c=(.91,-.415) -> (+.91,+.415).

def lp(x,z,h): return (.4149979*x+.9098224*z, -.9098224*x+.4149979*z,h)
camera(lp(6,-64,21),lp(-2,1,5),62,R/'FRW5-Hauptwache.png')
camera(lp(44,100,92),lp(-7,27,0),108,R/'FRW5-Innenhof.png')
camera(lp(-66,-95,105),lp(-6,25,0),112,R/'FRW5-Gesamtansicht.png')


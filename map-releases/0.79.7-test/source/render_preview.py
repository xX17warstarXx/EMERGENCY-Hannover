import bpy, math, json, pathlib, numpy as np
from mathutils import Vector, Quaternion
R=pathlib.Path(__file__).parent
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def cv(p):return (p[0],-p[2],p[1])
m=bpy.data.materials.new('FRW5 atlas');m.use_nodes=True;n=m.node_tree.nodes;t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(R/'Modell/FRW5-Atlas.png'));m.node_tree.links.new(t.outputs['Color'],n.get('Principled BSDF').inputs['Base Color'])
def mesh(name,verts):
 a=verts.reshape(-1,3,8);me=bpy.data.meshes.new(name);me.from_pydata([cv(p) for p in verts[:,:3]],[],[(3*i,3*i+1,3*i+2) for i in range(len(a))]);me.materials.append(m);uv=me.uv_layers.new()
 for loop in me.loops:
  u,v=verts[loop.vertex_index,6:];uv.data[loop.index].uv=(float(u),1-float(v))
 ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob);return ob
mesh('FRW5 Hall shell',np.load(R/'Modell/hall-shell.npy'))
g=np.load(R/'Modell/gate-leaf.npy')
for i,d in enumerate(json.loads((R/'gate-entities.json').read_text())):
 q=Quaternion(d['rotation']);p=Vector(d['pivot'])-Vector((-1209.,.09,-504.));a=g.copy()
 for j,v in enumerate(g):a[j,:3]=q@Vector(v[:3])+p
 mesh('Gate %02d'%(i+1),a)
bpy.ops.mesh.primitive_plane_add(size=200,location=(18,15,-.05));p=bpy.context.object;mat=bpy.data.materials.new('Ground');mat.diffuse_color=(.25,.25,.23,1);p.data.materials.append(mat)
def lp(x,z,h):return (.4149979*x+.9098224*z,-.9098224*x+.4149979*z,h)
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=12;scene.cycles.use_denoising=False;scene.cycles.samples=32
scene.render.resolution_x=1050;scene.render.resolution_y=650;scene.render.resolution_percentage=100
scene.world.use_nodes=True;scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.51,.60,.69,1);scene.world.node_tree.nodes.get('Background').inputs[1].default_value=.8
bpy.ops.object.light_add(type='SUN',location=(0,0,40));sun=bpy.context.object;sun.rotation_euler=(math.radians(26),math.radians(-38),math.radians(-28));sun.data.energy=2.3
bpy.ops.object.camera_add();cam=bpy.context.object;scene.camera=cam;cam.data.type='PERSP';cam.data.lens=34
cam.location=lp(4,-22,4.2);cam.rotation_euler=(Vector(lp(0,-6,3))-cam.location).to_track_quat('-Z','Y').to_euler()
scene.render.filepath=str(R/'FRW5-Hallenvorschau.png');bpy.ops.render.render(write_still=True)

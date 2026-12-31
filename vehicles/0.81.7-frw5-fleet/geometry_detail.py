"""RTW wheel clearance and actual tire tread geometry."""
import bpy,bmesh,math
from mathutils import Vector
def detail_geometry(c,root):
    rubber=bpy.data.materials['Reifen']
    pivots=[p for p in c.objects if p.type=='EMPTY' and 'PIVOT' in p.name]
    # Cut wheel apertures in solid cab and box. Normalize winding before Boolean.
    for prefix,ax in [('Sprinter Kabine tragende Schale','wheel_01_L_PIVOT'),('WAS 500 Koffer Grundkoerper','wheel_02_L_PIVOT')]:
        body=next(o for o in c.objects if o.name.startswith(prefix))
        bm=bmesh.new();bm.from_mesh(body.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(body.data);bm.free()
        axle=next(p for p in pivots if p.name.startswith(ax))
        bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=.438,depth=3,location=(0,axle.location.y,axle.location.z),rotation=(0,math.pi/2,0))
        cut=bpy.context.object;mod=body.modifiers.new('Radkasten','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cut
        bpy.ops.object.select_all(action='DESELECT');body.select_set(True);bpy.context.view_layer.objects.active=body;bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(cut,do_unlink=True)
    for p in pivots:
        vs=[];fs=[]
        for k in range(48):
            for row in range(3):
                t=math.tau*(k+(row%2)*.25)/48;er=Vector((0,math.cos(t),math.sin(t)));et=Vector((0,-math.sin(t),math.cos(t)))
                cent=Vector(((row-1)*.052,0,0))+er*(.363 if row==1 else .358)
                ux=Vector((.023,0,0));uy=et*.019;uz=er*.006;i=len(vs)
                for z in (-1,1):
                    for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]:vs.append(tuple(cent+x*ux+y*uy+z*uz))
                fs.extend(tuple(i+j for j in f) for f in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
        me=bpy.data.meshes.new('RTW tire tread');me.from_pydata(vs,[],fs);me.update();me.materials.append(rubber);o=bpy.data.objects.new('Feinprofil '+p.name,me);c.objects.link(o);o.parent=p
    # Keep rim details on the rotating hierarchy, not the chassis.
    steel=bpy.data.materials['Aluminium'];dark=bpy.data.materials['Spalt']
    def disk(n,ctr,r,depth,m,parent):
        x,y,z=ctr;v=[(x+q*depth/2,y+r*math.cos(math.tau*k/24),z+r*math.sin(math.tau*k/24)) for q in (-1,1) for k in range(24)]
        f=[tuple(reversed(range(24))),tuple(range(24,48))]+[(k,(k+1)%24,24+(k+1)%24,24+k) for k in range(24)]
        me=bpy.data.meshes.new(n);me.from_pydata(v,[],f);me.update();me.materials.append(m);o=bpy.data.objects.new(n,me);c.objects.link(o);o.parent=parent
    for p in pivots:
        side=-1 if '_L_' in p.name else 1
        for k in range(10):
            t=math.tau*k/10
            disk('Felge Lüftungsöffnung '+p.name,(side*.132,.165*math.cos(t),.165*math.sin(t)),.023,.008,dark,p)
        disk('Radnabe Stahlabdeckung '+p.name,(side*.159,0,0),.063,.016,steel,p)
    root['QualityTier']='Q4K curved RTW exterior prototype'

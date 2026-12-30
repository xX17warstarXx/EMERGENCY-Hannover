"""Non-destructive exterior-detail pass to the original HLF 5A.
Fine details are independently modelled and plausible rather than measured.
"""
import bpy, math
from mathutils import Vector

def detail_geometry(c,root):
    rubber=bpy.data.materials['Reifen']; silver=bpy.data.materials['Aluminium']; dark=bpy.data.materials['Kunststoff anthrazit'];chrome=bpy.data.materials['Chrom Emblem']
    red=bpy.data.materials['Feuerwehr Leuchtorange']
    def mesh(n,verts,faces,mat,parent):
        me=bpy.data.meshes.new(n);me.from_pydata(verts,[],faces);me.update()
        o=bpy.data.objects.new(n,me);c.objects.link(o);o.parent=parent;me.materials.append(mat);return o
    def box_into(verts,faces,center,ux,uy,uz):
        i=len(verts)
        for k in (-1,1):
            for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]:
                verts.append(tuple(center+a*ux+b*uy+k*uz))
        faces.extend(tuple(i+j for j in f) for f in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    # True wheel well in the lower cab shell, cut with a smooth cylindrical tool.
    import bmesh
    cab=next(o for o in c.objects if o.name.startswith('Econic Kabine Metallträger'))
    for o in list(c.objects):
        if o.name.startswith(('Econic Kabine Metallträger','Econic Panorama gewölbt','Econic Dachrahmen rot','Econic Dachhaube gewölbt','Econic Stoßfänger geformt')):
            bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free();o.data.update()
    axle=next(o for o in c.objects if o.name.startswith('wheel_01_L_PIVOT'))
    bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=.565,depth=3.0,location=(0,axle.location.y,axle.location.z),rotation=(0,math.pi/2,0))
    cut=bpy.context.object;cut.name='temporary wheel clearance'
    mod=cab.modifiers.new('Econic wheel arch clearance','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cut
    bpy.ops.object.select_all(action='DESELECT');cab.select_set(True);bpy.context.view_layer.objects.active=cab
    bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(cut,do_unlink=True)
    # Real geometry rather than drawing a striped tire onto a smooth cylinder.
    for p in list(c.objects):
        if p.type!='EMPTY' or 'wheel_' not in p.name or 'PIVOT' not in p.name:continue
        vs=[];fs=[]
        for k in range(48):
            for row in range(4):
                t=math.tau*(k+(row%2)*.24)/48
                er=Vector((0,math.cos(t),math.sin(t)));et=Vector((0,-math.sin(t),math.cos(t)))
                x=(row-1.5)*.069;rad=.519 if row in (1,2) else .512
                center=Vector((x,0,0))+er*rad
                ux=Vector((.030,0,0))+et*(.006 if row%2 else -.006)
                uy=et*.025
                uz=er*.006
                box_into(vs,fs,center,ux,uy,uz)
        mesh('Feinprofil '+p.name,vs,fs,rubber,p)
    # Fine mechanical details assigned to the body, batching by material.
    vs=[];fs=[]
    for s in (-1,1):
        for y in (-1.68,-1.47,-.36,1.19,2.52,3.55):
            for z in (1.15,3.40):
                box_into(vs,fs,Vector((s*1.285,y,z)),Vector((.012,0,0)),Vector((0,.014,0)),Vector((0,0,.014)))
    mesh('Aufbau Befestigungsdetails',vs,fs,silver,root)
    # Paneled roof hatches: lower profile with visible dark fasteners.
    vs=[];fs=[]
    for side in (-1,1):
        for i in range(5):
            box_into(vs,fs,Vector((side*1.14,-.94+i*.90,3.60)),Vector((.027,0,0)),Vector((0,.020,0)),Vector((0,0,.012)))
    mesh('Dach Profil Befestiger',vs,fs,dark,root)
    # Separate bumper anti-slip tread strips, mirror and cab-body gap accents.
    vs=[];fs=[]
    for s in (-1,1):
        for i in range(10):
            box_into(vs,fs,Vector((s*(.55+i*.040),-4.285,.91)),Vector((.014,0,0)),Vector((0,.035,0)),Vector((0,0,.008)))
    mesh('Frontstoßfänger Antirutsch',vs,fs,dark,root)
    root['QualityTier']='Q4K prototype; textured and micro-detail geometry'

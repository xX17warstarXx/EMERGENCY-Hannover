"""Surface-fitting correction for compact vehicles and upright truck cabins.
Reproject the glazing and its seals onto the actual cabin using a BVH ray cast.
Can be used after fleet_pbr.py to repair the UV-mapped Blender scene, then re-export.
"""
import bpy,bmesh,json,math,os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
R=Path(__file__).resolve().parent
def fix_collection(c):
    root=next(o for o in c.objects if o.type=='EMPTY' and o.name.endswith('_ROOT'))
    shell=next((o for o in c.objects if o.name.startswith(('Karosserie gerundete Schale','LKW Kabine gewölbt'))),None)
    if not shell:return False
    is_small=shell.name.startswith('Karosserie')
    loc=root.location.copy();root.location=(0,0,0);bpy.context.view_layer.update()
    vs=[shell.matrix_world@v.co for v in shell.data.vertices];fs=[tuple(p.vertices) for p in shell.data.polygons]
    tree=BVHTree.FromPolygons(vs,fs,all_triangles=all(len(f)==3 for f in fs))
    for o in list(c.objects):
        if o.type!='MESH':continue
        n=o.name
        front=n.startswith(('Windschutzscheibe','LKW Frontscheibe','LKW Scheibendichtung','Scheibenwischer')) and (is_small or n.startswith(('LKW','Scheibenwischer')))
        side=n.startswith(('Vordere Seitenscheibe','Hintere Seitenscheibe','Fond Seitenscheibe','LKW Seitenscheibe','Fenster Teilsteg'))
        rear=is_small and n.startswith(('Heckscheibe','Heckwischer'))
        if not (front or side or rear):continue
        seal=any(t in n.lower() for t in ('rahmen','dichtung','wischer','teilsteg'))
        offset=.026 if seal else .018
        # Tessellate flat glazing panels, then wrap them on the actual curved panels.
        if not seal and len(o.data.polygons)<30:
            bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=7,use_grid_fill=True);bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free();o.data.update()
        inv=o.matrix_world.inverted()
        for v in o.data.vertices:
            p=o.matrix_world@v.co
            if front:
                orig=Vector((p.x,-30,p.z));direction=Vector((0,1,0))
            elif rear:
                orig=Vector((p.x,30,p.z));direction=Vector((0,-1,0))
            else:
                s=1 if p.x>=0 else -1;orig=Vector((30*s,p.y,p.z));direction=Vector((-s,0,0))
            hit,normal,index,dist=tree.ray_cast(orig,direction,60)
            if hit is not None:
                # The exact hit is projected slightly outwards, not a floating geometric rectangle.
                v.co=inv@(hit-direction*offset)
        o.data.update()
    root.location=loc;bpy.context.view_layer.update()
    return True
def main():
    bpy.ops.wm.open_mainfile(filepath=str(R/'FRW5-Fuhrpark-Q4K.blend'))
    changed=[]
    for c in bpy.context.scene.collection.children:
        if c.name.startswith(('05-','06-')) and fix_collection(c):changed.append(c);print('GLAZING fixed',c.name,flush=True)
    for c in changed:
        root=next(o for o in c.objects if o.type=='EMPTY' and o.name.endswith('_ROOT'));loc=root.location.copy();root.location=(0,0,0);bpy.context.view_layer.update()
        bpy.ops.object.select_all(action='DESELECT')
        for o in c.objects:o.select_set(True)
        bpy.context.view_layer.objects.active=root
        bpy.ops.export_scene.gltf(filepath=str(R/'models'/(c.name.split()[0]+'-Q4K.glb')),export_format='GLB',use_selection=True,export_extras=True,export_yup=True,export_materials='EXPORT',export_animations=False,export_tangents=True)
        root.location=loc
    bpy.ops.object.select_all(action='DESELECT');bpy.ops.wm.save_as_mainfile(filepath=str(R/'FRW5-Fuhrpark-Q4K.blend'),compress=True)
if __name__=='__main__':main()

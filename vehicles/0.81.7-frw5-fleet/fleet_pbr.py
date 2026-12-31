"""Portable shared 4K PBR atlas; each individual vehicle has original geometry and vector markings.
Uses a single atlas for every new model to keep game texture memory predictable."""
import bpy,bmesh,math,json,os,struct
from mathutils import Vector
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(R/'FRW5-Fahrzeugmodelle.blend'))
scene=bpy.context.scene
cs=[c for c in scene.collection.children if c.name.startswith(('05-','06-'))]
# Normalise face winding and clear wheel apertures for the detailed RTW variants.
for c in cs:
    root=next(o for o in c.objects if o.type=='EMPTY' and o.name.endswith('_ROOT'))
    root.location=(0,0,0);bpy.context.view_layer.update()
    pivots=[o for o in c.objects if o.type=='EMPTY' and o.name.startswith('wheel_') and '_PIVOT' in o.name]
    is_rtw=c.name.startswith(('05-83-09','05-83-10'))
    if is_rtw:
        for prefix,ax in [('Sprinter Kabine tragende Schale','wheel_01_L_PIVOT'),('WAS 500 Koffer Grundkoerper','wheel_02_L_PIVOT')]:
            body=next(o for o in c.objects if o.name.startswith(prefix))
            bm=bmesh.new();bm.from_mesh(body.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(body.data);bm.free()
            p=next(p for p in pivots if p.name.startswith(ax))
            bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=.438,depth=3,location=(0,p.location.y,p.location.z),rotation=(0,math.pi/2,0));cut=bpy.context.object
            mod=body.modifiers.new('Radkasten','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cut
            bpy.ops.object.select_all(action='DESELECT');body.select_set(True);bpy.context.view_layer.objects.active=body;bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(cut,do_unlink=True)
    if c.name.startswith(('05-48','06-48','05-30','06-30')):
        body=next((o for o in c.objects if o.name.startswith('Econic Kabine Metallträger')),None)
        axle=next((p for p in pivots if p.name.startswith('wheel_01_L_PIVOT')),None)
        if body and axle:
            bm=bmesh.new();bm.from_mesh(body.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(body.data);bm.free()
            bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=axle.location.z+.065,depth=3.0,location=(0,axle.location.y,axle.location.z),rotation=(0,math.pi/2,0));cut=bpy.context.object
            mod=body.modifiers.new('Radhaus','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cut
            bpy.ops.object.select_all(action='DESELECT');body.select_set(True);bpy.context.view_layer.objects.active=body;bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(cut,do_unlink=True)
    # Move the truck glazing to the visible leading edge of the cab shell.
    cab=next((o for o in c.objects if o.name.startswith('LKW Kabine gewölbt')),None)
    if cab:
        nose=min((cab.matrix_world@v.co).y for v in cab.data.vertices)
        for o in c.objects:
            if o.type=='MESH' and o.name.startswith(('LKW Frontscheibe','LKW Scheibendichtung')):
                for v in o.data.vertices:
                    wp=o.matrix_world@v.co
                    wp.y=min(wp.y,nose+.035)
                    v.co=o.matrix_world.inverted()@wp
    # Tire tread and rotating hubs on every independent wheel.
    for p in pivots:
        tire=next((o for o in p.children if o.type=='MESH' and '_tire' in o.name),None)
        if tire is None:continue
        vs=[];fs=[];r=p.location.z;tw=max(v.co.x for v in tire.data.vertices)-min(v.co.x for v in tire.data.vertices)
        for k in range(36):
            for row in range(3):
                t=math.tau*(k+(row%2)*.25)/36;er=Vector((0,math.cos(t),math.sin(t)));et=Vector((0,-math.sin(t),math.cos(t)))
                cent=Vector(((row-1)*tw*.215,0,0))+er*(r-.006 if row==1 else r-.009)
                ux=Vector((tw*.10,0,0));uy=et*(r*.038);uz=er*.006;i=len(vs)
                for zz in (-1,1):
                    for xx,yy in [(-1,-1),(1,-1),(1,1),(-1,1)]:vs.append(tuple(cent+xx*ux+yy*uy+zz*uz))
                fs.extend(tuple(i+j for j in f) for f in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
        me=bpy.data.meshes.new('Feinprofil '+p.name);me.from_pydata(vs,[],fs);me.update();me.materials.append(bpy.data.materials['Reifen']);o=bpy.data.objects.new('Feinprofil '+p.name,me);c.objects.link(o);o.parent=p
    root.location=((cs.index(c)%5)*5.4,-(cs.index(c)//5)*15,0)
    print('DETAIL',c.name,len(pivots),flush=True)
# Define real material classes. Create images using Blender's PNG writer (external 4K maps).
mats=sorted({m for c in cs for o in c.objects if o.type=='MESH' for m in o.data.materials if m},key=lambda m:m.name)
# Consolidation by color+finish prevents redundant tiles from instance materials.
def signature(m):
    p=m.node_tree.nodes.get('Principled BSDF');return tuple(round(float(x),4) for x in (*p.inputs['Base Color'].default_value[:3],p.inputs['Roughness'].default_value,p.inputs['Metallic'].default_value))
sig=[];ind={}
for m in mats:
    key=signature(m)
    if key not in sig:sig.append(key)
    ind[m.name]=sig.index(key)
assert len(sig)<=64,len(sig)
tile=512;N=4096
# PNG data deliberately structured for compression. Variation follows tiles, not random pixel noise.
def srgb(a):return 12.92*a if a<.0031308 else 1.055*a**(1/2.4)-.055
Y,X=np.mgrid[0:tile,0:tile];a=(np.sin(X*math.tau/32)+np.cos(Y*math.tau/32))
dither=((X//8+Y//8)%2)*2-1
bcol=np.full((N,N,4),255,dtype=np.uint8);orm=np.full((N,N,4),255,dtype=np.uint8);norm=np.full((N,N,4),255,dtype=np.uint8);norm[:,:,:3]=[128,128,255]
lights=np.zeros((N,N,4),dtype=np.uint8);reflect=np.zeros((N,N,4),dtype=np.uint8);lights[:,:,3]=reflect[:,:,3]=255
for i,key in enumerate(sig):
    col=tuple(int(round(srgb(x)*255)) for x in key[:3]);rough,metal=key[3:];row,colid=divmod(i,8);sl=(slice(row*tile,(row+1)*tile),slice(colid*tile,(colid+1)*tile));names=' '.join(m.name for m in mats if ind[m.name]==i).lower()
    ismetal='aluminium' in names or 'chrom' in names;isrub='reifen' in names;islamp=any(s in names for s in ('blaulicht','led','ruecklicht','blinker'));isreflect='reflex' in names
    pattern=np.zeros((tile,tile),dtype=np.int16)
    if ismetal:pattern=((Y//3)%4-2)*1+((X//48)%2)
    elif isrub:pattern=dither+((X+Y)//12%2)*2
    elif islamp:pattern=(np.abs((X%32)-16)<2)*4+(np.abs((Y%32)-16)<2)*3
    else:pattern=np.rint(a*.45).astype(int)
    for k in range(3):bcol[sl[0],sl[1],k]=np.clip(col[k]+pattern,0,255)
    orm[sl[0],sl[1],0]=255
    orm[sl[0],sl[1],1]=np.clip(round(rough*255)+pattern,0,255)
    orm[sl[0],sl[1],2]=round(metal*255)
    if ismetal or isrub:
        norm[sl[0],sl[1],0]=128+np.where((X//8)%2,2,-2)*(3 if isrub else 1)
        norm[sl[0],sl[1],1]=128+np.where((Y//4)%2,2,-2)*(3 if isrub else 1)
    if islamp:lights[sl[0],sl[1],:3]=255
    if isreflect:reflect[sl[0],sl[1],:3]=255
# Use numpy arrays written as PNG by stdlib, avoiding Blender color conversion and preserving linear data.
import zlib
def png(path,arr):
    def chunk(t,x):return struct.pack('>I',len(x))+t+x+struct.pack('>I',zlib.crc32(t+x)&0xffffffff)
    # up filter is efficient for repeating texels.
    rows=np.empty((N,N*4+1),np.uint8);rows[:,0]=2;rows[0,0]=0;rows[0,1:]=arr[0].reshape(-1);rows[1:,1:]=(arr[1:]-arr[:-1]).reshape(N-1,-1)
    path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',N,N,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(rows.tobytes(),9))+chunk(b'IEND',b''))
images={}
for kind,arr in [('BaseColor',bcol),('ORM',orm),('Normal',norm),('LightMask',lights),('RetroreflectMask',reflect)]:
    path=R/'textures'/('FRW5_'+kind+'_4K.png');png(path,arr)
    if kind in ('BaseColor','ORM','Normal'):
        im=bpy.data.images.load(str(path));im.colorspace_settings.name='sRGB' if kind=='BaseColor' else 'Non-Color';im.pack();images[kind]=im
    print('ATLAS',kind,path.stat().st_size,flush=True)
del bcol,orm,norm,lights,reflect
# Assign each surface to an appropriate material atlas tile. Polygon-size scale maintains a
# continuous mapping on planar patches; faces with curved normals use local projection.
for c in cs:
    for o in c.objects:
        if o.type!='MESH':continue
        me=o.data
        bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();me.update()
        if not len(me.materials):continue
        uv=me.uv_layers.get('AtlasUV') or me.uv_layers.new(name='AtlasUV')
        # Per-object bounds normalisation, direction dependent.
        mins=[min(v.co[k] for v in me.vertices) for k in range(3)] if len(me.vertices) else [0]*3
        maxs=[max(v.co[k] for v in me.vertices) for k in range(3)] if len(me.vertices) else [1]*3
        for p in me.polygons:
            m=me.materials[p.material_index];row,col=divmod(ind[m.name],8)
            ax=max(range(3),key=lambda k:abs(p.normal[k]));aa,bb=[k for k in range(3) if k!=ax]
            sa=max(maxs[aa]-mins[aa],.000001);sb=max(maxs[bb]-mins[bb],.000001)
            for loop in p.loop_indices:
                v=me.vertices[me.loops[loop].vertex_index].co
                u=(v[aa]-mins[aa])/sa;vv=(v[bb]-mins[bb])/sb
                uv.data[loop].uv=((col*tile+12+u*(tile-24))/N,1-(row*tile+12+vv*(tile-24))/N)
        me.uv_layers.active=uv
    print('UV',c.name,flush=True)
for m in mats:
    nodes=m.node_tree.nodes;links=m.node_tree.links;nodes.clear()
    out=nodes.new('ShaderNodeOutputMaterial');p=nodes.new('ShaderNodeBsdfPrincipled');links.new(p.outputs['BSDF'],out.inputs['Surface'])
    uv=nodes.new('ShaderNodeUVMap');uv.uv_map='AtlasUV';tex={}
    for kind in ('BaseColor','ORM','Normal'):
        t=nodes.new('ShaderNodeTexImage');t.image=images[kind];t.label=kind+' 4K';t.interpolation='Linear';t.extension='EXTEND';links.new(uv.outputs['UV'],t.inputs['Vector']);tex[kind]=t
    links.new(tex['BaseColor'].outputs['Color'],p.inputs['Base Color'])
    sep=nodes.new('ShaderNodeSeparateColor');sep.mode='RGB';links.new(tex['ORM'].outputs['Color'],sep.inputs['Color']);links.new(sep.outputs['Green'],p.inputs['Roughness']);links.new(sep.outputs['Blue'],p.inputs['Metallic'])
    n=nodes.new('ShaderNodeNormalMap');n.uv_map='AtlasUV';links.new(tex['Normal'].outputs['Color'],n.inputs['Color']);links.new(n.outputs['Normal'],p.inputs['Normal'])
    if any(n in m.name for n in ('Leuchtorange','RAL','Glas','Blaulicht','Ruecklicht','Blinker')):p.inputs['Coat Weight'].default_value=.28;p.inputs['Coat Roughness'].default_value=.19
    m['PBR']='Shared 4K material atlas, individual modeled details and lettering'
# Export all as standalone GLB with embedded 4K maps, preserve hierarchies.
reports=[]
for i,c in enumerate(cs):
    root=next(o for o in c.objects if o.type=='EMPTY' and o.name.endswith('_ROOT'));loc=root.location.copy();root.location=(0,0,0);bpy.context.view_layer.update()
    bpy.ops.object.select_all(action='DESELECT')
    for o in c.objects:o.select_set(True)
    bpy.context.view_layer.objects.active=root
    ident=c.name.split()[0];path=R/'models'/f'{ident}-Q4K.glb'
    bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',use_selection=True,export_extras=True,export_yup=True,export_materials='EXPORT',export_animations=False,export_tangents=True)
    tris=sum(len(o.data.polygons) for o in c.objects if o.type=='MESH')
    reports.append(dict(id=ident,parts=len(c.objects),triangles=tris,wheel_pivots=sum(o.type=='EMPTY' and '_PIVOT' in o.name and o.name.startswith('wheel_') for o in c.objects),bytes=path.stat().st_size,textures='shared 4096x4096 atlas'))
    print('EXPORT',ident,tris,path.stat().st_size,flush=True)
    root.location=loc
bpy.ops.object.select_all(action='DESELECT');bpy.ops.wm.save_as_mainfile(filepath=str(R/'FRW5-Fuhrpark-Q4K.blend'),compress=True)
(R/'export-report.json').write_text(json.dumps(reports,indent=2))

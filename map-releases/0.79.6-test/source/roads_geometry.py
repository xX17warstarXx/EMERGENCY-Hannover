"""Local road-width correction, original mesh unchanged outside modified road polygons."""
import pathlib,sys,math,json,collections,struct,hashlib,zipfile,ctypes as C
import numpy as np
ROOT=pathlib.Path('/workspace/scratch/9d5f6bb54eb9');R=pathlib.Path(__file__).parent
sys.path.insert(0,str(ROOT/'roads63'));sys.path.insert(0,str(ROOT/'roads63/release'))
import geos_tools as g
import mesh_detail as m
BASE=pathlib.Path(sys.argv[1]);GEO=pathlib.Path(sys.argv[2])
sha=lambda b:hashlib.sha256(b).hexdigest()
MOTOR={'motorway','trunk','primary','secondary','tertiary','unclassified','residential','living_street','motorway_link','trunk_link','primary_link','secondary_link','tertiary_link'}
MAJOR={'motorway','trunk','primary','secondary','tertiary','motorway_link','trunk_link','primary_link','secondary_link','tertiary_link'}
O=np.array([-1209.,-504.]);RADIUS=850.
oldwidth=g.G.WIDTH
def profile(tags):
 h=tags.get('highway');one=tags.get('oneway') in ('yes','1','-1') or tags.get('junction') in ('roundabout','circular') or (h in ('motorway','motorway_link') and tags.get('oneway')!='no')
 try:n=int(tags.get('lanes',1 if one else 2))
 except (ValueError,TypeError):n=1 if one else 2
 n=min(6,max(1,n))
 wid=max(oldwidth.get(h,3),n*3.1+.4)
 return n,one,wid
def buffer(p,w):
 l=g.req(g.G.mk([tuple(x) for x in p]));b=g.req(g.G.buf(l,w/2,8,2,2,3));g.free(l);return b
def off(p,d):
 if abs(d)<1e-8:return p
 v=np.diff(p,axis=0);lens=np.linalg.norm(v,axis=1)
 if np.any(lens<.001):return None
 dirs=v/lens[:,None];norm=np.stack([-dirs[:,1],dirs[:,0]],axis=1)
 out=p.copy();out[0]+=d*norm[0];out[-1]+=d*norm[-1]
 for k in range(1,len(p)-1):
  sm=norm[k-1]+norm[k];den=np.dot(sm,norm[k])
  if den<.35:out[k]+=d*norm[k];continue
  out[k]+=sm*d/den
 return out
def subline(p,cum,a,b):
 def at(s):
  j=max(0,min(len(p)-2,np.searchsorted(cum,s,side='right')-1));return p[j]+(p[j+1]-p[j])*(s-cum[j])/max(cum[j+1]-cum[j],1e-9)
 return np.asarray([at(a)]+[p[j] for j in range(1,len(p)-1) if a+1e-5<cum[j]<b-1e-5]+[at(b)])
ways=json.loads(GEO.read_text())['ways'];target={};connections=collections.defaultdict(set)
# Shared endpoint topology for marking gaps. Do not treat every way vertex as a junction.
for w in ways:
 if w['tags'].get('highway') not in MOTOR:continue
 pts=[(round(x,3),round(z,3)) for x,y,z in w['points']]
 for a,b in zip(pts,pts[1:]):connections[a].add(b);connections[b].add(a)
for w in ways:
 t=w['tags'];h=t.get('highway')
 if h not in MOTOR or t.get('bridge','no')!='no' or t.get('tunnel','no')!='no' or t.get('oneway') in ('alternating','reversible'):continue
 p=np.asarray(w['points'],dtype=float)[:,[0,2]]
 if len(p)<2 or np.linalg.norm(p-O,axis=1).min()>RADIUS:continue
 # skip OSM ways that are restricted, and non-paved paths.
 if t.get('surface') in ('gravel','ground','unpaved','dirt','grass','sand'):continue
 n,one,width=profile(t)
 if width<=oldwidth.get(h,3)+.2:continue
 target[str(w['id'])]={'width':round(width,3),'lanes':n,'oneway':one,'class':0 if h in MAJOR else 1,'name':t.get('name',''),'highway':h}
print('targets',len(target),flush=True)
# Process 100m tiles aligned to the original 20m texel grid. Old triangles are
# stored in the old index order; use the actual geometry, not a resampled atlas.
b=zipfile.ZipFile(BASE).read('emergency_hannover/content/mesh/default/h56_highway.mesh')
old=m.parse(b);dt=np.dtype([('pos','<f4',(3,)),('uv','<f4',(2,)),('tan','<u2',(4,))])
v=np.frombuffer(old['v'],dtype=dt);ix=np.frombuffer(old['indices'],dtype='<u4').reshape(-1,3)
tri=v['pos'][ix][:,:,[0,2]].astype(float);uv=v['uv'][ix].mean(axis=1);classes=(np.floor(uv[:,0]*4).astype(int)+np.floor(uv[:,1]*4).astype(int)*4)
assert len(tri)==542995 and sha(b)=='8d0a9d4d05443786002887d5e219a3a14769601711d538fe0d7050a5a2254aff'
T=100.;START=-2500.
def trange(mi,ma):
 lo=np.clip(np.floor((np.asarray(mi)-START+1e-5)/T).astype(int),0,49);hi=np.clip(np.floor((np.asarray(ma)-START-1e-5)/T).astype(int),0,49)
 for i in range(lo[0],hi[0]+1):
  for j in range(lo[1],hi[1]+1):yield int(i),int(j)
polys={};tiles=collections.defaultdict(list);marks=collections.defaultdict(list)
for w in ways:
 k=str(w['id'])
 if k not in target:continue
 t=w['tags'];p=np.asarray(w['points'],float)[:,[0,2]];info=target[k];width=info['width']
 if np.any(np.linalg.norm(np.diff(p,axis=0),axis=1)<.001):continue
 poly=buffer(p,width);polys[k]=poly;mi_x,mi_z,ma_x,ma_z=g.bbox(poly)
 for tile in trange((mi_x,mi_z),(ma_x,ma_z)):tiles[tile].append(k)
 if info['lanes']<2 or t.get('lane_markings')=='no':continue
 # True lane-width markings: dash positions continuous across vertices, wide
 # junction gaps at meaningful intersections and at road ends.
 cum=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];L=cum[-1];blocked=[(0,min(L,3)),(max(0,L-3),L)]
 for i,q in enumerate(p):
  key=tuple(np.round(q,3))
  if len(connections[key])>=3:blocked.append((cum[i]-width*.6,cum[i]+width*.6))
 for d in [width*(i/info['lanes']-.5) for i in range(1,info['lanes'])]:
  for s in np.arange(2,L-1,6.):
   end=min(s+3,L-1)
   if end-s<.7 or any(s<b and end>a for a,b in blocked):continue
   line=off(subline(p,cum,s,end),d)
   if line is None:continue
   geom=buffer(line,.17)
   x,z,X,Z=g.bbox(geom)
   for tile in trange((x,z),(X,Z)):marks[tile].append(geom)
# Old mesh triangles cannot cross a 100m boundary: prior 20m texture cell partition,
# except constant markings which may cross; split precisely if necessary.
buckets=collections.defaultdict(list)
mins=tri.min(axis=1);maxs=tri.max(axis=1)
for j,(mi,ma) in enumerate(zip(mins,maxs)):
 for tile in trange(mi,ma):
  if tile in tiles:buckets[tile].append(j)
affected=set(j for xs in buckets.values() for j in xs);print('tiles',len(tiles),'affected tris',len(affected),flush=True)
new=[];stats=collections.Counter()
def emit(poly,cl,constant=False):
 if not poly or g.area(poly)<1e-9:return
 for points in g.triangles(poly):
  a=np.asarray(points,float);c=np.cross(a[1]-a[0],a[2]-a[0])
  if abs(c)<1e-9:continue
  if c>0:a=a[[0,2,1]]
  af=a.astype('<f4');c2=np.cross(af[1].astype(float)-af[0],af[2].astype(float)-af[0])
  if c2>=-1e-10:continue
  # use world-aligned 20m local UVs. For split triangles crossing UV cells,
  # clamp the single tile to avoid neighboring atlas materials.
  if constant:uv=np.broadcast_to([(cl%4+.5)/4,(cl//4+.5)/4],(3,2))
  else:
   cell=np.floor(a.mean(axis=0)/20)*20;uv=(np.array([cl%4,cl//4])*1024+16.5+np.clip((a-cell)/20,0,1)*991)/4096
  arr=np.empty(3,dtype=dt);arr['pos']=np.column_stack((af[:,0],np.full(3,.20),af[:,1]));arr['uv']=uv;arr['tan']=[0,0,0,65535];new.append(arr);stats[cl]+=1
def union(ps):return g.dissolve(ps)
# Preserve portions of old triangles outside all touched tiles, including rare
# marking triangles that straddle tile edges.
for j in affected:
 mi,ma=mins[j],maxs[j];others=[tile for tile in trange(mi,ma) if tile not in tiles]
 if not others:continue
 a=g.polygon(tri[j])
 for tx,tz in others:
  x,z=START+tx*T,START+tz*T;box=g.bounds(x,z,x+T,z+T);piece=g.intersect(a,box);emit(piece,int(classes[j]),classes[j] in (7,15));g.free(piece);g.free(box)
 g.free(a)
for i,(tile,ks) in enumerate(sorted(tiles.items())):
 tx,tz=tile;x,z=START+tx*T,START+tz*T;box=g.bounds(x,z,x+T,z+T)
 target_by=collections.defaultdict(list)
 for k in ks:target_by[target[k]['class']].append(g.clone(polys[k]))
 modified=[];occupied=None
 for cl,parts in sorted(target_by.items()):
  u=union(parts);clip=g.intersect(u,box);g.free(u)
  if occupied:
   diff=g.subtract(clip,occupied);newocc=g.join(clip,occupied);g.free(clip);g.free(occupied);occupied=newocc
  else:diff=g.clone(clip);occupied=clip
  modified.append((cl,diff))
 if occupied is None:g.free(box);continue
 paint=None
 if marks.get(tile):
  paint0=union([g.clone(a) for a in marks[tile]]);paint=g.intersect(paint0,occupied);g.free(paint0)
 # Old geometry outside widened polygons remains. Union per atlas class; original
 # input is a verified mutually exclusive partition.
 classes_old=collections.defaultdict(list)
 for j in buckets.get(tile,[]):classes_old[int(classes[j])].append(g.polygon(tri[j]))
 for cl,ps in classes_old.items():
  merge=union(ps);clip=g.intersect(merge,box);g.free(merge);piece=g.subtract(clip,occupied);g.free(clip)
  emit(piece,cl,cl in (7,15));g.free(piece)
 for cl,geom in modified:
  q=g.subtract(geom,paint) if paint else g.clone(geom);emit(q,cl);g.free(q);g.free(geom)
 if paint:emit(paint,15,True);g.free(paint)
 g.free(occupied);g.free(box)
 if i%15==0:print('tile',i+1,'/',len(tiles),'new tris',len(new),flush=True)
for poly in polys.values():g.free(poly)
for poly in {p for ps in marks.values() for p in ps}:g.free(poly)
arr=np.concatenate(new);_,first,inv=np.unique(arr.view('V28').reshape(-1),return_index=True,return_inverse=True)
nv=arr[first];ni=(inv+len(v)).astype('<u4')
keep=np.ones(len(ix),bool);keep[list(affected)]=False;kept=ix[keep].astype('<u4').tobytes()
allv=old['v']+nv.tobytes();allidx=kept+ni.tobytes();assert len(v)+len(nv)<1000000 and len(allidx)//4<3000000
geom=m.pack_chunk(0x5000,struct.pack('<I',len(v)+len(nv))+old['decl']+m.pack_chunk(0x5200,struct.pack('<HH',0,28)+m.pack_chunk(0x5210,allv)))
sub=m.pack_chunk(0x4000,m.MATERIAL+struct.pack('<?I?',True,len(allidx)//4,True)+allidx+old['op'])
# New buffers stay within original map bounds; calculate if a widened road reaches outer boundary.
xyz=np.concatenate((v['pos'],nv['pos']));bounds=m.pack_chunk(0x9000,struct.pack('<7f',*xyz.min(0),*xyz.max(0),np.linalg.norm(xyz.astype(float),axis=1).max()))
after=m.HEAD+m.pack_chunk(0x3000,b'\x01'+geom+sub+bounds+m.pack_chunk(0xa000,b''))
check=m.parse(after);assert check['n']==len(v)+len(nv) and check['v'][:len(old['v'])]==old['v']
# HND1 copies the unchanged vertex buffer and original contiguous index runs.
vo=b.index(old['v']);io=b.index(old['indices']);vnew=after.index(old['v']);inew=after.index(allidx)
recipe=bytearray(b'HND1')
def lit(x):
 if x:recipe.extend(b'L'+struct.pack('<Q',len(x))+x)
def cp(o,n):
 if n:recipe.extend(b'C'+struct.pack('<QQ',o,n))
lit(after[:vnew]);cp(vo,len(old['v']));lit(after[vnew+len(old['v']):inew])
run=None
for j,on in enumerate(np.r_[keep,False]):
 if on and run is None:run=j
 if not on and run is not None:cp(io+run*12,(j-run)*12);run=None
lit(ni.tobytes());lit(after[inew+len(allidx):]);recipe.extend(b'E')
(R/'road.mesh').write_bytes(after);(R/'road.delta').write_bytes(recipe);(R/'widths.json').write_text(json.dumps(target,indent=2))
(R/'geometry-report.json').write_text(json.dumps({'updated_osm_ways':len(target),'tiles':len(tiles),'old_triangles':len(ix),'unmodified_triangles':int(keep.sum()),'new_triangles':len(ni)//3,'new_mesh_sha':sha(after),'delta_bytes':len(recipe),'width_region':'FRW5/Weidetorkreisel, approximately 850m; whole selected way segments'},indent=2))
print((R/'geometry-report.json').read_text(),flush=True)

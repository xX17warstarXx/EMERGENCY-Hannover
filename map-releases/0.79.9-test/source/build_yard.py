"""0.79.9: independent walkable level yard, preserving all other geometry and public traffic."""
from pathlib import Path
import zipfile, struct, hashlib, json, zlib, math, sys, io, copy, collections
import numpy as np
from registry_codec import Reader,parse
R=Path(__file__).parent
sha=lambda v:hashlib.sha256(v).hexdigest()
U=lambda x:struct.pack('>I',x);Q=lambda x:struct.pack('>Q',x);S=lambda x:U(len(x))+x+b'\0'
CH=lambda i,b:struct.pack('<HI',i,len(b)+6)+b
F=lambda *v:struct.pack('<'+'f'*len(v),*v)
O=np.array([-1209.,-504.]);A=np.array([.4149979275130758,.9098223563750518]);B=np.array([A[1],-A[0]])
Y=.257
def local(p):q=np.array([p[0],p[2]])-O;return np.array([q@A,q@B])
def world(x,z,y=Y):q=O+x*A+z*B;return (float(q[0]),y,float(q[1]))
def delta(old,b):
 r=io.BytesIO(b);assert r.read(4)==b'HND1';o=io.BytesIO()
 while True:
  c=r.read(1)
  if c==b'E':assert not r.read();return o.getvalue()
  if c==b'C':
   p,n=struct.unpack('<QQ',r.read(16));assert p+n<=len(old);o.write(old[p:p+n])
  elif c==b'L':
   n=struct.unpack('<Q',r.read(8))[0];v=r.read(n);assert len(v)==n;o.write(v)
  else:raise ValueError(c)
def fnv(s):
 h=2166136261
 for b in s.encode()+b'\0':h=((h^b)*16777619)&0xffffffff
 return h
def prop(n,v):
 b=S(n.encode())+v;return U(len(b))+b
def comp(*p):
 b=bytes([len(p)])+b''.join(p);return U(len(b))+b
def vec(p):return U(0xcac349a2)+struct.pack('<ddd',*p)
base=zipfile.ZipFile(sys.argv[1]);patches=[zipfile.ZipFile(p) for p in sys.argv[2:-1]]
buildpath='content/mesh/default/h56_building.mesh';regpath='content/asset_package.bin';mappath='content/map/default/hannover.bin'
lanepaths=[f'content/ai_traffic_lane_world/hannover/hannover{i}.bin' for i in range(2)]
paths=[buildpath,regpath,mappath,*lanepaths];state={p:base.read('emergency_hannover/'+p) for p in paths}
for z in patches:
 for e in json.loads(z.read('manifest.json')):
  p=e['path']
  if p in state:
   assert sha(state[p])==e['old'],p
   v=z.read('payload/'+p);state[p]=delta(state[p],v) if e.get('delta') else v;assert sha(state[p])==e['new'],p
old=state[buildpath];reg=state[regpath];b=state[mappath]
# Recover precisely the original geometry groups (before the gate generator clears them).
src=Path(sys.argv[-1]).read_text();scratch=R/'generated';scratch.mkdir(exist_ok=True)
env={'__file__':str(scratch/'Generate0797.py')}
exec(src[:src.index('np.save(M/\'mesh-vertices.npy\'')],env)
v=env['arr'].astype('<f4');groups=env['groups'];keep=5895648
current=np.frombuffer(old,dtype='<f4',count=len(v)*8,offset=123+keep*32).reshape(-1,8)
vv=v.copy();vv[:,:3]+=np.array([-1209.,0.,-504.],dtype='f4');assert np.array_equal(vv,current),'Original FRW5 geometry differs'
# Remove only the two extruded courtyard/apron slabs and parking line triangles. Keep halls and trees.
remove={i for gn in ('Innenhof','Parkflaechen') for i,_ in groups[gn]}
mask=np.ones(len(v)//3,dtype=bool);mask[list(remove)]=False
shell=vv.reshape(-1,3,8)[mask].reshape(-1,8);oldn=struct.unpack_from('<I',old,49)[0];p=123+oldn*32;firstEnd=p+struct.unpack_from('<I',old,p+2)[0];secondEnd=firstEnd+struct.unpack_from('<I',old,firstEnd+2)[0];assert old[firstEnd+6:firstEnd+17]==b'2138711202\n'
def sub(start,count):
 return CH(0x4000,b'2138711202\n'+struct.pack('<?I?',True,count,True)+np.arange(start,start+count,dtype='<u4').tobytes()+CH(0x4010,struct.pack('<H',4)))
newsub=sub(keep,len(shell));newn=keep+len(shell);vertexchange=(newn-oldn)*32;change=vertexchange+len(newsub)-(secondEnd-firstEnd)
prefix=bytearray(old[:123])
for off,inc in [(38,change),(45,vertexchange),(109,vertexchange),(119,vertexchange)]:struct.pack_into('<I',prefix,off,struct.unpack_from('<I',old,off)[0]+inc)
struct.pack_into('<I',prefix,49,newn)
recipe=bytearray(b'HND1');parts=[]
def literal(v):
 v=bytes(v);parts.append(v);recipe.extend(b'L'+struct.pack('<Q',len(v))+v)
def reuse(o,l):
 if l:parts.append(old[o:o+l]);recipe.extend(b'C'+struct.pack('<QQ',o,l))
literal(prefix);reuse(123,keep*32);literal(shell.tobytes());reuse(p,firstEnd-p);literal(newsub);reuse(secondEnd,len(old)-secondEnd);recipe.extend(b'E')
newbuilding=b''.join(parts);assert sha(delta(old,recipe))==sha(newbuilding)
# The entire paved surface is planar, not an elevated thick block. Road top is .260m;
# yard is .257 to avoid coplanar flicker at overlaps, with parking paint at .262m.
V=[]
names=env['names']
def uv(n,u,v):
 i=names.index(n);return ((i%4*256+3+250*u)/1024,(i//4*256+3+(122 if i>=12 else 250)*v)/1024)
def plane(x0,x1,z0,z1,mat):
 ps=[world(x0,z0),world(x1,z0),world(x1,z1),world(x0,z1)]
 tex=[uv(mat,0,1),uv(mat,1,1),uv(mat,1,0),uv(mat,0,0)]
 for idxs in ((0,1,2),(0,2,3)):
  if np.cross(np.subtract(ps[idxs[1]],ps[idxs[0]]),np.subtract(ps[idxs[2]],ps[idxs[0]]))[1]<0:idxs=idxs[::-1]
  for i in idxs:V.append([*ps[i],0,1,0,*tex[i]])
# Adjacent pieces share boundaries; access arms reach the centre of existing public lanes.
rects=[(-24.4,24.5,7.8,50.2,'floor'),(-23.9,23.9,-19.5,-7.75,'concrete'),(-4.2,4.2,-23.66,-19.5,'concrete'),(-55.23,-24.4,13.4,19.6,'concrete')]
for x0,x1,z0,z1,mat in rects:plane(x0,x1,z0,z1,mat)
for i,_ in groups['Parkflaechen']:
 q=vv.reshape(-1,3,8)[i].copy();q[:,1]=Y+.005;V.extend(q.tolist())
g=np.asarray(V,dtype='<f4');assert np.isfinite(g).all() and g[:,1].min()>=Y-.00001
np.save(R/'yard-vertices.npy',g);gn=len(g);decl=old[53:107]
geom=CH(0x5000,struct.pack('<I',gn)+decl+CH(0x5200,struct.pack('<HH',0,32)+CH(0x5210,g.tobytes())))
pmin=g[:,:3].min(0);pmax=g[:,:3].max(0);radius=np.linalg.norm(g[:,:3],axis=1).max()
yard=old[:36]+CH(0x3000,b'\x01'+geom+sub(0,gn)+CH(0x9000,struct.pack('<7f',*pmin,*pmax,radius))+CH(0xa000,b''))
gid=2138711206;pgid=2138711207;pid=3500799001
yardpath='content/mesh/default/h0799_frw5_hof.mesh';prefabpath='content/prefab/default/h0799_frw5_hof.json'
prefab=(json.dumps({'Format':{'Type':'prefab','Version':'2','DifferenceToDefault':'true'},'Prototypes':{str(pid):{'qsf::MetadataComponent':'','qsf::MeshComponent':{'Mesh':str(gid),'CastShadows':'false'},'qsf::TransformComponent':'','qsf::WalkableComponent':''}}},indent=4)+'\n').encode()
# Registry: preserve other assets, update building cache and add independent ground asset.
_,_,_,_,sources,cache=parse(reg)
def asset(newid,template,name,data,deps):
 t,rev,fs,ds,extra,last=copy.deepcopy(sources[template]);fs[2]=name.encode();fs[3]=b'Hannover FRW5 yard';fs[5]=b'0nlyMo';fs[8]=sha(data).encode();ds=[deps,[]];sources[newid]=(t,rev,fs,ds,extra,last)
 rev,ext,digest,dep,meta=cache[template];cache[newid]=(rev,ext,sha(data).encode(),b'',[])
assert gid not in sources and pgid not in sources
asset(gid,2138711204,'h0799_frw5_hof',yard,[2138711202]);asset(pgid,2138711205,'h0799_frw5_hof',prefab,[gid])
rev,ext,digest,dep,meta=cache[2109877574];assert digest.decode()==sha(old);cache[2109877574]=(rev,ext,sha(newbuilding).encode(),dep,meta)
r=Reader(reg);r.take(18);r.s();r.s();r.s();r.take(1);head=reg[:r.p]
def sr(g,x):
 t,rev,fs,deps,extra,last=x;return Q(g)+U(t)+Q(g)+U(rev)+b''.join(S(f) for f in fs)+b''.join(U(len(d))+b''.join(Q(i) for i in d) for d in deps)+extra+S(last)
def cr(g,x):
 rev,ext,digest,dep,meta=x;return Q(g)+Q(g)+U(rev)+S(ext)+S(digest)+U(len(dep)//12)+dep+U(len(meta))+b''.join(S(a)+S(b) for a,b in meta)
newreg=head+U(len(sources))+b''.join(sr(g,x) for g,x in sources.items())+U(len(cache))+b''.join(cr(g,x) for g,x in cache.items());assert parse(newreg)[4:]==(sources,cache)
# Native map: add ground entity with WalkableComponent same construction as the tested road.
num=struct.unpack_from('>I',b,38)[0];end=42+num*8;u=zlib.decompress(b[end+12:]);reserves=dict(struct.iter_unpack('>II',b[42:end]));p=0x36;count=struct.unpack_from('>I',u,0x32)[0];assert count==170
descs=[];recs=[];all_desc=[]
for _ in range(count):
 start=p;eid,q,cn=struct.unpack_from('>QBH',u,p);cs=struct.unpack_from('>'+cn*'I',u,p+11);p+=11+4*cn;assert u[p:p+4]==U(0);p+=4;all_desc.append((eid,cs,u[start:p]))
for eid,cs,d in all_desc:
 sz=struct.unpack_from('>I',u,p)[0];rec=u[p:p+4+sz];p+=4+sz;descs.append(d);recs.append(rec)
assert p==len(u)
eid=790900000000000001;assert all(i!=eid for i,_,_ in all_desc)
classes=[fnv('qsf::MetadataComponent'),fnv('qsf::MeshComponent'),fnv('qsf::TransformComponent'),fnv('qsf::WalkableComponent')]
meta=comp(prop('Prefab',U(0xaa802c0b)+S(str(pgid).encode())),prop('Prototype',S(str(pid).encode())),prop('Name',S(b'Hannover_FRW5_Befahrbarer_Hof')),prop('LayerId',U(0)))
tr=comp(prop('Position',vec((0.,0.,0.))))
desc=Q(eid)+b'\0'+struct.pack('>H',len(classes))+b''.join(U(c) for c in classes)+U(0)
rec=Q(pid)+Q(pgid)+meta+comp(prop('CastShadows',b'\0'))+tr+comp()
descs.append(desc);recs.append(U(len(rec))+rec)
for c in classes:reserves[c]=reserves.get(c,0)+1
newraw=u[:0x32]+U(len(descs))+b''.join(descs)+b''.join(recs)
packed=zlib.compress(newraw,9);newmap=b[:34]+U(struct.unpack_from('>I',b,34)[0]+1)+U(len(reserves))+b''.join(U(k)+U(v) for k,v in sorted(reserves.items()))+b[end:end+4]+U(len(newraw))+U(len(packed))+packed
# Local graph: preserve all public lane record bytes, append emergency-only / free-area courtyard loop.
def lanes_fix(b,free):
 raw=zlib.decompress(b[44:]);prefix=raw[:31 if free else 22];p=len(prefix)
 n=struct.unpack_from('>I',raw,p)[0];p+=4
 nodes=[list(struct.unpack_from('<3f',raw,p+i*12)) for i in range(n)];p+=12*n
 m=struct.unpack_from('>I',raw,p)[0];p+=4;lanes=[];existing=[]
 for i in range(m):
  start=p;a,c,k=struct.unpack_from('>III',raw,p);p+=12
  pts=[list(struct.unpack_from('<4f',raw,p+16*j)) for j in range(k)];p+=16*k
  length=struct.unpack_from('<f',raw,p)[0];t,ii=struct.unpack_from('>II',raw,p+4);p+=12
  lanes.append((a,c,pts,t,ii));existing.append(raw[start:p])
 nc0=struct.unpack_from('>I',raw,p)[0];p+=4;assert nc0==0
 nc=struct.unpack_from('>I',raw,p)[0];p+=4;changes=raw[p:p+8*nc];p+=8*nc
 ni=struct.unpack_from('>I',raw,p)[0];p+=4;assert ni==2*m
 oldinc=raw[p:p+8*ni];p+=8*ni;assert raw[p:]==b'\0\0\0'
 def target(p):
  x,z=local(p)
  return -55.5<x<24.6 and -23.8<z<50.3 and abs(p[1]-.225)<.001
 for p in nodes:
  if target(p):p[1]=Y
 def lane_rec(a,c,pts,t,ii):
  length=sum(math.dist(v[:3],w[:3]) for v,w in zip(pts,pts[1:]));assert length>.1
  return U(a)+U(c)+U(len(pts))+b''.join(F(*v) for v in pts)+F(length)+U(t)+U(ii)
 changed=0
 for i,(a,c,pts,t,ii) in enumerate(lanes):
  flag=False
  if t in (1,5):
   for pt in pts:
    if target(pt):pt[1]=Y;flag=True
   if flag:existing[i]=lane_rec(a,c,pts,t,ii);changed+=1
 def nearest(x,z):
  a=min(range(len(nodes)),key=lambda i:math.dist(local(nodes[i]),(x,z)));assert math.dist(local(nodes[a]),(x,z))<.08
  return a
 def node(x,z):
  nodes.append(list(world(x,z)));return len(nodes)-1
 left=nearest(-12.625,14.);right=nearest(12.625,14.)
 # clear circulation around the existing central parking rows, not through their bays
 l1=node(-12.6,19.0);r1=node(14.,19.0);l2=node(-11.,37.5);r2=node(14.,37.5);r3=node(14.,46.5);rear=node(1.0,46.5)
 links=[(left,l1),(right,r1),(l1,r1),(l1,l2),(r1,r2),(l2,r2),(r2,r3),(r3,rear)]
 inc=list(struct.iter_unpack('>II',oldinc));newlanes=[]
 for a,c in links:
  for i,j in ((a,c),(c,a)):
   pts=[nodes[i]+[1.65],nodes[j]+[1.65]];idx=len(existing);typ=5 if free else 1
   existing.append(lane_rec(i,j,pts,typ,0));inc.extend([(i,idx),(j,idx)]);newlanes.append((i,j))
 # Prove public street has bidirectional reach to each new courtyard node in road graph.
 adj=collections.defaultdict(list);rev=collections.defaultdict(list)
 for a,c,*_ in lanes:
  adj[a].append(c);rev[c].append(a)
 for a,c in newlanes:adj[a].append(c);rev[c].append(a)
 def walk(g,s):
  seen={s};todo=[s]
  while todo:
   for j in g[todo.pop()]:
    if j not in seen:seen.add(j);todo.append(j)
  return seen
 street=nearest(-55.23,16.84);assert all(i in walk(adj,street) and i in walk(rev,street) for i in range(n,len(nodes)))
 out=prefix+U(len(nodes))+b''.join(F(*p) for p in nodes)+U(len(existing))+b''.join(existing)+U(0)+U(nc)+changes+U(len(inc))+b''.join(U(i)+U(j) for i,j in sorted(inc))+b'\0\0\0'
 packed=zlib.compress(out,9);return b[:36]+U(len(out))+U(len(packed))+packed,{'new_nodes':len(nodes)-n,'new_directed_lanes':len(newlanes),'height_adjusted_lanes':changed,'unchanged_public_lanes':sum(t==0 for _,_,_,t,_ in lanes)}
assets=[(buildpath,old,newbuilding,bytes(recipe)),(regpath,reg,newreg,None),(mappath,b,newmap,None),(yardpath,None,yard,None),(prefabpath,None,prefab,None)]
report={'road_height':.26,'previous_yard_height':.315,'new_yard_height':Y,'removed_slab_and_marking_triangles':len(remove),'new_yard_triangles':gn//3,'unchanged_map_entities':count}
for i,p in enumerate(lanepaths):
 new,stats=lanes_fix(state[p],i==1);assets.append((p,state[p],new,None));report[f'lane_world_{i}']=stats
last=patches[-1];guards=json.loads(last.read('guards.json'));guards.update({e['path']:e['new'] for e in json.loads(last.read('manifest.json'))});changed={a[0] for a in assets};guards={p:h for p,h in guards.items() if p not in changed}
out=R/'Hannover-0.79.9-Hof-Navigation-Test.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=8) as w:
 for f,a,c,d in assets:w.writestr('payload/'+f,c if d is None else d)
 w.writestr('manifest.json',json.dumps([{'path':f,'old':'absent' if a is None else sha(a),'new':sha(c),**({'delta':True} if d is not None else {})} for f,a,c,d in assets],indent=2));w.writestr('guards.json',json.dumps(guards,indent=2));w.writestr('yard-report.json',json.dumps(report,indent=2))
 w.writestr('Changelog.txt','0.79.9 Hof und Navigation\n(/) Hofbelag vom Gebaeude getrennt, auf Strassenhoehe abgesenkt, Zufahrten geschlossen.\n(+) Eigene WalkableComponent am Hof.\n(+) Durchgehende Hofrouten ab Westzufahrt, freie Fahrgaenge um Parkflaechen.\nStrassenverkehr, Tore und Beleuchtung unveraendert. Ingame-Abnahme ausstehend.\n')
(R/'yard-report.json').write_text(json.dumps(report,indent=2));print(out,out.stat().st_size,report)

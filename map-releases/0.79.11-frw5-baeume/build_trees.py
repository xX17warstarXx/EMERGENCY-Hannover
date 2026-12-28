"""Visuelle FRW5-Baeume, 0.79.10 -> 0.79.11. Only h56_building and registry.
Original geometry reconstructed and checked byte-for-byte before replacement."""
from pathlib import Path
import zipfile, struct, hashlib, json, math, sys, io, copy, random
import numpy as np
from registry_codec import Reader,parse
R=Path(__file__).parent; B=R.parent
sha=lambda v:hashlib.sha256(v).hexdigest()
U=lambda x:struct.pack('>I',x);Q=lambda x:struct.pack('>Q',x);S=lambda x:U(len(x))+x+b'\0'
CH=lambda i,b:struct.pack('<HI',i,len(b)+6)+b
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
base=zipfile.ZipFile(B/'Hannover-0.79.0-FRW5-Vollinstallation.zip')
patches=[B/x for x in ['visual0791/Hannover-0.79.1-FRW5-Minimap-Test.zip','visual0792/Hannover-0.79.2-FRW5-Visualfix-Test.zip','visual0793/Hannover-0.79.3-FRW5-Wappen-ab-0.79.2-Test.zip','traffic0794/Hannover-0.79.4-Strassen-Navigation-Test.zip','spawn0795/Hannover-0.79.5-Verkehr-ab-0.79.4-Test.zip','lanes0796/Hannover-0.79.6-Spurfuehrung-Test.zip','gates0797/Hannover-0.79.7-FRW5-Hallen-Tore-Test.zip','fold0798/Hannover-0.79.8-Falttore-Test.zip','yard0799/Hannover-0.79.9-Hof-Navigation-Test.zip','marks07910/Hannover-0.79.10-Hofmarkierungen-Test.zip']]
mp='content/mesh/default/h56_building.mesh';rp='content/asset_package.bin';paths=[mp,rp];state={p:base.read('emergency_hannover/'+p) for p in paths}
allhash={}
for p in patches:
 z=zipfile.ZipFile(p)
 for e in json.loads(z.read('manifest.json')):
  f=e['path'];allhash[f]=e['new']
  if f in state:
   assert sha(state[f])==e['old'],(p,f,sha(state[f]),e['old'])
   v=z.read('payload/'+f);state[f]=delta(state[f],v) if e.get('delta') else v;assert sha(state[f])==e['new'],f
old,reg=state[mp],state[rp]
assert sha(reg)=='cc7c74034c68436484b6b0cc3e9bb7240cee26e6c70321679d0d124c77ceb2b5'
src=(B/'gates0797/Generate0797.py').read_text();scratch=R/'generated';scratch.mkdir(exist_ok=True)
env={'__file__':str(scratch/'Generate0797.py')}
prefix=src[:src.index("np.save(M/'mesh-vertices.npy'")]
# Recover exact boundary after green strips, before all nine trees.
prefix=prefix.replace('for x,z,h,r in trees:\n tree(x,z,h,r)','tree_start=len(V)//3\nfor x,z,h,r in trees:\n tree(x,z,h,r)')
exec(prefix,env)
v=env['arr'].copy();v[:,:3]+=np.array([-1209.,0.,-504.],dtype='f4')
remove={i for gn in ('Innenhof','Parkflaechen') for i,_ in env['groups'][gn]}
tri=v.reshape(-1,3,8);shell=tri[[i not in remove for i in range(len(tri))]].reshape(-1,8)
keep=5895648;oldn=struct.unpack_from('<I',old,49)[0];assert oldn==keep+len(shell)
assert np.array_equal(np.frombuffer(old,dtype='<f4',count=len(shell)*8,offset=123+keep*32).reshape(-1,8),shell)
existing=tri[[i not in remove and i<env['tree_start'] for i in range(len(tri))]].reshape(-1,8)
assert np.array_equal(shell[:len(existing)],existing)
# Grow irregular, smoothly shaded foliage lobes. Retain the locations, lawn strips
# and first-generation footprint. No new map entities or WalkableComponents.
A=np.array([.4149979275130758,.9098223563750518]);C=np.array([A[1],-A[0]]);O=np.array([-1209.,-504.])
rng=random.Random(47911);V=[];names=env['names']
def world(p):x,y,z=p;q=O+x*A+z*C;return np.array([q[0],y,q[1]])
def wn(p):x,y,z=p;q=x*A+z*C;return np.array([q[0],y,q[1]])
def uv(n,u,v):
 i=names.index(n);return ((i%4*256+3+250*u)/1024,(i//4*256+3+(122 if i>=12 else 250)*v)/1024)
def triadd(p,n,m,t):
 p=[world(x) for x in p];n=[wn(x) for x in n]
 if np.dot(np.cross(p[1]-p[0],p[2]-p[0]),sum(n))<0:p=p[::-1];n=n[::-1];t=t[::-1]
 if np.linalg.norm(np.cross(p[1]-p[0],p[2]-p[0]))<1e-10:return
 for q,a,b in zip(p,n,t):V.append([*q,*a,*uv(m,*b)])
def branch(a,b,r0,r1,steps=9):
 a=np.array(a);b=np.array(b);d=b-a;d=d/np.linalg.norm(d);basis=np.array([0,0,1.]) if abs(d[2])<.9 else np.array([1.,0,0]);u=np.cross(d,basis);u/=np.linalg.norm(u);w=np.cross(d,u)
 rings=[];normals=[]
 for p,r in ((a,r0),(b,r1)):
  rings.append([p+r*(math.cos(k*math.tau/steps)*u+math.sin(k*math.tau/steps)*w) for k in range(steps)])
  normals.append([(math.cos(k*math.tau/steps)*u+math.sin(k*math.tau/steps)*w) for k in range(steps)])
 for j in range(steps):
  k=(j+1)%steps
  for ix in ((0,1,2),(0,2,3)):
   ps=[rings[0][j],rings[0][k],rings[1][k],rings[1][j]];ns=[normals[0][j],normals[0][k],normals[1][k],normals[1][j]]
   triadd([ps[i] for i in ix],[ns[i] for i in ix],'dark',[(0,0),(1,0),(1,1)])
def lobe(cx,cy,cz,rx,ry,rz,seed):
 q=random.Random(seed);rings=[];normals=[];cols=13;rows=8;phi=q.random()*math.tau
 for j in range(rows+1):
  t=math.pi*j/rows;ring=[];nr=[]
  for i in range(cols):
   a=math.tau*i/cols;d=np.array([math.sin(t)*math.cos(a),math.cos(t),math.sin(t)*math.sin(a)])
   noise=1+.09*math.sin(3*a+phi)*math.sin(t)+.055*math.cos(5*a+2*t+phi)
   p=np.array([cx,cy,cz])+d*np.array([rx,ry,rz])*noise;nn=d/np.array([rx,ry,rz]);nn/=np.linalg.norm(nn);ring.append(p);nr.append(nn)
  rings.append(ring);normals.append(nr)
 for j in range(rows):
  for i in range(cols):
   k=(i+1)%cols;ps=[rings[j][i],rings[j][k],rings[j+1][k],rings[j+1][i]];ns=[normals[j][i],normals[j][k],normals[j+1][k],normals[j+1][i]]
   # foliage uses grass texture, not the yellow sign tile from the old crown.
   for ix in ((0,1,2),(0,2,3)):triadd([ps[a] for a in ix],[ns[a] for a in ix],'grass',[(.06,.08),(.94,.11),(.63,.91)])
for num,(x,z,h,rad) in enumerate(env['trees']):
 branch((x,.22,z),(x+.07,h*.73,z-.025),.13,.052,12)
 for j in range(7):
  a=j*math.tau/7+rng.uniform(-.28,.28);spread=rad*rng.uniform(.39,.66);y=h*rng.uniform(.51,.78)
  cx=x+math.cos(a)*spread;cz=z+math.sin(a)*spread
  branch((x,h*.46,z),(cx,y,cz),.055,.018,8)
  lobe(cx,y,cz,rad*rng.uniform(.51,.66),h*rng.uniform(.14,.20),rad*rng.uniform(.51,.66),num*100+j)
 # Smaller irregular peripheral clusters give the outline a natural silhouette.
 for j in range(12):
  a=j*math.tau/12+rng.uniform(-.19,.19);spread=rad*rng.uniform(.49,.74);y=h*rng.uniform(.58,.85)
  lobe(x+math.cos(a)*spread,y,z+math.sin(a)*spread,rad*.30,h*.115,rad*.33,num*100+10+j)
 lobe(x,h*.83,z,rad*.58,h*.17,rad*.56,num*100+99)
g=np.asarray(V,dtype='<f4');assert len(g)%3==0 and np.isfinite(g).all()
# Existing tree triangles are contiguous at tail, all non-tree bytes retained.
newvertices=np.concatenate([existing,g],axis=0);newn=keep+len(newvertices)
p=123+oldn*32;firstEnd=p+struct.unpack_from('<I',old,p+2)[0];secondEnd=firstEnd+struct.unpack_from('<I',old,firstEnd+2)[0]
assert old[firstEnd+6:firstEnd+17]==b'2138711202\n'
def sub(start,count):return CH(0x4000,b'2138711202\n'+struct.pack('<?I?',True,count,True)+np.arange(start,start+count,dtype='<u4').tobytes()+CH(0x4010,struct.pack('<H',4)))
newsub=sub(keep,len(newvertices));vertexchange=(newn-oldn)*32;change=vertexchange+len(newsub)-(secondEnd-firstEnd)
head=bytearray(old[:123])
for off,inc in [(38,change),(45,vertexchange),(109,vertexchange),(119,vertexchange)]:struct.pack_into('<I',head,off,struct.unpack_from('<I',head,off)[0]+inc)
struct.pack_into('<I',head,49,newn)
recipe=bytearray(b'HND1');parts=[]
def literal(v):
 v=bytes(v);parts.append(v);recipe.extend(b'L'+struct.pack('<Q',len(v))+v)
def reuse(o,l):
 if l:parts.append(old[o:o+l]);recipe.extend(b'C'+struct.pack('<QQ',o,l))
literal(head);reuse(123,(keep+len(existing))*32);literal(g.tobytes());reuse(p,firstEnd-p);literal(newsub);reuse(secondEnd,len(old)-secondEnd);recipe.extend(b'E')
new=b''.join(parts);assert sha(delta(old,recipe))==sha(new)
assert new[123:123+(keep+len(existing))*32]==old[123:123+(keep+len(existing))*32]
# Registry cache and source entry only, map and traffic hash-guarded.
_,_,_,_,sources,cache=parse(reg)
t,rev,fs,ds,extra,last=sources[2109877574];fs[8]=sha(new).encode();sources[2109877574]=(t,rev,fs,ds,extra,last)
rev,ext,digest,dep,meta=cache[2109877574];assert digest.decode()==sha(old);cache[2109877574]=(rev,ext,sha(new).encode(),dep,meta)
r=Reader(reg);r.take(18);r.s();r.s();r.s();r.take(1);header=reg[:r.p]
def sr(g,x):
 t,rev,fs,deps,extra,last=x;return Q(g)+U(t)+Q(g)+U(rev)+b''.join(S(f) for f in fs)+b''.join(U(len(d))+b''.join(Q(i) for i in d) for d in deps)+extra+S(last)
def cr(g,x):
 rev,ext,digest,dep,meta=x;return Q(g)+Q(g)+U(rev)+S(ext)+S(digest)+U(len(dep)//12)+dep+U(len(meta))+b''.join(S(a)+S(b) for a,b in meta)
newreg=header+U(len(sources))+b''.join(sr(k,v) for k,v in sources.items())+U(len(cache))+b''.join(cr(k,v) for k,v in cache.items());assert parse(newreg)[4:]==(sources,cache)
guards=json.loads(zipfile.ZipFile(patches[-1]).read('guards.json'));guards.update(allhash);guards={k:v for k,v in guards.items() if k not in paths}
out=R/'Hannover-0.79.11-FRW5-Baeume-Test.zip'
manifest=[{'path':mp,'old':sha(old),'new':sha(new),'delta':True},{'path':rp,'old':sha(reg),'new':sha(newreg)}]
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
 z.writestr('manifest.json',json.dumps(manifest,indent=2));z.writestr('guards.json',json.dumps(guards,indent=2));z.writestr('payload/'+mp,recipe);z.writestr('payload/'+rp,newreg);z.writestr('Changelog.txt','0.79.11: 9 Baeume der FRW5 mit feineren Kronen und Aesten; nur Mesh + Registry. Hof, Tore, Karte, Minimap, Verkehr unveraendert. Ingame-Test offen.')
report={'old_tree_triangles':(len(shell)-len(existing))//3,'new_tree_triangles':len(g)//3,'trees':9,'preserved_non_tree_vertices':keep+len(existing),'manifest':manifest}
(R/'report.json').write_text(json.dumps(report,indent=2));print(report, 'ZIP',out.stat().st_size)

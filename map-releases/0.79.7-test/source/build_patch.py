"""Installable incremental shell-and-independent-gate patch, preserving all 0.79.6 traffic assets."""
from pathlib import Path
import zipfile, struct, hashlib, json, io, zlib, math, sys, copy
import numpy as np
R=Path(__file__).parent
sys.path.insert(0,str(R.parent/'traffic0794'))
from registry_codec import Reader,parse
sha=lambda v:hashlib.sha256(v).hexdigest()
U=lambda x:struct.pack('>I',x);Q=lambda x:struct.pack('>Q',x);S=lambda x:U(len(x))+x+b'\0'
CH=lambda i,b:struct.pack('<HI',i,len(b)+6)+b
def fnv(s):
 h=2166136261
 for b in s.encode()+b'\0':h=((h^b)*16777619)&0xffffffff
 return h
def prop(n,v):
 b=S(n.encode())+v;return U(len(b))+b
def comp(*p):
 b=bytes([len(p)])+b''.join(p);return U(len(b))+b
def vec(p):return U(0xcac349a2)+struct.pack('<ddd',*p)
def quat(p):return U(0x7c80a2f6)+struct.pack('<dddd',*p)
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
full=zipfile.ZipFile(sys.argv[1]);prior=[zipfile.ZipFile(p) for p in sys.argv[2:]]
state={}
for z in prior:
 for e in json.loads(z.read('manifest.json')):
  p=e['path']
  if p not in state:state[p]=None if e['old']=='absent' else full.read('emergency_hannover/'+p)
  assert ('absent' if state[p] is None else sha(state[p]))==e['old'],p
  x=z.read('payload/'+p);state[p]=delta(state[p],x) if e.get('delta') else x
  assert sha(state[p])==e['new'],p
meshpath='content/mesh/default/h56_building.mesh';regpath='content/asset_package.bin';mappath='content/map/default/hannover.bin'
gatepath='content/mesh/default/h0797_frw5_gate.mesh';prefabpath='content/prefab/default/h0797_frw5_gate.json'
old=state[meshpath];n=struct.unpack_from('<I',old,49)[0];keep=5895648;p=123+n*32;firstEnd=p+struct.unpack_from('<I',old,p+2)[0];secondEnd=firstEnd+struct.unpack_from('<I',old,firstEnd+2)[0]
assert old[firstEnd+6:firstEnd+17]==b'2138711202\n'
v=np.load(R/'Modell/hall-shell.npy').astype('<f4');v[:,:3]+=np.array([-1209.,0.,-504.],dtype='f4');newn=keep+len(v)
def sub(start,count):
 return CH(0x4000,b'2138711202\n'+struct.pack('<?I?',True,count,True)+np.arange(start,start+count,dtype='<u4').tobytes()+CH(0x4010,struct.pack('<H',4)))
newsub=sub(keep,len(v));append=v.tobytes();vertexchange=(newn-n)*32;change=vertexchange+len(newsub)-(secondEnd-firstEnd)
prefix=bytearray(old[:123])
for off,inc in [(38,change),(45,vertexchange),(109,vertexchange),(119,vertexchange)]:struct.pack_into('<I',prefix,off,struct.unpack_from('<I',old,off)[0]+inc)
struct.pack_into('<I',prefix,49,newn)
recipe=bytearray(b'HND1');parts=[]
def literal(b):
 b=bytes(b);parts.append(b);recipe.extend(b'L'+struct.pack('<Q',len(b))+b)
def reuse(o,l):
 if l:parts.append(old[o:o+l]);recipe.extend(b'C'+struct.pack('<QQ',o,l))
literal(prefix);reuse(123,keep*32);literal(append);reuse(p,firstEnd-p);literal(newsub);reuse(secondEnd,len(old)-secondEnd);recipe.extend(b'E')
new=b''.join(parts);assert len(new)==len(old)+change and sha(delta(old,recipe))==sha(new)
assert new[123:123+keep*32]==old[123:123+keep*32]
# Independent single-material shared-vertex OGRE mesh; same validated format.
g=np.load(R/'Modell/gate-leaf.npy').astype('<f4');gn=len(g);assert gn%3==0
decl=old[53:107];assert decl[:2]==b'\x00Q'
geom=CH(0x5000,struct.pack('<I',gn)+decl+CH(0x5200,struct.pack('<HH',0,32)+CH(0x5210,g.tobytes())))
pmin=g[:,:3].min(0);pmax=g[:,:3].max(0);radius=np.linalg.norm(g[:,:3],axis=1).max()
gate=old[:36]+CH(0x3000,b'\x01'+geom+sub(0,gn)+CH(0x9000,struct.pack('<7f',*pmin,*pmax,radius))+CH(0xa000,b''))
assert struct.unpack_from('<I',gate,49)[0]==gn and struct.unpack_from('<I',gate,38)[0]==len(gate)-36
gid=2138711204;pgid=2138711205;pid=3500797001
prefab=(json.dumps({'Format':{'Type':'prefab','Version':'2','DifferenceToDefault':'true'},'Prototypes':{str(pid):{'qsf::MetadataComponent':'','qsf::MeshComponent':{'Mesh':str(gid)},'qsf::TransformComponent':''}}},indent=4)+'\n').encode()
# Registry: preserve every existing record except building mesh cached checksum.
reg=state[regpath];_,_,_,_,src,cache=parse(reg);assert gid not in src and pgid not in src
def asset(newid,template,name,data,deps):
 t,rev,fs,ds,extra,last=copy.deepcopy(src[template]);fs[2]=name.encode();fs[3]=b'Hannover FRW5 gate';fs[5]=b'0nlyMo';fs[8]=sha(data).encode();ds=[deps,[]];src[newid]=(t,rev,fs,ds,extra,last)
 rev,ext,digest,dep,meta=cache[template];cache[newid]=(rev,ext,sha(data).encode(),b'',[])
asset(gid,2109877574,'h0797_frw5_gate',gate,[2138711202]);asset(pgid,2109877575,'h0797_frw5_gate',prefab,[gid])
rev,ext,digest,dep,meta=cache[2109877574];assert digest.decode()==sha(old);cache[2109877574]=(rev,ext,sha(new).encode(),dep,meta)
r=Reader(reg);r.take(18);r.s();r.s();r.s();r.take(1);head=reg[:r.p]
def sr(g,x):
 t,rev,fs,deps,extra,last=x;return Q(g)+U(t)+Q(g)+U(rev)+b''.join(S(f) for f in fs)+b''.join(U(len(d))+b''.join(Q(i) for i in d) for d in deps)+extra+S(last)
def cr(g,x):
 rev,ext,digest,dep,meta=x;return Q(g)+Q(g)+U(rev)+S(ext)+S(digest)+U(len(dep)//12)+dep+U(len(meta))+b''.join(S(a)+S(b) for a,b in meta)
newreg=head+U(len(src))+b''.join(sr(g,x) for g,x in src.items())+U(len(cache))+b''.join(cr(g,x) for g,x in cache.items());assert parse(newreg)[4:]==(src,cache)
# Native map records: preserve all existing 25 entities and component data byte-identically.
b=state[mappath];num=struct.unpack_from('>I',b,38)[0];end=42+num*8;u=zlib.decompress(b[end+12:]);reserves=dict(struct.iter_unpack('>II',b[42:end]));p=0x36;count=struct.unpack_from('>I',u,0x32)[0];assert count==25
ids=set()
for _ in range(count):
 eid,q,cn=struct.unpack_from('>QBH',u,p);ids.add(eid);p+=11+4*cn;assert u[p:p+4]==U(0);p+=4
ds_end=p
for _ in range(count):
 sz=struct.unpack_from('>I',u,p)[0];p+=4+sz
assert p==len(u)
gates=json.loads((R/'gates.json').read_text());assert len(gates)==29
descs=[];recs=[];classes=[fnv('qsf::MetadataComponent'),fnv('qsf::MeshComponent'),fnv('qsf::TransformComponent')]
assert classes==[483975945,3034164869,4118548358]
# Entity IDs are deterministic, collision checked, and encoded as 64-bit integers.
for i,gm in enumerate(gates,1):
 eid=790700000000000000+i;assert eid not in ids;ids.add(eid);gm['entity_id']=str(eid)
 name='Hannover_FRW5_Tor_%02d'%i
 yaw=gm['yaw'];angle=-math.pi/2 if gm['open'] else 0
 cy,sy=math.cos(yaw/2),math.sin(yaw/2);cx,sx=math.cos(angle/2),math.sin(angle/2)
 rot=(cy*cx,cy*sx,sy*cx,-sy*sx)
 gm['rotation']=rot
 meta=comp(prop('Prefab',U(0xaa802c0b)+S(str(pgid).encode())),prop('Prototype',S(str(pid).encode())),prop('Name',S(name.encode())),prop('LayerId',U(0)))
 mesh=comp();tr=comp(prop('Position',vec(gm['pivot'])),prop('Rotation',quat(rot)))
 descs.append(Q(eid)+b'\0'+struct.pack('>H',3)+b''.join(U(c) for c in classes)+U(0))
 v0=Q(pid)+Q(pgid)+meta+mesh+tr;recs.append(U(len(v0))+v0)
for c in classes:reserves[c]=reserves.get(c,0)+len(gates)
# Native map-owned point lights. SDK properties confirmed against local reference
# map serialization (32-bit light enum, doubles for intensity/range/falloff).
lights=[]
lclasses=[fnv('qsf::MetadataComponent'),fnv('qsf::LightComponent'),fnv('qsf::TransformComponent')]
for i,gm in enumerate(gates,1):
 eid=790700000000000100+i;assert eid not in ids;ids.add(eid)
 x,y,z=gm['pivot'];yaw=gm['yaw'];pos=[x+3.1*math.sin(yaw),3.76,z+3.1*math.cos(yaw)]
 lights.append({'id':str(eid),'position':pos,'range':5.4,'intensity':2.0})
 meta=comp(prop('Name',S(('Hannover_FRW5_Hallenlicht_%02d'%i).encode())),prop('LayerId',U(0)))
 light=comp(prop('LightType',U(0)),prop('DiffuseIntensity',struct.pack('<d',2.0)),prop('Range',struct.pack('<d',5.4)),prop('FalloffSmooth',struct.pack('<d',.3)),prop('CastShadows',b'\0'))
 tr=comp(prop('Position',vec(pos)))
 descs.append(Q(eid)+b'\0'+struct.pack('>H',3)+b''.join(U(c) for c in lclasses)+U(0))
 v0=Q(2**64-1)+Q(2**64-1)+meta+light+tr;recs.append(U(len(v0))+v0)
for c in lclasses:reserves[c]=reserves.get(c,0)+len(lights)
(R/'hall-lights.json').write_text(json.dumps(lights,indent=2))
added=len(gates)+len(lights)
newraw=u[:0x32]+U(count+added)+u[0x36:ds_end]+b''.join(descs)+u[ds_end:]+b''.join(recs)
packed=zlib.compress(newraw,9);newmap=b[:34]+U(struct.unpack_from('>I',b,34)[0]+added)+U(len(reserves))+b''.join(U(k)+U(v) for k,v in sorted(reserves.items()))+b[end:end+4]+U(len(newraw))+U(len(packed))+packed
assert zlib.decompress(newmap[42+len(reserves)*8+12:])==newraw
(R/'gate-entities.json').write_text(json.dumps(gates,indent=2,ensure_ascii=False))
assets=[(meshpath,old,new,bytes(recipe)),(regpath,reg,newreg,None),(mappath,b,newmap,None),(gatepath,None,gate,None),(prefabpath,None,prefab,None)]
guards={p:sha(state[p]) for p in state if p not in [a[0] for a in assets]}
manifest=[{'path':p,'old':'absent' if a is None else sha(a),'new':sha(c),**({'delta':True} if d is not None else {})} for p,a,c,d in assets]
out=R/'Hannover-0.79.7-FRW5-Hallen-Tore-Test.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=8) as w:
 for f,a,c,d in assets:w.writestr('payload/'+f,c if d is None else d)
 w.writestr('manifest.json',json.dumps(manifest,indent=2));w.writestr('guards.json',json.dumps(guards,indent=2));w.write(R/'gate-entities.json','gate-entities.json');w.write(R/'hall-lights.json','hall-lights.json')
 w.writestr('Changelog.txt','0.79.7 – FRW5 Hallen/Tore (Geometrietest)\n(/) 29 Torblaetter aus Gebaeudemesh getrennt und als einzelne Entities platziert.\n(+) 8 geoeffnete Tore fuer Einblick in die Hallen; Stellplatzmarkierungen, Regale, Stuetzen und 29 native Hallenlichter.\nDie separate Bewegungssteuerung benoetigt den lokalen SDK-Build; diese ZIP aendert keine DLL.\nVerkehr und bestehende Spawnpunkte unveraendert.\n')
print(out,out.stat().st_size,sha(out.read_bytes()),'gate entities',len(gates),'guards',len(guards))

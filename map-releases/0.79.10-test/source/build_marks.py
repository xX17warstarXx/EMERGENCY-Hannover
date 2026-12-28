"""0.79.10: restore parking markings at their previously visible height, independently of navigation."""
from pathlib import Path
import zipfile, struct, hashlib, json, zlib, sys, copy
import numpy as np
from registry_codec import Reader,parse
R=Path(__file__).parent
sha=lambda v:hashlib.sha256(v).hexdigest()
U=lambda x:struct.pack('>I',x);Q=lambda x:struct.pack('>Q',x);S=lambda x:U(len(x))+x+b'\0'
CH=lambda i,b:struct.pack('<HI',i,len(b)+6)+b
def prop(n,v):
 b=S(n.encode())+v;return U(len(b))+b
def comp(*p):
 b=bytes([len(p)])+b''.join(p);return U(len(b))+b
def vec(p):return U(0xcac349a2)+struct.pack('<ddd',*p)
def fnv(s):
 h=2166136261
 for b in s.encode()+b'\0':h=((h^b)*16777619)&0xffffffff
 return h
z=zipfile.ZipFile(sys.argv[1])
yardpath='content/mesh/default/h0799_frw5_hof.mesh';regpath='content/asset_package.bin';mappath='content/map/default/hannover.bin'
old=z.read('payload/'+yardpath);reg=z.read('payload/'+regpath);b=z.read('payload/'+mappath)
n=struct.unpack_from('<I',old,49)[0];g=np.frombuffer(old,dtype='<f4',count=n*8,offset=123).reshape(-1,8)
assert n==162;floor=g[:24].copy();marks=g[24:].copy()
assert np.allclose(floor[:,1],.257) and np.allclose(marks[:,1],.262)
# Previous known-visible paint height (original .239 + .09 building placement).
marks[:,1]=.329
assert np.array_equal(g[:24],floor);assert np.array_equal(g[24:,[0,2,3,4,5,6,7]],marks[:,[0,2,3,4,5,6,7]])
def mesh(v):
 gn=len(v);decl=old[53:107]
 geom=CH(0x5000,struct.pack('<I',gn)+decl+CH(0x5200,struct.pack('<HH',0,32)+CH(0x5210,v.tobytes())))
 sub=CH(0x4000,b'2138711202\n'+struct.pack('<?I?',True,gn,True)+np.arange(gn,dtype='<u4').tobytes()+CH(0x4010,struct.pack('<H',4)))
 pmin=v[:,:3].min(0);pmax=v[:,:3].max(0);radius=np.linalg.norm(v[:,:3],axis=1).max()
 return old[:36]+CH(0x3000,b'\x01'+geom+sub+CH(0x9000,struct.pack('<7f',*pmin,*pmax,radius))+CH(0xa000,b''))
newyard=mesh(floor);markmesh=mesh(marks)
gid=2138711208;pgid=2138711209;pid=3500799010
markpath='content/mesh/default/h07910_frw5_markierungen.mesh';prefabpath='content/prefab/default/h07910_frw5_markierungen.json'
# Visual-only entity, no WalkableComponent, no shadow or vertical edge.
prefab=(json.dumps({'Format':{'Type':'prefab','Version':'2','DifferenceToDefault':'true'},'Prototypes':{str(pid):{'qsf::MetadataComponent':'','qsf::MeshComponent':{'Mesh':str(gid),'CastShadows':'false'},'qsf::TransformComponent':''}}},indent=4)+'\n').encode()
_,_,_,_,sources,cache=parse(reg)
def asset(newid,template,name,data,deps):
 t,rev,fs,ds,extra,last=copy.deepcopy(sources[template]);fs[2]=name.encode();fs[3]=b'Hannover FRW5 pavement markings';fs[5]=b'0nlyMo';fs[8]=sha(data).encode();ds=[deps,[]];sources[newid]=(t,rev,fs,ds,extra,last)
 rev,ext,digest,dep,meta=cache[template];cache[newid]=(rev,ext,sha(data).encode(),b'',[])
assert gid not in sources and pgid not in sources
asset(gid,2138711206,'h07910_frw5_markierungen',markmesh,[2138711202]);asset(pgid,2138711207,'h07910_frw5_markierungen',prefab,[gid])
t,rev,fs,ds,extra,last=sources[2138711206];assert fs[8].decode()==sha(old);fs[8]=sha(newyard).encode();sources[2138711206]=(t,rev,fs,ds,extra,last)
rev,ext,digest,dep,meta=cache[2138711206];assert digest.decode()==sha(old);cache[2138711206]=(rev,ext,sha(newyard).encode(),dep,meta)
r=Reader(reg);r.take(18);r.s();r.s();r.s();r.take(1);head=reg[:r.p]
def sr(g,x):
 t,rev,fs,deps,extra,last=x;return Q(g)+U(t)+Q(g)+U(rev)+b''.join(S(f) for f in fs)+b''.join(U(len(d))+b''.join(Q(i) for i in d) for d in deps)+extra+S(last)
def cr(g,x):
 rev,ext,digest,dep,meta=x;return Q(g)+Q(g)+U(rev)+S(ext)+S(digest)+U(len(dep)//12)+dep+U(len(meta))+b''.join(S(a)+S(b) for a,b in meta)
newreg=head+U(len(sources))+b''.join(sr(g,x) for g,x in sources.items())+U(len(cache))+b''.join(cr(g,x) for g,x in cache.items());assert parse(newreg)[4:]==(sources,cache)
num=struct.unpack_from('>I',b,38)[0];end=42+num*8;u=zlib.decompress(b[end+12:]);reserves=dict(struct.iter_unpack('>II',b[42:end]));p=0x36;count=struct.unpack_from('>I',u,0x32)[0];assert count==171
descs=[];recs=[];all_desc=[]
for _ in range(count):
 start=p;eid,q,cn=struct.unpack_from('>QBH',u,p);cs=struct.unpack_from('>'+cn*'I',u,p+11);p+=11+4*cn;assert u[p:p+4]==U(0);p+=4;all_desc.append((eid,cs,u[start:p]))
for eid,cs,d in all_desc:
 sz=struct.unpack_from('>I',u,p)[0];rec=u[p:p+4+sz];p+=4+sz;descs.append(d);recs.append(rec)
assert p==len(u)
eid=790901000000000001;assert all(i!=eid for i,_,_ in all_desc)
classes=[fnv('qsf::MetadataComponent'),fnv('qsf::MeshComponent'),fnv('qsf::TransformComponent')]
meta=comp(prop('Prefab',U(0xaa802c0b)+S(str(pgid).encode())),prop('Prototype',S(str(pid).encode())),prop('Name',S(b'Hannover_FRW5_Parkplatzmarkierungen')),prop('LayerId',U(0)))
tr=comp(prop('Position',vec((0.,0.,0.))))
desc=Q(eid)+b'\0'+struct.pack('>H',len(classes))+b''.join(U(c) for c in classes)+U(0)
rec=Q(pid)+Q(pgid)+meta+comp(prop('CastShadows',b'\0'))+tr
descs.append(desc);recs.append(U(len(rec))+rec)
for c in classes:reserves[c]=reserves.get(c,0)+1
newraw=u[:0x32]+U(len(descs))+b''.join(descs)+b''.join(recs)
packed=zlib.compress(newraw,9);newmap=b[:34]+U(struct.unpack_from('>I',b,34)[0]+1)+U(len(reserves))+b''.join(U(k)+U(v) for k,v in sorted(reserves.items()))+b[end:end+4]+U(len(newraw))+U(len(packed))+packed
assets=[(yardpath,old,newyard),(regpath,reg,newreg),(mappath,b,newmap),(markpath,None,markmesh),(prefabpath,None,prefab)]
guards=json.loads(z.read('guards.json'));guards.update({e['path']:e['new'] for e in json.loads(z.read('manifest.json'))});changed={a[0] for a in assets};guards={p:h for p,h in guards.items() if p not in changed}
out=R/'Hannover-0.79.10-Hofmarkierungen-Test.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as w:
 for f,a,c in assets:w.writestr('payload/'+f,c)
 w.writestr('manifest.json',json.dumps([{'path':f,'old':'absent' if a is None else sha(a),'new':sha(c)} for f,a,c in assets],indent=2));w.writestr('guards.json',json.dumps(guards,indent=2))
 w.writestr('Changelog.txt','0.79.10 Hofmarkierungen\n(/) Bestehende Parkplatzmarkierungen wieder auf vorheriger sichtbarer Hoehe.\n(+) Separates rein visuelles Markierungsmesh ohne Schatten.\nHofoberflaeche und Navigation unveraendert.\n')
print(out, out.stat().st_size, 'floor',len(floor)//3,'marks',len(marks)//3,'guards',len(guards))

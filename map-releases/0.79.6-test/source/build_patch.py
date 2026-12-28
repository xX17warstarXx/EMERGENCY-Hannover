"""Incremental 0.79.5 -> 0.79.6; preserve station assets and native spawn IDs."""
import pathlib,zipfile,struct,zlib,json,math,hashlib,sys
R=pathlib.Path(__file__).parent
sys.path.insert(0,str(R.parent/'traffic0794'))
from registry_codec import parse,Reader
U=lambda n:struct.pack('>I',n)
Q=lambda n:struct.pack('>Q',n)
S=lambda v:U(len(v))+v+b'\0'
sha=lambda b:hashlib.sha256(b).hexdigest()
def fnv(s):
 h=2166136261
 for b in s.encode()+b'\0':h=((h^b)*16777619)&0xffffffff
 return h
old=zipfile.ZipFile(sys.argv[1]);full=zipfile.ZipFile(sys.argv[2])
map_path='content/map/default/hannover.bin';prefab_path='content/prefab/default/h56_highway.json';mesh_path='content/mesh/default/h56_highway.mesh';reg_path='content/asset_package.bin';lane_path='content/ai_traffic_lane_world/hannover/hannover0.bin'
b=old.read('payload/'+map_path)
num=struct.unpack_from('>I',b,38)[0];end=42+num*8;off=end+12
reserves=dict(struct.iter_unpack('>II',b[42:end]));u=zlib.decompress(b[off:]);p=0x32;count=struct.unpack_from('>I',u,p)[0];assert count==25;p+=4
descriptors=[]
for _ in range(count):
 eid,q,cn=struct.unpack_from('>QBH',u,p);p+=11;cs=list(struct.unpack_from('>'+cn*'I',u,p));p+=cn*4;assert u[p:p+4]==U(0);p+=4
 descriptors.append((eid,q,cs))
records=[]
for eid,q,cs in descriptors:
 start=p;size=struct.unpack_from('>I',u,p)[0];ids=u[p+4:p+20];p+=20;parts=[]
 for c in cs:
  length=struct.unpack_from('>I',u,p)[0];parts.append(u[p:p+4+length]);p+=4+length
 assert p==start+4+size
 records.append((ids,parts))
assert p==len(u)
points={int(a['entity_id']):a for a in json.loads((R/'spawn-relocated.json').read_text())}
walk=fnv('qsf::WalkableComponent');road=0;changed=0
for (eid,q,cs),(ids,parts) in zip(descriptors,records):
 if ids==Q(1665417781)+Q(2109877570) or b'h56_highway\0' in parts[0]:
  assert walk not in cs
  cs.append(walk);parts.append(U(1)+b'\0');road+=1
 if eid in points:
  pt=points[eid];i=cs.index(fnv('qsf::TransformComponent'));v=bytearray(parts[i]);p=v.index(b'Position\0')+13;r=v.index(b'Rotation\0')+13
  assert math.dist(struct.unpack_from('<ddd',v,p),pt['old_position'])<1e-6
  struct.pack_into('<ddd',v,p,*pt['position']);yaw=pt['yaw'];struct.pack_into('<dddd',v,r,math.cos(yaw/2),0,math.sin(yaw/2),0);parts[i]=bytes(v);changed+=1
assert road==1 and changed==18,(road,changed)
reserves[walk]=reserves.get(walk,0)+1
def rec(ids,parts):
 v=ids+b''.join(parts);return U(len(v))+v
newraw=u[:0x36]+b''.join(Q(eid)+bytes([q])+struct.pack('>H',len(cs))+b''.join(U(c) for c in cs)+U(0) for eid,q,cs in descriptors)+b''.join(rec(*r) for r in records)
packed=zlib.compress(newraw,9);newmap=b[:38]+U(len(reserves))+b''.join(U(g)+U(n) for g,n in sorted(reserves.items()))+b[end:end+4]+U(len(newraw))+U(len(packed))+packed
assert zlib.decompress(newmap[42+len(reserves)*8+12:])==newraw
# Native walking marker additionally persisted in prefab.
oldpref=full.read('emergency_hannover/'+prefab_path);pref=json.loads(oldpref)
pref['Prototypes']['1665417781']['qsf::WalkableComponent']=''
newpref=(json.dumps(pref,indent=4)+'\n').encode()
reg=old.read('payload/'+reg_path);_,_,_,_,src,cache=parse(reg)
mesh=full.read('emergency_hannover/'+mesh_path);newmesh=(R/'road.mesh').read_bytes()
assert cache[2109877569][2].decode()==sha(mesh)
src[2109877570][2][8]=sha(newpref).encode()
for g,v in [(2109877569,newmesh),(2109877570,newpref)]:
 rev,ext,digest,dep,meta=cache[g];cache[g]=(rev,ext,sha(v).encode(),dep,meta)
r=Reader(reg);r.take(18);r.s();r.s();r.s();r.take(1);head=reg[:r.p]
def sr(g,x):
 t,rev,fs,deps,extra,last=x;return Q(g)+U(t)+Q(g)+U(rev)+b''.join(S(f) for f in fs)+b''.join(U(len(d))+b''.join(Q(i) for i in d) for d in deps)+extra+S(last)
def cr(g,x):
 rev,ext,digest,dep,meta=x;return Q(g)+Q(g)+U(rev)+S(ext)+S(digest)+U(len(dep)//12)+dep+U(len(meta))+b''.join(S(a)+S(b) for a,b in meta)
newreg=head+U(len(src))+b''.join(sr(g,x) for g,x in src.items())+U(len(cache))+b''.join(cr(g,x) for g,x in cache.items())
assert parse(newreg)[4:]==(src,cache)
oldlane=old.read('payload/'+lane_path);newlane=(R/'lanes.bin').read_bytes()
guard=json.loads(old.read('guards.json'));assert guard.pop(mesh_path)==sha(mesh)
guard.update({x['path']:x['new'] for x in json.loads(old.read('manifest.json')) if x['path'] not in (map_path,reg_path,lane_path)})
assets=[(mesh_path,mesh,newmesh,(R/'road.delta').read_bytes()),(prefab_path,oldpref,newpref,None),(map_path,b,newmap,None),(reg_path,reg,newreg,None),(lane_path,oldlane,newlane,None)]
items=[{'path':p,'old':sha(a),'new':sha(c),**({'delta':True} if d is not None else {})} for p,a,c,d in assets]
out=R/'Hannover-0.79.6-Spurfuehrung-Test.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=8) as w:
 for f,a,c,d in assets:w.writestr('payload/'+f,c if d is None else d)
 w.writestr('manifest.json',json.dumps(items,indent=2));w.writestr('guards.json',json.dumps(guard,indent=2))
 for f in ['lane-report.json','geometry-report.json','spawn-relocated.json']:w.write(R/f,f)
 w.writestr('Changelog.txt','0.79.6 – Spurführungstest\n(/) Durchgehende Fahrkorridore statt Zentrierung an jedem Zwischenknoten.\n(/) 200 Straßenabschnitte im Umfeld FRW5/Weidetorkreisel mit OSM-Spurbreiten neu modelliert.\n(+) Parallele Fahrspuren und native Spurwechselzuordnungen.\n(+) Straßenmesh als begehbare Oberfläche markiert (Klickziel-Test).\n(/) Direkte Kurvenverbindungen für Tore 4/6 und vorhandene Spawnpunkte an neue Spuren angepasst.\nIngame-Abnahme ausstehend.\n')
print(out, out.stat().st_size,sha(out.read_bytes()),'road marker',road,'spawn points',changed,'guards',len(guard))

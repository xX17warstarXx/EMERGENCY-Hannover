"""Generate Hannover map spawn entities referencing installed native EM20 prefab IDs.
Reference files are used to validate registry and serializer layout; not redistributed."""
import collections, hashlib, io, json, math, pathlib, re, struct, sys, zipfile, zlib
R=pathlib.Path(__file__).parent
sys.path.insert(0,str(R.parent/'traffic0794'))
from registry_codec import parse
P=pathlib.Path(sys.argv[1]); REF=pathlib.Path(sys.argv[2])
sha=lambda b:hashlib.sha256(b).hexdigest()
U=lambda x:struct.pack('>I',x)
Q=lambda x:struct.pack('>Q',x)
S=lambda v:U(len(v))+v+b'\0'
def fnv(s):
 h=2166136261
 for b in s.encode()+b'\0':h=((h^b)*16777619)&0xffffffff
 return h
def require(v,msg):
 if not v:raise ValueError(msg)
def prop(n,v):
 b=S(n.encode())+v;return U(len(b))+b
def comp(*p):
 b=bytes([len(p)])+b''.join(p);return U(len(b))+b
def vec(values):return U(0xcac349a2)+struct.pack('<ddd',*values)
def quat(yaw):return U(0x7c80a2f6)+struct.pack('<dddd',math.cos(yaw/2),0,math.sin(yaw/2),0)
def textprop(s):return S(s.encode())
def as_json(p):
 return json.loads(re.sub(r'/\*.*?\*/|//[^\n]*','',p.read_text(encoding='utf-8-sig'),flags=re.S))
registry=parse((REF/'asset_package.bin').read_bytes())[4]
prefabs={}
civil=['qsf::MetadataComponent','qsf::TransformComponent','qsf::DebugBoxComponent','em5::VehicleSpawnPointComponent']
unit=['qsf::MetadataComponent','qsf::TransformComponent','em5::UnitSpawnPointComponent','qsf::DebugTextComponent','qsf::DebugBoxComponent']
expected={'civil_in':('spawn_civil_car_entry',civil),'civil_out':('spawn_civil_car_exit',civil),'unit_in':('spawn_entry_ground_firefighters',unit),'unit_out':('spawn_exit_ground',unit)}
munich=(REF/'map01_munich.bin').read_bytes()
for o in range(20,30000):
 if munich[o:o+1]==b'\x78' and munich[o+1] in (1,94,156,218):
  try:
   refraw=zlib.decompress(munich[o:]);break
  except zlib.error:continue
else:raise ValueError('Reference map format')
for kind,(name,classes) in expected.items():
 data=as_json(REF/(name+'.json'));prototypes=data['Prototypes'];require(len(prototypes)==1,name)
 pid,components=next(iter(prototypes.items()))
 require(set(components)==set(classes),name+' component mismatch')
 ids=[g for g,v in registry.items() if v[2][:3]==[b'prefab',b'spawnpoint',name.encode()]]
 require(len(ids)==1,name+' registry id')
 gid=ids[0];require(str(gid).encode() in refraw,name+' original map instance missing')
 pattern=struct.pack('>H',len(classes))+b''.join(U(fnv(c)) for c in classes)+U(0)
 require(pattern in refraw,name+' original component order mismatch')
 if kind.startswith('civil'):
  c=components[civil[-1]];require(c['VehicleList']==['sample_vehicle_pool'],name+' pool mismatch')
  require(c['Type']=='VEHICLESPAWNPOINTTYPE_'+('ENTRY' if kind.endswith('in') else 'EXIT'),name+' type mismatch')
 else:
  c=components[unit[2]];require('TLF' in c['UnitList'],name+' TLF missing')
  if kind=='unit_out':require(c['Type']=='UNITSPAWNPOINTTYPE_EXIT',name+' not exit')
 prefabs[kind]=(gid,int(pid),classes)
require('sample_vehicle_pool' in as_json(REF/'vehicles.json')['SpawnPool'],'missing civil pool')
require('CivilVehiclesDefaultGroup' in as_json(REF/'spawngroups.json')['SpawnGroup'],'missing default civil group')
# Reference map uses the 32-bit VehicleSpawn property, confirmed with a nonzero value.
require(re.search(rb'\x00\x00\x00\x15\x00\x00\x00\x0cVehicleSpawn\x00.{4}',refraw,re.S) is not None,'missing vehicle spawn property format')
patch=zipfile.ZipFile(P);manifest=json.loads(patch.read('manifest.json'))
lane_path='content/ai_traffic_lane_world/hannover/hannover0.bin';map_path='content/map/default/hannover.bin'
b=patch.read('payload/'+lane_path);lu=zlib.decompress(b[44:]);p=22
n=struct.unpack_from('>I',lu,p)[0];p+=4
nodes=[struct.unpack_from('<3f',lu,p+i*12) for i in range(n)];p+=n*12
m=struct.unpack_from('>I',lu,p)[0];p+=4
lanes=[];adj=collections.defaultdict(list);rev=collections.defaultdict(list);alladj=collections.defaultdict(list);allrev=collections.defaultdict(list)
for i in range(m):
 a,b,k=struct.unpack_from('>III',lu,p);p+=12;pts=[struct.unpack_from('<4f',lu,p+j*16) for j in range(k)];p+=16*k
 length,t,ii=struct.unpack_from('<f',lu,p)[0],*struct.unpack_from('>II',lu,p+4);p+=12
 lanes.append({'lane':i,'a':a,'b':b,'pts':pts,'length':length,'type':t})
 if t==0:adj[a].append(b);rev[b].append(a)
 alladj[a].append(b);allrev[b].append(a)
def reach(graph,start):
 seen={start};todo=[start]
 while todo:
  for v in graph[todo.pop()]:
   if v not in seen:seen.add(v);todo.append(v)
 return seen
anchor=min(adj,key=lambda i:math.dist(nodes[i],(-1209,.26,-504)))
scc=reach(adj,anchor)&reach(rev,anchor)
require(len(scc)>5000,'No sizeable public network at FRW5')
# Pick points on actual lane segments, in traffic direction and with space from junctions.
def sample(lane,fraction=.5):
 pts=lane['pts'];segments=[(a,b,math.dist(a[:3],b[:3])) for a,b in zip(pts,pts[1:])];target=sum(x[2] for x in segments)*fraction
 for a,b,length in segments:
  if target<=length or (a,b,length)==segments[-1]:
   t=min(1.,target/length);pos=tuple(a[i]+t*(b[i]-a[i]) for i in range(3));dx,dz=b[0]-a[0],b[2]-a[2];yaw=math.atan2(-dx,-dz)
   return pos,yaw
  target-=length
 raise ValueError('Lane sample')
public=[x for x in lanes if x['type']==0 and x['a'] in scc and x['b'] in scc and x['length']>=16]
points=[]
def add(kind,region,lane,fraction=.5):
 pos,yaw=sample(lane,fraction);require(all(math.isfinite(x) for x in pos+(yaw,)),'nonfinite position')
 a,b=lane['a'],lane['b']
 points.append({'kind':kind,'region':region,'lane':lane['lane'],'a':a,'b':b,'position':pos,'yaw':yaw})
# Connected west and south boundaries. Current ground-only graph does not reach north/east from FRW5.
for side,axis,sign,want in [('West',0,-1,4),('Sued',2,1,2)]:
 for kind,di in [('civil_in',-1),('civil_out',1)]:
  candidates=[]
  for l in public:
   a,b=l['pts'][0],l['pts'][-1];pos,yaw=sample(l)
   if not 2350<sign*pos[axis]<2490:continue
   if di*sign*(b[axis]-a[axis])<.25*l['length']:continue
   candidates.append((abs(sign*pos[axis]-2470),-l['length'],l['lane'],l))
  cnt=0
  for _,__,___,l in sorted(candidates):
   pos,yaw=sample(l)
   # Separate spawn points in same direction and from opposite points to avoid blocking.
   if any(math.dist(pos,p['position'])<(180 if p['kind']==kind else 22) for p in points):continue
   add(kind,side,l);cnt+=1
   if cnt>=want:break
  require(cnt>=1,'No point '+side+kind)
# Local FRW5 test circulation: public road spots near (not on) station apron.
O=(-1209.,-504.);A=(.4149979275130758,.9098223563750518);B=(A[1],-A[0])
def local(pos):
 x,z=pos[0]-O[0],pos[2]-O[1];return (x*A[0]+z*A[1],x*B[0]+z*B[1])
for kind,targets in [('civil_in',[(-140,-28),(145,-32)]),('civil_out',[(-250,-28),(230,-32)])]:
 for target in targets:
  cand=[]
  for l in public:
   pos,yaw=sample(l);x,z=local(pos)
   if not 80<math.hypot(x,z)<350 or any(math.dist(pos,p['position'])<35 for p in points):continue
   cand.append((math.dist((x,z),target),-l['length'],l['lane'],l))
  require(cand,'Local candidate not found');add(kind,'FRW5-Umfeld',min(cand)[-1])
# Emergency entrance at front bay 4, facing away, and separate exit bay 6.
for kind,x,direction in [('unit_in',-2.525,-1),('unit_out',7.575,1)]:
 cand=[]
 for l in lanes:
  if l['type']!=1:continue
  a,b=local(l['pts'][0]),local(l['pts'][-1])
  if all(abs(t[0]-x)<.12 and -15.1<t[1]<-9.4 for t in (a,b)) and direction*(b[1]-a[1])>4:
   cand.append(l)
 require(len(cand)==1,kind+' gate lane')
 add(kind,'FRW5',cand[0],.25 if kind=='unit_in' else .75)
# Guarantee every civil entry can reach every civil exit without restricted lane type.
entries=[p for p in points if p['kind']=='civil_in'];exits=[p for p in points if p['kind']=='civil_out']
for a in entries:
 seen=reach(adj,a['b']);require(all(b['a'] in seen for b in exits),'civil route unreachable')
uentry=next(p for p in points if p['kind']=='unit_in');uexit=next(p for p in points if p['kind']=='unit_out')
require(anchor in reach(alladj,uentry['b']) and uexit['a'] in reach(alladj,anchor),'emergency route unreachable')
# Existing 0.79.4 map header, layers, entity descriptors, and entity records.
old=patch.read('payload/'+map_path);require(sha(old)==next(e['new'] for e in manifest if e['path']==map_path),'map input mismatch')
u=zlib.decompress(old[470:]);require(u[:8]==b'\xc0\x01\x00\x02\x00\x02Ma','map header')
count_off=0x32;count=struct.unpack_from('>I',u,count_off)[0];require(count==7,'unexpected base layer count')
p=count_off+4;descriptors=[];existing_ids=set()
for _ in range(count):
 start=p;eid,q,cn=struct.unpack_from('>QBH',u,p);p+=11;cs=struct.unpack_from('>'+cn*'I',u,p);p+=4*cn
 require(struct.unpack_from('>I',u,p)[0]==0,'unexpected child');p+=4
 descriptors.append((eid,cs));existing_ids.add(eid)
ds_end=p;records=[]
for eid,cs in descriptors:
 start=p;size=struct.unpack_from('>I',u,p)[0];p+=20;parts=[]
 for c in cs:
  length=struct.unpack_from('>I',u,p)[0];parts.append(u[p:p+4+length]);p+=4+length
 require(p==start+4+size,'entity record mismatch')
 records.append((u[start+4:start+20],parts))
require(p==len(u),'trailing map data')
# Set native population limit (same serialized property name as reference); no pedestrians yet.
root,parts=records[0];require(descriptors[0][1][0]==fnv('qsf::MapPropertiesComponent'),'wrong root')
a=parts[0];require(b'VehicleSpawn\0' not in a and b'PersonSpawn\0' not in a,'spawn counts already set')
newbody=bytes([a[4]+2])+a[5:]+prop('VehicleSpawn',U(48))+prop('PersonSpawn',U(0))
parts[0]=U(len(newbody))+newbody
def record(ids,chunks):
 b=ids+b''.join(chunks);return U(len(b))+b
newd=[];newr=[];added_counts=collections.Counter()
for i,pt in enumerate(points):
 kind=pt['kind'];gid,pid,classes=prefabs[kind];eid=int.from_bytes(hashlib.sha256(('Hannover0795:'+kind+':'+str(i)).encode()).digest()[:8],'big')
 require(eid not in existing_ids,'entity ID collision');existing_ids.add(eid)
 name=f'Hannover_{kind}_{pt["region"]}_{i+1:02d}'
 pt['entity_name']=name;pt['entity_id']=str(eid);pt['prefab_id']=gid
 cs=[fnv(c) for c in classes];added_counts.update(cs)
 newd.append(Q(eid)+b'\0'+struct.pack('>H',len(cs))+b''.join(U(c) for c in cs)+U(0))
 meta=comp(prop('Prefab',U(0xaa802c0b)+textprop(str(gid))),prop('Prototype',textprop(str(pid))),prop('Name',textprop(name)),prop('LayerId',U(0)))
 transform=comp(prop('Position',vec(pt['position'])),prop('Rotation',quat(pt['yaw'])))
 if kind.startswith('civil'):
  # Explicit Type and pool, as native Munich map does; default civil vehicle group.
  spawn=comp(prop('Type',U(0 if kind=='civil_in' else 1)),prop('VehicleList',U(1)+textprop('sample_vehicle_pool')))
  chunks=[meta,transform,comp(),spawn]
 else:
  # Unit prefab supplies original ground unit list and type; no modification to vanilla files.
  chunks=[meta,transform,comp(),comp(),comp()]
 newr.append(record(Q(pid)+Q(gid),chunks))
 require(len(chunks)==len(cs),'component count')
newraw=u[:count_off]+U(count+len(points))+u[count_off+4:ds_end]+b''.join(newd)+b''.join(record(a,b) for a,b in records)+b''.join(newr)
# Header is a preallocation table. Preserve all original reserved counts and increase new types.
total=struct.unpack_from('>I',old,34)[0];num=struct.unpack_from('>I',old,38)[0]
reserves=dict(struct.iter_unpack('>II',old[42:42+num*8]));require(42+num*8==458,'header shape')
for h,nc in added_counts.items():reserves[h]=reserves.get(h,0)+nc
packed=zlib.compress(newraw,9)
new=old[:34]+U(total+len(points))+U(len(reserves))+b''.join(U(h)+U(nc) for h,nc in sorted(reserves.items()))+old[458:462]+U(len(newraw))+U(len(packed))+packed
# Independently re-read descriptors and complete record structure, verifying exact originals.
off=42+len(reserves)*8+12;require(zlib.decompress(new[off:])==newraw,'zlib')
p=count_off+4;ds=[]
for _ in range(count+len(points)):
 eid,q,cn=struct.unpack_from('>QBH',newraw,p);p+=11
 cs=struct.unpack_from('>'+cn*'I',newraw,p);p+=cn*4;require(struct.unpack_from('>I',newraw,p)[0]==0,'child');p+=4;ds.append((eid,cs))
require(ds[:count]==descriptors,'existing descriptors changed')
for j,(eid,cs) in enumerate(ds):
 start=p;size=struct.unpack_from('>I',newraw,p)[0];ids=newraw[p+4:p+20];p+=20;parts=[]
 for c in cs:
  length=struct.unpack_from('>I',newraw,p)[0];parts.append(newraw[p:p+4+length]);p+=4+length
 require(p==start+4+size,'roundtrip record')
 if j<count:
  require((ids,parts)==records[j],'existing entity changed')
 else:
  pt=points[j-count];gid,pid,classes=prefabs[pt['kind']]
  require(ids==Q(pid)+Q(gid) and cs==tuple(fnv(c) for c in classes),'prefab mismatch')
  require(pt['entity_name'].encode() in parts[0],'name missing')
require(p==len(newraw),'roundtrip trailing bytes')
gu=json.loads(patch.read('guards.json'))
report={'version':'0.79.5','civil_entry_count':len(entries),'civil_exit_count':len(exits),'unit_entry_count':1,'unit_exit_count':1,'max_civil_vehicles':48,'max_persons':0,'public_scc_nodes':len(scc),'all_civil_entry_exit_routes_verified':len(entries)*len(exits),'points':points,'limits':'Offline only. Map-edge connections west/south and local test points; north/east not connected to FRW5 SCC. Native runtime, spawning, route selection and player alarm remain to be tested.'}
(R/'spawn-report.json').write_text(json.dumps(report,indent=2))
# Incremental 0.79.4 -> 0.79.5, and cumulative 0.79.3 -> 0.79.5.
mold=next(e for e in manifest if e['path']==map_path)
for cumulative in [True,False]:
 fn='Hannover-0.79.5-Verkehr-Test.zip' if cumulative else 'Hannover-0.79.5-Verkehr-ab-0.79.4-Test.zip'
 out=R/fn
 if cumulative:
  items=[dict(e) for e in manifest]
  next(e for e in items if e['path']==map_path)['new']=sha(new)
  guards=dict(gu)
 else:
  items=[{'path':map_path,'old':sha(old),'new':sha(new)}]
  guards=dict(gu);guards.update({e['path']:e['new'] for e in manifest if e['path']!=map_path})
 with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=8) as w:
  if cumulative:
   for e in manifest:
    if e['path']!=map_path:w.writestr('payload/'+e['path'],patch.read('payload/'+e['path']))
  w.writestr('payload/'+map_path,new);w.writestr('manifest.json',json.dumps(items,indent=2));w.writestr('guards.json',json.dumps(guards,indent=2));w.writestr('spawn-report.json',json.dumps(report,indent=2))
  w.writestr('Changelog.txt','0.79.5 – Verkehrstest\n(+) Native Zivilfahrzeug-Spawns und Despawns an verbundenen Straßenspuren, Pool aus vorhandener EM20-Installation.\n(+) Native Feuerwehr-Ein- und Ausfahrt FRW5.\n(/) Maximale Zivilfahrzeug-Anzahl 48; keine Fußgänger bis zur flächendeckenden Fußgängernavigation.\nIngame-Abnahme ausstehend.\n')
 print(fn,out.stat().st_size,sha(out.read_bytes()))
print('points',[(p['kind'],p['region'],tuple(round(x,1) for x in p['position'])) for p in points])
print('all pairs',report['all_civil_entry_exit_routes_verified'])

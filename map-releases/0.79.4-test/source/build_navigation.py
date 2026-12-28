"""Experimental native lane-world builder; input is the user's OSM development export."""
import csv,io,zipfile,struct,zlib,json,math,hashlib,sys,pathlib,collections,re
def box(x0,y0,x1,y1):return (x0-.5,y0-.5,x1+.5,y1+.5)
def intersects(p,q,o):
 lo,hi=0.,1.
 for a,b,n,m in zip(p,q,o[:2],o[2:]):
  d=b-a
  if abs(d)<1e-10:
   if not n<=a<=m:return False
  else:
   s,t=sorted(((n-a)/d,(m-a)/d));lo=max(lo,s);hi=min(hi,t)
   if lo>hi:return False
 return True
R=pathlib.Path(__file__).parent
full,roads,dev,geo,types=map(pathlib.Path,sys.argv[1:6])
sha=lambda b:hashlib.sha256(b).hexdigest()
U=lambda n:struct.pack('>I',n)
F=lambda *v:struct.pack('<'+'f'*len(v),*v)
config=json.loads(re.sub(r'//[^\n]*','',types.read_text(encoding='utf-8-sig')))
areas={x['Name']:x for x in config['Type']}
for name,want in [('STREET_ALL',0),('STREET_NO_CIVIL',1),('FREE_AREA',5)]:
 assert int(areas[name]['Id'])==want
 assert any(x['MoverType']=='0' and int(x['InDirection'])>0 for x in areas[name]['User'])
z=zipfile.ZipFile(dev)
def read(n):return list(csv.DictReader(io.TextIOWrapper(z.open(n),encoding='utf-8-sig'),delimiter=';'))
nodes={r['id']:(float(r['x']),float(r['z'])) for r in read('traffic_nodes.csv') if r['layer']=='0'}
ways={str(w['id']):w['tags'] for w in json.loads(geo.read_text())['ways']}
O=(-1209.,-504.); A=(.4149979275130758,.9098223563750518); B=(A[1],-A[0])
def loc(p):x,z=p[0]-O[0],p[1]-O[1];return (x*A[0]+z*A[1],x*B[0]+z*B[1])
def world(x,z):return (O[0]+x*A[0]+z*B[0],O[1]+x*A[1]+z*B[1])
def dist(a,b):return math.dist(nodes[a],nodes[b])
# Buffered footprint exclusion for the approved FRW5 geometry only.
obstacles=[box(-23.75,-7.6,23.75,7.6),box(-33.5,50.25,21.5,64.75),box(-40.25,35.4,-23.75,48.6),box(-38.7,20.45,-25.3,33.65),box(-43.65,-9.2,-23.75,5.8)]

def collides(a,b):
 p,q=loc(nodes[a]),loc(nodes[b])
 if min(p[0],q[0])>60 or max(p[0],q[0])<-65 or min(p[1],q[1])>85 or max(p[1],q[1])<-30:return False
 return any(intersects(p,q,o) for o in obstacles)
# Existing graph preserves directed OSM edges and map clip. No non-surface bridges, tunnels or prohibited roads.
edges={}; skipped=collections.Counter()
for r in read('traffic_edges.csv'):
 a,b=r['source'],r['target'];t=ways[r['way']];h=r['highway']
 if a not in nodes or b not in nodes or a==b:skipped['layer_or_degenerate']+=1;continue
 if t.get('bridge','no')!='no' or t.get('tunnel','no')!='no' or t.get('highway')=='construction':skipped['grade_separation']+=1;continue
 if any(t.get(k) in ('no','private') for k in ('motor_vehicle','motorcar','vehicle','access')) and t.get('emergency') not in ('yes','designated'):skipped['restricted']+=1;continue
 if t.get('emergency')=='no':skipped['emergency_prohibited']+=1;continue
 if dist(a,b)<.15 or collides(a,b):skipped['geometry']+=1;continue
 # Private driveways and parking aisles not for ambient civil traffic; route emergency units only.
 typ=1 if h=='service' and (t.get('service') in ('driveway','parking_aisle') or t.get('access') in ('destination','customers','delivery','private')) else 0
 edges[a,b]=(typ,h)
# Split the actual adjacent Karl-Wiechert-Allee segment at a frontage entry.
candidate=[]
for a,b in edges:
 p,q=loc(nodes[a]),loc(nodes[b])
 if p[0]*q[0]<0 and -29<p[1]<-20 and -29<q[1]<-20:
  v=(0-p[0])/(q[0]-p[0]);candidate.append((abs(p[1]+v*(q[1]-p[1])+24),a,b,v))
assert candidate,'No frontage segment'
_,a,b,v=min(candidate);entry='FRW5:street';nodes[entry]=tuple(nodes[a][i]+v*(nodes[b][i]-nodes[a][i]) for i in range(2))
for fr,to in [(a,b),(b,a)]:
 if (fr,to) in edges:
  val=edges.pop((fr,to));edges[fr,entry]=val;edges[entry,to]=val
local_edges={}
def new(name,x,z):
 k='FRW5:'+name;nodes[k]=world(x,z);return k
def link(a,b):
 assert not collides(a,b),(a,b,loc(nodes[a]),loc(nodes[b]))
 for x,y in [(a,b),(b,a)]:edges[x,y]=(1,'station');local_edges[x,y]=(5,'station')
staging=new('front_center',0,-15.);link(staging,entry)
front=[]
for i in range(8):
 x=(i-3.5)*5.05
 gate=new('front_gate_'+str(i+1),x,-9.5);pt=new('front_apron_'+str(i+1),x,-15.)
 link(gate,pt);front.append((x,pt,gate))
for (_,p,_),(_,q,_) in zip(front,front[1:]):link(p,q)
link(front[3][1],staging);link(staging,front[4][1])
# Remove duplicate direct center arc, so every path can use the staging junction.
for x,y in [(front[3][1],front[4][1]),(front[4][1],front[3][1])]:
 edges.pop((x,y));local_edges.pop((x,y))
# Courtyard via the existing west service drive, not through the building.
west=min((k for k in nodes if not k.startswith('FRW5:') and math.dist(loc(nodes[k]),(-55.23,16.84))<.7),key=lambda k:math.dist(loc(nodes[k]),(-55.23,16.84)),default=None)
# Verify a connected public road path before adding service courtyard.
if west and any(west in pair for pair in edges):
 p=new('court_entry',-14.4,16.5);via=new('court_west',-47.6,16.8);link(west,via);link(via,p)
 court=[]
 for i in range(8):
  x=(i-3.5)*5.05
  g=new('rear_gate_'+str(i+1),x,9.5);p2=new('rear_apron_'+str(i+1),x,14.);link(g,p2);court.append(p2)
 for p2,q2 in zip(court,court[1:]):link(p2,q2)
 link(p,court[1])
# Ensure all 8 front bays reach the public road in both directions and the main component.
adj=collections.defaultdict(list);rev=collections.defaultdict(list)
for a,b in edges:adj[a].append(b);rev[b].append(a)
def reachable(graph,start):
 seen={start};todo=[start]
 while todo:
  for v in graph[todo.pop()]:
   if v not in seen:seen.add(v);todo.append(v)
 return seen
fwd=reachable(adj,entry);back=reachable(rev,entry)
assert all(g in fwd and g in back for _,_,g in front)
assert all(g in fwd and g in back for g in nodes if g.startswith('FRW5:rear_gate_'));assert len(fwd)>1000 and len(back)>1000,(len(fwd),len(back))
# Keep only street network nodes actually used; lane IDs deterministic and sorted.
def build(old,graph,free=False):
 raw=zlib.decompress(old[44:]);prefix=raw[:31 if free else 22]
 names=sorted({n for e in graph for n in e});idx={n:i for i,n in enumerate(names)}
 def pos(n):x,z=nodes[n];return (x,.225 if n.startswith('FRW5:') and n!=entry else .26,z)
 out=bytearray(prefix+U(len(names)));out.extend(b''.join(F(*pos(n)) for n in names));out.extend(U(len(graph)))
 conn=[]
 for lane,((a,b),(typ,h)) in enumerate(sorted(graph.items())):
  pa,pb=pos(a),pos(b);dx,dz=pb[0]-pa[0],pb[2]-pa[2];l=math.hypot(dx,dz);assert l>.1
  radius=1.5 if h in ('service','station') else 1.65
  # Centerline junction endpoints; subtle right-side separation on two-way public segments.
  shift=min(1.05,l*.10) if not free and h not in ('service','station') and (b,a) in graph else 0.
  mid=((pa[0]+pb[0])/2-dz/l*shift,(pa[1]+pb[1])/2,(pa[2]+pb[2])/2+dx/l*shift)
  pts=[pa,mid,pb] if shift>.05 else [pa,pb];length=sum(math.dist(x,y) for x,y in zip(pts,pts[1:]))
  out.extend(U(idx[a])+U(idx[b])+U(len(pts))+b''.join(F(*p,radius if not free else 1.7) for p in pts)+F(length)+U(typ)+U(0))
  conn.extend([(idx[a],lane),(idx[b],lane)])
 out.extend(U(0)+U(0)+U(len(conn))+b''.join(U(a)+U(b) for a,b in sorted(conn)))
 # Explicit street graph: no Voronoi autogeneration, no funnel or dynamic data.
 out.extend(b'\0\0\0')
 comp=zlib.compress(out,9);result=old[:36]+U(len(out))+U(len(comp))+comp
 assert zlib.decompress(result[44:])==out
 # Full structural re-read (including index bounds, connection incidences and flags).
 o=len(prefix);n=struct.unpack_from('>I',out,o)[0];o+=4+12*n;m=struct.unpack_from('>I',out,o)[0];o+=4;ends=[]
 for _ in range(m):
  a,b,c=struct.unpack_from('>III',out,o);assert a<n and b<n and c>=2;o+=12+16*c
  length,t,ii=struct.unpack_from('<f',out,o)[0],*struct.unpack_from('>II',out,o+4);assert length>0 and t in ((5,) if free else (0,1)) and ii==0;o+=12;ends.append((a,b))
 assert struct.unpack_from('>III',out,o)==(0,0,2*m);o+=12
 for _ in range(2*m):
  a,b=struct.unpack_from('>II',out,o);assert a in ends[b];o+=8
 assert out[o:]==b'\0\0\0'
 return result,len(names),len(graph)
base=zipfile.ZipFile(full);patch=zipfile.ZipFile(roads);manifest=json.loads(patch.read('manifest.json'));guards=json.loads(patch.read('guards.json'))
newfiles={};stats={}
for i,graph in [(0,edges),(1,local_edges)]:
 path=f'content/ai_traffic_lane_world/hannover/hannover{i}.bin';old=base.read('emergency_hannover/'+path)
 assert guards.pop(path)==sha(old)
 new,n,m=build(old,graph,i==1);newfiles[path]=new
 manifest.append({'path':path,'old':sha(old),'new':sha(new)})
 stats[str(i)]={'nodes':n,'directed_lanes':m,'compressed_bytes':len(new)}
stats.update({'FRW5_front_gates_reachable_both_ways':8,'FRW5_rear_gates_reachable_both_ways':sum(k.startswith('FRW5:rear_gate_') for k in nodes),'reachable_from_FRW5':len(fwd),'can_reach_FRW5':len(back),'skipped_edges':dict(skipped),'note':'Offline format and graph tests only. Native EM20 navigation, collision/AI movement, performance and map1 transitions require ingame tests. Map1 is local FRW5 only, not a citywide free-area navmesh.'})
out=R/'Hannover-0.79.4-Strassen-Navigation-Test.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=8) as w:
 for f in patch.namelist():
  if f.startswith('payload/'):w.writestr(f,patch.read(f))
 for p,v in newfiles.items():w.writestr('payload/'+p,v)
 w.writestr('manifest.json',json.dumps(manifest,indent=2));w.writestr('guards.json',json.dumps(guards,indent=2));w.writestr('navigation-report.json',json.dumps(stats,indent=2))
 w.writestr('Changelog.txt','0.79.4 - Testpatch Straßen und Navigation\n(/) Straßenmaterial neutralisiert und Mesh ausgerichtet.\n(+) Experimentelles natives, gerichtetes Straßennetz mit FRW5-Zufahrten, basierend auf OSM.\n(/) Lokale Bewegungsflächen FRW5.\nOffline geprüft, Ingame-Abnahme ausstehend; keine flächendeckende Fußgängernavigation.\n')
(R/'navigation-report.json').write_text(json.dumps(stats,indent=2));print(json.dumps(stats,indent=2));print(out,out.stat().st_size,sha(out.read_bytes()))

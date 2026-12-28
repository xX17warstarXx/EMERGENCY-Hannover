"""Rebuild native traffic lanes as continuous offset corridors, not midpoint sawteeth."""
import pathlib,sys,struct,zlib,zipfile,json,csv,io,math,collections,hashlib
import numpy as np
R=pathlib.Path(__file__).parent
P=pathlib.Path(sys.argv[1]);DEV=pathlib.Path(sys.argv[2]);GEO=pathlib.Path(sys.argv[3])
old=zipfile.ZipFile(P);path='content/ai_traffic_lane_world/hannover/hannover0.bin';b=old.read('payload/'+path);raw=zlib.decompress(b[44:]);p=22
U=lambda n:struct.pack('>I',n)
F=lambda *v:struct.pack('<'+'f'*len(v),*v)
n=struct.unpack_from('>I',raw,p)[0];p+=4;nodes=np.array([struct.unpack_from('<3f',raw,p+i*12) for i in range(n)],float);p+=n*12
m=struct.unpack_from('>I',raw,p)[0];p+=4
edges={};oldlanes=[]
for i in range(m):
 a,c,k=struct.unpack_from('>III',raw,p);p+=12;pts=np.array([struct.unpack_from('<4f',raw,p+16*j) for j in range(k)]);p+=16*k
 length,t,ii=struct.unpack_from('<f',raw,p)[0],*struct.unpack_from('>II',raw,p+4);p+=12
 edges[a,c]={'type':t,'pts':pts,'old_lane':i};oldlanes.append((a,c))
z=zipfile.ZipFile(DEV)
def read(n):return list(csv.DictReader(io.TextIOWrapper(z.open(n),encoding='utf-8-sig'),delimiter=';'))
srcnodes={r['id']:(float(r['x']),float(r['z'])) for r in read('traffic_nodes.csv') if r['layer']=='0'}
# Map previous IDs back to source OSM edges by matching the original positional grid.
def key(x,z):return (round(x,2),round(z,2))
lookup=collections.defaultdict(list)
for i,(x,y,z0) in enumerate(nodes):lookup[key(x,z0)].append(i)
def find(x,z0):
 for dx in (0,-.01,.01):
  for dz in (0,-.01,.01):
   for j in lookup.get(key(x+dx,z0+dz),[]):
    if math.hypot(nodes[j,0]-x,nodes[j,2]-z0)<.015:return j
 return None
srcmap={a:find(*v) for a,v in srcnodes.items()}
tags={str(w['id']):w['tags'] for w in json.loads(GEO.read_text())['ways']}
widths=json.loads((R/'widths.json').read_text())
width_default={'motorway':8,'trunk':7,'primary':7,'secondary':6,'tertiary':6,'residential':5,'service':3,'footway':1.5,'path':1.2,'cycleway':2}
for e in read('traffic_edges.csv'):
 a,c=srcmap.get(e['source']),srcmap.get(e['target'])
 if (a,c) in edges:edges[a,c]['way']=e['way'];edges[a,c]['h']=e['highway']
# Old split at the main frontage: infer road way using other endpoint and local geometry.
O=np.array([-1209.,-504.]);A=np.array([.4149979275130758,.9098223563750518]);B=np.array([A[1],-A[0]])
def local(v):
 xz=v[[0,2]]-O;return np.array([xz@A,xz@B])
def world(x,z,y=.225):
 q=O+x*A+z*B;return np.array([q[0],y,q[1]])
loc=np.array([local(v) for v in nodes])
entry=min(range(n),key=lambda j:math.dist(loc[j],(0,-24.)))
assert abs(loc[entry,0])<.1 and -26<loc[entry,1]<-22
for (a,c),e in edges.items():
 if e['type']==0 and 'way' not in e and entry in (a,c):
  e['way']='1525675962';e['h']='residential'
 if e['type']==0 and 'way' not in e:
  e['h']='residential'
# Physical direction profiles. Lane counts on widened ways mirror the OSM
# total and directional fields; outside widened region preserve one lane per
# directed edge to avoid placing traffic outside the existing narrow mesh.
def getprofile(a,c,e):
 if e['type']==1:return (1,3.0,0.)
 wid=widths.get(e.get('way',''));h=e.get('h','residential');w=wid['width'] if wid else width_default.get(h,3.0)
 rev=(c,a) in edges and edges[c,a]['type']==0
 cnt=1;other=1 if rev else 0
 if wid:
  total=wid['lanes'];t=tags[e['way']]
  if not rev:cnt=total;other=0
  else:
   # Direction from original CSV is determined by the order of the OSM way.
   # Determine forward sign from neighboring OSM polyline points below.
   if total>=2:
    fw,bw=0,0
    try:fw=int(t.get('lanes:forward','0'));bw=int(t.get('lanes:backward','0'))
    except ValueError:pass
    if fw+bw!=total or not fw or not bw:fw=(total+1)//2;bw=total-fw
    if is_forward(a,c,e['way']):cnt,other=fw,bw
    else:cnt,other=bw,fw
 if rev and cnt+other<2:other=1
 return cnt,w,other
W={str(w['id']):np.asarray(w['points'],float)[:,[0,2]] for w in json.loads(GEO.read_text())['ways'] if str(w['id']) in widths}
def is_forward(a,c,way):
 line=W[way];v=nodes[c,[0,2]]-nodes[a,[0,2]];mid=(nodes[a,[0,2]]+nodes[c,[0,2]])/2;delta=np.diff(line,axis=0);lens=(delta**2).sum(1)
 d=mid-line[:-1];t=np.clip((d*delta).sum(1)/np.maximum(lens,1e-12),0,1);closest=line[:-1]+t[:,None]*delta
 k=np.argmin(((closest-mid)**2).sum(1));return float(v@delta[k])>=0
for (a,c),e in edges.items():e['profile']=getprofile(a,c,e)
neigh=collections.defaultdict(set)
for a,c in edges:neigh[a].add(c);neigh[c].add(a)
# Continuous chains through non-junction nodes, same physical profile and type.
def next_edge(a,c):
 if len(neigh[c])!=2:return None
 nxt=next(iter(neigh[c]-{a}),None)
 if nxt is None or (c,nxt) not in edges:return None
 ea,eb=edges[a,c],edges[c,nxt]
 if ea['type']!=eb['type'] or ea['profile']!=eb['profile']:return None
 return (c,nxt)
def prev_edge(a,c):
 if len(neigh[a])!=2:return None
 prev=next(iter(neigh[a]-{c}),None)
 if prev is None or (prev,a) not in edges:return None
 return (prev,a) if next_edge(prev,a)==(a,c) else None
visited=set();chains=[]
for ed in sorted(edges):
 if ed in visited or prev_edge(*ed) is not None:continue
 ch=[ed];visited.add(ed)
 while (nxt:=next_edge(*ch[-1])) is not None and nxt not in visited:
  ch.append(nxt);visited.add(nxt)
 chains.append(ch)
for ed in sorted(edges):
 if ed in visited:continue
 ch=[ed];visited.add(ed)
 while (nxt:=next_edge(*ch[-1])) is not None and nxt not in visited:
  ch.append(nxt);visited.add(nxt)
 chains.append(ch)
assert len(visited)==m
chains=[sub for ch in chains for sub in ([ch[:len(ch)//2],ch[len(ch)//2:]] if len(ch)>1 and ch[0][0]==ch[-1][1] else [ch])]
# For each chain use a continuous offset, except real junctions where merge
# smoothly in a short section. No recentering at intermediate OSM points.
def offset_polyline(poly,d,closed=False):
 if abs(d)<1e-9:return poly.copy()
 q=poly.copy();v=np.diff(poly[:,[0,2]],axis=0);lens=np.linalg.norm(v,axis=1);dirs=v/np.maximum(lens[:,None],1e-9);normal=np.stack((-dirs[:,1],dirs[:,0]),axis=1)
 for i in range(len(poly)):
  if i==0:vec=normal[0]
  elif i==len(poly)-1:vec=normal[-1]
  else:
   sm=normal[i-1]+normal[i];den=sm@normal[i]
   vec=normal[i] if den<.4 else sm/den
   if np.linalg.norm(vec)>1.65:vec*=1.65/np.linalg.norm(vec)
  q[i,[0,2]]+=d*vec
 return q
def sample_poly(poly,step=5.):
 # preserve all original vertices, plus samples for endpoint taper.
 lens=np.linalg.norm(np.diff(poly,axis=0),axis=1);cum=np.r_[0,np.cumsum(lens)];L=cum[-1];dist=np.unique(np.r_[cum,np.arange(step,L,step)])
 ans=[]
 for s in dist:
  j=max(0,min(len(lens)-1,int(np.searchsorted(cum,s,side='right')-1)));ans.append(poly[j]+(poly[j+1]-poly[j])*((s-cum[j])/max(lens[j],1e-9)))
 return np.asarray(ans),dist
def clean(poly):
 keep=[0]
 for i in range(1,len(poly)):
  if np.linalg.norm(poly[i]-poly[keep[-1]])>.06:keep.append(i)
 return poly[keep]
alllanes=[];changes=[];multi=collections.Counter();local_lane_ids=[];corridors=[]
for ch in chains:
 a,c=ch[0];end=ch[-1][1];e=edges[a,c];cnt,width,other=e['profile'];typ=e['type'];seq=[a]+[q[1] for q in ch]
 poly=nodes[seq];poly=clean(poly)
 if len(poly)<2:continue
 # Road widths remain 3.1m/lane where rebuilt. On single-lane, two-way old
 # segments retain a realistic right-of-center orientation and generous radius.
 total=cnt+other;spacing=width/max(1,total)
 # Right-hand traffic: near curb outward. For one-way roads positions symmetric.
 distances=[(j+.5)*spacing + (other-total/2)*spacing for j in range(cnt)]
 # Above when symmetric cnt=1 other=1 yields positive half lane; one-way
 # 3 lanes are -spacing,0,+spacing. All geometry width-bound.
 if typ==1:distances=[0.]
 inds=[]
 for d in distances:
  if abs(d)<1e-8:pts=poly.copy()
  else:
   # Densify only near junctions/vertices, offset with bounded miters.
   sampled,arclen=sample_poly(poly);pts=offset_polyline(sampled,d)
   L=arclen[-1];taper=min(max(5.,abs(d)*2.5),L*.42)
   alpha=np.minimum(1.,np.minimum(arclen,L-arclen)/max(taper,.1));alpha=alpha*alpha*(3-2*alpha)
   pts=sampled+(pts-sampled)*alpha[:,None];pts[0]=nodes[a];pts[-1]=nodes[end]
  pts=clean(pts)
  if len(pts)<2:continue
  pts[0]=nodes[a];pts[-1]=nodes[end]
  radius=max(1.35,min(1.65,spacing*.5)) if typ==0 else 1.5
  idx=len(alllanes);inds.append(idx);alllanes.append({'a':a,'b':end,'type':typ,'pts':pts,'rad':radius,'offset':d,'chain':ch})
 if cnt>1:
  multi[cnt]+=1
  for i,j in zip(inds,inds[1:]):
   if sum(np.linalg.norm(np.diff(poly,axis=0),axis=1))>=12:changes.extend([(i,j),(j,i)])
  corridors.append({'ways':sorted(set(edges[q].get('way','') for q in ch)),'lanes':len(inds),'length':round(float(sum(np.linalg.norm(np.diff(poly,axis=0),axis=1))),2),'lane_ids':inds})
# Add direct, gently curved front-apron links from gate 4 and 6. Preserve
# original grid and all original station paths to keep other bays reachable.
for x in [-2.525,7.575]:
 gate=min(range(n),key=lambda j:math.dist(loc[j],(x,-9.5)));assert math.dist(loc[gate],(x,-9.5))<.1
 # Use a cubic Bezier path that begins aligned with the door and ends at the
 # station access node; no 90-degree turn across the apron.
 P0=nodes[gate];P1=world(x,-15);P2=world(0,-19.5);P3=nodes[entry]
 pts=np.array([(1-t)**3*P0+3*(1-t)**2*t*P1+3*(1-t)*t*t*P2+t**3*P3 for t in np.linspace(0,1,13)])
 for a,c,pp in [(gate,entry,pts),(entry,gate,pts[::-1])]:
  alllanes.append({'a':a,'b':c,'type':1,'pts':pp,'rad':1.5,'offset':0.,'chain':[]})
# Remove unused original intermediate nodes from the native end-node array.
used=sorted({l[k] for l in alllanes for k in ('a','b')});idx={j:i for i,j in enumerate(used)}
out=bytearray(raw[:22]+U(len(used)));out.extend(b''.join(F(*nodes[j]) for j in used));out.extend(U(len(alllanes)))
conn=[];adj=collections.defaultdict(list);rev=collections.defaultdict(list);pub=collections.defaultdict(list);pubrev=collections.defaultdict(list)
for i,l in enumerate(alllanes):
 a,c=l['a'],l['b'];pts=l['pts'];rad=l['rad']
 length=float(np.linalg.norm(np.diff(pts,axis=0),axis=1).sum());assert length>.1 and np.isfinite(pts).all()
 out.extend(U(idx[a])+U(idx[c])+U(len(pts))+b''.join(F(*q,rad) for q in pts)+F(length)+U(l['type'])+U(0))
 conn.extend([(idx[a],i),(idx[c],i)]);adj[a].append(c);rev[c].append(a)
 if l['type']==0:pub[a].append(c);pubrev[c].append(a)
out.extend(U(0)+U(len(changes))+b''.join(U(a)+U(b) for a,b in sorted(changes))+U(len(conn))+b''.join(U(a)+U(b) for a,b in sorted(conn))+b'\0\0\0')
packed=zlib.compress(out,9);result=b[:36]+U(len(out))+U(len(packed))+packed
assert zlib.decompress(result[44:])==out
# Re-read and validate end positions and all native lane, connection and lane-change indexes.
p=22;nn=struct.unpack_from('>I',out,p)[0];p+=4;nodecoords=[struct.unpack_from('<3f',out,p+12*j) for j in range(nn)];p+=12*nn;ll=struct.unpack_from('>I',out,p)[0];p+=4;ends=[]
for i in range(ll):
 a,c,k=struct.unpack_from('>III',out,p);p+=12;pts=[struct.unpack_from('<4f',out,p+j*16) for j in range(k)];p+=16*k
 length,t,ii=struct.unpack_from('<f',out,p)[0],*struct.unpack_from('>II',out,p+4);p+=12
 assert a<nn and c<nn and k>=2 and pts[0][:3]==nodecoords[a] and pts[-1][:3]==nodecoords[c] and length>0 and t in (0,1) and ii==0;ends.append((a,c))
nc=struct.unpack_from('>I',out,p)[0];p+=4;assert nc==0
nc=struct.unpack_from('>I',out,p)[0];p+=4;assert nc==len(changes)
for i in range(nc):
 a,c=struct.unpack_from('>II',out,p);p+=8;assert a<ll and c<ll and ends[a]==ends[c]
nc=struct.unpack_from('>I',out,p)[0];p+=4;assert nc==2*ll
for i in range(nc):
 a,c=struct.unpack_from('>II',out,p);p+=8;assert a in ends[c]
assert out[p:]==b'\0\0\0'
# Move existing 18 spawn points onto exact new lanes in the old travel direction.
report=json.loads(old.read('spawn-report.json'));relocated=[]
def near(pt,dir0,l):
 v=l['pts'];seg=np.diff(v,axis=0);length=np.linalg.norm(seg,axis=1);rat=np.clip(((pt-v[:-1])*seg).sum(1)/np.maximum(length**2,1e-9),.03,.97)
 q=v[:-1]+rat[:,None]*seg;dist=np.linalg.norm(q-pt,axis=1)
 dot=(seg[:,[0,2]]@dir0)/np.maximum(length,1e-9)
 ok=np.where(dot>.6)[0]
 if len(ok)==0:return None
 j=ok[np.argmin(dist[ok])];d=seg[j];yaw=math.atan2(-d[0],-d[2]);return float(dist[j]),q[j],yaw
for pt in report['points']:
 oldpos=np.asarray(pt['position'],float);dir0=np.array([-math.sin(pt['yaw']),-math.cos(pt['yaw'])]);typ=0 if pt['kind'].startswith('civil') else 1
 best=[]
 for i,l in enumerate(alllanes):
  if l['type']!=typ:continue
  if np.any(oldpos<l['pts'].min(0)-15) or np.any(oldpos>l['pts'].max(0)+15):continue
  r=near(oldpos,dir0,l)
  if r is not None:best.append((r[0],i,r[1],r[2]))
 assert best,pt['entity_name']
 d,i,q,yaw=min(best,key=lambda r:(r[0],r[1]))
 # Preserve every existing spawn/exit unless movement to new lane is required.
 assert d<7,(pt['entity_name'],d)
 relocated.append({**pt,'old_position':pt['position'],'position':q.tolist(),'yaw':yaw,'lane':i,'a':alllanes[i]['a'],'b':alllanes[i]['b'],'shift_m':round(d,3)})
def reach(g,a):
 s={a};todo=[a]
 while todo:
  for c in g[todo.pop()]:
   if c not in s:s.add(c);todo.append(c)
 return s
entries=[x for x in relocated if x['kind']=='civil_in'];exits=[x for x in relocated if x['kind']=='civil_out']
for a in entries:
 seen=reach(pub,a['b']);assert all(x['a'] in seen for x in exits),(a['entity_name'],'lost route')
for a in [x for x in relocated if x['kind']=='unit_in']:
 seen=reach(adj,a['b']);assert all(x['a'] in seen for x in relocated if x['kind']=='unit_out')
(R/'lanes.bin').write_bytes(result);(R/'spawn-relocated.json').write_text(json.dumps(relocated,indent=2))
# Data-driven geometry preview in the test area, not game runtime.
preview=[]
for i,l in enumerate(alllanes):
 if np.linalg.norm(l['pts'][:,[0,2]]-O,axis=1).min()<850:
  preview.append({'id':i,'type':l['type'],'offset':l['offset'],'points':l['pts'][:,[0,2]].tolist()})
(R/'lanes-preview.json').write_text(json.dumps(preview))
(R/'lane-report.json').write_text(json.dumps({'old_lanes':m,'new_lanes':len(alllanes),'continuous_corridors':len(chains),'native_parallel_corridors':dict(multi),'lane_change_directions':len(changes),'spawn_exit_pairs_verified':len(entries)*len(exits),'max_spawn_relocation_m':max(p['shift_m'] for p in relocated),'multi_lane_corridors':corridors,'note':'No native simulation run; multi-lane availability verified, actual lane choice is controlled by EM20.'},indent=2))
print('nodes',nn,'lanes',ll,'corridors',len(chains),'parallel',multi,'lane changes',len(changes),'spawn pairs',len(entries)*len(exits),'max shift',max(p['shift_m'] for p in relocated),flush=True)

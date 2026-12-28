"""Increment on 0.79.7: four upright outward-folding leaves per gate; retain hall and lights."""
from pathlib import Path
import zipfile, struct, hashlib, json, zlib, math, sys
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
def quat(p):return U(0x7c80a2f6)+struct.pack('<dddd',*p)
z=zipfile.ZipFile(sys.argv[1])
meshpath='content/mesh/default/h0797_frw5_gate.mesh';regpath='content/asset_package.bin';mappath='content/map/default/hannover.bin'
old=z.read('payload/'+meshpath);reg=z.read('payload/'+regpath);b=z.read('payload/'+mappath)
# Build a single 0.955m panel with dark blue profiles and three large glazed sections, matching the reference.
names=['brick','cream','yellow','roof','glass','frame','door','red','floor','asphalt','dark','grass','metal','sign','white','concrete']
a=np.array([1.,0.,0.]);c=np.array([0.,0.,1.]);V=[];groups={};group='FoldingPanel'
src=Path(sys.argv[2]).read_text()
exec(src[src.index('def uv('):src.index('def lettering(')])
L=.955
box(-L/2+.011,-3.76,-.038,L/2-.011,0.,.038,'door')
for side in (-1,1):
 for lo,hi in [(-2.95,-2.16),(-2.07,-1.28),(-1.19,-.28)]:
  front(-L/2+.082,L/2-.082,lo,hi,side*.039,'glass',.009,side)
 for yy in (-3.03,-2.16,-1.28,-.28):
  front(-L/2+.026,L/2-.026,yy,yy+.063,side*.048,'door',.009,side)
 # Narrow vertical seam/profile leaves the panel visibly segmented.
 for xx in (-L/2+.018,L/2-.056):
  front(xx,xx+.038,-3.72,-.025,side*.048,'door',.009,side)
g=np.asarray(V,dtype='<f4');np.save(R/'folding-panel.npy',g)
gn=len(g);decl=old[53:107]
geom=CH(0x5000,struct.pack('<I',gn)+decl+CH(0x5200,struct.pack('<HH',0,32)+CH(0x5210,g.tobytes())))
sub=CH(0x4000,b'2138711202\n'+struct.pack('<?I?',True,gn,True)+np.arange(gn,dtype='<u4').tobytes()+CH(0x4010,struct.pack('<H',4)))
pmin=g[:,:3].min(0);pmax=g[:,:3].max(0);radius=np.linalg.norm(g[:,:3],axis=1).max()
mesh=old[:36]+CH(0x3000,b'\x01'+geom+sub+CH(0x9000,struct.pack('<7f',*pmin,*pmax,radius))+CH(0xa000,b''))
assert struct.unpack_from('<I',mesh,49)[0]==gn and struct.unpack_from('<I',mesh,38)[0]==len(mesh)-36
# Update both registry checksums for the existing gate asset (same prefab/material).
_,_,_,_,sources,cache=parse(reg);gid=2138711204
t,rev,fs,ds,extra,last=sources[gid];assert fs[8].decode()==sha(old)
fs[8]=sha(mesh).encode();sources[gid]=(t,rev,fs,ds,extra,last)
rev,ext,digest,dep,meta=cache[gid];assert digest.decode()==sha(old)
cache[gid]=(rev,ext,sha(mesh).encode(),dep,meta)
r=Reader(reg);r.take(18);r.s();r.s();r.s();r.take(1);head=reg[:r.p]
def sr(g,x):
 t,rev,fs,deps,extra,last=x;return Q(g)+U(t)+Q(g)+U(rev)+b''.join(S(f) for f in fs)+b''.join(U(len(d))+b''.join(Q(i) for i in d) for d in deps)+extra+S(last)
def cr(g,x):
 rev,ext,digest,dep,meta=x;return Q(g)+Q(g)+U(rev)+S(ext)+S(digest)+U(len(dep)//12)+dep+U(len(meta))+b''.join(S(a)+S(b) for a,b in meta)
newreg=head+U(len(sources))+b''.join(sr(g,x) for g,x in sources.items())+U(len(cache))+b''.join(cr(g,x) for g,x in cache.items());assert parse(newreg)[4:]==(sources,cache)
# Preserve all 54 other records byte-for-byte; remove old overhead gate entities.
num=struct.unpack_from('>I',b,38)[0];end=42+num*8;u=zlib.decompress(b[end+12:]);reserves=dict(struct.iter_unpack('>II',b[42:end]));p=0x36;count=struct.unpack_from('>I',u,0x32)[0];assert count==83
gates=json.loads(z.read('gate-entities.json'));oldids={int(gm['entity_id']) for gm in gates};assert len(oldids)==29
descs=[];recs=[];all_desc=[]
for _ in range(count):
 start=p;eid,q,cn=struct.unpack_from('>QBH',u,p);p+=11+4*cn;assert u[p:p+4]==U(0);p+=4;all_desc.append((eid,u[start:p]))
for eid,d in all_desc:
 sz=struct.unpack_from('>I',u,p)[0];r=u[p:p+4+sz];p+=4+sz
 if eid not in oldids:descs.append(d);recs.append(r)
assert p==len(u) and len(descs)==54
classes=[483975945,3034164869,4118548358];pid=3500797001;pgid=2138711205
def panel_pose(g,panel,progress):
 side=1 if panel<2 else -1
 inner=panel%2
 theta=math.radians(81)*progress*progress*(3-2*progress)
 lx=side*(-2*L+(1.5 if inner else .5)*L*math.cos(theta))
 lz=-.5*L*math.sin(theta)
 x,y,z=g['pivot'];yaw=g['yaw'];cy,sy=math.cos(yaw),math.sin(yaw)
 a=yaw+side*(1 if inner==0 else -1)*theta
 return (x+cy*lx+sy*lz,y,z-sy*lx+cy*lz),(math.cos(a/2),0,math.sin(a/2),0)
panels=[];cpp=[]
for i,gm in enumerate(gates,1):
 ids=[]
 for j in range(4):
  eid=790800000000000000+(i-1)*4+j+1;ids.append(eid)
  pos,rot=panel_pose(gm,j,float(gm['open']))
  name=f'Hannover_FRW5_Falttor_{i:02d}_Fluegel_{j+1}'
  meta=comp(prop('Prefab',U(0xaa802c0b)+S(str(pgid).encode())),prop('Prototype',S(str(pid).encode())),prop('Name',S(name.encode())),prop('LayerId',U(0)))
  tr=comp(prop('Position',vec(pos)),prop('Rotation',quat(rot)))
  descs.append(Q(eid)+b'\0'+struct.pack('>H',3)+b''.join(U(c) for c in classes)+U(0))
  rec=Q(pid)+Q(pgid)+meta+comp()+tr;recs.append(U(len(rec))+rec)
  panels.append({'id':str(eid),'gate':i,'panel':j,'position':pos,'rotation':rot})
 gm['panels']=list(map(str,ids))
 cpp.append(' {{'+', '.join(str(id)+'ULL' for id in ids)+'}, '+', '.join(f'{v:.12f}' for v in [*gm['pivot'],gm['yaw']])+', '+str(gm['open']).lower()+'},')
for c in classes:reserves[c]+=87
newraw=u[:0x32]+U(len(descs))+b''.join(descs)+b''.join(recs)
packed=zlib.compress(newraw,9);newmap=b[:34]+U(struct.unpack_from('>I',b,34)[0]+87)+U(len(reserves))+b''.join(U(k)+U(v) for k,v in sorted(reserves.items()))+b[end:end+4]+U(len(newraw))+U(len(packed))+packed
assert len(descs)==170 and len(panels)==116
(R/'controller/GateData.h').write_text('#pragma once\n#include "GateLogic.h"\nstatic const gate_logic::Gate GATES[]={\n'+'\n'.join(cpp)+'\n};\n')
(R/'folding-panels.json').write_text(json.dumps(panels,indent=2))
(R/'folding-gates.json').write_text(json.dumps(gates,indent=2))
assets=[(meshpath,old,mesh),(regpath,reg,newreg),(mappath,b,newmap)]
guards=json.loads(z.read('guards.json'));guards.update({e['path']:e['new'] for e in json.loads(z.read('manifest.json')) if e['path'] not in {a[0] for a in assets}})
out=R/'Hannover-0.79.8-Falttore-Test.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as w:
 for f,old,new in assets:w.writestr('payload/'+f,new)
 w.writestr('manifest.json',json.dumps([{'path':f,'old':sha(old),'new':sha(new)} for f,old,new in assets],indent=2));w.writestr('guards.json',json.dumps(guards,indent=2))
 w.write(R/'folding-panels.json','folding-panels.json');w.write(R/'folding-gates.json','folding-gates.json')
 w.writestr('Changelog.txt','0.79.8 – FRW5 Falttore\n(/) 29 Tore mit je vier seitlich nach aussen faltenden Fluegeln (116 Entities).\n(/) Torprofil und Verglasung angepasst. Hallenbeleuchtung, Gebaeude und Verkehr unveraendert.\nVor Kartenpatch alte 0.79.7-Torsteuerung deinstallieren; neue SDK-Torsteuerung getrennt installieren.\n')
print(out, out.stat().st_size, 'registry',sha(newreg),'panels',len(panels),'unchanged entities',54,'guards',len(guards))

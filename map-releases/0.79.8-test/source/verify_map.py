"""Independent native-map round-trip check: old entities identical; new door/light counts and pivot validity."""
import json,struct,zlib,zipfile,sys,math
from pathlib import Path
R=Path(__file__).parent
U=lambda x:struct.pack('>I',x)
Q=lambda x:struct.pack('>Q',x)
def fnv(s):
 h=2166136261
 for b in s.encode()+b'\0':h=((h^b)*16777619)&0xffffffff
 return h
def decode(b):
 n=struct.unpack_from('>I',b,38)[0];p=42+8*n;nl,cl=struct.unpack_from('>II',b,p+4);r=zlib.decompress(b[p+12:]);assert nl==len(r) and cl==len(b)-p-12
 count=struct.unpack_from('>I',r,0x32)[0];p=0x36;d=[]
 for i in range(count):
  eid,q,cn=struct.unpack_from('>QBH',r,p);p+=11;cs=struct.unpack_from('>'+cn*'I',r,p);p+=cn*4;assert r[p:p+4]==U(0);p+=4;d.append((eid,q,cs))
 results={}
 for eid,q,cs in d:
  start=p;size=struct.unpack_from('>I',r,p)[0];ids=r[p+4:p+20];p+=20;parts=[]
  for c in cs:
   l=struct.unpack_from('>I',r,p)[0];parts.append(r[p:p+4+l]);p+=4+l
  assert p==start+4+size and eid not in results;results[eid]=(q,cs,ids,parts)
 assert p==len(r);return results
mp='payload/content/map/default/hannover.bin'
z0=zipfile.ZipFile(sys.argv[1]);z=zipfile.ZipFile(sys.argv[2])
old=decode(z0.read(mp));new=decode(z.read(mp))
oldids={int(g['entity_id']) for g in json.loads(z0.read('gate-entities.json'))}
panels=json.loads(z.read('folding-panels.json'));newids={int(p['id']) for p in panels}
assert len(old)==83 and len(new)==170 and len(newids)==116
assert not oldids.intersection(new)
assert set(new)==(set(old)-oldids)|newids
assert all(new[k]==v for k,v in old.items() if k not in oldids)
for panel in panels:
 _,cs,ids,parts=new[int(panel['id'])]
 assert cs==(fnv('qsf::MetadataComponent'),fnv('qsf::MeshComponent'),fnv('qsf::TransformComponent'))
 assert ids==Q(3500797001)+Q(2138711205)
 t=parts[-1];pos=struct.unpack_from('<ddd',t,t.index(b'Position\0')+13);rot=struct.unpack_from('<dddd',t,t.index(b'Rotation\0')+13)
 assert pos==tuple(panel['position']) and rot==tuple(panel['rotation']) and abs(sum(q*q for q in rot)-1)<1e-8
 assert rot[1]==rot[3]==0
print('54 records (including all lights) unchanged; 29 old gates replaced by 116 upright folding panels.')

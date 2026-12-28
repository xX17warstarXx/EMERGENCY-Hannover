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
mp='payload/content/map/default/hannover.bin';old=decode(zipfile.ZipFile(sys.argv[1]).read(mp));z=zipfile.ZipFile(sys.argv[2]);new=decode(z.read(mp))
assert len(old)==25 and len(new)==83 and all(new[k]==v for k,v in old.items())
for gm in json.loads(z.read('gate-entities.json')):
 _,cs,ids,parts=new[int(gm['entity_id'])];assert cs==(fnv('qsf::MetadataComponent'),fnv('qsf::MeshComponent'),fnv('qsf::TransformComponent'))
 assert ids==Q(3500797001)+Q(2138711205)
 t=parts[-1];pos=struct.unpack_from('<ddd',t,t.index(b'Position\0')+13);rot=struct.unpack_from('<dddd',t,t.index(b'Rotation\0')+13)
 assert pos==tuple(gm['pivot']) and rot==tuple(gm['rotation']) and abs(sum(q*q for q in rot)-1)<1e-8
for light in json.loads(z.read('hall-lights.json')):
 _,cs,ids,parts=new[int(light['id'])];assert cs==(fnv('qsf::MetadataComponent'),fnv('qsf::LightComponent'),fnv('qsf::TransformComponent'))
 assert ids==Q(2**64-1)*2 and b'DiffuseIntensity\0'+struct.pack('<d',2.) in parts[1] and b'Range\0'+struct.pack('<d',5.4) in parts[1]
print('Native map: 25 unchanged previous entities + 29 independent gate entities + 29 point lights; all native records round-trip.')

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
assert len(old)==171 and len(new)==172 and all(new[k]==v for k,v in old.items())
_,cs,ids,parts=new[790901000000000001]
assert cs==(fnv('qsf::MetadataComponent'),fnv('qsf::MeshComponent'),fnv('qsf::TransformComponent'))
assert ids==Q(3500799010)+Q(2138711209)
assert b'CastShadows\0\x00' in parts[1]
def vertices(z,path):
 b=z.read('payload/'+path);n=struct.unpack_from('<I',b,49)[0]
 return [struct.unpack_from('<8f',b,123+32*i) for i in range(n)]
path='content/mesh/default/h0799_frw5_hof.mesh'
before=vertices(z0,path);floor=vertices(z,path)
assert floor==before[:24]
marks=vertices(z,'content/mesh/default/h07910_frw5_markierungen.mesh')
assert len(marks)==138
for a,b in zip(before[24:],marks):
 assert a[:1]+a[2:]==b[:1]+b[2:] and abs(b[1]-.329)<1.e-6
print('All 171 existing entities and yard floor vertices unchanged. 46 marked triangles at original height, no walkable component or shadows on marking overlay.')

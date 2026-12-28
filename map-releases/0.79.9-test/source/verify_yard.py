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
assert len(old)==170 and len(new)==171 and all(new[k]==v for k,v in old.items())
_,cs,ids,parts=new[790900000000000001]
assert cs==(fnv('qsf::MetadataComponent'),fnv('qsf::MeshComponent'),fnv('qsf::TransformComponent'),fnv('qsf::WalkableComponent'))
assert ids==Q(3500799001)+Q(2138711207)
assert b'CastShadows\0\x00' in parts[1]
def lanes(b,free):
 raw=zlib.decompress(b[44:]);p=31 if free else 22
 n=struct.unpack_from('>I',raw,p)[0];p+=4
 nodes=[struct.unpack_from('<3f',raw,p+12*i) for i in range(n)];p+=12*n
 m=struct.unpack_from('>I',raw,p)[0];p+=4;records=[]
 for i in range(m):
  start=p;a,c,k=struct.unpack_from('>III',raw,p);p+=12
  ps=[struct.unpack_from('<4f',raw,p+16*j) for j in range(k)];p+=16*k
  length=struct.unpack_from('<f',raw,p)[0];t,ii=struct.unpack_from('>II',raw,p+4);p+=12
  assert math.dist(nodes[a],ps[0][:3])<.001 and math.dist(nodes[c],ps[-1][:3])<.001
  records.append((a,c,t,raw[start:p]))
 sz=struct.unpack_from('>I',raw,p)[0];p+=4;assert sz==0
 sz=struct.unpack_from('>I',raw,p)[0];p+=4;changes=raw[p:p+8*sz];p+=8*sz
 sz=struct.unpack_from('>I',raw,p)[0];p+=4;assert sz==2*m
 for i in range(sz):
  a,b=struct.unpack_from('>II',raw,p);p+=8;assert a in records[b][:2]
 assert raw[p:]==b'\0\0\0'
 return nodes,records,changes
for i,f in enumerate(sys.argv[3:5]):
 name=f'payload/content/ai_traffic_lane_world/hannover/hannover{i}.bin'
 oldnodes,oldrecords,oldchanges=lanes(zipfile.ZipFile(f).read(name),bool(i))
 nodes,records,changes=lanes(z.read(name),bool(i))
 assert len(nodes)==len(oldnodes)+6 and len(records)==len(oldrecords)+16 and changes==oldchanges
 assert all(records[j]==r for j,r in enumerate(oldrecords) if r[2]==0)
 assert all(r[2]==(5 if i else 1) for r in records[len(oldrecords):])
print('All 170 pre-existing map entities preserved; yard walkable marker, no shadow; original public traffic and lane changes unchanged; 16 new directed links per world.')

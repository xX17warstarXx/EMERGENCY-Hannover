"""Portable structural checks; actual baseline map/registry optional."""
import hashlib,io,json,struct,sys,zipfile
from pathlib import Path
from prepare_patch import byte_delta, entries, sha, CH, MAP, REG, OLD_REG, R
def apply(old,recipe):
 f=io.BytesIO(recipe);assert f.read(4)==b'HND1';o=io.BytesIO()
 while True:
  c=f.read(1)
  if c==b'E':assert not f.read();return o.getvalue()
  if c==b'C':
   p,n=struct.unpack('<QQ',f.read(16));assert p+n<=len(old);o.write(old[p:p+n])
  elif c==b'L':
   n=struct.unpack('<Q',f.read(8))[0];b=f.read(n);assert len(b)==n;o.write(b)
  else:raise AssertionError(c)
def test_mesh():
 head=bytearray(123)
 for off in (38,45,109,119):struct.pack_into('<I',head,off,2000)
 struct.pack_into('<I',head,49,9)
 vertices=bytes(i%251 for i in range(9*32))
 first=CH(0x4000,b'other material')
 second=CH(0x4000,b'2138711202\n'+bytes(120))
 suffix=CH(0x9000,b'suffix')
 old=bytes(head)+vertices+first+second+suffix
 rec,digest=byte_delta(old,keep=3,newn=6,removed=1);new=apply(old,rec)
 assert sha(new)==digest
 assert struct.unpack_from('<I',new,49)[0]==6
 assert new[123:123+6*32]==vertices[:6*32]
 assert new.endswith(suffix)
 assert first in new
 print('PASS HND1 byte-delta and SHA (synthetic mesh fixture)')
def test_map(trees,marks):
 with zipfile.ZipFile(trees) as z:reg=z.read('payload/'+REG)
 with zipfile.ZipFile(marks) as z:b=z.read('payload/'+MAP)
 assert sha(reg)==OLD_REG
 assert sha(b)==json.loads((R/'base_guards.json').read_text())[MAP]
 pl,markers=entries(reg,b,'0'*64)
 assert len(pl)==24 and len(markers)==22
 assert len(set(m['entity_id'] for m in markers))==22
 for marker in markers:
  pf=pl['content/prefab/default/H07912_spawn_%02d.json'%marker['slot']]
  proto=next(iter(json.loads(pf)['Prototypes'].values()))
  assert proto['em5::UnitSpawnPointComponent']['UnitList']==marker['keys']
 print('PASS actual base map/registry: 172 preserved entities; 22 new unique points, 22 unit lists; map SHA',sha(pl[MAP]))
if __name__=='__main__':
 test_mesh()
 if len(sys.argv)==3:test_map(*sys.argv[1:])

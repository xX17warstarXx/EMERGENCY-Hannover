"""Verify export integrity and actual texture dimensions, not engine compatibility."""
from pathlib import Path
import struct,json,io
from PIL import Image
R=Path(__file__).resolve().parent
raw=(R/'models/05-83-01-Q4K.glb').read_bytes()
magic,version,n=struct.unpack_from('<4sII',raw);assert(magic==b'glTF' and version==2 and n==len(raw))
js,tag=struct.unpack_from('<I4s',raw,12);assert tag==b'JSON'
d=json.loads(raw[20:20+js]);off=20+js
length,tag=struct.unpack_from('<I4s',raw,off);assert tag==b'BIN\0' and off+8+length==n
binary=memoryview(raw)[off+8:]
for v in d['bufferViews']:assert v.get('byteOffset',0)+v['byteLength']<=length
sizes={}
for im in d['images']:
    v=d['bufferViews'][im['bufferView']];o=v.get('byteOffset',0)
    with Image.open(io.BytesIO(binary[o:o+v['byteLength']])) as png:
        assert png.size==(4096,4096);png.verify()
    sizes[im['name']]=[4096,4096]
assert len(sizes)==3
p=[p for m in d['meshes'] for p in m['primitives']]
assert all('TEXCOORD_0' in x['attributes'] and 'TANGENT' in x['attributes'] for x in p)
assert all('normalTexture' in m and 'baseColorTexture' in m['pbrMetallicRoughness'] and 'metallicRoughnessTexture' in m['pbrMetallicRoughness'] for m in d['materials'])
assert sum('PIVOT' in x.get('name','') and 'Feinprofil' not in x.get('name','') for x in d['nodes'])==4
assert sum('Feinprofil' in x.get('name','') for x in d['nodes'])==4
for m in ('BaseColor','ORM','Normal','LightMask','RetroreflectMask'):
    with Image.open(R/'textures'/('RTW058301_'+m+'_4K.png')) as im:assert im.size==(4096,4096);im.verify()
report={'status':'pass','embedded_4k_textures':sizes,'primitives_with_uv_and_tangents':len(p),'wheel_pivots':4,'tread_meshes':4,'standalone_4k_maps':5}
(R/'validation-report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))

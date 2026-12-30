"""Structural GLB validation, not an EM20, physics or hydraulic test."""
import json, struct, math
from pathlib import Path
R=Path(__file__).resolve().parent
raw=(R/'models/05-30-01.glb').read_bytes()
magic,version,n=struct.unpack_from('<4sII',raw)
assert magic==b'glTF' and version==2 and n==len(raw)
pos=12; chunks={}
while pos<n:
    size,tag=struct.unpack_from('<I4s',raw,pos);pos+=8
    assert size%4==0 and pos+size<=n
    chunks[tag]=raw[pos:pos+size];pos+=size
assert pos==n
doc=json.loads(chunks[b'JSON']); limit=len(chunks[b'BIN\0'])
for v in doc['bufferViews']:assert v.get('byteOffset',0)+v['byteLength']<=limit
nodes=doc['nodes']; names={o['name']:i for i,o in enumerate(nodes)}
assert len(names)==len(nodes)
parents={c:i for i,o in enumerate(nodes) for c in o.get('children',[])}
root=next(o for o in nodes if o.get('extras',{}).get('Funkrufname'))
assert root['extras']['Funkrufname']=='Florian Hannover 05/30-01'
assert root['extras']['Leiterteile']==5
assert not any('Kennzeichen' in n for n in names)
def child(parent, node):
    assert parents[names[node]]==names[parent],(parent,node)
chain=['DLK_TURNTABLE_YAW','DLK_ELEVATION']+[f'DLK_STAGE_{i}_SLIDE' for i in range(1,6)]+['DLK_JOINT_PITCH','DLK_JOINT_EXTENSION','DLK_BASKET_LEVEL']
for p,c in zip(chain, chain[1:]):child(p,c)
for name in chain:assert 'mesh' not in nodes[names[name]]
for i in (1,2):
    for s in ('L','R'):child(f'STABILIZER_{i}_{s}_SLIDE',f'STABILIZER_{i}_{s}_LEG')
assert sum('PIVOT' in n for n in names)==4
for mark in ('Mercedes Stern','RC400C Korbboden','DLK Heckwarnmarkierung','Hoch Geräteraum','Aufrichtzylinder'):
    assert any(n.startswith(mark) for n in names),mark
report=json.loads((R/'build-report.json').read_text())[0]
assert report['id']=='05-30-01'
w,l,h=report['bounds_xyz']
assert abs(l-10.06)<.15 and abs(h-3.20)<.12 and w<3.10
print('PASS: GLB, buffer extents, IDs, 4 wheel pivots, 5-stage chain, basket, joint, 4 stabilizers, nominal envelope (mirrors included).')
print(json.dumps(report,indent=2))

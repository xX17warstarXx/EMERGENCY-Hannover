"""Verify every expected file, GLB structure, embedded 4K PBR textures, independent wheel nodes."""
from pathlib import Path
import json,struct,hashlib
R=Path(__file__).resolve().parent
fleet=json.loads((R/'fleet_models.json').read_text())
reports=[]
expected={d['id'] for d in fleet if d['family']}
paths={p.stem.removesuffix('-Q4K'):p for p in (R/'models').glob('*-Q4K.glb')}
assert expected==set(paths),(expected-set(paths),set(paths)-expected)
for d in fleet:
    if not d['family']:continue
    p=paths[d['id']];raw=p.read_bytes()
    magic,ver,total=struct.unpack_from('<4sII',raw);assert (magic,ver,total)==(b'glTF',2,len(raw))
    l,t=struct.unpack_from('<I4s',raw,12);assert t==b'JSON';g=json.loads(raw[20:20+l]);n,b=struct.unpack_from('<I4s',raw,20+l);assert b==b'BIN\x00'
    blob=raw[28+l:28+l+n];assert len(blob)==n
    imgs=[]
    for im in g.get('images',[]):
        assert 'bufferView' in im;bv=g['bufferViews'][im['bufferView']];data=blob[bv.get('byteOffset',0):bv.get('byteOffset',0)+bv['byteLength']]
        assert data[:8]==b'\x89PNG\r\n\x1a\n';size=struct.unpack_from('>II',data,16);assert size==(4096,4096);imgs.append(size)
    assert len(imgs)>=3,(p,len(imgs))
    prims=[pr for m in g['meshes'] for pr in m['primitives']]
    assert all({'POSITION','NORMAL','TEXCOORD_0','TANGENT'}<=set(x['attributes']) for x in prims),(p,'missing vertex attributes')
    tris=sum(g['accessors'][pr['indices']]['count']//3 if 'indices'in pr else g['accessors'][pr['attributes']['POSITION']]['count']//3 for pr in prims)
    roots=[o for o in g['nodes'] if o.get('name','').endswith('_ROOT')];assert len(roots)==1,(p,'roots',len(roots))
    wheels=[o for o in g['nodes'] if o.get('name','').startswith('wheel_') and '_PIVOT' in o['name']];expected_w=0 if d['family'].startswith('ab_') else 8 if d['family'] in ('faun_crane','actros_tmb') else 6 if d['family'] in ('tgs_gtlf','tgs_wlf') else 4
    assert len(wheels)==expected_w,(p,len(wheels),expected_w)
    assert all(w.get('children') for w in wheels)
    # Validate that data accessor and buffer references stay inside binary buffer.
    for bv in g['bufferViews']:assert bv.get('byteOffset',0)+bv['byteLength']<=len(blob)
    report=dict(id=d['id'],file=p.name,sha256=hashlib.sha256(raw).hexdigest(),triangles=tris,images=len(imgs),image_dimensions=[4096,4096],wheel_pivots=len(wheels),primitives=len(prims),source_status=d['status'],bytes=len(raw))
    reports.append(report);print('PASS',d['id'],tris,len(imgs),len(wheels),flush=True)
out=dict(version='0.81.7',models=len(reports),vehicle_models=sum(not d['family'].startswith('ab_') for d in fleet if d['family']),containers=sum(d['family'].startswith('ab_') for d in fleet if d['family']),unresolved=[d['id'] for d in fleet if not d['family']],test_scope='GLB structural checks only; no QSF/EM20 integration or in-game validation',reports=reports)
(R/'validation-report.json').write_text(json.dumps(out,indent=2,ensure_ascii=False))
print(json.dumps({k:v for k,v in out.items() if k!='reports'},ensure_ascii=False))

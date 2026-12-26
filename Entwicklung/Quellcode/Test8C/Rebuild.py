"""Restore verified 0.77 railway and 8B water mesh; register their hashes.
Usage: python Rebuild.py Stable071.zip Integration077.zip MeshRepair8B.zip output_dir
"""
import zipfile, struct, hashlib, re, pathlib, sys, json, math
sha=lambda x:hashlib.sha256(x).hexdigest()
def check(test,msg):
    if not test:raise ValueError(msg)
base,prior,repair,out=sys.argv[1:]; out=pathlib.Path(out); (out/'Payload').mkdir(parents=True,exist_ok=True)
with zipfile.ZipFile(base) as s,zipfile.ZipFile(prior) as p,zipfile.ZipFile(repair) as r:
    orig=s.read('emergency_hannover/content/asset_package.bin'); prev=p.read('payload/content/asset_package.bin')
    check(sha(orig)=='a44ce7849fc7f110d6073692f16a779040c7a00cd71f04451f613d7c8953f49b','wrong baseline')
    check(sha(prev)=='8de13eb033b8f48e9e1576e43b0db440ba3b25da0ca21a281370671daf97d530','wrong 0.77')
    pkg=bytearray(orig); entries=[]
    for key,ident,source in [('railway',2109877579,p.read('payload/content/mesh/default/h56_railway.mesh')),('waterway',2109877584,r.read('Modelle/h56_waterway.mesh'))]:
        name='h56_'+key+'.mesh'; path='content/mesh/default/'+name; old=s.read('emergency_hannover/'+path)
        marker=struct.pack('>Q',ident)*2+b'\xff'*4+b'\x00\x00\x00\x04mesh\x00\x00\x00\x00@'
        check(orig.count(marker)==1 and prev.count(marker)==1,'ambiguous asset record')
        pos=orig.index(marker)+len(marker); oldreg=orig[pos:pos+64]; check(re.fullmatch(b'[0-9a-f]{64}',oldreg),'invalid old registry')
        if key=='railway':check(prev[prev.index(marker)+len(marker):prev.index(marker)+len(marker)+64]==sha(source).encode(),'0.77 registry mismatch')
        g=source.index(b'\n')+8; check(struct.unpack_from('<H',source,g)[0]==0x5000,'mesh format')
        verts=struct.unpack_from('<I',source,g+6)[0]; end=g+struct.unpack_from('<I',source,g+2)[0]; q=source.index(b'\n',end+6)+1
        check(source[end+6:q]==str(ident-2).encode()+b'\n','material ID mismatch')
        shared,count,large=struct.unpack_from('<?I?',source,q); ids=struct.unpack_from('<'+str(count)+('I' if large else 'H'),source,q+6)
        check(shared and count%3==0 and max(ids)<verts and all(len(set(ids[i:i+3]))==3 for i in range(0,count,3)),'invalid triangles')
        pkg[pos:pos+64]=sha(source).encode();(out/'Payload'/name).write_bytes(source)
        entries.append(dict(name=name,path=path,oldHash=sha(old).upper(),newHash=sha(source).upper(),registryBefore=oldreg.decode(),triangles=count//3,assetId=ident,offset=pos))
    check(len(pkg)==len(orig),'registry size changed')
    for i,(before,after) in enumerate(zip(orig,pkg)):
        check(before==after or any(e['offset']<=i<e['offset']+64 for e in entries),'unrelated registry byte changed')
    (out/'Payload'/'asset_package.bin').write_bytes(pkg)
    entries.append(dict(name='asset_package.bin',path='content/asset_package.bin',oldHash=sha(orig).upper(),newHash=sha(pkg).upper()))
    (out/'Manifest.json').write_text(json.dumps(dict(files=entries),indent=2)+'\n');print(json.dumps(entries,indent=2))

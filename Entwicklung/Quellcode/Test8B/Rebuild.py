"""Rebuild only the corrupted triangle indices using user's 0.56 source.
Usage: python Rebuild.py original056.zip stable071.zip output_directory
"""
import collections, hashlib, json, math, pathlib, struct, sys, zipfile

def require(ok, message):
    if not ok: raise ValueError(message)

def parse(d, old):
    require(d.startswith(b'\x00\x10[MeshSerializer_'), 'not expected mesh')
    g=d.index(b'\n')+8
    require(struct.unpack_from('<H',d,g)[0]==0x5000,'geometry missing')
    end=g+struct.unpack_from('<I',d,g+2)[0]
    n=struct.unpack_from('<I',d,g+6)[0]
    p=g+10
    require(struct.unpack_from('<H',d,p)[0]==0x5100,'declaration missing')
    p+=struct.unpack_from('<I',d,p+2)[0]
    require(struct.unpack_from('<H',d,p)[0]==0x5200,'buffer missing')
    stride=struct.unpack_from('<H',d,p+8)[0]
    require(stride==(32 if old else 28),'unexpected stride')
    require(p+16+n*stride==end,'unexpected vertex size')
    verts=[]
    for i in range(n):
        x,y,z=struct.unpack_from('<fff',d,p+16+i*stride)
        u,v=struct.unpack_from('<ff',d,p+16+i*stride+(24 if old else 12))
        require(all(math.isfinite(a) for a in (x,y,z,u,v)),'bad vertex')
        verts.append((x,y,z,u,v))
    require(struct.unpack_from('<H',d,end)[0]==0x4000,'submesh missing')
    q=d.index(b'\n',end+6)+1
    shared,count,large=struct.unpack_from('<?I?',d,q)
    require(shared and count%3==0 and large==old,'unexpected index format')
    start=q+6; fmt='<'+str(count)+('I' if large else 'H')
    indices=struct.unpack_from(fmt,d,start)
    return verts,indices,start,fmt

def area_y(verts, t):
    a,b,c=(verts[i] for i in t)
    return (b[2]-a[2])*(c[0]-a[0])-(b[0]-a[0])*(c[2]-a[2])

def sha(d): return hashlib.sha256(d).hexdigest().upper()
def read(z,k):
    matches=[n for n in z.namelist() if n.replace('\\','/').endswith('/h56_'+k+'.mesh')]
    require(len(matches)==1,'ambiguous mesh');return z.read(matches[0])

def main():
    source,stable,out=sys.argv[1:]; out=pathlib.Path(out);out.mkdir(parents=True,exist_ok=True)
    records=[]
    with zipfile.ZipFile(source) as a, zipfile.ZipFile(stable) as b:
        pkg=b.read('emergency_hannover/content/asset_package.bin')
        for k in ('railway','waterway'):
            old,d=read(a,k),read(b,k)
            ov,oi,_,_=parse(old,True); sv,si,start,fmt=parse(d,False)
            require(len(oi)==len(si),'index count mismatch')
            require(all(0<=i<len(ov) for i in oi),'source index range')
            def key(v):return (v[0],v[2],v[3],v[4])
            by=collections.defaultdict(list)
            for i,v in enumerate(sv):by[key(v)].append(i)
            remap=[];near=0;maxdelta=0
            for v in ov:
                hits=by[key(v)]
                if not hits:
                    hits=[i for i,w in enumerate(sv) if w[3:]==v[3:] and max(abs(v[0]-w[0]),abs(v[2]-w[2]))<=0.0001]
                    near+=1
                require(len(hits)==1,'mapping missing or ambiguous')
                w=sv[hits[0]];maxdelta=max(maxdelta,abs(v[0]-w[0]),abs(v[2]-w[2]));remap.append(hits[0])
            ni=tuple(remap[i] for i in oi)
            require(len(set(ni))==len(sv),'unreferenced vertex')
            for i in range(0,len(oi),3):
                require(area_y(ov,oi[i:i+3])>0 and area_y(sv,ni[i:i+3])>0,'wrong or degenerate triangle')
            packed=struct.pack(fmt,*ni); fixed=d[:start]+packed+d[start+len(packed):]
            require(len(fixed)==len(d),'size changed')
            require(parse(fixed,False)[1]==ni,'roundtrip failed')
            name='h56_'+k+'.mesh'; (out/name).write_bytes(fixed)
            records.append(dict(name=name,oldHash=sha(d),newHash=sha(fixed),sourceHash=sha(old),size=len(d),vertices=len(sv),triangles=len(ni)//3,exactMatches=len(ov)-near,nearMatches=near,maxPositionDeltaMeters=maxdelta,oldOutOfRange=sum(i>=len(sv) for i in si),oldZeroIndices=si.count(0),sourceTriangles=len(oi)//3))
    (out.parent/'Manifest.json').write_text(json.dumps(dict(packageHash=sha(pkg),models=records),indent=2)+'\n')
    print(json.dumps(records,indent=2))
if __name__=='__main__':main()

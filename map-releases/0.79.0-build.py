import pathlib,zipfile,struct,hashlib,json,sys,io,copy
import numpy as np
from PIL import Image
R=pathlib.Path(__file__).resolve().parent; W=R.parent
Z=zipfile.ZipFile(W/'upload/Hannover-Aktueller-Kartenstand-20261227-215215.zip')
def read(p):return Z.read(p.replace('/','\\'))
sha=lambda b:hashlib.sha256(b).hexdigest()
U=lambda x:struct.pack('>I',x)
Q=lambda x:struct.pack('>Q',x)
S=lambda x:U(len(x))+x+b'\0'
CH=lambda i,b:struct.pack('<HI',i,len(b)+6)+b
# Import only the read-only parser (the pack script has side effects).
src=(W/'frw5v2/Pack.py').read_text();exec(src[src.index('class Reader:'):src.index('h=parse(read(')])
meshpath='content/mesh/default/h56_building.mesh'
regpath='content/asset_package.bin'
old=read(meshpath); reg=read(regpath)
assert sha(old)=='9577e6a78946dbc422886f00be1678b85b8133ab77b8e741884f553e8e10b908'
n=struct.unpack_from('<I',old,49)[0];p=123+n*32
end=old.index(b'\n',p+6); shared,count,large=struct.unpack_from('<?I?',old,end+1)
start=end+7;stop=start+count*4
assert n==count==5895648 and shared and large
inds=sorted(set(map(int,(W/'test9b/Station-Triangle-Indizes.txt').read_text().split())))
assert len(inds)==735
# Enlarge the front sign while keeping the approved model unchanged otherwise.
v=np.load(W/'frw5v2/Modell/mesh-vertices.npy').copy()
params=json.loads((W/'frw5v2/Maße.json').read_text());a=np.array(params['map_axis']);c=np.array([a[2],0,-a[0]])
localx=v[:,:3]@a; localz=v[:,:3]@c
mask=(v[:,6]>=.25)&(v[:,6]<.5)&(v[:,7]>=.75)&(v[:,7]<1)&(localz>7.68)&(localz<7.80)&(v[:,1]>=9.849)&(v[:,1]<=11.101)
assert mask.sum()==36,mask.sum()
v[mask,:3]+=((localx[mask]*2.25)[:,None]*a).astype('f4') # 10.4 m wide
v[:,:3]+=np.array(params['origin'],dtype='f4')
newn=n+len(v)
mat,tex,derived=2138711202,2138711201,2138711203
# Delta recipe consists of old ranges and literals. Full hash is computed independently.
parts=[];delta=bytearray(b'HND1')
def literal(b):
 b=bytes(b);parts.append(b);delta.extend(b'L'+struct.pack('<Q',len(b))+b)
def reuse(o,l):
 if l:parts.append(old[o:o+l]);delta.extend(b'C'+struct.pack('<QQ',o,l))
prefix=bytearray(old[:123])
newsub=CH(0x4000,str(mat).encode()+b'\n'+struct.pack('<?I?',True,len(v),True)+np.arange(n,newn,dtype='<u4').tobytes()+CH(0x4010,struct.pack('<H',4)))
append=v.tobytes(); removed=len(inds)*12; change=len(append)-removed+len(newsub)
for off,inc in [(38,change),(45,len(append)),(109,len(append)),(119,len(append))]:
 struct.pack_into('<I',prefix,off,struct.unpack_from('<I',old,off)[0]+inc)
struct.pack_into('<I',prefix,49,newn)
assert struct.unpack_from('<H',prefix,43)[0]==0x5000
assert struct.unpack_from('<H',prefix,107)[0]==0x5200
assert struct.unpack_from('<H',prefix,117)[0]==0x5210
literal(prefix);reuse(123,n*32);literal(append)
subhead=bytearray(old[p:start]);struct.pack_into('<I',subhead,2,struct.unpack_from('<I',subhead,2)[0]-removed);struct.pack_into('<I',subhead,end+2-p,count-3*len(inds));literal(subhead)
last=start
for i in inds:
 pos=start+i*12;assert old[pos:pos+12]==struct.pack('<3I',i*3,i*3+1,i*3+2)
 reuse(last,pos-last);last=pos+12
reuse(last,stop-last)
# Preserve old operation chunk, then add new material submesh before bounds.
oldsubend=p+struct.unpack_from('<I',old,p+2)[0]
reuse(stop,oldsubend-stop);literal(newsub);reuse(oldsubend,len(old)-oldsubend);delta.extend(b'E')
new=b''.join(parts);assert len(new)==len(old)+change
assert new[123:123+n*32]==old[123:p]
assert struct.unpack_from('<I',new,38)[0]==len(new)-36
# Registry: preserve every record except the old mesh digest and its new material dependency.
h=parse(reg); pool=parse(read('hannover_pooltest/asset_package.bin'))
s=copy.deepcopy(h[4]);k=copy.deepcopy(h[5]); assert not {mat,tex,derived}&(set(s)|set(k)|set(pool[4]))
vh=parse((W/'frw5v2/Payload/asset_package.bin').read_bytes())
ids={2138711101:tex,2138711102:mat,2138711103:derived}
dn=f'_material_0_crgb_aa_{tex}_1_18446744073709551615_1_18446744073709551615_1'
matpath='content/material/hannover/h_frw5_release.material';ddspath='content/texture/_derived/'+dn+'.dds'
mb=(W/'frw5v2/Payload/material/hannover/h_frw5_station_v2.material').read_bytes().replace(b'2138711103',str(derived).encode())
dds=next((W/'frw5v2/Payload/texture/_derived').glob('*.dds')).read_bytes()
for o,g in ids.items():
 t,rev,fs,deps,extra,last=copy.deepcopy(vh[4][o])
 fs[2]={tex:b'h_frw5_release_c',mat:b'h_frw5_release',derived:dn.encode()}[g];fs[3]=b'Hannover 0.79.0 FRW5'
 if g==mat:fs[8]=sha(mb).encode()
 s[g]=(t,rev,fs,[[ids.get(x,x) for x in d] for d in deps],extra,last)
 if o in vh[5]:
  rev,ext,digest,d,meta=copy.deepcopy(vh[5][o])
  k[g]=(rev,ext,sha(mb if g==mat else dds).encode(),U(0)+Q(derived) if g==mat else d,meta)
oldid=2109877574
t,rev,fs,deps,extra,last=s[oldid]
assert k[oldid][2]==sha(old).encode()
deps[0].append(mat)
if fs[8]==sha(old).encode():fs[8]=sha(new).encode()
rev,ext,digest,d,meta=k[oldid];k[oldid]=(rev,ext,sha(new).encode(),d,meta)
# Preserve exact original registry header incl. description.
r=Reader(reg);r.take(18);r.s();r.s();r.s();r.take(1);head=reg[:r.p]
def sr(g,x):
 t,rev,fs,deps,extra,last=x;return Q(g)+U(t)+Q(g)+U(rev)+b''.join(S(f) for f in fs)+b''.join(U(len(d))+b''.join(Q(i) for i in d) for d in deps)+extra+S(last)
def cr(g,x):
 rev,ext,digest,d,meta=x;return Q(g)+Q(g)+U(rev)+S(ext)+S(digest)+U(len(d)//12)+d+U(len(meta))+b''.join(S(a)+S(b) for a,b in meta)
regnew=head+U(len(s))+b''.join(sr(g,x) for g,x in s.items())+U(len(k))+b''.join(cr(g,x) for g,x in k.items())
check=parse(regnew);assert check[4]==s and check[5]==k
for g in h[4]:
 if g!=oldid:assert check[4][g]==h[4][g]
for g in h[5]:
 if g!=oldid:assert check[5][g]==h[5][g]
manifest=[dict(path=meshpath,old=sha(old),new=sha(new),delta=True),dict(path=matpath,old='absent',new=sha(mb)),dict(path=ddspath,old='absent',new=sha(dds)),dict(path=regpath,old=sha(reg),new=sha(regnew))]
# Exact verified map BIN guard, no map file write necessary. See launcher guard.
mapguard={'content/map/default/hannover.bin':sha(read('content/map/default/hannover.bin'))}
name='Hannover-0.79.0-FRW5.zip'
with zipfile.ZipFile(R/name,'w',zipfile.ZIP_DEFLATED,compresslevel=8) as z:
 z.writestr('manifest.json',json.dumps(manifest,indent=2));z.writestr('guards.json',json.dumps(mapguard));z.writestr('payload/'+meshpath,delta);z.writestr('payload/'+matpath,mb);z.writestr('payload/'+ddspath,dds);z.writestr('payload/'+regpath,regnew)
 z.writestr('Changelog.txt','(+) FRW5-Neubau mit vier Gebäudeteilen und verbreitertem Frontschild.\n(-) 735 Standardwachen-Dreiecke entfernt.\n(/) Bestehende Karte, DLL und Fahrzeuglogik unverändert.\nIngame-Abnahme ausstehend.')
(R/'manifest-local.json').write_text(json.dumps(manifest,indent=2))
(R/'guards.json').write_text(json.dumps(mapguard))
# fixture only required files, not user project
for path,b in [(meshpath,old),(regpath,reg),('content/map/default/hannover.bin',read('content/map/default/hannover.bin'))]:
 f=R/'fixture'/path;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b)
print('station',len(v)//3,'triangles, old removed',len(inds),'delta size',len(delta),'archive', (R/name).stat().st_size, 'sha',sha((R/name).read_bytes()))

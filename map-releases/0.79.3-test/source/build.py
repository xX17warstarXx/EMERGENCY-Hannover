"""Generate 0.79.2 from the exact user-confirmed 0.79.1 patch + public 0.79.0 base."""
import pathlib,zipfile,struct,hashlib,json,sys,io,copy
import numpy as np
from PIL import Image
from registry_codec import Reader,parse
R=pathlib.Path(__file__).parent
base=zipfile.ZipFile(sys.argv[1]); priorpath=pathlib.Path(sys.argv[2]);prior=zipfile.ZipFile(priorpath)
sha=lambda b:hashlib.sha256(b).hexdigest()
U=lambda x:struct.pack('>I',x)
Q=lambda x:struct.pack('>Q',x)
S=lambda x:U(len(x))+x+b'\0'
CH=lambda i,b:struct.pack('<HI',i,len(b)+6)+b
def check(ok,msg):
 if not ok:raise ValueError(msg)
check(sha(priorpath.read_bytes())=='0001ef4a8094c6a1bd6d550e56d2584a8d246143bfa4aa33b920aad930de4191','Expected tested 0.79.1 ZIP')
entries={m['path']:m for m in json.loads(prior.read('manifest.json'))}
def apply(old,payload):
 r=io.BytesIO(payload);check(r.read(4)==b'HND1','delta magic');out=io.BytesIO()
 while True:
  flag=r.read(1)
  if flag==b'E':check(not r.read(1),'Trailing bytes');return out.getvalue()
  if flag==b'C':
   off,n=struct.unpack('<QQ',r.read(16));check(off+n<=len(old),'copy bounds');out.write(old[off:off+n])
  elif flag==b'L':
   n=struct.unpack('<Q',r.read(8))[0];b=r.read(n);check(len(b)==n,'literal bounds');out.write(b)
  else:raise ValueError('bad opcode')
def get(p):
 m=entries[p];old=None if m['old']=='absent' else base.read('emergency_hannover/'+p)
 check(('absent' if old is None else sha(old))==m['old'],'Base SHA '+p)
 data=prior.read('payload/'+p)
 if m.get('delta'):data=apply(old,data)
 check(sha(data)==m['new'],'Prior SHA '+p);return data
meshpath='content/mesh/default/h56_building.mesh'
regpath='content/asset_package.bin'
texpath='content/texture/_derived/_material_0_crgb_aa_2138711201_1_18446744073709551615_1_18446744073709551615_1.dds'
mappath='content/map/default/hannover.bin';minipath='content/texture/hannover/hannover_minimap.dds'
old=get(meshpath);n=struct.unpack_from('<I',old,49)[0];keep=5895648;p=123+n*32
firstEnd=p+struct.unpack_from('<I',old,p+2)[0];secondEnd=firstEnd+struct.unpack_from('<I',old,firstEnd+2)[0]
check(old[firstEnd+6:firstEnd+17]==b'2138711202\n','Wrong old FRW5 submesh')
params=json.loads((R/'Maße.json').read_text());v=np.load(R/'Modell/mesh-vertices.npy').copy()
check(n==keep+25478*3,'Wrong old vertex count')
v[:,:3]+=np.asarray(params['origin'],dtype='f4');newn=keep+len(v);append=v.tobytes()
newsub=CH(0x4000,b'2138711202\n'+struct.pack('<?I?',True,len(v),True)+np.arange(keep,newn,dtype='<u4').tobytes()+CH(0x4010,struct.pack('<H',4)))
vertexchange=(newn-n)*32;change=vertexchange+len(newsub)-(secondEnd-firstEnd)
prefix=bytearray(old[:123])
for off,inc in [(38,change),(45,vertexchange),(109,vertexchange),(119,vertexchange)]:struct.pack_into('<I',prefix,off,struct.unpack_from('<I',old,off)[0]+inc)
struct.pack_into('<I',prefix,49,newn)
recipe=bytearray(b'HND1');parts=[]
def literal(b):
 b=bytes(b);parts.append(b);recipe.extend(b'L'+struct.pack('<Q',len(b))+b)
def reuse(o,l):
 if l:parts.append(old[o:o+l]);recipe.extend(b'C'+struct.pack('<QQ',o,l))
literal(prefix);reuse(123,keep*32);literal(append);reuse(p,firstEnd-p);literal(newsub);reuse(secondEnd,len(old)-secondEnd);recipe.extend(b'E')
new=b''.join(parts)
check(len(new)==len(old)+change and struct.unpack_from('<I',new,38)[0]==len(new)-36,'Mesh length mismatch')
check(new[123:123+keep*32]==old[123:123+keep*32],'Unrelated vertex change')
check(new[123+newn*32:123+newn*32+(firstEnd-p)]==old[p:firstEnd],'Unrelated submesh change')
check(sha(apply(old,recipe))==sha(new),'Delta verification failed')
# Existing 1024x1024 DXT1 atlas and all mip levels; no extra asset IDs.
def dds(im,template):
 size=im.width;check(size==im.height and size==1024,'DDS size')
 head=bytearray(template[:128]);struct.pack_into('<I',head,20,size*size//2)
 b=[]
 for lev in range(11):
  k=max(1,size>>lev);buf=io.BytesIO();im.resize((k,k),Image.Resampling.BOX).save(buf,format='DDS',pixel_format='DXT1');x=buf.getvalue()[128:];check(len(x)==max(1,(k+3)//4)**2*8,'Mip mismatch');b.append(x)
 out=bytes(head)+b''.join(b);check(Image.open(io.BytesIO(out)).size==(1024,1024),'DDS invalid');return out
tex=get(texpath);atlas=Image.open(R/'Modell/FRW5-Atlas.png').convert('RGB');atlasdds=dds(atlas,tex)
reg=get(regpath);h=parse(reg);s=copy.deepcopy(h[4]);k=copy.deepcopy(h[5])
def cachehash(g,data,image=None):
 rev,ext,digest,dep,meta=k[g]
 if image is not None:
  avg=tuple(round(x) for x in np.asarray(image).mean(axis=(0,1)));meta=[(a,(' '.join(map(str,avg))).encode() if a==b'AverageImageColor' else b) for a,b in meta]
 k[g]=(rev,ext,sha(data).encode(),dep,meta)
cachehash(2109877574,new);cachehash(2138711203,atlasdds,atlas)
s[2138711201][2][8]=sha((R/'Modell/FRW5-Atlas.png').read_bytes()).encode()
r=Reader(reg);r.take(18);r.s();r.s();r.s();r.take(1);head=reg[:r.p]
def sr(g,x):
 t,rev,fs,deps,extra,last=x;return Q(g)+U(t)+Q(g)+U(rev)+b''.join(S(f) for f in fs)+b''.join(U(len(d))+b''.join(Q(i) for i in d) for d in deps)+extra+S(last)
def cr(g,x):
 rev,ext,digest,dep,meta=x;return Q(g)+Q(g)+U(rev)+S(ext)+S(digest)+U(len(dep)//12)+dep+U(len(meta))+b''.join(S(a)+S(b) for a,b in meta)
regnew=head+U(len(s))+b''.join(sr(g,x) for g,x in s.items())+U(len(k))+b''.join(cr(g,x) for g,x in k.items())
check(parse(regnew)[4:]==(s,k),'Registry roundtrip failed')
check(all(h[4][g]==s[g] for g in s if g!=2138711201),'Unexpected registry source change')
check(all(h[5][g]==k[g] for g in k if g not in (2109877574,2138711203)),'Unexpected registry cache change')
files={meshpath:(old,new,bytes(recipe),True),texpath:(tex,atlasdds,atlasdds,False),regpath:(reg,regnew,regnew,False)}
guards={mappath:sha(get(mappath)),minipath:sha(get(minipath))}
manifest=[]
out=R/'Hannover-0.79.3-FRW5-Wappen-Test.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=8) as z:
 for p,(before,after,payload,isdelta) in files.items():
  m={'path':p,'old':sha(before),'new':sha(after)}
  if isdelta:m['delta']=True
  manifest.append(m);z.writestr('payload/'+p,payload)
 z.writestr('manifest.json',json.dumps(manifest,indent=2));z.writestr('guards.json',json.dumps(guards,indent=2))
 z.writestr('Changelog.txt','0.79.3 - FRW5 visual fix and Hannover city arms\n(/) Three planting strips corrected using actual highway mesh; two trees relocated.\n(/) Baked facade signs replace overlapping letter meshes.\n(/) Desaturated brown-red brick and neutral trim.\n(/) Previously confirmed minimap and map file unchanged.\nCorrect Hannover city shield replaces generic cross. Requires tested 0.79.1.\n')
(R/'manifest.json').write_text(json.dumps(manifest,indent=2));(R/'guards.json').write_text(json.dumps(guards,indent=2))
print('New mesh triangles:',len(v)//3,'new mesh sha',sha(new),'archive',out.stat().st_size,sha(out.read_bytes()))

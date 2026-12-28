"""0.79.4 road appearance patch for confirmed 0.79.3. No native navigation mutation."""
import pathlib,zipfile,struct,hashlib,json,sys,io,zlib,copy
import numpy as np
from PIL import Image,ImageDraw
from registry_codec import Reader,parse
R=pathlib.Path(__file__).parent
base=zipfile.ZipFile(sys.argv[1]);pa=[zipfile.ZipFile(p) for p in sys.argv[2:4]]
sha=lambda b:hashlib.sha256(b).hexdigest()
U=lambda x:struct.pack('>I',x);Q=lambda x:struct.pack('>Q',x);S=lambda x:U(len(x))+x+b'\0'
def require(ok,msg):
 if not ok:raise ValueError(msg)
for p,h in zip(sys.argv[1:4],['2a2e3833c0f84470b822019e3d61ae46d3ff76d13b00a63a186e3602ed6e6623','0001ef4a8094c6a1bd6d550e56d2584a8d246143bfa4aa33b920aad930de4191','c5ce7bb66349b1cbb4b1460a0281e236b71deb6f2c314c16ca9c79902ccec760']):
 require(sha(pathlib.Path(p).read_bytes())==h,'Wrong source '+p)
entries=[{x['path']:x for x in json.loads(z.read('manifest.json'))} for z in pa]
def apply(old,b):
 r=io.BytesIO(b);require(r.read(4)==b'HND1','delta magic');out=io.BytesIO()
 while True:
  flag=r.read(1)
  if flag==b'E':require(not r.read(1),'Trailing delta');return out.getvalue()
  if flag==b'C':
   off,n=struct.unpack('<QQ',r.read(16));require(off+n<=len(old),'copy bounds');out.write(old[off:off+n])
  elif flag==b'L':
   n=struct.unpack('<Q',r.read(8))[0];l=r.read(n);require(len(l)==n,'literal bounds');out.write(l)
  else:raise ValueError('bad opcode')
def get(p):
 old=base.read('emergency_hannover/'+p) if 'emergency_hannover/'+p in base.namelist() else None
 for z,es in zip(pa,entries):
  if p not in es:continue
  e=es[p];require(('absent' if old is None else sha(old))==e['old'],'Unexpected base '+p)
  b=z.read('payload/'+p);old=apply(old,b) if e.get('delta') else b
  require(sha(old)==e['new'],'Unexpected patched hash '+p)
 require(old is not None,'Missing '+p);return old
texpath='content/texture/_derived/_material_0_crgb_aa_2109877566_1_18446744073709551615_1_18446744073709551615_1.dds'
regpath='content/asset_package.bin';mappath='content/map/default/hannover.bin'
tex=get(texpath);require(sha(tex)=='c11d4a15de19481d4bce1c0389c8b1cbefc739cb6a89431af70501558b598ebf','Wrong old road texture')
require(tex[84:88]==b'DXT1' and struct.unpack_from('<III',tex,12)==(4096,4096,8388608),'DDS header mismatch')
# Keep original surface classes and textures except the three asphalt types,
# service/driveways and concrete-paving strip. Neutral dark tones counteract
# warm game lighting, with subtle low-frequency and fine non-directional grain.
oldim=Image.open(io.BytesIO(tex)).convert('RGB');atlas=oldim.copy()
changed={0:(70,78,87),1:(85,92,100),2:(103,109,115),3:(146,147,145),14:(89,96,103)}
rng=np.random.default_rng(794);B=1024
for i,color in changed.items():
 x=i%4*B;y=i//4*B
 if i==3:
  tile=np.asarray(oldim.crop((x,y,x+B,y+B)),dtype=np.float32);gray=tile.mean(2);grain=np.clip(gray-gray.mean(),-15,15)*.6
 else:
  # seamless tile with a low contrast asphalt grain; no lava-like large blobs
  fine=rng.normal(0,1.7,(992,992));grain=np.pad(fine,((16,16),(16,16)),mode='wrap')
 rgb=np.clip(np.asarray(color)[None,None,:]+grain[:,:,None],0,255).astype('uint8')
 atlas.paste(Image.fromarray(rgb),(x,y))
# Encode only changed compressed blocks in each mip, copying other original
# atlas tiles byte-for-byte, and generate independent tile mips to avoid bleed.
tiles=[atlas.crop((i%4*B,i//4*B,(i%4+1)*B,(i//4+1)*B)) for i in range(16)]
parts=[tex[:128]];recipe=bytearray(b'HND1');recipe.extend(b'C'+struct.pack('<QQ',0,128))
def reuse(offset,n):
 if n:parts.append(tex[offset:offset+n]);recipe.extend(b'C'+struct.pack('<QQ',offset,n))
def literal(b):
 if b:parts.append(b);recipe.extend(b'L'+struct.pack('<Q',len(b))+b)
offset=128
for lev in range(13):
 dim=max(1,4096>>lev);blocks=max(1,(dim+3)//4);size=blocks*blocks*8
 if dim>=16:
  tile=dim//4;bpt=tile//4
  enc={}
  for i in changed:
   buf=io.BytesIO();tiles[i].resize((tile,tile),Image.Resampling.BOX).save(buf,format='DDS',pixel_format='DXT1');enc[i]=buf.getvalue()[128:];require(len(enc[i])==bpt*bpt*8,'Tile mip size')
  for row in range(blocks):
   ty=row//bpt;local=row%bpt
   for tx in range(4):
    i=ty*4+tx;length=bpt*8
    if i in changed:literal(enc[i][local*length:(local+1)*length])
    else:reuse(offset+(row*blocks+tx*bpt)*8,length)
 else:
  buf=io.BytesIO();atlas.resize((dim,dim),Image.Resampling.BOX).save(buf,format='DDS',pixel_format='DXT1');literal(buf.getvalue()[128:])
 offset+=size
require(offset==len(tex),'DDS length mismatch')
recipe.extend(b'E');newtex=b''.join(parts);require(len(newtex)==len(tex) and sha(apply(tex,recipe))==sha(newtex),'DDS delta mismatch')
actual=Image.open(io.BytesIO(newtex)).convert('RGB')
# Preview the actual encoded mip-0 (not a synthetic game screenshot).
sample=Image.new('RGB',(800,410),(240,240,240));d=ImageDraw.Draw(sample)
d.text((12,8),'ALT 0.79.3',fill=(0,0,0));d.text((412,8),'NEU 0.79.4',fill=(0,0,0))
for i,(idx,label) in enumerate([(0,'Hauptstrasse'),(1,'Nebenstrasse'),(2,'Asphaltweg'),(3,'Pflaster'),(14,'Zufahrt')]):
 for j,img in enumerate([oldim,actual]):
  x=idx%4*B;y=idx//4*B
  sm=img.crop((x+180,y+180,x+844,y+844)).resize((380,55),Image.Resampling.BOX)
  sample.paste(sm,(10+j*400,24+i*75))
  d.text((12+j*400,80+i*75),label,fill=(0,0,0))
sample.save(R/'Strassenmaterial-Vergleich.jpg',quality=90)
# The map stores doubles in the road entity transform. Correct tiny manual
# x/z displacement against original projected road graph and raise 2 cm.
# Terrain is flat y=.1 in all 256 chunks; rail remains y=.28.
rawmap=get(mappath);u=bytearray(zlib.decompress(rawmap[470:]));name=b'h56_highway\0'
require(u.count(name)==1,'Road instance ambiguous');ix=u.index(name);p=u.index(b'Position\0',ix)+13
oldpos=struct.unpack_from('<ddd',u,p)
require(np.allclose(oldpos,(-.159912109375,.03999999165534973,-.332763671875)),'Road transform unexpected')
require(u.count(b'MiniMap\0')==1,'Confirmed minimap missing')
# 0.20 local road mesh + 0.06 entity y = .26 world, .02 below existing rail.
struct.pack_into('<ddd',u,p,0.,.06,0.)
comp=zlib.compress(u,9);newmap=rawmap[:462]+U(len(u))+U(len(comp))+comp
require(zlib.decompress(newmap[470:])==u,'Map roundtrip')
reg=get(regpath);h=parse(reg);s=copy.deepcopy(h[4]);k=copy.deepcopy(h[5]);g=2109877568
rev,ext,digest,dep,meta=k[g];require(digest.decode()==sha(tex),'Road cache hash mismatch')
avg=tuple(round(x) for x in np.asarray(actual).mean(axis=(0,1)));meta=[(a,(' '.join(map(str,avg))).encode() if a==b'AverageImageColor' else b) for a,b in meta]
k[g]=(rev,ext,sha(newtex).encode(),dep,meta)
r=Reader(reg);r.take(18);r.s();r.s();r.s();r.take(1);head=reg[:r.p]
def sr(g,x):
 t,rev,fs,deps,extra,last=x;return Q(g)+U(t)+Q(g)+U(rev)+b''.join(S(f) for f in fs)+b''.join(U(len(d))+b''.join(Q(i) for i in d) for d in deps)+extra+S(last)
def cr(g,x):
 rev,ext,digest,dep,meta=x;return Q(g)+Q(g)+U(rev)+S(ext)+S(digest)+U(len(dep)//12)+dep+U(len(meta))+b''.join(S(a)+S(b) for a,b in meta)
regnew=head+U(len(s))+b''.join(sr(g,x) for g,x in s.items())+U(len(k))+b''.join(cr(g,x) for g,x in k.items())
require(parse(regnew)[4:]==(s,k),'Registry roundtrip')
files={texpath:(tex,newtex,bytes(recipe),True),mappath:(rawmap,newmap,newmap,False),regpath:(reg,regnew,regnew,False)}
guards={p:sha(get(p)) for p in ['content/mesh/default/h56_highway.mesh','content/mesh/default/h56_building.mesh','content/texture/hannover/hannover_minimap.dds','content/texture/_derived/_material_0_crgb_aa_2138711201_1_18446744073709551615_1_18446744073709551615_1.dds','content/ai_traffic_lane_world/hannover/hannover0.bin','content/ai_traffic_lane_world/hannover/hannover1.bin']}
manifest=[];out=R/'Hannover-0.79.4-Strassen-Test.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=8) as z:
 for p,(before,after,payload,isdelta) in files.items():
  m={'path':p,'old':sha(before),'new':sha(after)}
  if isdelta:m['delta']=True
  manifest.append(m);z.writestr('payload/'+p,payload)
 z.writestr('manifest.json',json.dumps(manifest,indent=2));z.writestr('guards.json',json.dumps(guards,indent=2));z.writestr('Changelog.txt','0.79.4 - Road surface test\n(/) Cool neutral asphalt and driveway/paving tiles, no strong brown mottling.\n(/) Road entity aligned to source road graph, 2cm raised; world height 0.26m, terrain 0.1m.\n(/) FRW5, minimap image, roads topology, lane worlds unchanged.\n')
(R/'manifest.json').write_text(json.dumps(manifest,indent=2));(R/'guards.json').write_text(json.dumps(guards,indent=2))
print('Road patch',out.stat().st_size,sha(out.read_bytes()),'transform',oldpos,'-> (0,0.06,0)')

"""Generate narrow 0.79.1 visual test delta from verified public 0.79.0 map."""
import pathlib,zipfile,struct,hashlib,json,sys,io,zlib,copy
import numpy as np
from PIL import Image,ImageDraw
R=pathlib.Path(__file__).parent
Z=zipfile.ZipFile(sys.argv[1])
BASE='emergency_hannover/'
def read(p):return Z.read(BASE+p)
sha=lambda b:hashlib.sha256(b).hexdigest()
U=lambda x:struct.pack('>I',x)
Q=lambda x:struct.pack('>Q',x)
S=lambda x:U(len(x))+x+b'\0'
CH=lambda i,b:struct.pack('<HI',i,len(b)+6)+b
def check(ok,msg):
 if not ok:raise ValueError(msg)
meshpath='content/mesh/default/h56_building.mesh'
regpath='content/asset_package.bin'
mappath='content/map/default/hannover.bin'
texpath='content/texture/_derived/_material_0_crgb_aa_2138711201_1_18446744073709551615_1_18446744073709551615_1.dds'
minipath='content/texture/hannover/hannover_minimap.dds'
old=read(meshpath)
check(sha(old)=='c5c3fd4994a2252cb7abd4490c446ad7d900fcb5ba28fd146e824427eab0f684','Unexpected released mesh')
n=struct.unpack_from('<I',old,49)[0];base=5895648; p=123+n*32
end=old.index(b'\n',p+6);shared,count,large=struct.unpack_from('<?I?',old,end+1)
start=end+7;stop=start+count*4
firstEnd=p+struct.unpack_from('<I',old,p+2)[0]
secondEnd=firstEnd+struct.unpack_from('<I',old,firstEnd+2)[0]
check(old[firstEnd+6:firstEnd+17]==b'2138711202\n','Wrong second material')
# The residual connected component is the complete, isolated old building section
# directly under the regenerated main station; exact published mesh hash is required.
remove=np.arange(71308,71446,dtype=np.int64)
idx=np.frombuffer(old,dtype='<u4',count=count,offset=start).reshape(-1,3)
vold=np.frombuffer(old,dtype='<f4',count=n*8,offset=123).reshape(n,8)
params=json.loads((R/'Maße.json').read_text());o=np.array(params['origin']);a=np.array(params['map_axis']);c=np.array([a[2],0,-a[0]])
local=vold[idx[remove],:3]-o
check((local@a).min()>-22 and (local@a).max()<26 and (local@c).min()>-9 and (local@c).max()<9,'Residual geometry moved')
check(np.isclose(local[:,:,1].max(),12),'Wrong residual roof')
v=np.load(R/'Modell/mesh-vertices.npy').copy()
v[:,:3]+=o.astype('f4');newn=base+len(v)
append=v.tobytes()
newsub=CH(0x4000,b'2138711202\n'+struct.pack('<?I?',True,len(v),True)+np.arange(base,newn,dtype='<u4').tobytes()+CH(0x4010,struct.pack('<H',4)))
vertexchange=(newn-n)*32; removed=len(remove)*12; change=vertexchange-removed+len(newsub)-(secondEnd-firstEnd)
prefix=bytearray(old[:123])
for off,inc in [(38,change),(45,vertexchange),(109,vertexchange),(119,vertexchange)]:
 struct.pack_into('<I',prefix,off,struct.unpack_from('<I',old,off)[0]+inc)
struct.pack_into('<I',prefix,49,newn)
subhead=bytearray(old[p:start]);struct.pack_into('<I',subhead,2,struct.unpack_from('<I',old,p+2)[0]-removed);struct.pack_into('<I',subhead,end+2-p,count-3*len(remove))
recipe=bytearray(b'HND1');parts=[]
def literal(b):
 b=bytes(b);parts.append(b);recipe.extend(b'L'+struct.pack('<Q',len(b))+b)
def reuse(o,l):
 if l:parts.append(old[o:o+l]);recipe.extend(b'C'+struct.pack('<QQ',o,l))
literal(prefix);reuse(123,base*32);literal(append);literal(subhead)
a0=start+int(remove[0])*12;a1=start+int(remove[-1]+1)*12
reuse(start,a0-start);reuse(a1,stop-a1);reuse(stop,firstEnd-stop);literal(newsub);reuse(secondEnd,len(old)-secondEnd);recipe.extend(b'E')
new=b''.join(parts)
check(len(new)==len(old)+change and struct.unpack_from('<I',new,38)[0]==len(new)-36,'Mesh length mismatch')
check(new[123:123+base*32]==old[123:123+base*32],'Changed unrelated vertices')
# DDS encoding with full verified mip chain.
def dds(im,template):
 size=im.width;check(size==im.height and size==1024,'DDS size')
 head=bytearray(template[:128]);struct.pack_into('<I',head,20,size*size//2)
 b=[]
 for lev in range(11):
  k=max(1,size>>lev);buf=io.BytesIO();im.resize((k,k),Image.Resampling.BOX).save(buf,format='DDS',pixel_format='DXT1');x=buf.getvalue()[128:];check(len(x)==max(1,(k+3)//4)**2*8,'Mip mismatch');b.append(x)
 out=bytes(head)+b''.join(b);check(Image.open(io.BytesIO(out)).size==(1024,1024),'DDS invalid');return out
# Build the minimap from the updated city geometry (all visible submeshes).
atlas=Image.open(R/'Modell/FRW5-Atlas.png').convert('RGB');atlasdds=dds(atlas,read(texpath))
im=Image.new('RGB',(1024,1024),(201,211,185));d=ImageDraw.Draw(im)
def draw_mesh(b,col):
 n=struct.unpack_from('<I',b,49)[0];stride=struct.unpack_from('<H',b,115)[0]
 v=np.frombuffer(b,dtype='<f4',count=n*stride//4,offset=123).reshape(n,-1)
 p=123+n*stride
 while p<len(b):
  chunk,l=struct.unpack_from('<HI',b,p)
  if chunk!=0x4000:break
  e=b.index(b'\n',p+6);shared,ct,large=struct.unpack_from('<?I?',b,e+1)
  check(shared and ct%3==0,'Unsupported minimap submesh')
  ix=np.frombuffer(b,dtype='<u4' if large else '<u2',count=ct,offset=e+7).reshape(-1,3)
  for j in range(0,len(ix),80000):
   x=v[ix[j:j+80000],:3][:,:,[0,2]]
   u=x[:,1]-x[:,0];w=x[:,2]-x[:,0];mask=np.abs(u[:,0]*w[:,1]-u[:,1]*w[:,0])>.005
   pix=np.rint((x[mask]+2500)*1023/5000).astype(np.int32)
   for tri in pix:d.polygon([tuple(pt) for pt in tri],fill=col)
  p+=l
for name,col in [('h56_waterway',(88,150,188)),('h56_highway',(117,120,117)),('h56_building',(177,158,142)),('h56_railway',(75,79,79))]:
 draw_mesh(new if name=='h56_building' else read('content/mesh/default/'+name+'.mesh'),col)
im.save(R/'Hannover-Minimap.png');mini=dds(im,read(texpath))
# Parse registry with the previously verified native records.
from registry_codec import Reader, parse
reg=read(regpath);h=parse(reg);s=copy.deepcopy(h[4]);k=copy.deepcopy(h[5]);mt=2138711093
miniRegistry=parse((R/'minimap-registry-template.bin').read_bytes())
check(mt not in s and mt not in k,'Minimap ID collision')
s[mt]=copy.deepcopy(miniRegistry[4][mt]);k[mt]=copy.deepcopy(miniRegistry[5][mt])
def cachehash(g,data,image=None):
 rev,ext,digest,dep,meta=k[g]
 if image is not None:
  avg=tuple(round(x) for x in np.asarray(image).mean(axis=(0,1)));meta=[(a,(' '.join(map(str,avg))).encode() if a==b'AverageImageColor' else b) for a,b in meta]
 k[g]=(rev,ext,sha(data).encode(),dep,meta)
cachehash(2109877574,new);cachehash(2138711203,atlasdds,atlas);cachehash(mt,mini,im)
s[2138711201][2][8]=sha((R/'Modell/FRW5-Atlas.png').read_bytes()).encode()
r=Reader(reg);r.take(18);r.s();r.s();r.s();r.take(1);head=reg[:r.p]
def sr(g,x):
 t,rev,fs,deps,extra,last=x;return Q(g)+U(t)+Q(g)+U(rev)+b''.join(S(f) for f in fs)+b''.join(U(len(d))+b''.join(Q(i) for i in d) for d in deps)+extra+S(last)
def cr(g,x):
 rev,ext,digest,dep,meta=x;return Q(g)+Q(g)+U(rev)+S(ext)+S(digest)+U(len(dep)//12)+dep+U(len(meta))+b''.join(S(a)+S(b) for a,b in meta)
regnew=head+U(len(s))+b''.join(sr(g,x) for g,x in s.items())+U(len(k))+b''.join(cr(g,x) for g,x in k.items())
check(parse(regnew)[4:]==(s,k),'Registry roundtrip failed')
# Add explicit MiniMap asset proxy property to the existing MapProperties record.
# The binary layout is inferred from same-map BorderTexture/TerrainAsset properties;
# no runtime engine validation has yet been performed. Preserve all unrelated bytes.
oldmap=read(mappath);check(sha(oldmap)=='aaaf000d210a0666adcb91b4d4e6a6e635ec9b287aa34fae2630dba3481ce54f','Wrong map base')
u=zlib.decompress(oldmap[470:]);check(len(u)==3078 and b'MiniMap\0' not in u,'Unexpected serialized map')
entity=0x143;group=0x157;groupLen=struct.unpack_from('>I',u,group)[0];endgroup=group+4+groupLen
check(groupLen==0x178 and u[group+4]==7 and u[0x164:0x16c]==b'MapName\0','MapProperties layout differs')
value=S(b'MiniMap')+bytes.fromhex('aa802c0b')+S(str(mt).encode())
prop=U(len(value))+value
uu=bytearray(u);struct.pack_into('>I',uu,entity,struct.unpack_from('>I',u,entity)[0]+len(prop));struct.pack_into('>I',uu,group,groupLen+len(prop));uu[group+4]=8
uu[endgroup:endgroup]=prop
compressed=zlib.compress(uu,9);mapnew=oldmap[:462]+U(len(uu))+U(len(compressed))+compressed
check(zlib.decompress(mapnew[470:])==uu and uu.count(b'MiniMap\0')==1,'Map roundtrip failed')
# Create patch with exact old and new SHA256; new texture is absent in base.
files={meshpath:(old,new,bytes(recipe),True),texpath:(read(texpath),atlasdds,atlasdds,False),minipath:(None,mini,mini,False),mappath:(oldmap,mapnew,mapnew,False),regpath:(reg,regnew,regnew,False)}
manifest=[]
with zipfile.ZipFile(R/'Hannover-0.79.1-FRW5-Minimap-Test.zip','w',zipfile.ZIP_DEFLATED,compresslevel=8) as z:
 for p,(before,after,payload,isdelta) in files.items():
  m={'path':p,'old':'absent' if before is None else sha(before),'new':sha(after)}
  if isdelta:m['delta']=True
  manifest.append(m);z.writestr('payload/'+p,payload)
 z.writestr('manifest.json',json.dumps(manifest,indent=2))
 z.writestr('Changelog.txt','(+) Eight street-facing and eight yard-facing gates; distinct geometric lettering, corrected windows, piers, roof and connected wings.\n(-) 138 residual triangles of the old building.\n(+) Courtyard surface, parking marks and visual landscaping.\n(+) Minimap texture and candidate explicit map reference.\nOffline verification only; test in game and roll back on engine error.\n')
(R/'manifest.json').write_text(json.dumps(manifest,indent=2))
print('New mesh triangles:',len(v)//3,'removed residual',len(remove),'new mesh sha',sha(new),'archive', (R/'Hannover-0.79.1-FRW5-Minimap-Test.zip').stat().st_size)

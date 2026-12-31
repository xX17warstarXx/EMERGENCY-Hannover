"""Generate original 4096px unique-UV PBR textures, deterministic and no photos.
No lighting baked into basecolor. Packed R=reserved white AO, G=rough, B=metal.
Normal map is tangent-space OpenGL (+Y) procedural micro-surface detail.
"""
import json,numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage
from pathlib import Path
R=Path(__file__).resolve().parent
S=4096
j=json.loads((R/'uv-data.json').read_text());mats=list(j['materials'])
ids={m:i+1 for i,m in enumerate(mats)}
mask=Image.new('L',(S,S),0);draw=ImageDraw.Draw(mask)
for obj in j['objects']:
    for mat,uv in obj['triangles']:
        pts=[(min(S-1,max(0,round(u*(S-1)))),min(S-1,max(0,round((1-v)*(S-1))))) for u,v in uv]
        draw.polygon(pts,fill=ids[mat])
a=np.array(mask)
coverage=float(np.count_nonzero(a)/a.size)
# Padding by nearest label up to 2px around packed islands, for bilinear filtering.
dist,idx=ndimage.distance_transform_edt(a==0,return_indices=True)
sel=(a==0)&(dist<=2)
a[sel]=a[idx[0][sel],idx[1][sel]]
del dist,idx,sel
Image.fromarray(a).save(R/'textures'/'UV-material-ID.png')
rng=np.random.default_rng(20261230)
def noise(size):
    im=Image.fromarray(rng.integers(0,256,(size,size),dtype=np.uint8))
    return (np.asarray(im.resize((S,S),Image.Resampling.BICUBIC),dtype=np.float32)-127.5)/127.5
coarse=noise(64);mid=noise(512);fine=(rng.integers(0,256,(S,S),dtype=np.uint8).astype(np.float32)-127.5)/127.5
# A low-amplitude height map for microroughness. Larger surface shape stays geometry.
height=.4*mid+.6*fine
gx=(np.roll(height,-1,axis=1)-np.roll(height,1,axis=1))*.5
gy=(np.roll(height,1,axis=0)-np.roll(height,-1,axis=0))*.5
base=np.zeros((S,S,3),np.uint8);orm=np.zeros_like(base);orm[:,:,0]=255;norm=np.zeros_like(base);norm[:]=[128,128,255]
lights=np.zeros_like(base);retro=np.zeros((S,S),np.uint8)
def srgb(a):return np.where(a<=.0031308,12.92*a,1.055*np.power(np.maximum(a,0),1/2.4)-.055)
def u8(a):return np.uint8(np.clip(a*255+.5,0,255))
for i,m in enumerate(mats,1):
    sel=a==i;d=j['materials'][m]
    lin=np.array(d['color'],np.float32)
    rgb=srgb(lin);r=d['roughness'];metal=d['metallic']
    amp=0.0;variation=.02;roughvar=.015
    if 'Reifen' in m:amp=.32;variation=.10;roughvar=.065;r=.81;metal=0;rgb=np.array([.094,.099,.100])
    elif 'Aluminium' in m:amp=.16;variation=.045;roughvar=.04;metal=.82;r=.34
    elif 'Chrom' in m:amp=.035;variation=.018;roughvar=.018;metal=.94;r=.21
    elif 'Kunststoff' in m or 'Spalt' in m:amp=.12;variation=.045;roughvar=.035;metal=0
    elif 'Glas' in m:amp=.008;variation=.012;roughvar=.008;metal=0;r=.15
    elif 'Leuchtorange' in m or 'RAL' in m:amp=.04;variation=.025;roughvar=.025;metal=.04;r=.29
    elif 'Reflex' in m:amp=.018;variation=.018;roughvar=.015;metal=.02;retro[sel]=255
    elif m in ['Blaulicht','LED blau','LED weiss','Ruecklicht','Blinker']:
        amp=.025;variation=.018;roughvar=.015;metal=0;r=.20
        lights[sel]=u8(rgb)
    # Subtle paint orange-peel, fine grit, plastic grain and rubber microtexture.
    v=(.60*coarse[sel]+.27*mid[sel]+.13*fine[sel])*variation
    z=rgb[None,:]*(1+v[:,None])
    base[sel]=u8(z)
    orm[sel,1]=u8(r+roughvar*(.65*mid[sel]+.35*fine[sel]))
    orm[sel,2]=u8(np.full(v.shape,metal))
    x=-gx[sel]*amp;y=-gy[sel]*amp
    length=np.sqrt(1+x*x+y*y)
    norm[sel]=u8(np.stack((x/length*.5+.5,y/length*.5+.5,1/length*.5+.5),axis=-1))
for image,name in [(base,'BaseColor'),(orm,'ORM'),(norm,'Normal'),(lights,'LightMask'),(retro,'RetroreflectMask')]:
    Image.fromarray(image).save(R/'textures'/('RTW058301_'+name+'_4K.png'),compress_level=4)
report={'resolution':[S,S],'uv_coverage':round(coverage,4),'material_count':len(mats),'maps':['BaseColor','ORM (AO white placeholder, roughness, metallic)','Normal (+Y)','LightMask (not emissive by default)','RetroreflectMask (engine integration)'],'source':'Procedural, unique UV layout; original geometry and markings; no reused photos or game assets'}
(R/'texture-report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report),flush=True)

import numpy as np,zipfile,struct,sys
from PIL import Image,ImageDraw,ImageFilter
from pathlib import Path
R=Path(__file__).parent
Z=zipfile.ZipFile(sys.argv[1])
a=np.array([.415,0,.9098269]);a/=np.linalg.norm(a);c=np.array([a[2],0,-a[0]]);o=np.array([-1209.,0.,-504.])
scale=12;x0=-60;z0=-35;W=120*scale;H=115*scale
def px(x,z):return ((x-x0)*scale,(z-z0)*scale)
def draw_mesh(name,im,colors):
 b=Z.read('emergency_hannover/content/mesh/default/'+name+'.mesh');n=struct.unpack_from('<I',b,49)[0];stride=struct.unpack_from('<H',b,115)[0]
 v=np.frombuffer(b,dtype='<f4',count=n*stride//4,offset=123).reshape(n,-1)
 p=123+n*stride;d=ImageDraw.Draw(im);i=0
 while p<len(b):
  chunk,l=struct.unpack_from('<HI',b,p)
  if chunk!=0x4000:break
  e=b.index(b'\n',p+6);shared,ct,large=struct.unpack_from('<?I?',b,e+1);ix=np.frombuffer(b,dtype='<u4' if large else '<u2',count=ct,offset=e+7).reshape(-1,3)
  hit=0
  for j in range(0,len(ix),80000):
   q=v[ix[j:j+80000],:3];m=((q[:,:,0]>o[0]-120).any(1)&(q[:,:,0]<o[0]+120).any(1)&(q[:,:,2]>o[2]-120).any(1)&(q[:,:,2]<o[2]+120).any(1));q=q[m]-o
   x=q@a;z=q@c
   m=(x.max(1)>x0)&(x.min(1)<x0+W/scale)&(z.max(1)>z0)&(z.min(1)<z0+H/scale)
   x=x[m];z=z[m];hit+=len(x)
   for xx,zz in zip(x,z):
    d.polygon([px(xx[k],zz[k]) for k in range(3)],fill=colors[i%len(colors)])
  print(name,i,b[p+6:e],hit)
  p+=l;i+=1
mask=Image.new('L',(W,H));draw_mesh('h56_highway',mask,[255]);mask.save(R/'road-mask.png')
im=Image.new('RGB',(W,H),(220,220,220));draw_mesh('h56_highway',im,[(125,85,50),(125,125,125),(70,80,120),(145,110,80)]);d=ImageDraw.Draw(im)
strips=[(-36.0,-12.1,12.0,2.1),(27.0,-2.5,3.8,13.0),(27.0,23,3.5,22.0),(25.2,56.3,4.1,15.0),(-43.8,17.0,3.0,12.0),(-43.8,42.5,3.0,14.0)]
trees=[(-42,-11.4,5.7,2.0),(-29,-11.3,4.7,1.7),(27,.0,6.4,2.1),(27,19,5.5,1.8),(27,39,6.2,2.0),(26.5,57,6.8,2.3),(-43.8,17,5.1,1.7),(-43.8,39,5.9,2.1),(-43.8,47,5.3,1.8)]
for i,(x,z,w,dep) in enumerate(strips): 
 d.rectangle([px(x-w/2,z-dep/2),px(x+w/2,z+dep/2)],outline=(255,0,0),width=3);d.text(px(x,z),str(i+1),fill=(0,0,0))
for i,(x,z,h,rad) in enumerate(trees):
 d.ellipse([px(x-rad,z-rad),px(x+rad,z+rad)],outline=(0,150,0),width=3);d.text(px(x,z),'T'+str(i+1),fill=(0,0,0))
for x,z,w,dep in [(0,0,47.5,15.2),(-33.7,-1.7,19.9,15),(-6,57.5,55,14.5),(-32,42,13.2,16.5),(-32,27.05,13.2,13.4)]:
 d.rectangle([px(x-w/2,z-dep/2),px(x+w/2,z+dep/2)],outline='blue',width=3)
for i in range(-50,60,10):d.text(px(i,-30),str(i),fill='black')
for i in range(-30,80,10):d.text(px(-58,i),str(i),fill='black')
im.resize((720,690)).save(R/'road-inspect.jpg')
import json
params=json.loads((R/'Maße.json').read_text())
expanded=np.asarray(mask.filter(ImageFilter.MaxFilter(15)))>0
def check_clear(x,z,w,d):
 i=int((x-x0-w/2)*scale);j=int((z-z0-d/2)*scale)
 ii=int((x-x0+w/2)*scale+1);jj=int((z-z0+d/2)*scale+1)
 assert not expanded[j:jj,i:ii].any(),('Road overlap',x,z,w,d)
for x,z,w,d in params['strips']:check_clear(x,z,w,d)
for x,z,h,r in params['trees']:check_clear(x,z,2*r,2*r)
print('All 8 planting strips and 9 tree footprints clear of roads with ~0.6m buffer.')
# Second diagram shows the corrected green strips on the actual road projection.
im=Image.new('RGB',(W,H),(220,220,220));draw_mesh('h56_highway',im,[(125,85,50)]);d=ImageDraw.Draw(im)
for x,z,w,dep in params['strips']:d.rectangle([px(x-w/2,z-dep/2),px(x+w/2,z+dep/2)],fill=(50,115,45))
for x,z,h,r in params['trees']:d.ellipse([px(x-r,z-r),px(x+r,z+r)],outline=(15,75,25),width=3)
for x,z,w,dep in [(0,0,47.5,15.2),(-33.7,-1.7,19.9,15),(-6,57.5,55,14.5),(-32,42,13.2,16.5),(-32,27.05,13.2,13.4)]:
 d.rectangle([px(x-w/2,z-dep/2),px(x+w/2,z+dep/2)],outline='blue',width=3)
im.resize((720,690)).save(R/'road-fixed.jpg')
